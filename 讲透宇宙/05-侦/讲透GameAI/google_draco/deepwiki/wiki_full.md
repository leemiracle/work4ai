# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitignore
- CMakeLists.txt
- README.md
- cmake/draco_install.cmake
- cmake/draco_options.cmake
- cmake/draco_targets.cmake
- docs/_config.yml
- docs/index.md
- javascript/npm/draco3d/README.md
- javascript/npm/draco3dgltf/README.md

</details>



Draco is an open-source library for compressing and decompressing 3D geometric meshes and point clouds. It is designed to improve the storage and transmission of 3D graphics by significantly reducing file sizes without compromising visual fidelity. This enables faster downloads, quicker loading of 3D graphics in browsers, and reduced bandwidth requirements for VR and AR applications.

This wiki provides documentation for the Draco codebase, explaining its architecture, components, and usage.

## Core Architecture

Draco is organized into several key components that handle different aspects of 3D geometry compression and decompression, ranging from core data structures to specialized algorithms like EdgeBreaker.

### System Component Diagram
The following diagram maps high-level system components to their respective implementation areas within the repository.

```mermaid
flowchart TD
    subgraph "Core Library Components"
        Encoder["Encoder Classes<br>src/draco/compression"]
        Decoder["Decoder Classes<br>src/draco/compression"]
        Transcoder["draco_transcoder<br>src/draco/tools"]
        MeshStructures["Mesh Data Structures<br>src/draco/mesh"]
        PointCloudStructures["PointCloud Data Structures<br>src/draco/point_cloud"]
        FormatHandlers["Format I/O<br>src/draco/io"]
    end
    
    subgraph "User Interfaces"
        CLI["Command Line Tools<br>src/draco/tools"]
        CPPApi["C++ API"]
        JSApi["JavaScript API<br>src/draco/javascript"]
    end
    
    subgraph "Third-Party Integrations"
        Maya["Maya Plugin"]
        Unity["Unity Plugin"]
        ThreeJS["THREE.js Integration"]
    end
    
    Input["Input 3D Files<br>(OBJ, PLY, STL, glTF)"] --> FormatHandlers
    FormatHandlers --> Encoder
    Encoder --> DracoFile["Compressed .drc File"]
    DracoFile --> Decoder
    DracoFile --> Transcoder
    Decoder --> OutputMesh["Reconstructed Mesh/PointCloud"]
    Transcoder --> GltfOutput["glTF with Draco compression"]
    
    CLI --> Encoder
    CLI --> Decoder
    CLI --> Transcoder
    CPPApi --> Encoder
    CPPApi --> Decoder
    JSApi --> WebDecoder["draco_decoder.js"]
    
    MeshStructures --- Encoder
    MeshStructures --- Decoder
    PointCloudStructures --- Encoder
    PointCloudStructures --- Decoder
```

Sources: [CMakeLists.txt:92-151](), [javascript/npm/draco3d/README.md:15-29](), [javascript/npm/draco3dgltf/README.md:9-20]()

## Code Organization

The core functionality of Draco is implemented in C++ with interfaces for JavaScript (via Emscripten), command-line tools, and plugins.

### Data Model Entities
The following diagram illustrates the relationship between core C++ classes and the data flow during encoding/decoding.

```mermaid
classDiagram
    class GeometryAttribute {
        +attribute_type()
        +data_type()
        +num_components()
    }
    
    class PointAttribute {
        +indices_map_
        +GetAddress()
    }
    
    class PointCloud {
        +num_points_
        +AddAttribute()
        +attribute(attribute_id)
    }
    
    class Mesh {
        +num_faces_
        +SetFace(face_id, face)
        +GetFace(face_id)
    }
    
    class Encoder {
        +EncodeMeshToBuffer()
        +EncodePointCloudToBuffer()
    }
    
    class Decoder {
        +DecodeMeshFromBuffer()
        +DecodePointCloudFromBuffer()
    }
    
    GeometryAttribute <|-- PointAttribute
    PointCloud o-- PointAttribute : contains
    PointCloud <|-- Mesh
    Encoder ..> PointCloud : processes
    Decoder ..> PointCloud : reconstructs
```

Sources: [src/draco/attributes/geometry_attribute.h:32-150](), [src/draco/attributes/point_attribute.h:35-180](), [CMakeLists.txt:92-106]()

## Compression Pipeline

Draco uses a pipeline approach to compress and decompress 3D geometries, applying different techniques depending on whether the input is a mesh (with connectivity) or a point cloud.

```mermaid
flowchart TD
    subgraph "Compression Pipeline"
        Input["Input 3D Model"] --> ReadMesh["draco::ReadMeshFromFile"]
        ReadMesh --> TypeCheck["Detect Geometry Type"]
        TypeCheck -->|"Mesh"| MeshPrep["Prepare Mesh"]
        TypeCheck -->|"Point Cloud"| AttrEncode["draco::AttributesEncoder"]
        MeshPrep --> ConnEncode["Connectivity Encoding"]
        MeshPrep --> MeshAttrEncode["Mesh Attributes Encoding"]
        ConnEncode --> EdgeBreaker["EdgeBreaker Algorithm"]
        ConnEncode --> Sequential["Sequential Algorithm"]
        EdgeBreaker & Sequential --> Entropy1["Entropy Encoding"]
        MeshAttrEncode & AttrEncode --> Prediction["Prediction Schemes"]
        Prediction --> Quantization["draco::AttributeQuantizationTransform"]
        Quantization --> Entropy2["Attribute Entropy Encoding"]
        Entropy1 & Entropy2 --> Metadata["draco::Metadata"]
        Metadata --> DracoFile["Draco File (.drc)"]
    end
    
    subgraph "Decompression Pipeline"
        DracoFile --> ParseHeader["draco::DecoderBuffer"]
        ParseHeader --> DecodeType["Detect Geometry Type"]
        DecodeType -->|"Mesh"| DecodeConn["Decode Connectivity"]
        DecodeType -->|"Point Cloud"| DecodeAttr["draco::AttributesDecoder"]
        DecodeConn --> DecoderAlgo["EdgeBreaker/Sequential Decoder"]
        DecoderAlgo --> DecodeAttr
        DecodeAttr --> Transform["Apply Attribute Transforms"]
        Transform --> Reconstruct["Reconstruct Geometry"]
        Reconstruct --> Output["Output 3D Model"]
    end
```

Sources: [CMakeLists.txt:93-151](), [javascript/npm/draco3d/README.md:19-27](), [javascript/npm/draco3dgltf/README.md:61-63]()

## Key Features

1.  **Mesh Compression**:
    *   Connectivity encoding using EdgeBreaker or Sequential algorithms.
    *   Attribute compression with prediction and quantization.
2.  **Point Cloud Compression**:
    *   Efficient encoding of position, color, normal, and custom attributes.
    *   kD-tree based point cloud encoding.
3.  **Attribute Compression**:
    *   Supports positions, normals, colors, texture coordinates, and generic attributes.
    *   Configurable quantization levels for precision control (e.g., `NORMAL` quantization defaults to 8 [README.md:121-121]()).
4.  **Format Support**:
    *   Input/Output: OBJ, PLY, STL, and glTF via the `draco_transcoder` [README.md:71-73]().
5.  **Metadata Support**:
    *   Partial support for glTF extensions like `EXT_mesh_features` and `EXT_structural_metadata` [README.md:45-46]().

Sources: [README.md:148-152](), [javascript/npm/draco3d/README.md:19-27](), [cmake/draco_options.cmake:79-86]()

## Platform Support and Integration

Draco is designed to work across multiple platforms. The library can be built as a static or shared library [cmake/draco_install.cmake:63-84]().

*   **Web Integration**: JavaScript and WebAssembly (WASM) decoders are hosted on GStatic for optimized browser caching [README.md:101-107]().
*   **Plugins**: Official support for Maya and Unity plugins [cmake/draco_install.cmake:86-92]().
*   **Node.js**: NPM packages `draco3d` and `draco3dgltf` provide Node.js compatible wrappers for encoding and decoding [javascript/npm/draco3d/README.md:33-36]().

Sources: [README.md:129-133](), [cmake/draco_install.cmake:54-61](), [javascript/npm/draco3dgltf/README.md:9-12]()

## Command Line Tools

Draco includes several executable tools:

| Tool | Purpose |
| :--- | :--- |
| `draco_encoder` | Compresses 3D models (OBJ, PLY) into `.drc` files. |
| `draco_decoder` | Decompresses `.drc` files into OBJ or PLY. |
| `draco_transcoder` | Handles glTF assets, including bitstream-specific features [README.md:75-77](). |

Sources: [cmake/draco_install.cmake:54-61](), [README.md:71-73]()

## Versioning

Draco follows a versioned release cycle. Major updates often include performance improvements (e.g., 200% increase in NPM performance in v1.4.0 [README.md:117-117]()) and security fixes.

*   **Current Version**: 1.5.7 [README.md:17-17]().
*   **Bitstream Compatibility**: The `DRACO_GLTF_BITSTREAM` flag limits features to those defined in the Draco glTF specification [README.md:75-77]().

Sources: [README.md:17-23](), [cmake/draco_options.cmake:119-121]()

---

# Page: Getting Started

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

# Page: Building Draco

# Building Draco

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitmodules
- BUILDING.md
- CMakeLists.txt
- cmake/draco_build_definitions.cmake
- cmake/draco_flags.cmake
- cmake/draco_install.cmake
- cmake/draco_options.cmake
- cmake/draco_sanitizer.cmake
- cmake/draco_targets.cmake
- cmake/toolchains/android-ndk-common.cmake
- cmake/toolchains/arm-ios-common.cmake
- cmake/toolchains/arm64-android-ndk-libcpp.cmake
- cmake/toolchains/arm64-ios.cmake
- cmake/toolchains/arm64-linux-gcc.cmake
- cmake/toolchains/armv7-android-ndk-libcpp.cmake
- cmake/toolchains/armv7-ios.cmake
- cmake/toolchains/armv7-linux-gcc.cmake
- cmake/toolchains/armv7s-ios.cmake
- cmake/toolchains/i386-ios.cmake
- cmake/toolchains/x86-android-ndk-libcpp.cmake
- cmake/toolchains/x86_64-android-ndk-libcpp.cmake
- cmake/toolchains/x86_64-ios.cmake

</details>



This document provides detailed instructions for building the Draco 3D Data Compression library from source. It covers build configurations for multiple platforms including Linux, macOS, Windows, iOS, Android, and WebAssembly.

## Build System Overview

Draco uses CMake as its build system, which generates platform-specific build files (like Makefiles, Visual Studio projects, or Xcode projects). The build system is organized as follows:

### Build Process Flow
Title: Draco Build Lifecycle
```mermaid
flowchart TD
    subgraph "Build_Process"
        CMakeConfig["draco_setup_options()"]
        PlatformBuild["Platform-specific Build"]
        Output["Build Artifacts"]
        Installation["draco_setup_install_target()"]
    end
    
    subgraph "Input_Files"
        Sources["Draco Source Files"]
        CMakeFiles["CMakeLists.txt"]
        ToolchainFiles["cmake/toolchains/*.cmake"]
    end
    
    subgraph "Outputs"
        Libraries["draco_static / draco_shared"]
        Executables["draco_encoder / draco_decoder"]
        Headers["draco_features.h"]
        CMakeConfigPkg["draco-config.cmake"]
    end
    
    Sources --> CMakeConfig
    CMakeFiles --> CMakeConfig
    ToolchainFiles --> CMakeConfig
    
    CMakeConfig --> PlatformBuild
    PlatformBuild --> Output
    Output --> Installation
    
    Installation --> Libraries
    Installation --> Executables
    Installation --> Headers
    Installation --> CMakeConfigPkg
```
Sources: [CMakeLists.txt:15-90](), [cmake/draco_build_definitions.cmake:36-157](), [cmake/draco_install.cmake:25-123]()

## Prerequisites

To build Draco, you need:

1. **CMake** version 3.12 or higher [CMakeLists.txt:15-15]()
2. A C++ compiler with C++11 support (or C++17 for transcoder) [CMakeLists.txt:16-18](), [cmake/draco_targets.cmake:112-112]()
3. Git (for cloning the repository and submodules) [BUILDING.md:80-87]()

For extended functionality:
- **Transcoder support**: Requires submodules (Eigen, gulrak/filesystem, TinyGLTF) [BUILDING.md:181-195]()
- **Web builds**: Requires Emscripten [cmake/draco_emscripten.cmake:1-100]()
- **Mobile platforms**: Requires appropriate SDKs and toolchains [cmake/toolchains/arm-ios-common.cmake:20-30]()

## Basic Build Instructions

Draco does not support in-source builds. You must create a separate build directory [CMakeLists.txt:29-38]().

```bash
# Clone the repository
git clone https://github.com/google/draco.git
cd draco

# Create a build directory
mkdir build_dir && cd build_dir

# Run CMake configuration
cmake ../

# Build the library
cmake --build .
```
Sources: [BUILDING.md:22-46](), [CMakeLists.txt:29-38]()

## CMake Configuration Options

Draco provides numerous build options to customize the library. These are managed via the `draco_option` macro [cmake/draco_options.cmake:25-55]().

| Option | Description | Default |
|--------|-------------|---------|
| `DRACO_FAST` | Try to build faster libs (e.g., -O3 or /Ox) | OFF |
| `DRACO_MESH_COMPRESSION` | Enable mesh compression | ON |
| `DRACO_POINT_CLOUD_COMPRESSION` | Enable point cloud compression | ON |
| `DRACO_TRANSCODER_SUPPORTED` | Enable the Draco transcoder (requires C++17) | OFF |
| `DRACO_TESTS` | Enables unit tests | OFF |
| `DRACO_WASM` | Enables WebAssembly support | OFF |
| `DRACO_UNITY_PLUGIN` | Build plugin library for Unity | OFF |
| `DRACO_MAYA_PLUGIN` | Build plugin library for Maya | OFF |
| `DRACO_ANIMATION_ENCODING` | Enable animation encoding | OFF |
| `DRACO_INSTALL` | Enable installation targets | ON |
| `DRACO_BUILD_EXECUTABLES` | Enable building encoder/decoder tools | ON |

Sources: [cmake/draco_options.cmake:64-142](), [cmake/draco_build_definitions.cmake:40-46](), [BUILDING.md:74-145]()

## Draco Build Targets

The build system generates targets using specialized macros like `draco_add_executable` and `draco_add_library` [cmake/draco_targets.cmake:54-182]().

Title: Draco Target Hierarchy
```mermaid
graph TD
    subgraph "Core_Libraries"
        draco_static["draco_static"]
        draco_shared["draco_shared"]
    end
    
    subgraph "Command_Line_Tools"
        draco_encoder["draco_encoder"]
        draco_decoder["draco_decoder"]
        draco_transcoder["draco_transcoder"]
    end
    
    subgraph "Plugins"
        dracodec_unity["dracodec_unity"]
        draco_maya_wrapper["draco_maya_wrapper"]
    end
    
    draco_static --> draco_encoder
    draco_static --> draco_decoder
    draco_static --> draco_transcoder
    draco_static --> dracodec_unity
    draco_static --> draco_maya_wrapper
```
Sources: [cmake/draco_targets.cmake:54-182](), [cmake/draco_install.cmake:54-92]()

## Platform-Specific Instructions

### Windows
On Windows, CMake defaults to Visual Studio project generation. Use the `-A` flag to specify architecture [BUILDING.md:60-72]().

```bash
# For 32-bit builds
cmake ../ -G "Visual Studio 16 2019" -A Win32

# For 64-bit builds
cmake ../ -G "Visual Studio 16 2019" -A x64
```

### iOS
Draco includes toolchain files for cross-compiling to iOS. These utilize `arm-ios-common.cmake` for shared logic [cmake/toolchains/arm-ios-common.cmake:20-30]().

```bash
# Example for arm64
cmake ../ -DCMAKE_TOOLCHAIN_FILE=../cmake/toolchains/arm64-ios.cmake
```
Sources: [cmake/toolchains/arm64-ios.cmake:1-28](), [cmake/toolchains/armv7-ios.cmake:1-28](), [cmake/toolchains/x86_64-ios.cmake:1-29]()

### Android
Android builds require the `DRACO_ANDROID_NDK_PATH` to be set to point to your NDK installation [cmake/toolchains/android-ndk-common.cmake:1-20]().

```bash
# Example for ARMv7
cmake ../ -DCMAKE_TOOLCHAIN_FILE=../cmake/toolchains/armv7-android-ndk-libcpp.cmake \
         -DDRACO_ANDROID_NDK_PATH=/path/to/ndk
```
Sources: [cmake/toolchains/armv7-android-ndk-libcpp.cmake:1-31](), [cmake/toolchains/arm64-android-ndk-libcpp.cmake:1-31]()

### WebAssembly
WebAssembly builds require Emscripten. The build system uses `draco_emscripten.cmake` to configure specific flags like `-s WASM=1` [cmake/draco_emscripten.cmake:1-100]().

```bash
export EMSCRIPTEN=/path/to/emscripten
cmake ../ -DCMAKE_TOOLCHAIN_FILE=$EMSCRIPTEN/cmake/Modules/Platform/Emscripten.cmake -DDRACO_WASM=ON
```
Sources: [BUILDING.md:203-221](), [cmake/draco_emscripten.cmake:1-50]()

## Building with Transcoder Support

The transcoder requires several third-party libraries. These are integrated via `draco_dependencies.cmake` [cmake/draco_dependencies.cmake:1-100]().

Title: Transcoder Dependency Graph
```mermaid
flowchart LR
    subgraph "Third_Party"
        Eigen["Eigen"]
        Filesystem["gulrak/filesystem"]
        TinyGLTF["TinyGLTF"]
    end
    
    subgraph "Configuration"
        Submodules["git submodule update --init"]
        EnableFlag["-DDRACO_TRANSCODER_SUPPORTED=ON"]
    end
    
    subgraph "Target"
        draco_transcoder_exe["draco_transcoder"]
    end
    
    Submodules --> Third_Party
    EnableFlag --> draco_transcoder_exe
    Third_Party --> draco_transcoder_exe
```
Sources: [BUILDING.md:77-112](), [cmake/draco_build_definitions.cmake:71-77](), [CMakeLists.txt:16-18]()

## Installation and Deployment

The `draco_setup_install_target` macro handles the installation of headers, libraries, and CMake config files [cmake/draco_install.cmake:25-123]().

### Installed Artifacts
- **Headers**: All `.h` files from the source tree are installed to `include/draco/` [cmake/draco_install.cmake:32-49]().
- **Libraries**: Static (`draco_static`) and Shared (`draco_shared`) libraries [cmake/draco_install.cmake:71-83]().
- **Config**: `draco-config.cmake` for `find_package(draco)` support [cmake/draco_install.cmake:99-123]().

Sources: [cmake/draco_install.cmake:25-125](), [cmake/draco_targets.cmake:21-29]()

---

# Page: Command-Line Tools

# Command-Line Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- javascript/npm/draco3d/README.md
- javascript/npm/draco3dgltf/README.md
- src/draco/compression/attributes/prediction_schemes/mesh_prediction_scheme_constrained_multi_parallelogram_encoder.h
- src/draco/compression/attributes/prediction_schemes/mesh_prediction_scheme_parallelogram_shared.h
- src/draco/compression/attributes/prediction_schemes/prediction_scheme_decoder_factory.h
- src/draco/compression/config/compression_shared.h
- src/draco/compression/mesh/mesh_edgebreaker_decoder_impl.cc
- src/draco/compression/mesh/mesh_edgebreaker_traversal_predictive_decoder.h
- src/draco/compression/mesh/mesh_edgebreaker_traversal_valence_decoder.h
- src/draco/io/mesh_io.cc
- src/draco/io/point_cloud_io.cc
- src/draco/tools/draco_decoder.cc
- src/draco/tools/draco_encoder.cc

</details>



This document describes the command-line tools provided by the Draco library for encoding and decoding 3D geometry data. These tools allow users to compress meshes and point clouds into the Draco format, and to decompress them back into standard 3D file formats.

## Overview

Draco provides two main command-line tools:

1.  **draco_encoder**: Compresses mesh or point cloud data into Draco's compact binary format.
2.  **draco_decoder**: Decompresses Draco-encoded files back into standard 3D file formats.

These tools enable rapid experimentation with Draco's compression capabilities without requiring application integration.

```mermaid
flowchart LR
    subgraph "Command Line Tools"
        encoder["draco_encoder"]
        decoder["draco_decoder"]
    end
    
    input["Input 3D Files\n(OBJ, PLY, STL, GLTF)"] --> encoder
    encoder --> draco["Compressed .drc File"]
    draco --> decoder
    decoder --> output["Output 3D Files\n(OBJ, PLY, STL)"]
    
    classDef tool stroke:#333,stroke-width:2px;
    class encoder,decoder tool;
```

Sources: [src/draco/tools/draco_encoder.cc:199-200](), [src/draco/tools/draco_decoder.cc:51-51]()

## The Encoder Tool

The `draco_encoder` compresses 3D models into the Draco format, applying quantization and other compression techniques to reduce file size while maintaining visual quality.

### Usage

```bash
draco_encoder [options] -i input
```

### Command-Line Options

| Option | Description | Default |
| :--- | :--- | :--- |
| `-i <input>` | Input file (OBJ, PLY, STL, or GLTF) | Required |
| `-o <output>` | Output file name | `[input].drc` |
| `-point_cloud` | Force input to be encoded as a point cloud | `false` |
| `-qp <value>` | Quantization bits for position attributes | 11 |
| `-qt <value>` | Quantization bits for texture coordinate attributes | 10 |
| `-qn <value>` | Quantization bits for normal attributes | 8 |
| `-qg <value>` | Quantization bits for generic attributes | 8 |
| `-cl <value>` | Compression level [0-10], most=10, least=0 | 7 |
| `--skip <ATTR>` | Skip a given attribute (NORMAL, TEX_COORD, GENERIC) | None |
| `--metadata` | Use metadata to encode extra information | `false` |
| `-preserve_polygons` | Encode polygon info as an attribute | `false` |

Sources: [src/draco/tools/draco_encoder.cc:46-97](), [src/draco/tools/draco_encoder.cc:203-220]()

### Encoder Workflow and Implementation

The encoder utilizes the `draco::ExpertEncoder` or `draco::Encoder` classes to transform geometry into a bitstream. It first reads the input file using `draco::ReadMeshFromFile` or `draco::ReadPointCloudFromFile`.

```mermaid
graph TD
    subgraph "Encoder Implementation Space"
        main["main()"]
        readMesh["draco::ReadMeshFromFile()"]
        readPC["draco::ReadPointCloudFromFile()"]
        expertEnc["draco::ExpertEncoder"]
        encBuf["draco::EncoderBuffer"]
        writeBuf["draco::WriteBufferToFile()"]
    end

    main --> readMesh
    main --> readPC
    readMesh --> expertEnc
    readPC --> expertEnc
    expertEnc -->|"EncodeToBuffer()"| encBuf
    encBuf --> writeBuf
```

Sources: [src/draco/tools/draco_encoder.cc:149-171](), [src/draco/tools/draco_encoder.cc:173-195](), [src/draco/io/mesh_io.cc:36-108](), [src/draco/io/point_cloud_io.cc:24-56]()

## The Decoder Tool

The `draco_decoder` decompresses Draco-encoded files back into standard 3D file formats.

### Usage

```bash
draco_decoder [options] -i input
```

### Command-Line Options

| Option | Description | Default |
| :--- | :--- | :--- |
| `-i <input>` | Input Draco file (.drc) | Required |
| `-o <output>` | Output file name (.obj, .ply, or .stl) | `[input].ply` |

Sources: [src/draco/tools/draco_decoder.cc:36-42]()

### Decoder Workflow and Implementation

The decoder uses `draco::Decoder` to process the `draco::DecoderBuffer`. It identifies the geometry type via `draco::Decoder::GetEncodedGeometryType` and then calls either `DecodeMeshFromBuffer` or `DecodePointCloudFromBuffer`.

```mermaid
graph TD
    subgraph "Decoder Implementation Space"
        dMain["main()"]
        readFile["draco::ReadFileToBuffer()"]
        decBuf["draco::DecoderBuffer"]
        dracoDec["draco::Decoder"]
        meshEnc["draco::ObjEncoder / PlyEncoder / StlEncoder"]
    end

    dMain --> readFile
    readFile -->|"Init()"| decBuf
    decBuf -->|"GetEncodedGeometryType()"| dracoDec
    dracoDec -->|"DecodeMeshFromBuffer()"| dMain
    dMain -->|"EncodeToFile()"| meshEnc
```

Sources: [src/draco/tools/draco_decoder.cc:71-117](), [src/draco/tools/draco_decoder.cc:135-176]()

## Supported File Formats

Draco supports reading from and writing to several common 3D formats. Support for glTF is conditional based on the `DRACO_TRANSCODER_SUPPORTED` build flag.

| Format | Extension | Encoder (Input) | Decoder (Output) |
| :--- | :--- | :--- | :--- |
| Wavefront OBJ | `.obj` | Yes [src/draco/io/mesh_io.cc:64]() | Yes [src/draco/tools/draco_decoder.cc:135]() |
| Stanford PLY | `.ply` | Yes [src/draco/io/mesh_io.cc:76]() | Yes [src/draco/tools/draco_decoder.cc:148]() |
| STL | `.stl` | Yes [src/draco/io/mesh_io.cc:82]() | Yes [src/draco/tools/draco_decoder.cc:161]() |
| glTF / GLB | `.gltf`, `.glb` | Yes [src/draco/io/mesh_io.cc:88]() | No |

### Format Specific Behaviors

*   **OBJ**: Supports metadata and polygon preservation if enabled via flags [src/draco/io/mesh_io.cc:67-68]().
*   **STL**: Point clouds cannot be stored as STL; the tool will return an error if attempted [src/draco/tools/draco_decoder.cc:170]().
*   **glTF**: The command-line tools do not directly write glTF files; Draco is intended as an extension (`KHR_draco_mesh_compression`) within glTF assets [javascript/npm/draco3dgltf/README.md:9-12]().

## Best Practices

### Quantization and Bitstream Versions

Draco uses different bitstream versions for Point Clouds and Meshes. As of the current release, the Point Cloud bitstream is at v2.3 and the Mesh bitstream is at v2.2 [src/draco/compression/config/compression_shared.h:26-29]().

*   **Positions (`-qp`)**: Default 11 bits [src/draco/tools/draco_encoder.cc:48]().
*   **Normals (`-qn`)**: Default 8 bits [src/draco/tools/draco_encoder.cc:51](). Note: v1.4.0 changed the default to 8 from previous versions [README.md:121]().
*   **Texture Coordinates (`-qt`)**: Default 10 bits [src/draco/tools/draco_encoder.cc:49]().

### Compression Levels

The compression level (`-cl`) ranges from 0 to 10. Level 10 provides the highest compression ratio by enabling more complex prediction schemes and encoding methods but requires more computation time [src/draco/tools/draco_encoder.cc:82-83]().

Sources: [src/draco/tools/draco_encoder.cc:46-57](), [src/draco/compression/config/compression_shared.h:25-37]()

---

# Page: Core Library Architecture

# Core Library Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/draco/attributes/geometry_attribute.h
- src/draco/attributes/geometry_indices.h
- src/draco/compression/attributes/prediction_schemes/mesh_prediction_scheme_geometric_normal_predictor_base.h
- src/draco/compression/decode.cc
- src/draco/compression/point_cloud/point_cloud_decoder.cc
- src/draco/core/bit_utils.h
- src/draco/core/bounding_box.cc
- src/draco/core/bounding_box.h
- src/draco/core/decoder_buffer.h
- src/draco/core/draco_index_type.h
- src/draco/core/macros.h
- src/draco/core/status.h
- src/draco/core/status_test.cc
- src/draco/core/vector_d_test.cc
- src/draco/mesh/corner_table.cc
- src/draco/mesh/corner_table.h
- src/draco/mesh/mesh.h
- src/draco/point_cloud/point_cloud.cc
- src/draco/point_cloud/point_cloud.h

</details>



Draco's core library provides the foundation for efficient 3D geometry compression and decompression. It implements essential data structures and algorithms for processing meshes and point clouds, with support for various attributes like positions, normals, colors, and texture coordinates.

This page provides an overview of the core architecture components, their relationships, and how data flows through the system. For information about specific compression algorithms, see [Mesh and Point Cloud Compression](#3.1). For details about file format handling, see [I/O and Format Support](#3.3).

## System Overview

Draco's architecture is built around a modular design that separates concerns while providing a cohesive pipeline for compression and decompression.

```mermaid
graph TD
    subgraph "Core Library Architecture"
        Core["Core Utilities"]
        Attributes["Attribute System"]
        PointCloud["Point Cloud Representation"]
        Mesh["Mesh Representation"]
        CompressionPC["Point Cloud Compression"]
        CompressionMesh["Mesh Compression"]
        IO["I/O System"]
        Metadata["Metadata Handling"]
    end
    
    Core --> Attributes
    Core --> PointCloud
    Core --> CompressionPC
    Core --> CompressionMesh
    Core --> IO
    Core --> Metadata
    
    Attributes --> PointCloud
    PointCloud --> Mesh
    
    PointCloud --> CompressionPC
    Mesh --> CompressionMesh
    
    CompressionPC --> IO
    CompressionMesh --> IO
    
    Metadata --> PointCloud
    Metadata --> Mesh
```

Sources: [src/draco/point_cloud/point_cloud.h:15-32](), [src/draco/mesh/mesh.h:48-51]()

## Core Utilities

The core module (`src/draco/core/`) provides fundamental utilities and data structures used throughout the library. This includes memory management, error reporting via `Status`, and bit-level stream manipulation.

```mermaid
classDiagram
    class DecoderBuffer {
        -data_: char*
        -pos_: int64_t
        -bit_mode_: bool
        +Init(data, data_size)
        +Decode(out_val)
        +StartBitDecoding(decode_size, out_size)
        +DecodeLeastSignificantBits32(nbits, out_value)
    }
    
    class BitUtils {
        <<Utility>>
        +MostSignificantBit(n)
        +ReverseBits32(n)
        +ConvertSignedIntToSymbol(val)
        +ConvertSymbolToSignedInt(val)
    }
    
    class Status {
        -code_: Code
        -error_msg_: string
        +ok() bool
        +code() Code
        +error_msg_string() string
    }

    class BoundingBox {
        -min_point_: Vector3f
        -max_point_: Vector3f
        +Update(new_point)
        +Size() Vector3f
        +Center() Vector3f
    }
    
    DecoderBuffer -- BitUtils : uses
```

Key utilities include:

| Component | Purpose |
|-----------|---------|
| `DecoderBuffer` | Wrapper around input data providing byte-aligned and bit-aligned decoding [src/draco/core/decoder_buffer.h:30-30]() |
| `Status` | Class for holding return codes and error messages [src/draco/core/status.h:26-26]() |
| `BoundingBox` | Computing axis-aligned bounding boxes for 3D points [src/draco/core/bounding_box.h:23-23]() |
| `BitUtils` | Bit manipulation and symbol mapping for entropy coding [src/draco/core/bit_utils.h:18-19]() |
| `IndexType` | Template for creating strongly typed indices (e.g., `PointIndex`, `FaceIndex`) to prevent logic bugs [src/draco/core/draco_index_type.h:64-64]() |

Sources: [src/draco/core/decoder_buffer.h:30-121](), [src/draco/core/status.h:26-80](), [src/draco/core/bit_utils.h:33-123](), [src/draco/core/draco_index_type.h:15-49](), [src/draco/core/bounding_box.h:23-74]()

## Attribute System

The attribute system manages geometric data such as positions, normals, and texture coordinates. It decouples the raw data storage in buffers from the semantic meaning of the geometry.

```mermaid
classDiagram
    class GeometryAttribute {
        +Type: enum
        -buffer_: DataBuffer*
        -byte_stride_: int64_t
        -byte_offset_: int64_t
        -num_components_: uint8_t
        +Init(attribute_type, buffer, ...)
        +GetValue(att_index, out_data)
        +GetAddress(att_index)
    }
    
    class PointAttribute {
        -indices_map_: IndexMap
        -unique_id_: uint32_t
        +SetIdentityMapping()
        +SetExplicitMapping(num_points)
        +MapValue(point_index)
    }
    
    GeometryAttribute <|-- PointAttribute : Inherits/Extends
```

The attribute system provides:

1.  **GeometryAttribute**: Accesses data stored in a `DataBuffer`. It defines the `Type` (POSITION, NORMAL, COLOR, etc.) and the layout (stride, offset, data type) [src/draco/attributes/geometry_attribute.h:43-73]().
2.  **PointAttribute**: Extends generic attributes to handle the mapping between `PointIndex` and `AttributeValueIndex`. This allows multiple points to share the same attribute value (e.g., for indexed geometry) [src/draco/point_cloud/point_cloud.cc:150-170]().
3.  **Strongly Typed Indices**: Uses `AttributeValueIndex`, `PointIndex`, and `FaceIndex` to ensure type safety during geometry processing [src/draco/attributes/geometry_indices.h:26-35]().

Sources: [src/draco/attributes/geometry_attribute.h:33-73](), [src/draco/attributes/geometry_indices.h:26-47](), [src/draco/point_cloud/point_cloud.cc:134-182]()

## Geometry Representations

Draco uses two primary data structures for representing 3D geometry: `PointCloud` and `Mesh`.

```mermaid
classDiagram
    class PointCloud {
        -num_points_: PointIndex::ValueType
        -attributes_: vector<unique_ptr<PointAttribute>>
        -named_attribute_index_: array<vector<int>>
        +NumPoints()
        +AddAttribute(pa)
        +GetNamedAttribute(type)
    }
    
    class Mesh {
        -faces_: IndexTypeVector<FaceIndex, Face>
        -attribute_data_: vector<AttributeData>
        +AddFace(face)
        +SetNumFaces(num_faces)
        +CornerToPointId(ci)
    }
    
    PointCloud <|-- Mesh : Inherits
```

### Point Cloud
The `PointCloud` class is the base representation. It stores a collection of points, where each point is associated with one or more `PointAttribute` objects [src/draco/point_cloud/point_cloud.h:32-32](). It tracks attributes by unique IDs and by semantic types [src/draco/point_cloud/point_cloud.cc:56-100]().

### Mesh
The `Mesh` class extends `PointCloud` by adding connectivity data in the form of faces (triangles) [src/draco/mesh/mesh.h:51-51](). 
- **Faces**: A collection of `PointIndex` triplets [src/draco/mesh/mesh.h:53-53]().
- **Attribute Element Types**: Meshes can define if an attribute is per-vertex, per-corner, or per-face [src/draco/mesh/mesh.h:37-46]().
- **Traversal**: Provides utilities like `CornerToPointId` to navigate the relationship between face corners and point data [src/draco/mesh/mesh.h:142-152]().

Sources: [src/draco/point_cloud/point_cloud.cc:27-100](), [src/draco/mesh/mesh.h:37-152]()

## Compression and I/O

The core architecture supports a modular compression pipeline. While the specific algorithms are detailed in child pages, the architecture defines the interfaces for:

- **Encoding/Decoding**: High-level entry points for converting between geometry objects and compressed bitstreams.
- **Prediction Schemes**: Frameworks for reducing data entropy before entropy coding (e.g., Parallelogram prediction) [src/draco/compression/attributes/prediction_schemes/mesh_prediction_scheme_geometric_normal_predictor_base.h:25-25]().
- **Format Support**: I/O components for reading/writing standard formats like OBJ, PLY, and glTF [src/draco/mesh/mesh.h:26-31]().

For details, see [Mesh and Point Cloud Compression](#3.1) and [I/O and Format Support](#3.3).

Sources: [src/draco/compression/decode.cc:20-40](), [src/draco/compression/point_cloud/point_cloud_decoder.cc:20-50]()

## Summary

The Draco core library provides a robust, type-safe framework for 3D data. By separating attributes from connectivity and providing optimized stream buffers, it enables high-performance compression across various platforms.

Sources: [src/draco/core/draco_index_type.h:15-20](), [src/draco/mesh/mesh.h:48-51](), [src/draco/point_cloud/point_cloud.h:32-32]()

---

# Page: Mesh and Point Cloud Compression

# Mesh and Point Cloud Compression

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/draco/attributes/attribute_octahedron_transform.cc
- src/draco/attributes/attribute_transform_data.h
- src/draco/compression/attributes/attributes_decoder.h
- src/draco/compression/attributes/attributes_encoder.h
- src/draco/compression/attributes/kd_tree_attributes_decoder.cc
- src/draco/compression/attributes/kd_tree_attributes_encoder.cc
- src/draco/compression/attributes/normal_compression_utils.h
- src/draco/compression/attributes/point_d_vector.h
- src/draco/compression/attributes/prediction_schemes/mesh_prediction_scheme_tex_coords_portable_decoder.h
- src/draco/compression/attributes/sequential_attribute_decoder.cc
- src/draco/compression/attributes/sequential_integer_attribute_decoder.cc
- src/draco/compression/encode_base.h
- src/draco/compression/expert_encode.cc
- src/draco/compression/mesh/mesh_edgebreaker_decoder_impl.h
- src/draco/compression/mesh/mesh_sequential_decoder.cc
- src/draco/compression/mesh/mesh_sequential_encoder.cc
- src/draco/compression/point_cloud/algorithms/dynamic_integer_points_kd_tree_decoder.h
- src/draco/compression/point_cloud/algorithms/float_points_tree_decoder.h
- src/draco/compression/point_cloud/algorithms/point_cloud_compression_method.h
- src/draco/compression/point_cloud/point_cloud_encoder.cc
- src/draco/io/ply_decoder_test.cc
- src/draco/mesh/mesh_attribute_corner_table.h

</details>



This page describes the core compression techniques used by Draco to efficiently compress 3D meshes and point clouds. We will cover the algorithms used for both connectivity (topology) compression and attribute compression (positions, normals, texture coordinates, etc.), along with the prediction schemes that enable high compression ratios.

For information about file formats and I/O operations, see [I/O and Format Support]().

## Overview of the Compression System

Draco uses different compression approaches depending on whether the input is a mesh (which has connectivity information) or a point cloud (which only has attribute data). The entry point for advanced users is the `ExpertEncoder`, which routes data based on geometry type.

### High-Level Compression Flow

```mermaid
flowchart TD
    Input["Input Geometry"] --> Expert["ExpertEncoder"]
    Expert -->|"Mesh"| MeshEnc["MeshEncoder"]
    Expert -->|"Point Cloud"| PCEnc["PointCloudEncoder"]
    
    MeshEnc --> ConnEnc["Connectivity Encoding\n(MeshEdgebreakerEncoder or MeshSequentialEncoder)"]
    ConnEnc --> AttrEnc["AttributesEncoder"]
    
    PCEnc --> PCMethod{"Select PC Method"}
    PCMethod -->|"Sequential"| PCSeq["PointCloudSequentialEncoder"]
    PCMethod -->|"KD-Tree"| PCKD["PointCloudKdTreeEncoder"]
    
    PCSeq --> AttrEnc
    PCKD --> KDAlgo["KD-Tree Algorithm\n(FloatPointsTreeEncoder)"]
    
    AttrEnc --> Prediction["Prediction Schemes\n(Parallelogram, Delta, etc.)"]
    Prediction --> Entropy["Entropy Coding\n(RAns)"]
```

Sources: [src/draco/compression/expert_encode.cc:35-49](), [src/draco/compression/expert_encode.cc:62-105](), [src/draco/compression/expert_encode.cc:123-138]().

## Compression Methods

Draco offers multiple compression methods depending on the input geometry type and desired speed:

| Geometry Type | Encoding Method | Code Entity | Description |
|---------------|-----------------|-------------|-------------|
| Mesh | `MESH_SEQUENTIAL_ENCODING` | `MeshSequentialEncoder` | Simple sequential encoding of triangle indices. Used when speed = 10. |
| Mesh | `MESH_EDGEBREAKER_ENCODING` | `MeshEdgebreakerEncoder` | Advanced connectivity encoding using topology traversal. |
| Point Cloud | `POINT_CLOUD_SEQUENTIAL_ENCODING` | `PointCloudSequentialEncoder` | Sequential encoding of point attributes. |
| Point Cloud | `POINT_CLOUD_KD_TREE_ENCODING` | `PointCloudKdTreeEncoder` | KD-tree based point encoding for high efficiency. |

Sources: [src/draco/compression/expert_encode.cc:62-105](), [src/draco/compression/expert_encode.cc:125-138](), [src/draco/compression/point_cloud/algorithms/point_cloud_compression_method.h:21-30]().

## Mesh Connectivity Compression

### Sequential Connectivity
The `MeshSequentialEncoder` provides a simple way to encode mesh connectivity by storing face indices directly or as compressed differences.

- **Direct Encoding**: Indices are stored as `uint8_t`, `uint16_t`, or `uint32_t` (Varint) based on the range of `num_points`. [src/draco/compression/mesh/mesh_sequential_encoder.cc:45-75]().
- **Compressed Indices**: When `compress_connectivity` is enabled, the encoder computes differences between consecutive indices and applies entropy coding. [src/draco/compression/mesh/mesh_sequential_encoder.cc:97-118]().

### EdgeBreaker Algorithm
The EdgeBreaker algorithm is the primary method for high-ratio mesh compression. It traverses the mesh and encodes topology using a sequence of symbols (C, L, E, R, S). For detailed documentation on this algorithm, see [EdgeBreaker Algorithm]().

## Point Cloud KD-Tree Compression

For point clouds, Draco utilizes a KD-tree based compression algorithm implemented in `FloatPointsTreeEncoder` and `FloatPointsTreeDecoder`.

```mermaid
flowchart LR
    subgraph "KD-Tree Decompression"
        Buffer["DecoderBuffer"] --> Version["bitstream_version"]
        Version --> TreeDec["FloatPointsTreeDecoder::DecodePointCloud"]
        TreeDec --> KDInternal["DecodePointCloudKdTreeInternal"]
        KDInternal --> DynKD["DynamicIntegerPointsKdTreeDecoder"]
        DynKD --> Dequant["DequantizePoints3"]
    end
```

Key KD-Tree components:
- **`FloatPointsTreeDecoder`**: Orchestrates the decoding process, handling versioning and method selection. [src/draco/compression/point_cloud/algorithms/float_points_tree_decoder.h:29-87]().
- **`DynamicIntegerPointsKdTreeDecoder`**: A templated class that performs the actual tree traversal and bit decoding. It uses different `Policy` structs based on `compression_level` to select bit decoders (e.g., `RAnsBitDecoder`, `DirectBitDecoder`). [src/draco/compression/point_cloud/algorithms/dynamic_integer_points_kd_tree_decoder.h:70-155]().

Sources: [src/draco/compression/point_cloud/algorithms/float_points_tree_decoder.h:100-137](), [src/draco/compression/point_cloud/algorithms/dynamic_integer_points_kd_tree_decoder.h:37-68]().

## Attribute Compression Pipeline

Attribute compression is managed by `AttributesEncoder` and `AttributesDecoder`. The process involves rearranging encoders based on dependencies (e.g., normals depending on positions).

### Encoding Order and Dependencies
The `PointCloudEncoder` determines the order of attribute encoding. Encoders can depend on "portable" versions of other attributes to ensure the decoder can reconstruct data in the correct sequence. [src/draco/compression/point_cloud/point_cloud_encoder.cc:194-205]().

### Prediction Schemes
Prediction schemes reduce the data range by predicting values from context.

- **`MeshPredictionSchemeTexCoordsPortableDecoder`**: Specifically designed for UV coordinates. It uses a specialized predictor and encodes orientations using `RAnsBitDecoder`. [src/draco/compression/attributes/prediction_schemes/mesh_prediction_scheme_tex_coords_portable_decoder.h:28-82]().
- **Prediction Hierarchy**: Schemes like `MESH_PREDICTION_GEOMETRIC_NORMAL` and `MESH_PREDICTION_PARALLELOGRAM` are validated against attribute types during initialization. [src/draco/compression/encode_base.h:68-110]().

### Sequential Attribute Decoding
The `SequentialAttributeDecoder` handles the basic flow of attribute reconstruction:
1. **Initialize**: Sets up the attribute and parent dependencies. [src/draco/compression/attributes/sequential_attribute_decoder.cc:22-28]().
2. **Decode Values**: Reads raw or residual data from the buffer. [src/draco/compression/attributes/sequential_attribute_decoder.cc:100-116]().
3. **Transform**: Applies transforms (like dequantization) to return data to its original format. [src/draco/compression/attributes/sequential_attribute_decoder.cc:55-59]().

Sources: [src/draco/compression/point_cloud/point_cloud_encoder.cc:101-144](), [src/draco/compression/attributes/sequential_attribute_decoder.cc:19-53](), [src/draco/compression/attributes/prediction_schemes/mesh_prediction_scheme_tex_coords_portable_decoder.h:116-139]().

## Data Structures for Compression

Draco uses specialized containers to handle multi-dimensional point data during compression:

- **`PointDVector`**: A vector-like container for points of arbitrary dimensionality. It provides a `PointDVectorIterator` that is compatible with STL algorithms like `std::partition`. [src/draco/compression/attributes/point_d_vector.h:96-104]().
- **`PseudoPointD`**: A view into a contiguous block of memory representing a single point, allowing for efficient swaps during sorting or tree construction. [src/draco/compression/attributes/point_d_vector.h:41-81]().

Sources: [src/draco/compression/attributes/point_d_vector.h:30-37](), [src/draco/compression/attributes/point_d_vector.h:105-121]().

## Summary Table: Compression Controls

| Option | Function | Default |
|--------|----------|---------|
| `quantization_bits` | Sets precision for attributes | 11 (Pos), 10 (Tex), 8 (Norm) |
| `encoding_method` | Selects between Sequential and EdgeBreaker/KD-Tree | Auto (based on speed) |
| `compression_level` | Adjusts KD-Tree encoding complexity (0-6) | 7 (maps to internal levels) |

Sources: [src/draco/compression/expert_encode.cc:158-162](), [src/draco/compression/expert_encode.cc:125-138](), [src/draco/compression/point_cloud/algorithms/dynamic_integer_points_kd_tree_decoder.h:72-73]().

---

# Page: File Format Specification

# File Format Specification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/spec/00.00.04.abstract.md
- docs/spec/00.00.05.toc.md
- docs/spec/01.00.00.scope.md
- docs/spec/03.00.00.symbols.md
- docs/spec/04.00.00.conventions.md
- docs/spec/attributes.decoder.md
- docs/spec/connectivity.decoder.md
- docs/spec/core.functions.md
- docs/spec/corner.md
- docs/spec/draco.decoder.md
- docs/spec/index.md
- docs/spec/metadata.decoder.md
- docs/spec/prediction.wrap.transform.md
- docs/spec/sequential.integer.attribute.decoder.md
- docs/spec/sequential.quantization.attribute.decoder.md
- src/draco/compression/attributes/prediction_schemes/mesh_prediction_scheme_multi_parallelogram_decoder.h
- src/draco/compression/attributes/prediction_schemes/mesh_prediction_scheme_multi_parallelogram_encoder.h
- src/draco/compression/attributes/prediction_schemes/mesh_prediction_scheme_tex_coords_encoder.h
- src/draco/compression/attributes/sequential_integer_attribute_encoder.cc
- src/draco/compression/mesh/mesh_edgebreaker_traversal_valence_encoder.h
- src/draco/metadata/metadata.h
- src/draco/metadata/metadata_decoder.cc
- src/draco/metadata/metadata_encoder.cc
- src/draco/metadata/metadata_encoder_test.cc

</details>



## Introduction

This document provides a detailed specification of the Draco file format, describing its structure, encoding conventions, and binary layout. Draco is a library for compressing and decompressing 3D geometric meshes and point clouds. The file format is designed to efficiently store this compressed geometric data.

For information about the compression algorithms used in Draco, see [Mesh and Point Cloud Compression](#3.1).

## File Structure Overview

All Draco encoded mesh files are comprised of four main sections:

1.  **Header** - Contains format identification and version information.
2.  **Metadata** (optional) - Contains descriptive information about the encoded data.
3.  **Connectivity** - Contains topology information (how vertices are connected).
4.  **Attributes** - Contains geometric data (positions, normals, color, etc.).

The sections must be decoded in sequential order: header first, then metadata (if present), followed by connectivity, and finally attributes. [docs/spec/04.00.00.conventions.md:5-13]()

### Code Entity Bridge: High-Level Decoding
The following diagram maps the logical file sections to the primary decoding entry point in `draco_decoder.cc`.

```mermaid
graph TD
    subgraph "Natural Language: File Sections"
    Section1["1. Header"]
    Section2["2. Metadata"]
    Section3["3. Connectivity"]
    Section4["4. Attributes"]
    end

    subgraph "Code Entity: draco::Decoder"
    Entry["Decode()"] --> H["ParseHeader()"]
    H --> M{"flags & METADATA_FLAG_MASK"}
    M -->|True| DM["DecodeMetadata()"]
    M -->|False| DC["DecodeConnectivityData()"]
    DM --> DC
    DC --> DA["DecodeAttributeData()"]
    end

    Section1 -.-> H
    Section2 -.-> DM
    Section3 -.-> DC
    Section4 -.-> DA
```
Sources: [docs/spec/draco.decoder.md:3-14](), [docs/spec/04.00.00.conventions.md:5-13]()

## Header Format

The header is the first section of a Draco file and contains basic information about the compressed data. [docs/spec/draco.decoder.md:17-29]()

| Field | Size (bytes) | Description |
| :--- | :--- | :--- |
| Draco String | 5 | Identification string ("DRACO") |
| Major Version | 1 | Major version number |
| Minor Version | 1 | Minor version number |
| Encoder Type | 1 | Type of encoder used (POINT_CLOUD or MESH) |
| Encoder Method | 1 | Method of encoding used (SEQUENTIAL or EDGEBREAKER) |
| Flags | 2 | Bit flags, including whether metadata is present |

Sources: [docs/spec/draco.decoder.md:17-29]()

## Metadata Format

If the `METADATA_FLAG_MASK` bit is set in the header flags, the file contains metadata. Metadata is handled by the `MetadataEncoder` and `MetadataDecoder` classes. [src/draco/metadata/metadata_encoder.cc:21-49]()

### Metadata Structure
Metadata is organized as a collection of `EntryValue` objects (key-value pairs) and nested sub-metadata. [src/draco/metadata/metadata.h:96-160]()

```mermaid
flowchart TD
    subgraph "draco::MetadataDecoder"
        DM["DecodeMetadata()"] --> PMC["ParseMetadataCount()"]
        PMC --> Loop["Loop for num_att_metadata"]
        Loop --> PAM["ParseAttributeMetadataId()"]
        PAM --> DME["DecodeMetadataElement()"]
        DME --> PME["ParseMetadataElement()"]
        PME --> PSK["ParseSubMetadataKey()"]
        PSK --> DME
    end
```

*   **Attribute Metadata**: Metadata specifically associated with a geometry attribute, identified by `att_metadata_id`. [docs/spec/metadata.decoder.md:28-36]()
*   **File Metadata**: Global metadata for the entire geometry. [docs/spec/metadata.decoder.md:12-12]()

Sources: [docs/spec/metadata.decoder.md:1-77](), [src/draco/metadata/metadata.h:96-160](), [src/draco/metadata/metadata_encoder.cc:51-80]()

## Connectivity Data Format

Connectivity defines the mesh topology. The format varies significantly based on the `encoder_method` specified in the header.

### Sequential Connectivity
Comprised of a connectivity header and raw indices data. [docs/spec/04.00.00.conventions.md:16-23]()

### EdgeBreaker Connectivity
A more complex format using five sections:
1.  **Connectivity Header**: Basic parameters.
2.  **Encoded Split Data**: Topology split events.
3.  **EdgeBreaker Symbol Data**: Compressed traversal symbols (C, L, E, R, S).
4.  **Start Face Configuration**: Initial face states.
5.  **Attribute Connectivity**: Mapping between attributes and corners. [docs/spec/04.00.00.conventions.md:25-32]()

### Valence EdgeBreaker Connectivity
An extension that adds:
1.  **EdgeBreaker Valence Header**.
2.  **Context Data**: Used for valence-based prediction. [docs/spec/04.00.00.conventions.md:34-41]()

Sources: [docs/spec/04.00.00.conventions.md:16-41]()

## Attribute Data Format

Attributes store geometric properties. The section is split into the **Attribute Header** and one or more **Attribute Type** sections (e.g., Positions, Normals). [docs/spec/04.00.00.conventions.md:43-50]()

### Attributes Decoding Flow
The `DecodeAttributeData()` function orchestrates the restoration of vertex values. [docs/spec/attributes.decoder.md:37-75]()

```mermaid
graph TD
    subgraph "draco::AttributesDecoder"
    PAD["ParseAttributeDecodersData()"] --> DAS["DecodeAttributeSeams()"]
    DAS --> RVI["RecomputeVerticesInternal()"]
    RVI --> APC["Attribute_AssignPointsToCorners()"]
    APC --> GS["GenerateSequence()"]
    GS --> DPA["DecodePortableAttributes()"]
    DPA --> TAF["TransformAttributesToOriginalFormat()"]
    end
```

*   **RecomputeVerticesInternal**: Reconstructs vertex connectivity when attributes are split across seams. [docs/spec/attributes.decoder.md:83-122]()
*   **Attribute_AssignPointsToCorners**: Maps attribute values to specific corners of the mesh faces. [docs/spec/attributes.decoder.md:130-184]()

Sources: [docs/spec/attributes.decoder.md:1-184]()

## Data Encoding Conventions

### Bitstream and Endianness
*   **Bit Reading**: Bits are read from high to low order. Bit readers pad to the current byte upon finishing. [docs/spec/04.00.00.conventions.md:55-57]()
*   **Endianness**: All multi-byte integers (I16, UI16, I32, UI32, I64, UI64) and Floats (IEEE 754) are **little-endian**. [docs/spec/04.00.00.conventions.md:59-61]()

### Variable-Length Integers (LEB128)
Draco uses `varUI32` and `varUI64` types decoded via the `LEB128()` function. [docs/spec/04.00.00.conventions.md:63-69]()

```cpp
uint64_t LEB128() {
  result = 0;
  shift = 0;
  while(true) {
    in = UI8;
    result |= (low order 7 bits of in) << shift;
    if (high order bit of in == 0) break;
    shift += 7;
  }
  return result;
}
```
Sources: [docs/spec/core.functions.md:7-18](), [docs/spec/04.00.00.conventions.md:63-69]()

## Attribute Transformations and Prediction

Before storage, attributes often undergo transformations to improve compression ratios.

### Sequential Integer Attribute Decoder
Decodes symbols into signed integers. [docs/spec/sequential.integer.attribute.decoder.md:2-32]()
*   **Prediction Schemes**: If `seq_att_dec_prediction_scheme` is not `PREDICTION_NONE`, `DecodePredictionData()` is called. [docs/spec/sequential.integer.attribute.decoder.md:57-61]()
*   **Wrap Transform**: Used to keep predicted values within a specific range (min/max). [docs/spec/prediction.wrap.transform.md:1-45]()

### Normal Attribute Decoding
Specialized handling for unit vectors, often using octahedral coordinates or canonicalized transforms. [docs/spec/sequential.integer.attribute.decoder.md:46-52]()

Sources: [docs/spec/sequential.integer.attribute.decoder.md:1-65](), [docs/spec/prediction.wrap.transform.md:1-45]()

---

# Page: I/O and Format Support

# I/O and Format Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- cmake/draco_tests.cmake
- javascript/npm/draco3dgltf/bunny.drc
- javascript/npm/draco3dgltf/draco3dgltf.js
- javascript/npm/draco3dgltf/draco_nodejs_example.js
- src/draco/attributes/attribute_quantization_transform.cc
- src/draco/attributes/point_attribute.cc
- src/draco/attributes/point_attribute.h
- src/draco/compression/mesh/mesh_edgebreaker_encoder_impl.cc
- src/draco/compression/mesh/mesh_edgebreaker_shared.h
- src/draco/compression/point_cloud/algorithms/float_points_tree_decoder.cc
- src/draco/compression/point_cloud/point_cloud_encoder.h
- src/draco/core/options.cc
- src/draco/core/options.h
- src/draco/io/file_utils.h
- src/draco/io/file_writer_utils.cc
- src/draco/io/gltf_decoder.cc
- src/draco/io/gltf_decoder_test.cc
- src/draco/io/gltf_encoder.cc
- src/draco/io/gltf_encoder_test.cc
- src/draco/io/gltf_utils.h
- src/draco/io/obj_decoder.cc
- src/draco/io/obj_decoder_test.cc
- src/draco/io/obj_encoder.h
- src/draco/io/parser_utils.cc
- src/draco/io/ply_decoder.cc
- src/draco/io/ply_property_reader.h
- src/draco/io/ply_property_writer.h
- src/draco/io/ply_reader.cc
- src/draco/io/stdio_file_reader.cc
- src/draco/io/stdio_file_writer.cc
- src/draco/io/stl_decoder.cc
- src/draco/io/stl_decoder.h
- src/draco/io/stl_decoder_test.cc
- src/draco/io/stl_encoder.cc
- src/draco/io/stl_encoder.h
- src/draco/io/stl_encoder_test.cc
- src/draco/scene/scene.h
- testdata/STL/bunny.stl
- testdata/one_face_123_cesium_rtc.gltf

</details>



This page documents Draco's file format support and I/O architecture. It covers the supported 3D model file formats, the decoder and encoder components for each format, and the general I/O utilities provided by the Draco library.

## Supported File Formats

Draco provides support for reading and writing several common 3D file formats:

| Format | Extension | Description | Decoder | Encoder | Supported Features |
|--------|-----------|-------------|---------|---------|-------------------|
| Wavefront OBJ | .obj | Text-based format representing geometry, normals, tex-coords, and faces | `ObjDecoder` | `ObjEncoder` | Mesh, point clouds, materials, normals, texture coordinates |
| Stanford PLY | .ply | Binary or ASCII format supporting arbitrary vertex attributes | `PlyDecoder` | `PlyEncoder` | Mesh, point clouds, vertex colors, normals |
| STL | .stl | Binary format for 3D printing, supports triangular faces | `StlDecoder` | `StlEncoder` | Mesh geometry, normals |
| glTF | .gltf, .glb | JSON-based format for 3D scenes (requires Transcoder) | `GltfDecoder` | `GltfEncoder` | Mesh, materials, textures, animations, skins, scene structure |

Sources: [src/draco/io/obj_decoder.cc:28-49](), [src/draco/io/ply_decoder.cc:39-45](), [src/draco/io/stl_decoder.h:25-34](), [src/draco/io/gltf_decoder.cc:69-96]()

## I/O Architecture

The I/O system is organized into several layers, from low-level file access to high-level format-specific processing.

### I/O System Component Mapping

The following diagram maps high-level I/O concepts to specific classes and data structures in the Draco codebase.

```mermaid
graph TD
    subgraph "High-Level I/O"
        ReadMesh["ReadMeshFromFile()"]
        ReadPC["ReadPointCloudFromFile()"]
    end
    
    subgraph "Format Decoders (Code Entity Space)"
        ObjD["ObjDecoder"]
        PlyD["PlyDecoder"]
        StlD["StlDecoder"]
        GltfD["GltfDecoder"]
    end
    
    subgraph "Core I/O (Code Entity Space)"
        StdioFR["StdioFileReader"]
        FRFactory["FileReaderFactory"]
        DecBuf["DecoderBuffer"]
        ParserUtils["draco::parser"]
    end
    
    subgraph "Output Structures"
        Mesh["Mesh"]
        PC["PointCloud"]
        Scene["Scene"]
    end

    ReadMesh --> ObjD
    ReadMesh --> PlyD
    ReadPC --> ObjD
    ReadPC --> PlyD
    
    ObjD --> DecBuf
    PlyD --> DecBuf
    GltfD --> DecBuf
    
    DecBuf --> StdioFR
    StdioFR -- "Registers in" --> FRFactory
    
    ObjD --> ParserUtils
    
    ObjD --> Mesh
    PlyD --> PC
    GltfD --> Scene
```

Sources: [src/draco/io/stdio_file_reader.cc:24-30](), [src/draco/io/obj_decoder.cc:51-74](), [src/draco/io/ply_decoder.cc:69-92](), [src/draco/io/gltf_decoder.cc:445-455](), [src/draco/scene/scene.h:43-100]()

## File Reading and Buffering

Draco uses a factory pattern for file reading. `StdioFileReader` is the default implementation, providing access to the local filesystem via standard C I/O.

- **`StdioFileReader`**: Opens files and reads content into memory buffers. [src/draco/io/stdio_file_reader.cc:29-50]()
- **`DecoderBuffer`**: A wrapper around raw memory that provides safe access, peeking, and advancement during parsing. [src/draco/io/parser_utils.cc:26-46]()
- **`draco::parser` Utilities**: Functions for parsing basic types (floats, ints, strings) and skipping whitespace or lines within a `DecoderBuffer`. [src/draco/io/parser_utils.cc:70-136]()

### Data Flow: File to Decoder

```mermaid
sequenceDiagram
    participant App as Application
    participant FRF as FileReaderFactory
    participant SFR as StdioFileReader
    participant DB as DecoderBuffer
    participant DEC as ObjDecoder/PlyDecoder
    
    App->>FRF: Open(file_name)
    FRF->>SFR: Open(file_name)
    SFR-->>FRF: unique_ptr<FileReaderInterface>
    FRF-->>App: file_ptr
    App->>SFR: ReadFileToBuffer(&buffer)
    SFR->>SFR: GetFileSize()
    SFR->>SFR: fread()
    App->>DB: Init(buffer.data(), size)
    App->>DEC: DecodeFromBuffer(&DB, &mesh)
```

Sources: [src/draco/io/stdio_file_reader.cc:52-66](), [src/draco/io/obj_decoder.cc:81-86](), [src/draco/io/ply_decoder.cc:62-67]()

## Format-Specific Decoders

### ObjDecoder
The `ObjDecoder` handles Wavefront OBJ files. It performs two passes:
1. **Counting Pass**: Determines the number of positions, normals, tex-coords, and faces. [src/draco/io/obj_decoder.cc:88-103]()
2. **Decoding Pass**: Populates the `Mesh` or `PointCloud` attributes and connectivity. [src/draco/io/obj_decoder.cc:132-164]()

It supports complex OBJ features like:
- **Polygon Triangulation**: Automatically triangulates faces with more than 3 vertices. [src/draco/io/obj_decoder.cc:165-182]()
- **Sub-objects and Materials**: Maps OBJ `usemtl` and `g`/`o` tags to Draco attributes. [src/draco/io/obj_decoder.cc:183-195]()

### PlyDecoder
The `PlyDecoder` supports the Stanford PLY format. It utilizes a `PlyReader` to parse the PLY header and manage element data.
- **Header Parsing**: Extracts element types (vertex, face) and properties (x, y, z, red, etc.). [src/draco/io/ply_reader.cc:77-93]()
- **Attribute Mapping**: Uses `PlyPropertyReader` to map PLY properties to Draco `PointAttribute` values. [src/draco/io/ply_decoder.cc:139-158]()
- **Connectivity**: Triangulates PLY face lists into Draco faces. [src/draco/io/ply_decoder.cc:94-137]()

### GltfDecoder (Transcoder)
When `DRACO_TRANSCODER_SUPPORTED` is enabled, Draco provides advanced glTF support.
- **`DecodeFromFileToScene`**: Decodes a glTF file into a full `Scene` object, including hierarchy and materials. [src/draco/io/gltf_decoder_test.cc:58-68]()
- **Material Support**: Extracts PBR materials and textures, mapping them to the `MaterialLibrary`. [src/draco/io/gltf_decoder.cc:98-131]()
- **Structural Metadata**: Supports extensions like `EXT_mesh_features` and `EXT_structural_metadata`. [src/draco/io/gltf_decoder.cc:87-94]()

## Format-Specific Encoders

Encoders transform Draco `Mesh`, `PointCloud`, or `Scene` objects back into standard file formats.

### StlEncoder
The `StlEncoder` produces binary STL files.
- **Header**: Writes a standard 80-byte header. [src/draco/io/stl_encoder.cc:56-65]()
- **Face Loop**: Iterates through mesh faces, writing the normal and three vertex positions for each. [src/draco/io/stl_encoder.cc:80-109]()

### GltfEncoder
The `GltfEncoder` handles the serialization of Draco `Scene` objects to glTF 2.0.
- **`JsonWriter`**: A utility class used to build the glTF JSON structure with proper indentation and separators. [src/draco/io/gltf_utils.h:76-146]()
- **Buffer Management**: Collects geometry data into binary buffers and creates glTF accessors and buffer views. [src/draco/io/gltf_encoder.cc:208-223]()

## I/O Options and Customization

Draco uses an `Options` class to configure I/O behavior. Common options include:
- `deduplicate_input_values`: Whether to merge identical attribute values during OBJ decoding. [src/draco/io/obj_decoder.cc:42]()
- `preserve_polygons`: Whether to keep original polygon edges in OBJ files. [src/draco/io/obj_decoder.cc:45]()

Sources: [src/draco/core/options.h:15-25](), [src/draco/io/obj_decoder.cc:28-49]()

## Testing and Verification

The Draco repository includes a comprehensive test suite for I/O operations defined in `cmake/draco_tests.cmake`.

| Test Target | Source File | Description |
|-------------|-------------|-------------|
| `draco_tests` | `obj_decoder_test.cc` | Verifies OBJ parsing accuracy |
| `draco_tests` | `ply_decoder_test.cc` | Tests ASCII/Binary PLY decoding |
| `draco_tests` | `gltf_encoder_test.cc` | Validates glTF scene export |
| `draco_factory_tests`| `file_reader_factory_test.cc` | Tests the I/O factory system |

Sources: [cmake/draco_tests.cmake:23-25](), [cmake/draco_tests.cmake:63-69](), [cmake/draco_tests.cmake:83-84]()

---

# Page: Web Integration

# Web Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- javascript/draco_decoder.js
- javascript/draco_decoder.wasm
- javascript/draco_decoder_gltf.js
- javascript/draco_decoder_gltf.wasm
- javascript/draco_encoder.js
- javascript/draco_wasm_wrapper.js
- javascript/draco_wasm_wrapper_gltf.js
- javascript/npm/draco3d/package.json
- javascript/npm/draco3dgltf/package.json
- maya/draco_maya_wrapper_macos.tar.bz
- maya/draco_maya_wrapper_windows.tar.bz
- src/draco/core/draco_version.h
- unity/Plugin/libdracodec_unity_android.tar.bz
- unity/Plugin/libdracodec_unity_ios.tar.bz
- unity/Plugin/libdracodec_unity_macos.tar.bz

</details>



This page documents Draco's web integration capabilities, explaining how the library can be used in web browsers to decode compressed 3D models. Draco provides JavaScript and WebAssembly decoders that integrate with 3D rendering libraries like Three.js, enabling efficient loading and display of compressed 3D geometry in web applications.

For details on the specific JS interfaces, see [JavaScript API](#4.1). For technical details on the Wasm implementation, see [WebAssembly Support](#4.2).

## Architecture Overview

Draco's web integration follows a modular architecture designed for efficient decoding in browser environments. It leverages Emscripten-generated glue code to bridge the high-performance C++ core with the browser's JavaScript environment.

### Code-to-System Mapping
The following diagram maps the logical web components to the specific files and modules within the Draco repository.

```mermaid
graph TD
    subgraph "Natural Language: Web Environment"
        JS_API["JavaScript API"]
        WASM_CORE["Wasm Execution Engine"]
        GLTF_EXT["glTF Extension Support"]
    end

    subgraph "Code Entity: Draco Repository"
        DracoDecoderModule["DracoDecoderModule (draco_decoder.js)"]
        WasmBinary["draco_decoder.wasm"]
        WasmWrapper["draco_wasm_wrapper.js"]
        GltfDecoder["draco_decoder_gltf.js"]
    end

    JS_API --- DracoDecoderModule
    WASM_CORE --- WasmBinary
    WASM_CORE --- WasmWrapper
    GLTF_EXT --- GltfDecoder
```
Sources: [javascript/draco_decoder.js:2-8](), [javascript/draco_wasm_wrapper.js:1-2]()

## Decoder Modules

Draco provides two primary decoder types for web environments, typically distributed via NPM packages like `draco3d` [javascript/npm/draco3d/package.json:2-5]() and `draco3dgltf` [javascript/npm/draco3dgltf/package.json:2-5]().

| Component | File Path | Role |
|:---|:---|:---|
| **JavaScript Decoder** | `javascript/draco_decoder.js` | Emscripten-generated module containing the core decoding logic. [javascript/draco_decoder.js:2-8]() |
| **WebAssembly Decoder** | `javascript/draco_decoder.wasm` | Compiled C++ core for high-performance decompression. [javascript/draco_decoder.wasm:1]() |
| **Wasm Wrapper** | `javascript/draco_wasm_wrapper.js` | Helper script to manage Wasm memory and module instantiation. [javascript/draco_wasm_wrapper.js:1-10]() |
| **Encoder** | `javascript/draco_encoder.js` | JavaScript interface for compressing meshes in web/Node.js environments. [javascript/draco_encoder.js:2-8]() |

### Versioning
The web modules are aligned with the core C++ library version. The current version is defined in the core headers and reflected in the NPM manifests.
*   **Library Version:** `1.5.7` [src/draco/core/draco_version.h:21]()
*   **NPM Version:** `1.5.7` [javascript/npm/draco3d/package.json:3]()

## Decoder Lifecycle and Initialization

The decoder initialization process ensures that the runtime environment (Web or Node.js) is correctly detected and the appropriate binary assets are loaded.

```mermaid
sequenceDiagram
    participant App as "Web Application"
    participant Mod as "DracoDecoderModule (JS)"
    participant Wasm as "draco_decoder.wasm"

    App->>Mod: Instantiate Module()
    Mod->>Mod: Detect ENVIRONMENT_IS_WEB/NODE
    alt is WebAssembly Supported
        Mod->>Wasm: Fetch/Load Binary
        Wasm->>Mod: instantiate(ma)
    end
    Mod->>Mod: onRuntimeInitialized()
    Mod-->>App: resolve(readyPromise)
```
Sources: [javascript/draco_decoder.js:8](), [javascript/draco_decoder.js:10](), [javascript/draco_decoder.wasm:1]()

## Key Features

### 1. Multi-Environment Support
The JavaScript glue code detects whether it is running in a browser `window`, a `Worker`, or `Node.js` [javascript/draco_decoder.js:8](). This allows Draco to be used in server-side geometry processing or client-side rendering.

### 2. Version Validation
The `isVersionSupported` function [javascript/draco_decoder.js:8]() ensures that the decoder can handle the bitstream version of the input data. It currently supports major versions up to 1 and specific minor version ranges [javascript/draco_decoder.js:8]().

### 3. Parallel Decoding
While the core decoder is synchronous, web integrations (like the Three.js `DRACOLoader`) typically wrap these modules in Web Workers to prevent blocking the main UI thread during heavy decompression tasks.

## Integration Examples

### Node.js Integration
In Node.js, the decoder utilizes the `fs` module to load the Wasm binary and provides a synchronous or asynchronous interface for reading data [javascript/draco_decoder.js:8]().

### glTF Support
For glTF assets, a specialized version of the decoder (`draco3dgltf`) is provided. This package is optimized for the `KHR_draco_mesh_compression` extension requirements [javascript/npm/draco3dgltf/package.json:4]().

---

**Next Steps:**
*   For detailed API usage and Three.js integration, see [JavaScript API](#4.1).
*   For low-level WebAssembly configuration and performance tuning, see [WebAssembly Support](#4.2).

---

# Page: JavaScript API

# JavaScript API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- javascript/example/DRACOLoader.js
- javascript/example/README.md
- javascript/example/webgl_loader_draco.html
- javascript/example/webgl_loader_draco_advanced.html
- javascript/npm/draco3d/draco_decoder_nodejs.js
- javascript/npm/draco3d/draco_encoder_nodejs.js
- javascript/npm/draco3d/draco_nodejs_example.js
- javascript/npm/draco3dgltf/bunny.drc
- javascript/npm/draco3dgltf/draco3dgltf.js
- javascript/npm/draco3dgltf/draco_decoder_gltf_nodejs.js
- javascript/npm/draco3dgltf/draco_encoder_gltf_nodejs.js
- javascript/npm/draco3dgltf/draco_nodejs_example.js
- javascript/time_draco_decode.html
- src/draco/compression/mesh/mesh_edgebreaker_shared.h
- src/draco/compression/point_cloud/algorithms/float_points_tree_decoder.cc
- src/draco/io/obj_decoder_test.cc
- src/draco/io/parser_utils.cc

</details>



This page documents the JavaScript API for Draco 3D Data Compression, which enables web applications to load and decode Draco-compressed 3D meshes and point clouds. For information about the WebAssembly implementation specifically, see [WebAssembly Support](#4.2).

## Overview

The Draco JavaScript API provides functionality for decoding compressed 3D geometry in web browsers. It consists of:

1. A JavaScript decoder implementation.
2. A WebAssembly decoder implementation (for better performance).
3. Integration with Three.js via the `DRACOLoader` utility.
4. Node.js support for server-side encoding and decoding.

The API is primarily designed for client-side decoding of Draco-compressed 3D models in web applications, with particular emphasis on integration with the Three.js library for rendering.

## DRACOLoader Architecture

### Key Components

The `DRACOLoader` serves as a high-level wrapper around the Emscripten-generated decoder modules, providing a worker-pool-based system to handle asynchronous decoding.

```mermaid
graph TD
    subgraph "DRACOLoader Interface [javascript/example/DRACOLoader.js]"
        Loader["THREE.DRACOLoader"]
        Config["decoderConfig"]
        WorkerPool["workerPool[]"]
        TaskCache["taskCache WeakMap"]
        AttributeIDs["defaultAttributeIDs"]
        AttributeTypes["defaultAttributeTypes"]
    end
    
    subgraph "Decoder Implementation"
        JSDecoder["draco_decoder.js"]
        WASMWrapper["draco_wasm_wrapper.js"]
        WASMModule["draco_decoder.wasm"]
    end
    
    subgraph "Worker System [javascript/example/DRACOLoader.js]"
        Worker["DRACOLoader.DRACOWorker"]
        DecoderModule["DracoDecoderModule"]
        Decoder["draco.Decoder"]
        DecoderBuffer["draco.DecoderBuffer"]
    end
    
    Loader --> Config
    Loader --> WorkerPool
    Loader --> TaskCache
    Loader --> AttributeIDs
    Loader --> AttributeTypes
    
    Loader --> |"Loads"| JSDecoder
    Loader --> |"Loads"| WASMWrapper
    WASMWrapper --> |"Loads"| WASMModule
    
    Loader --> |"Creates"| Worker
    Worker --> |"Instantiates"| DecoderModule
    DecoderModule --> |"Creates"| Decoder
    Decoder --> |"Uses"| DecoderBuffer
```

Sources: [javascript/example/DRACOLoader.js:5-31](), [javascript/example/DRACOLoader.js:407-472]()

### Initialization Flow

The loader determines whether to use the pure JavaScript decoder or the WebAssembly version based on browser support or explicit configuration in `decoderConfig.type`.

```mermaid
sequenceDiagram
    participant App as Application
    participant Loader as DRACOLoader
    participant Files as Decoder Files
    
    App->>Loader: new THREE.DRACOLoader()
    App->>Loader: setDecoderPath(path)
    App->>Loader: setDecoderConfig({type})
    App->>Loader: preload()
    
    Loader->>Loader: _initDecoder()
    
    alt WebAssembly (default)
        Loader->>Files: Load draco_wasm_wrapper.js
        Loader->>Files: Load draco_decoder.wasm
    else JavaScript (fallback)
        Loader->>Files: Load draco_decoder.js
    end
    
    Loader->>Loader: Create workerSourceURL
    Loader-->>App: Ready for decoding
```

Sources: [javascript/example/DRACOLoader.js:264-316](), [javascript/example/DRACOLoader.js:276-289]()

## Decoding Process

The decoding process involves:

1. Loading a compressed buffer via `THREE.FileLoader` [javascript/example/DRACOLoader.js:85-108]().
2. Assigning a worker from the pool for decoding via `_getWorker` [javascript/example/DRACOLoader.js:181-197]().
3. The worker creating a `decoderModule.Decoder` instance and decoding the buffer [javascript/example/DRACOLoader.js:475-500]().
4. Extracting geometry data (attributes and indices) into typed arrays.
5. Creating a `THREE.BufferGeometry` from the decoded data [javascript/example/DRACOLoader.js:225-248]().

### Decoding Flow

```mermaid
sequenceDiagram
    participant App as Application
    participant Loader as DRACOLoader
    participant Worker as Web Worker [DRACOWorker]
    participant Decoder as Draco Decoder [decoderModule.Decoder]
    
    App->>Loader: load(url, onLoad)
    Loader->>Loader: Load file as ArrayBuffer
    Loader->>Loader: decodeGeometry(buffer, taskConfig)
    Loader->>Worker: _getWorker(taskID)
    Loader->>Worker: postMessage({type: "decode", buffer})
    
    Worker->>Decoder: new decoderModule.Decoder()
    Worker->>Decoder: GetEncodedGeometryType(buffer)
    
    alt Geometry is Mesh
        Worker->>Decoder: DecodeBufferToMesh()
        Worker->>Worker: Extract indices via GetFaceFromMesh
    else Geometry is Point Cloud
        Worker->>Decoder: DecodeBufferToPointCloud()
    end
    
    Worker->>Worker: Extract attributes via GetAttribute
    Worker-->>Loader: postMessage({geometry})
    Loader->>Loader: _createGeometry(geometryData)
    Loader-->>App: THREE.BufferGeometry
```

Sources: [javascript/example/DRACOLoader.js:125-223](), [javascript/example/DRACOLoader.js:407-559](), [javascript/npm/draco3d/draco_nodejs_example.js:66-86]()

## API Reference

### THREE.DRACOLoader

The main class for loading and decoding Draco files in Three.js environments.

#### Properties

| Property | Type | Description |
|----------|------|-------------|
| `decoderPath` | String | Path to the folder containing decoder files [javascript/example/DRACOLoader.js:9](). |
| `decoderConfig` | Object | Config for decoder type ('js' or 'wasm') [javascript/example/DRACOLoader.js:10](). |
| `workerLimit` | Number | Maximum number of workers (default: 4) [javascript/example/DRACOLoader.js:14](). |
| `defaultAttributeIDs` | Object | Maps Three.js names to Draco built-in IDs [javascript/example/DRACOLoader.js:19-24](). |
| `defaultAttributeTypes` | Object | Maps Three.js names to TypedArray names [javascript/example/DRACOLoader.js:25-30](). |

#### Methods

| Method | Description |
|--------|-------------|
| `setDecoderPath(path)` | Sets the path to decoder files [javascript/example/DRACOLoader.js:38-44](). |
| `setDecoderConfig(config)`| Sets decoder configuration options [javascript/example/DRACOLoader.js:46-52](). |
| `setWorkerLimit(limit)` | Sets maximum number of workers [javascript/example/DRACOLoader.js:54-60](). |
| `load(url, onLoad, ...)` | Loads and decodes a Draco file from a URL [javascript/example/DRACOLoader.js:83-110](). |
| `decodeDracoFile(buffer, callback, ...)` | Decodes a Draco file from an existing buffer [javascript/example/DRACOLoader.js:113-123](). |
| `preload()` | Pre-initializes the decoder module and workers [javascript/example/DRACOLoader.js:264-270](). |
| `dispose()` | Terminates workers and clears memory [javascript/example/DRACOLoader.js:389-401](). |

### Node.js API

Draco provides Node.js support through the `draco3d` and `draco3dgltf` NPM packages.

#### Encoder/Decoder Module Creation
In Node.js, modules are initialized asynchronously via promises:
```javascript
const draco3d = require('draco3d');
draco3d.createDecoderModule({}).then(function(module) {
  const decoder = new module.Decoder();
  // ...
});
```
Sources: [javascript/npm/draco3d/draco_nodejs_example.js:29-35]()

## Usage Examples

### Basic Web Integration

```javascript
var dracoLoader = new THREE.DRACOLoader();
dracoLoader.setDecoderPath('https://www.gstatic.com/draco/versioned/decoders/1.5.7/');

dracoLoader.load('bunny.drc', function (geometry) {
  geometry.computeVertexNormals();
  var material = new THREE.MeshStandardMaterial({ vertexColors: THREE.VertexColors });
  var mesh = new THREE.Mesh(geometry, material);
  scene.add(mesh);
});
```
Sources: [javascript/example/webgl_loader_draco.html:47-92]()

### Node.js Mesh Decoding

```javascript
function decodeDracoData(rawBuffer, decoderModule) {
  const decoder = new decoderModule.Decoder();
  const buffer = new decoderModule.DecoderBuffer();
  buffer.Init(new Int8Array(rawBuffer), rawBuffer.byteLength);
  
  const geometryType = decoder.GetEncodedGeometryType(buffer);
  let dracoGeometry;
  if (geometryType === decoderModule.TRIANGULAR_MESH) {
    dracoGeometry = new decoderModule.Mesh();
    decoder.DecodeBufferToMesh(buffer, dracoGeometry);
  }
  // Clean up
  decoderModule.destroy(buffer);
  return dracoGeometry;
}
```
Sources: [javascript/npm/draco3d/draco_nodejs_example.js:66-86]()

## Performance Considerations

### WebAssembly vs JavaScript
The WebAssembly decoder (`draco_decoder.wasm`) is significantly faster and is used by default if `WebAssembly` is available in the global scope [javascript/example/DRACOLoader.js:276-289]().

### Worker Pool
`DRACOLoader` maintains a `workerPool` to prevent blocking the main UI thread during heavy decompression. The `workerLimit` (default 4) controls the number of concurrent worker threads [javascript/example/DRACOLoader.js:14-15]().

### Caching
The loader uses a `taskCache` (a `WeakMap`) to prevent re-decoding the same buffer if multiple requests are made for the same data [javascript/example/DRACOLoader.js:148-171]().

### CDN Recommendation
It is recommended to pull decoders from the Google Static CDN to benefit from cross-site browser caching:
`https://www.gstatic.com/draco/versioned/decoders/[VERSION]/`
Sources: [javascript/time_draco_decode.html:15](), [javascript/example/README.md:48-53]()

---

# Page: WebAssembly Support

# WebAssembly Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- javascript/draco_decoder.js
- javascript/draco_decoder.wasm
- javascript/draco_decoder_gltf.js
- javascript/draco_decoder_gltf.wasm
- javascript/draco_encoder.js
- javascript/draco_encoder.wasm
- javascript/draco_encoder_wrapper.js
- javascript/draco_wasm_wrapper.js
- javascript/draco_wasm_wrapper_gltf.js
- src/draco/javascript/emscripten/decoder_webidl_wrapper.cc
- src/draco/javascript/emscripten/decoder_webidl_wrapper.h
- src/draco/javascript/emscripten/draco_web_decoder.idl

</details>



This document explains how Draco supports WebAssembly (WASM) for high-performance 3D geometry decompression in web browsers. Draco's WebAssembly implementation provides efficient decompression of Draco-encoded meshes and point clouds in JavaScript environments, particularly for web-based 3D applications using libraries like THREE.js.

For information about the core compression algorithms, see [Mesh and Point Cloud Compression](#3.1). For details on JavaScript API usage, see [JavaScript API](#4.1).

## Architecture Overview

Draco's WebAssembly support follows a layered architecture to provide efficient decompression of 3D models in web browsers. The system bridges the gap between high-performance C++ code and the JavaScript execution environment using Emscripten and WebIDL.

```mermaid
flowchart TD
    subgraph "Web Application Space"
        ThreeJS["THREE.js"]
        AppCode["Application Code"]
    end

    subgraph "JavaScript Bridge (Code Entity Space)"
        DracoLoader["DRACOLoader"] 
        Worker["Web Worker"]
        WasmWrapper["draco_wasm_wrapper.js"]
        JsModule["draco_decoder.js"]
    end

    subgraph "WebAssembly Runtime"
        WasmBinary["draco_decoder.wasm"]
        EmscriptenGlue["Emscripten Glue Code"]
    end

    subgraph "C++ Backend (Code Entity Space)"
        DecoderWebIDL["decoder_webidl_wrapper.cc"]
        DecoderCore["draco::Decoder"]
        Status["draco::Status"]
    end

    AppCode --> ThreeJS
    ThreeJS --> DracoLoader
    DracoLoader --> Worker
    Worker --> WasmWrapper
    WasmWrapper --> JsModule
    JsModule --> WasmBinary
    JsModule --> EmscriptenGlue
    EmscriptenGlue --> DecoderWebIDL
    DecoderWebIDL --> DecoderCore
    DecoderCore --> Status
```

Sources:
- [javascript/draco_decoder.js:1-9]()
- [javascript/draco_wasm_wrapper.js:1-18]()
- [src/draco/javascript/emscripten/decoder_webidl_wrapper.h:97-100]()
- [src/draco/javascript/emscripten/decoder_webidl_wrapper.cc:15-26]()

## WebAssembly Components

The Draco WebAssembly implementation consists of several key classes exposed through the IDL (Interface Definition Language). These classes map directly to Draco's internal C++ structures.

```mermaid
classDiagram
    class DracoDecoderModule {
        +Decoder Create()
        +onModuleLoaded(callback)
        +isVersionSupported(version)
    }
    
    class Decoder {
        +DecodeArrayToPointCloud(data, pointCloud)
        +DecodeArrayToMesh(data, mesh)
        +GetAttributeId(pc, type)
        +GetAttributeFloatForAllPoints(pc, pa, values)
        +GetTrianglesUInt16Array(m, out_size, out_values)
    }
    
    class PointCloud {
        +num_points()
        +num_attributes()
    }
    
    class Mesh {
        +num_faces()
    }
    
    class PointAttribute {
        +attribute_type()
        +data_type()
        +num_components()
        +unique_id()
    }
    
    class MetadataQuerier {
        +HasEntry(metadata, entryName)
        +GetIntEntry(metadata, entryName)
        +GetStringEntry(metadata, entryName)
    }
    
    DracoDecoderModule --> Decoder : creates
    Decoder --> PointCloud : decodes to
    Decoder --> Mesh : decodes to
    PointCloud <|-- Mesh : extends
    PointCloud --> PointAttribute : has
    Decoder --> MetadataQuerier : uses
```

Sources:
- [src/draco/javascript/emscripten/draco_web_decoder.idl:198-283]()
- [src/draco/javascript/emscripten/decoder_webidl_wrapper.h:100-128]()
- [src/draco/javascript/emscripten/decoder_webidl_wrapper.h:63-95]()
- [src/draco/javascript/emscripten/draco_web_decoder.idl:64-77]()

## WebAssembly Build and Initialization

Draco's WebAssembly module is built using Emscripten, which compiles the C++ code into WebAssembly binary and generates JavaScript glue code. The initialization process ensures that both the runtime environment and the module parsing are complete before the `Ready` promise is resolved.

```mermaid
sequenceDiagram
    participant App as Web Application
    participant Loader as DRACOLoader
    participant Module as DracoDecoderModule
    participant WASM as WebAssembly Runtime

    App->>Loader: Load decoder
    Loader->>Module: Import draco_decoder.js
    Module->>WASM: Load draco_decoder.wasm
    WASM-->>Module: Module Compiled
    Module-->>Loader: onRuntimeInitialized()
    Module-->>Loader: onModuleParsed()
    Note over Module,WASM: Both events must fire for isRuntimeInitialized && isModuleParsed
    Module->>Module: Execute onModuleLoaded()
    Module-->>App: Ready Promise Resolved
    App->>Module: new Decoder()
```

Sources:
- [javascript/draco_decoder.js:8-16]()
- [javascript/draco_wasm_wrapper.js:8-16]()

### Module Initialization

The Draco decoder module is initialized asynchronously. The `DracoDecoderModule` function returns an object containing a `ready` promise.

```javascript
DracoDecoderModule().then(function(module) {
  // Module is loaded, create decoder
  const decoder = new module.Decoder();
  // Use decoder...
});
```

The module also includes a `isVersionSupported` check [javascript/draco_decoder.js:8-8]() which validates compatibility for versions 1.0 through 1.5, and ensures major version 0 does not exceed minor version 10.

Sources:
- [javascript/draco_decoder.js:8-16]()

## Decoder WebIDL Interface

The interface between JavaScript and C++ is defined in `draco_web_decoder.idl`. This file specifies the methods that will be available on the JavaScript objects. The `Decoder` class in `decoder_webidl_wrapper.h` implements these bindings.

| IDL Interface | C++ Implementation | Purpose |
|---------------|--------------------|---------|
| `Decoder` | `class Decoder` | Main entry point for decoding [src/draco/javascript/emscripten/decoder_webidl_wrapper.h:100-100]() |
| `PointCloud` | `draco::PointCloud` | Container for point data [src/draco/javascript/emscripten/draco_web_decoder.idl:97-97]() |
| `Mesh` | `draco::Mesh` | Container for mesh data (faces + points) [src/draco/javascript/emscripten/draco_web_decoder.idl:105-105]() |
| `MetadataQuerier` | `class MetadataQuerier` | Utility for reading metadata entries [src/draco/javascript/emscripten/decoder_webidl_wrapper.h:63-63]() |

Sources:
- [src/draco/javascript/emscripten/draco_web_decoder.idl:1-283]()
- [src/draco/javascript/emscripten/decoder_webidl_wrapper.h:100-128]()

## Data Types and Arrays

To efficiently move data from the WebAssembly heap to JavaScript, Draco uses wrapper classes around `std::vector<T>`. These are defined as `DracoArray<T>` in C++.

| JavaScript Array Type | C++ Underlying Type | IDL Definition |
|-----------------------|---------------------|----------------|
| `DracoFloat32Array` | `DracoArray<float>` | [src/draco/javascript/emscripten/draco_web_decoder.idl:137-141]() |
| `DracoInt8Array` | `DracoArray<int8_t>` | [src/draco/javascript/emscripten/draco_web_decoder.idl:143-147]() |
| `DracoUInt8Array` | `DracoArray<uint8_t>` | [src/draco/javascript/emscripten/draco_web_decoder.idl:149-153]() |
| `DracoInt16Array` | `DracoArray<int16_t>` | [src/draco/javascript/emscripten/draco_web_decoder.idl:155-159]() |
| `DracoUInt16Array` | `DracoArray<uint16_t>` | [src/draco/javascript/emscripten/draco_web_decoder.idl:161-165]() |
| `DracoInt32Array` | `DracoArray<int32_t>` | [src/draco/javascript/emscripten/draco_web_decoder.idl:167-171]() |
| `DracoUInt32Array` | `DracoArray<uint32_t>` | [src/draco/javascript/emscripten/draco_web_decoder.idl:173-177]() |

The `DracoArray` class provides `GetValue(int index)` and `size()` methods [src/draco/javascript/emscripten/decoder_webidl_wrapper.h:38-53]().

Sources:
- [src/draco/javascript/emscripten/decoder_webidl_wrapper.h:38-61]()
- [src/draco/javascript/emscripten/draco_web_decoder.idl:137-177]()

## Decoding Process

The decoding flow starts with raw bytes and ends with populated attribute arrays.

```mermaid
flowchart TD
    Raw["Raw Bytes (Uint8Array)"] --> DecodeCall["Decoder.DecodeArrayToMesh"]
    DecodeCall --> BufferInit["draco::DecoderBuffer.Init"]
    BufferInit --> CoreDecode["draco::Decoder.DecodeBufferToGeometry"]
    CoreDecode --> StatusCheck["Check draco::Status"]
    StatusCheck --> AttrExtraction["GetAttributeFloatForAllPoints"]
    AttrExtraction --> JsArray["Populate DracoFloat32Array"]
```

The `DecodeArrayToMesh` function internally creates a `DecoderBuffer` and initializes it with the provided data [src/draco/javascript/emscripten/decoder_webidl_wrapper.cc:119-123](). It then calls the core C++ `decoder_.DecodeBufferToGeometry` [src/draco/javascript/emscripten/decoder_webidl_wrapper.cc:113-115]().

Sources:
- [src/draco/javascript/emscripten/decoder_webidl_wrapper.cc:104-123]()
- [src/draco/javascript/emscripten/decoder_webidl_wrapper.cc:218-269]()

## Specialized glTF Support

Draco provides a specialized version of the decoder for glTF: `draco_decoder_gltf.js` and `draco_decoder_gltf.wasm`. This version is optimized for the specific requirements of the glTF 2.0 Draco extension, often resulting in smaller binary sizes by omitting unused features.

Sources:
- [javascript/draco_decoder_gltf.js:2-10]()
- [javascript/draco_wasm_wrapper_gltf.js:1-18]()

## Performance Considerations

1. **Memory Management**: Memory for `DracoArray` and `Mesh` objects is allocated on the Emscripten heap. In high-volume applications, ensure `module.destroy(object)` is called if using the low-level Emscripten API.
2. **Bulk Transfer**: Use methods like `GetTrianglesUInt16Array` [src/draco/javascript/emscripten/decoder_webidl_wrapper.cc:191-197]() which use `memcpy` or direct pointer access to transfer large blocks of data rather than calling `GetValue` in a loop.
3. **Attribute Transforms**: Draco supports quantization and octahedron transforms. The `AttributeQuantizationTransform` and `AttributeOctahedronTransform` classes can be used to query transform parameters [src/draco/javascript/emscripten/draco_web_decoder.idl:80-93]().

Sources:
- [src/draco/javascript/emscripten/decoder_webidl_wrapper.cc:191-216]()
- [src/draco/javascript/emscripten/draco_web_decoder.idl:80-93]()

## API Usage Example: Mesh Decoding

```javascript
// Assuming module is initialized
const decoder = new module.Decoder();
const mesh = new module.Mesh();

// Decode from Uint8Array 'buffer'
const status = decoder.DecodeArrayToMesh(buffer, buffer.byteLength, mesh);

if (status.ok()) {
  // Get face data into a typed array
  const numFaces = mesh.num_faces();
  const faceData = new Uint32Array(numFaces * 3);
  // Use specialized method for bulk transfer
  decoder.GetTrianglesUInt32Array(mesh, faceData.byteLength, faceData);

  // Get position attribute
  const posId = decoder.GetAttributeId(mesh, module.POSITION);
  const posAttr = decoder.GetAttribute(mesh, posId);
  const posData = new module.DracoFloat32Array();
  decoder.GetAttributeFloatForAllPoints(mesh, posAttr, posData);
}
```

Sources:
- [src/draco/javascript/emscripten/decoder_webidl_wrapper.cc:120-123]()
- [src/draco/javascript/emscripten/decoder_webidl_wrapper.cc:198-204]()
- [src/draco/javascript/emscripten/decoder_webidl_wrapper.cc:238-241]()

---

# Page: Platform Integrations

# Platform Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- javascript/npm/draco3d/package.json
- javascript/npm/draco3dgltf/package.json
- maya/draco_maya_wrapper_macos.tar.bz
- maya/draco_maya_wrapper_windows.tar.bz
- src/draco/core/draco_version.h
- src/draco/scene/scene_utils.cc
- src/draco/scene/scene_utils.h
- unity/Plugin/libdracodec_unity_android.tar.bz
- unity/Plugin/libdracodec_unity_ios.tar.bz
- unity/Plugin/libdracodec_unity_macos.tar.bz

</details>



This page provides an overview of how the Draco compression library can be integrated with various platforms and software frameworks. It covers the official platform-specific implementations that extend Draco's core compression functionality to different environments.

For information about the core compression algorithms, see [Core Library Architecture](#3). For details on web-specific JavaScript APIs, see [Web Integration](#4).

## Overview of Integration Options

Draco provides several methods for integrating its compression technology across different platforms and environments:

Title: Draco Platform Architecture
```mermaid
flowchart TD
    subgraph "Core_Draco_Library"
        Encoder["Encoder"]
        Decoder["Decoder"]
        Transcoder["Transcoder [DRACO_TRANSCODER_SUPPORTED]"]
    end
    
    subgraph "Platform_Integrations"
        Web["Web Integration"]
        Maya["Maya Plugin"]
        Unity["Unity Plugin"]
        CMD["Command Line Tools"]
    end
    
    subgraph "Distribution_Formats"
        CPP["C++ Library"]
        JS["JavaScript API"]
        WASM["WebAssembly Module"]
        NPM["NPM Packages"]
        Plugins["Binary Plugins (.tar.bz)"]
    end
    
    Encoder --> CPP
    Decoder --> CPP
    Transcoder --> CPP
    
    CPP --> CMD
    CPP --> Maya
    CPP --> Unity
    
    CPP --> WASM
    WASM --> Web
    JS --> Web
    
    Web --> NPM
    Maya --> Plugins
    Unity --> Plugins
```
Sources: [src/draco/scene/scene_utils.h:20-27](), [javascript/npm/draco3d/package.json:1-21]()

## Web Integration

Draco provides comprehensive web integration through JavaScript and WebAssembly, allowing efficient decompression of 3D models in web browsers. Two primary NPM packages are available:

- **draco3d**: Full implementation containing all Draco features for meshes and point clouds [javascript/npm/draco3d/package.json:2-5]().
- **draco3dgltf**: A specialized version optimized for the glTF Draco mesh compression extension [javascript/npm/draco3dgltf/package.json:2-5]().

The library versioning is synchronized across these platforms, currently at version `1.5.7` [src/draco/core/draco_version.h:21]().

Sources: [javascript/npm/draco3d/package.json:1-21](), [javascript/npm/draco3dgltf/package.json:1-21](), [src/draco/core/draco_version.h:15-25]()

## Maya Plugin

The Maya plugin enables Maya users to import and export Draco-compressed 3D models directly within the Maya environment.

For details, see [Maya Plugin](#5.1).

Title: Maya Wrapper Data Flow
```mermaid
flowchart TD
    subgraph "Maya_Host"
        MUI["Maya UI"]
        PyEnv["Python Environment"]
    end

    subgraph "Draco_Maya_Wrapper"
        Wrapper["draco_maya_wrapper"]
        DrcMesh["struct Drc2PyMesh"]
        DecodeFn["drc2py_decode()"]
        EncodeFn["drc2py_encode()"]
    end

    subgraph "Draco_Core_Entities"
        DrMesh["draco::Mesh"]
        DrEncoder["draco::Encoder"]
        DrDecoder["draco::Decoder"]
    end

    MUI --> PyEnv
    PyEnv --> Wrapper
    Wrapper --> DrcMesh
    DrcMesh <--> DecodeFn
    DrcMesh <--> EncodeFn
    DecodeFn --> DrDecoder
    EncodeFn --> DrEncoder
    DrDecoder --> DrMesh
    DrEncoder --> DrMesh
```
Sources: [maya/draco_maya_wrapper_windows.tar.bz](), [maya/draco_maya_wrapper_macos.tar.bz]()

The plugin utilizes a wrapper to facilitate the transfer of geometric data (vertices, faces, normals, and UVs) between Maya's internal representation and Draco's compressed format. Binary distributions are provided for both Windows and macOS.

Sources: [maya/draco_maya_wrapper_windows.tar.bz](), [maya/draco_maya_wrapper_macos.tar.bz]()

## Unity Integration

Draco provides a Unity plugin to enable high-performance decompression within Unity projects, supporting a wide range of mobile and desktop platforms.

For details, see [Unity Integration](#5.2).

Title: Unity Native Plugin Architecture
```mermaid
flowchart TD
    subgraph "Unity_Engine"
        CS["C# Scripts / Unity API"]
        PluginImport["Native Plugin Importer"]
    end

    subgraph "Native_Binaries"
        Android["libdracodec_unity_android.so"]
        IOS["libdracodec_unity_ios.a"]
        MacOS["libdracodec_unity_macos.bundle"]
    end

    subgraph "Draco_Native_Core"
        UnityDecoder["Draco Unity Decoder Entry Point"]
    end

    CS --> PluginImport
    PluginImport --> Android
    PluginImport --> IOS
    PluginImport --> MacOS
    Android --> UnityDecoder
    IOS --> UnityDecoder
    MacOS --> UnityDecoder
```
Sources: [unity/Plugin/libdracodec_unity_android.tar.bz](), [unity/Plugin/libdracodec_unity_ios.tar.bz](), [unity/Plugin/libdracodec_unity_macos.tar.bz]()

The integration relies on platform-specific native libraries:
* `libdracodec_unity_android` for Android devices [unity/Plugin/libdracodec_unity_android.tar.bz]().
* `libdracodec_unity_ios` for iOS devices [unity/Plugin/libdracodec_unity_ios.tar.bz]().
* `libdracodec_unity_macos` for macOS development and deployment [unity/Plugin/libdracodec_unity_macos.tar.bz]().

Sources: [unity/Plugin/libdracodec_unity_android.tar.bz](), [unity/Plugin/libdracodec_unity_ios.tar.bz](), [unity/Plugin/libdracodec_unity_macos.tar.bz]()

## Scene and Transcoder Integration

For platforms requiring full scene graph support (like glTF processing), Draco includes a `Scene` subsystem. This is primarily used by the `draco_transcoder`.

The `SceneUtils` class provides high-level operations for these integrations:
* **MeshToScene**: Converts a `draco::Mesh` into a `draco::Scene` [src/draco/scene/scene_utils.h:113-114]().
* **InstantiateMesh**: Creates a specific mesh instance within a scene context [src/draco/scene/scene_utils.h:119-120]().
* **ComputeAllInstances**: Traverses the scene hierarchy to find all mesh placements and their global transforms [src/draco/scene/scene_utils.cc:36-49]().

This infrastructure allows integrations to handle complex assets with multiple materials and instanced geometry.

Sources: [src/draco/scene/scene_utils.h:27-158](), [src/draco/scene/scene_utils.cc:36-93]()

---

# Page: Maya Plugin

# Maya Plugin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- maya/.gitignore
- src/draco/maya/draco_maya_plugin.cc
- src/draco/maya/draco_maya_plugin.h

</details>



## Purpose and Scope

This document provides technical documentation for the Draco Maya Plugin, which allows for importing and exporting compressed 3D models between Maya and Draco formats. The plugin enables efficient storage and transfer of 3D mesh data by leveraging Draco's compression capabilities within the Maya environment. It provides a C-style interface designed to be consumed by Maya's Python or MEL scripting environments.

## Architecture Overview

The Draco Maya Plugin acts as a bridge between Autodesk Maya and the Draco compression library. It encapsulates the complex Draco C++ API into a simplified interface.

### Plugin Integration Diagram

This diagram shows the relationship between Maya's scripting layer and the internal Draco components.

```mermaid
flowchart TD
    subgraph "Maya Environment"
        MayaScene["Maya Scene"]
        PyScript["Python/MEL Scripts"]
    end
    
    subgraph "draco_maya_plugin.cc"
        PluginAPI["drc2py_encode / drc2py_decode"]
        MeshConvert["decode_faces / decode_vertices / decode_normals / decode_uvs"]
    end
    
    subgraph "Draco Core"
        Encoder["draco::Encoder"]
        Decoder["draco::Decoder"]
        DracoBuffer["draco::DecoderBuffer"]
    end
    
    MayaScene <--> PyScript
    PyScript <--> PluginAPI
    PluginAPI <--> MeshConvert
    MeshConvert <--> Encoder
    MeshConvert <--> Decoder
    Encoder <--> DracoBuffer
    Decoder <--> DracoBuffer
```

Sources: [src/draco/maya/draco_maya_plugin.h:13-81](), [src/draco/maya/draco_maya_plugin.cc:17-159]()

### Data Structure

The plugin uses a specialized data structure called `Drc2PyMesh` to transfer mesh data between Maya and Draco. This structure acts as the interchange format that holds the geometry information in contiguous memory blocks.

```mermaid
classDiagram
    class Drc2PyMesh {
        +int faces_num
        +int* faces
        +int vertices_num
        +float* vertices
        +int normals_num
        +float* normals
        +int uvs_num
        +int uvs_real_num
        +float* uvs
    }
    note for Drc2PyMesh "Defined in draco_maya_plugin.h"
```

Sources: [src/draco/maya/draco_maya_plugin.h:48-68]()

## Core API

The Maya Plugin provides three main exported functions that form its API, declared with `extern "C"` to ensure C-linkage for cross-language compatibility.

| Function | Purpose | Signature |
|----------|---------|-----------|
| `drc2py_decode` | Decodes Draco data into a `Drc2PyMesh` structure | [src/draco/maya/draco_maya_plugin.h:70-71]() |
| `drc2py_encode` | Encodes a `Drc2PyMesh` into a Draco file | [src/draco/maya/draco_maya_plugin.h:73-73]() |
| `drc2py_free` | Safely frees memory allocated for a `Drc2PyMesh` | [src/draco/maya/draco_maya_plugin.h:72-72]() |

Sources: [src/draco/maya/draco_maya_plugin.h:70-74]()

## Decoding Process

The decoding process transforms a Draco compressed buffer into a `Drc2PyMesh` format that Maya can ingest.

### Decoding Workflow

```mermaid
flowchart TD
    Input["char* data"] --> BufferInit["draco::DecoderBuffer::Init"]
    BufferInit --> TypeCheck["draco::Decoder::GetEncodedGeometryType"]
    TypeCheck -->|"draco::TRIANGULAR_MESH"| MeshDecode["draco::Decoder::DecodeMeshFromBuffer"]
    TypeCheck -->|"Other"| KO_TYPE["DecodeResult::KO_GEOMETRY_TYPE_INVALID"]
    MeshDecode -->|"Success"| DrcMesh["draco::Mesh"]
    MeshDecode -->|"Failure"| KO_MESH["DecodeResult::KO_MESH_DECODING"]
    
    DrcMesh --> DF["decode_faces"]
    DrcMesh --> DV["decode_vertices"]
    DrcMesh --> DN["decode_normals"]
    DrcMesh --> DU["decode_uvs"]
    
    DF & DV & DN & DU --> Output["Drc2PyMesh*"]
```

Sources: [src/draco/maya/draco_maya_plugin.cc:133-159](), [src/draco/maya/draco_maya_plugin.cc:20-104]()

The decoding process follows these steps:

1. **Buffer Initialization**: Initialize a `draco::DecoderBuffer` with the raw input data [src/draco/maya/draco_maya_plugin.cc:135-136]().
2. **Type Verification**: Check if the data represents a triangular mesh [src/draco/maya/draco_maya_plugin.cc:137-144]().
3. **Draco Decoding**: Use `draco::Decoder` to generate a `draco::Mesh` object [src/draco/maya/draco_maya_plugin.cc:146-151]().
4. **Attribute Extraction**:
   - `decode_faces`: Copies indices from `draco::Mesh::face` [src/draco/maya/draco_maya_plugin.cc:20-31]().
   - `decode_vertices`: Extracts `draco::GeometryAttribute::POSITION` [src/draco/maya/draco_maya_plugin.cc:32-55]().
   - `decode_normals`: Extracts `draco::GeometryAttribute::NORMAL` [src/draco/maya/draco_maya_plugin.cc:56-79]().
   - `decode_uvs`: Extracts `draco::GeometryAttribute::TEX_COORD` [src/draco/maya/draco_maya_plugin.cc:80-104]().

## Encoding Process

The encoding process converts a `Drc2PyMesh` into a compressed Draco file.

### Encoding Workflow

```mermaid
flowchart TD
    Input["Drc2PyMesh*"] --> Validation["Check faces_num / vertices_num"]
    Validation --> Create["new draco::Mesh"]
    Create --> SetFaces["draco::Mesh::SetFace"]
    SetFaces --> AddPos["draco::Mesh::AddAttribute (POSITION)"]
    AddPos --> AddNorm["draco::Mesh::AddAttribute (NORMAL)"]
    AddNorm --> AddUV["draco::Mesh::AddAttribute (TEX_COORD)"]
    
    AddUV --> Deduplicate["draco::Mesh::DeduplicateAttributeValues"]
    Deduplicate --> Encode["draco::Encoder::EncodeMeshToBuffer"]
    Encode --> Write["std::ofstream::write"]
```

Sources: [src/draco/maya/draco_maya_plugin.cc:162-259]()

The encoding process follows these steps:

1. **Validation**: Ensure the input mesh has at least one face and vertex [src/draco/maya/draco_maya_plugin.cc:163-164]().
2. **Mesh Assembly**:
   - Faces are marshalled using `draco::Mesh::SetFace` [src/draco/maya/draco_maya_plugin.cc:171-179]().
   - Attributes (Position, Normal, UV) are initialized using `draco::GeometryAttribute::Init` and added via `draco::Mesh::AddAttribute` [src/draco/maya/draco_maya_plugin.cc:184-187]().
   - Values are set using `SetAttributeValue` [src/draco/maya/draco_maya_plugin.cc:193-195]().
3. **Compression**: The mesh is encoded using `draco::Encoder` [src/draco/maya/draco_maya_plugin.cc:241-247]().
4. **I/O**: The resulting buffer is written to the specified `file_path` using `std::ofstream` [src/draco/maya/draco_maya_plugin.cc:252-257]().

## Memory Management

The plugin manages heap memory for the interchange structure. The `drc2py_free` function is critical to prevent memory leaks when the Python/MEL script is finished with the mesh data.

- **Allocation**: Memory for arrays (`faces`, `vertices`, etc.) is allocated using `new[]` inside the `decode_*` helper functions [src/draco/maya/draco_maya_plugin.cc:23,43,66,91]().
- **Deallocation**: `drc2py_free` checks each pointer, calls `delete[]`, and nullifies the pointers [src/draco/maya/draco_maya_plugin.cc:106-131]().

## Error Handling

The plugin uses two enum classes to communicate status back to the caller.

### DecodeResult
| Value | Code Symbol | Description |
|-------|-------------|-------------|
| 0 | `OK` | Success |
| -1 | `KO_GEOMETRY_TYPE_INVALID` | Not a Draco geometry |
| -2 | `KO_TRIANGULAR_MESH_NOT_FOUND` | Not a triangular mesh |
| -3 | `KO_MESH_DECODING` | Internal Draco decoder error |

### EncodeResult
| Value | Code Symbol | Description |
|-------|-------------|-------------|
| 0 | `OK` | Success |
| -1 | `KO_WRONG_INPUT` | Missing faces or vertices |
| -2 | `KO_MESH_ENCODING` | Internal Draco encoder error |
| -3 | `KO_FILE_CREATION` | Failed to open output file path |

Sources: [src/draco/maya/draco_maya_plugin.h:34-45]()

## Platform Considerations

The plugin uses the `EXPORT_API` macro to handle symbol visibility. On Windows (`_MSC_VER`), this resolves to `__declspec(dllexport)` to ensure the functions are visible in the resulting DLL for Maya to load [src/draco/maya/draco_maya_plugin.h:24-29]().

---

# Page: Unity Integration

# Unity Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/draco/unity/draco_unity_plugin.cc
- unity/DracoMeshLoader.cs
- unity/Plugin/libdracodec_unity_windows.tar.bz
- unity/README.md

</details>



This document describes how to use the Draco compression library with Unity for compressing and decompressing 3D geometric meshes and point clouds in game development applications. Unity integration allows developers to leverage Draco's efficient compression capabilities to reduce the size of 3D assets, improving download times and runtime performance.

Sources: [unity/README.md:1-13]()

## Overview

Draco provides a native Unity plugin that enables the decompression of Draco-encoded assets within Unity applications. The integration supports two primary workflows:
*   **Design Time**: Importing Draco compressed meshes (.drc) as assets directly into the Unity Editor.
*   **Runtime**: Loading and decoding Draco files during application execution.

For the most comprehensive and up-to-date Unity integration tools, it is recommended to use the [DracoUnity](https://github.com/atteneder/DracoUnity) package by Andreas Atteneder, which provides a more fully-featured implementation with proper Unity Asset Store integration.

Sources: [unity/README.md:1-13](), [unity/README.md:108-113]()

### Integration Architecture

The integration bridges the C++ Draco core with the Unity C# environment using a P/Invoke layer.

```mermaid
flowchart TD
    subgraph "Unity Managed Space (C#)"
        Loader["DracoMeshLoader.cs"]
        UnityMesh["UnityEngine.Mesh"]
        NativeData["DracoData Struct"]
    end
    
    subgraph "Native Plugin (C++)"
        PluginAPI["draco_unity_plugin.cc"]
        CoreDecoder["draco::Decoder"]
        DracoMesh["draco::Mesh"]
    end
    
    Loader -- "P/Invoke: DecodeDracoMesh" --> PluginAPI
    PluginAPI -- "Calls" --> CoreDecoder
    CoreDecoder -- "Produces" --> DracoMesh
    PluginAPI -- "Wraps" --> NativeData
    NativeData -- "UnsafeUtility.MemCpy" --> UnityMesh
```

Sources: [unity/DracoMeshLoader.cs:22-121](), [src/draco/unity/draco_unity_plugin.cc:155-187]()

## Plugin Components

### Native Decoder Libraries
The plugin is built as a native library (`dracodec_unity`) for various platforms.

| Platform | Library name |
| -------- | ------------ |
| Mac OS | `dracodec_unity.bundle` |
| Android | `libdracodec_unity.so` |
| Windows | `dracodec_unity.dll` |

Sources: [unity/README.md:21-26]()

### C# Interface
The primary interface is `DracoMeshLoader`, which defines the data structures and external function signatures required to communicate with the native library.

*   **`DracoMesh`**: A struct containing the count of faces, vertices, and attributes [unity/DracoMeshLoader.cs:71-76]().
*   **`DracoAttribute`**: Describes metadata for a specific geometry attribute (type, data type, components) [unity/DracoMeshLoader.cs:63-69]().
*   **`DracoData`**: A container for the raw pointer to decoded attribute or index data [unity/DracoMeshLoader.cs:57-61]().

## Data Flow and Implementation

The following diagram illustrates the transition from a raw byte buffer to a fully populated `UnityEngine.Mesh`.

```mermaid
sequenceDiagram
    participant C# as "DracoMeshLoader.cs"
    participant Native as "draco_unity_plugin.cc"
    participant Core as "draco::Decoder"

    C#->>Native: DecodeDracoMesh(byte[] buffer, length, out meshPtr)
    Native->>Core: DecodeMeshFromBuffer(&buffer)
    Core-->>Native: std::unique_ptr<draco::Mesh>
    Native-->>C#: Return DracoMesh* (metadata)
    
    C#->>Native: GetMeshIndices(meshPtr, out indicesDataPtr)
    Native-->>C#: Return DracoData* (raw index pointer)
    C#->>C#: UnsafeUtility.MemCpy(unityTriangles, indicesDataPtr->data)
    
    C#->>Native: GetAttributeByType(meshPtr, POSITION, 0, out attrPtr)
    Native->>Native: ConvertAttributeData(num_points, attr)
    Native-->>C#: Return DracoAttribute*
    
    C#->>Native: GetAttributeData(meshPtr, attrPtr, out dataPtr)
    Native-->>C#: Return DracoData* (raw vertex pointer)
    C#->>C#: UnsafeUtility.MemCpy(unityVertices, dataPtr->data)
```

Sources: [unity/DracoMeshLoader.cs:139-200](), [src/draco/unity/draco_unity_plugin.cc:155-187](), [src/draco/unity/draco_unity_plugin.cc:241-255]()

### Key Functions

*   **`DecodeDracoMesh`**: Takes the compressed byte array and initializes a `draco::Mesh` object on the native heap, returning a pointer to a wrapper struct [src/draco/unity/draco_unity_plugin.cc:155-187]().
*   **`GetAttributeData`**: Handles the extraction of specific attributes. It calls `ConvertAttributeData` internally, which performs type-switching to copy data into a format Unity can consume [src/draco/unity/draco_unity_plugin.cc:71-90](), [src/draco/unity/draco_unity_plugin.cc:241-255]().
*   **`ReleaseDracoMesh` / `ReleaseDracoData`**: Critical for memory management; these functions must be called to free the native memory allocated during decompression [src/draco/unity/draco_unity_plugin.cc:95-107](), [src/draco/unity/draco_unity_plugin.cc:121-153]().

## Implementation Details

### Attribute Mapping
Draco attributes are mapped to Unity's vertex components via `AttributeType` and `DataType` enums that must match the native definitions in `geometry_attribute.h` and `draco_types.h`.

| Draco Attribute | Unity Component |
| :--- | :--- |
| `POSITION` | `Vector3[] vertices` |
| `NORMAL` | `Vector3[] normals` |
| `COLOR` | `Color[] colors` |
| `TEX_COORD` | `Vector2[] uvs` |

Sources: [unity/DracoMeshLoader.cs:26-54](), [unity/DracoMeshLoader.cs:170-195]()

### Performance Requirements
*   **Unsafe Code**: The integration uses `Unity.Collections.LowLevel.Unsafe` and pointers for high-performance memory copying. The Unity project must have "Allow unsafe code" enabled in Player Settings [unity/README.md:83-85](), [unity/DracoMeshLoader.cs:18-22]().
*   **Asset Handling**: To load `.drc` files at runtime via `Resources.Load`, the files must be renamed with a `.bytes` extension (e.g., `model.drc.bytes`) so Unity treats them as binary assets [unity/README.md:87-93]().

## Common Use Cases

1.  **Reducing Download Size**: Compressing 3D assets to minimize the footprint of mobile games or web-based Unity builds.
2.  **Runtime Asset Streaming**: Fetching compressed geometry over the network and decompressing it on-the-fly to reduce latency.
3.  **Editor Tooling**: Using `DracoFileImporter.cs` to allow artists to drag and drop Draco files directly into the Unity project [unity/README.md:108-120]().

Sources: [unity/README.md:10-13](), [unity/README.md:108-113]()

---

# Page: Advanced Topics

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/draco/core/constants.h
- src/draco/scene/light.cc
- src/draco/scene/light_test.cc
- src/draco/scene/scene_utils.cc
- src/draco/scene/scene_utils.h

</details>



This document covers advanced technical topics for Draco power users and contributors. It provides high-level explanations of the core algorithms and the scene transcoder used in Draco's compression and decompression pipeline.

## Advanced Topics Overview

The advanced features of Draco allow for sophisticated optimization of 3D data. These are categorized into connectivity compression (EdgeBreaker), attribute optimization (Prediction Schemes), and scene-level processing (Transcoder).

```mermaid
graph TD
    subgraph "Advanced Compression Techniques"
        EB["EdgeBreaker Algorithm"]
        PS["Prediction Schemes"]
    end

    subgraph "Scene & Transcoding"
        TR["Transcoder"]
        SG["Scene Graph"]
    end

    EB -->|Connectivity| Core["Draco Core Library"]
    PS -->|Attributes| Core
    TR -->|Processing| SG
    SG -->|Input/Output| Core
```

Sources:
- [src/draco/scene/scene_utils.h:27-158]()
- [src/draco/scene/light.h:25-41]()

## Prediction Schemes

Prediction schemes are a core part of Draco's attribute compression. They reduce data entropy by predicting attribute values based on previously decoded data and encoding only the difference between the prediction and the actual value. Draco implements several specialized schemes:

*   **Parallelogram Prediction**: Exploits local planarity by using three vertices of a parallelogram to predict the fourth.
*   **Multi-Parallelogram Prediction**: Uses multiple adjacent faces to generate a weighted average prediction.
*   **Texture Coordinate Prediction**: Specialized for UV coordinates, considering geometric positions to predict texture mapping.
*   **Geometric Normal Prediction**: Computes predicted normal vectors based on the configuration of adjacent triangles.

For details, see [Prediction Schemes](#6.1).

## EdgeBreaker Algorithm

The EdgeBreaker algorithm is the primary method for mesh connectivity compression in Draco. It represents mesh traversal using a sequence of symbols (C, S, L, R, E) that describe how triangles are connected.

*   **Traversal Modes**: Supports different mesh types and manifoldness.
*   **Topology Split Events**: Handles complex topologies like holes and handles by recording split points in the traversal.
*   **Valence-based Decoding**: Optimizes the reconstruction of the mesh by tracking vertex connectivity.

For details, see [EdgeBreaker Algorithm](#6.2).

## Transcoder and Scene Graph

The Draco Transcoder is a high-level component designed for processing complex 3D scenes, particularly for glTF conversion. Unlike the core library which focuses on individual meshes, the Transcoder operates on a `draco::Scene` [src/draco/scene/scene_utils.h:22]().

### Scene Management Entities
The `draco::Scene` architecture manages multiple meshes, materials, and their spatial relationships.

```mermaid
classDiagram
    class SceneUtils {
        +ComputeAllInstances(Scene)
        +MeshToScene(Mesh)
        +Cleanup(Scene)
        +SetDracoCompressionOptions()
    }
    class MeshInstance {
        +MeshIndex mesh_index
        +SceneNodeIndex scene_node_index
        +Matrix4d transform
    }
    class Light {
        +Vector3f color
        +float intensity
        +LightType type
    }
    SceneUtils ..> MeshInstance : "Computes"
    SceneUtils ..> Light : "Processes in Scene"
```

### Key Transcoder Features
*   **Instance Management**: `SceneUtils::ComputeAllInstances` [src/draco/scene/scene_utils.cc:36-49]() calculates global transformations for all mesh instances in a scene hierarchy.
*   **Mesh Instantiation**: `SceneUtils::InstantiateMesh` [src/draco/scene/scene_utils.cc:119-120]() allows creating concrete mesh data from instanced definitions.
*   **Scene Optimization**: The `SceneUtils::Cleanup` [src/draco/scene/scene_utils.cc:134-135]() function removes unused meshes, materials, and nodes to reduce file size.
*   **Light Support**: The `draco::Light` [src/draco/scene/light.cc:25-31]() class manages point, spot, and directional lights within the scene graph, supporting intensity and cone angle properties.

For details, see [Transcoder and Scene Graph](#6.3).

Sources:
- [src/draco/scene/scene_utils.h:27-158]()
- [src/draco/scene/scene_utils.cc:36-115]()
- [src/draco/scene/light.h:25-41]()
- [src/draco/scene/light.cc:25-41]()

---

# Page: Prediction Schemes

# Prediction Schemes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/spec/00.00.02.authors.md
- docs/spec/04.00.00.conventions.md
- docs/spec/boundary.decoder.md
- docs/spec/core.functions.md
- docs/spec/metadata.decoder.md
- docs/spec/prediction.decoder.md
- docs/spec/prediction.multi.parallelogram.decoder.md
- docs/spec/prediction.normal.decoder.md
- docs/spec/prediction.normal.transform.md
- docs/spec/prediction.parallelogram.decoder.md
- docs/spec/prediction.texcoords.decoder.md
- docs/spec/prediction.wrap.transform.md
- docs/spec/sequential.integer.attribute.decoder.md
- docs/spec/sequential.normal.attribute.decoder.md
- docs/spec/vector.md
- src/draco/compression/attributes/prediction_schemes/mesh_prediction_scheme_constrained_multi_parallelogram_decoder.h
- src/draco/compression/attributes/prediction_schemes/mesh_prediction_scheme_geometric_normal_decoder.h
- src/draco/compression/attributes/prediction_schemes/mesh_prediction_scheme_geometric_normal_encoder.h
- src/draco/compression/attributes/prediction_schemes/mesh_prediction_scheme_tex_coords_decoder.h
- src/draco/compression/mesh/mesh_edgebreaker_traversal_decoder.h
- src/draco/compression/mesh/mesh_edgebreaker_traversal_encoder.h
- src/draco/io/obj_encoder.cc

</details>



## Purpose and Overview

Prediction schemes are a critical component in Draco's compression pipeline that substantially improve compression ratios by reducing the entropy of attribute data. Rather than encoding raw attribute values, Draco encodes the differences (residuals) between predicted values and actual values, which are typically smaller and more compressible.

This document details the various prediction schemes used in Draco, how they're encoded and decoded, and their role in the overall compression process. For information about the EdgeBreaker algorithm used for mesh connectivity compression, see [EdgeBreaker Algorithm](#6.2).

## Prediction in the Compression Pipeline

Prediction schemes operate within the attribute encoding process of Draco's compression pipeline:

Title: Attribute Encoding Pipeline
```mermaid
flowchart LR
    subgraph "Attribute Encoding"
        direction LR
        AttrInput["Raw Attribute\nData"]
        PredictionStage["Prediction\nScheme"]
        ResidualData["Residual\nValues"]
        QuantStage["Quantization"]
        EntropyStage["Entropy\nCoding"]
        AttrOutput["Compressed\nAttributes"]
        
        AttrInput --> PredictionStage
        PredictionStage --> ResidualData
        ResidualData --> QuantStage
        QuantStage --> EntropyStage
        EntropyStage --> AttrOutput
    end
```

Sources: [docs/spec/prediction.decoder.md:1-22]()

## Prediction Schemes Hierarchy

Draco implements several specialized prediction schemes optimized for different attribute types:

Title: Prediction Scheme Classification
```mermaid
graph TD
    PredictionScheme["Prediction Scheme"] --> None["PREDICTION_NONE\nNo prediction"]
    PredictionScheme --> Difference["PREDICTION_DIFFERENCE\nDelta encoding"]
    PredictionScheme --> Mesh["Mesh-specific\nSchemes"]
    
    Mesh --> Parallelogram["MESH_PREDICTION_PARALLELOGRAM\nUses adjacent triangles"]
    Mesh --> MultiParallelogram["MESH_PREDICTION_CONSTRAINED_MULTI_PARALLELOGRAM\nUses multiple parallelograms"]
    Mesh --> TexCoords["MESH_PREDICTION_TEX_COORDS_PORTABLE\nSpecialized for texture coordinates"]
    Mesh --> GeometricNormal["MESH_PREDICTION_GEOMETRIC_NORMAL\nNormal vector prediction"]
```

Sources: [docs/spec/prediction.decoder.md:244-259](), [src/draco/compression/attributes/prediction_schemes/mesh_prediction_scheme_tex_coords_decoder.h:57-59]()

## Prediction Scheme Selection

During the decoding process, the prediction scheme is specified for each attribute in `ParsePredictionData()` [docs/spec/prediction.decoder.md:3-12]().

Title: Decoding Sequence for Predictions
```mermaid
sequenceDiagram
    participant Decoder as "SequentialIntegerAttributeDecoder"
    participant Parse as "ParsePredictionData()"
    participant Data as "DecodePredictionData()"
    participant Logic as "PredictionScheme Logic"
    
    Decoder->>Parse: Read prediction scheme (I8)
    Parse->>Decoder: Return scheme and transform type
    
    alt scheme != PREDICTION_NONE
        Decoder->>Data: Decode prediction data (RANS/Varint)
        Data->>Decoder: Return prediction parameters
    end
    
    Decoder->>Logic: ComputeOriginalValues()
    Logic->>Decoder: Return reconstructed attribute values
```

Sources: [docs/spec/prediction.decoder.md:3-13](), [docs/spec/prediction.decoder.md:183-198](), [docs/spec/sequential.integer.attribute.decoder.md:34-62]()

## Prediction Transforms

Prediction schemes can be combined with transformation functions that further improve compression by ensuring predicted values stay within valid ranges:

| Transform Type | Description | Use Case |
|----------------|-------------|----------|
| `PREDICTION_TRANSFORM_WRAP` | Handles wrapping of values around bounds via `PredictionSchemeWrapTransformBase_ClampPredictedValue` | Used for UV coordinates, rotations [docs/spec/prediction.wrap.transform.md:3-20]() |
| `PREDICTION_TRANSFORM_NORMAL_OCTAHEDRON_CANONICALIZED` | Specialized transform for normal vectors using octahedral mapping | Used with `MESH_PREDICTION_GEOMETRIC_NORMAL` [docs/spec/prediction.decoder.md:81-84]() |

Sources: [docs/spec/prediction.decoder.md:74-85](), [docs/spec/prediction.wrap.transform.md:1-45]()

## Decoding Process

The general process for decoding attribute values involves combining predicted values with encoded residuals (corrections).

### Data Flow in Prediction Decoding

Title: Residual to Original Value Flow
```mermaid
flowchart TD
    EncodedData["seq_int_att_dec_symbols_to_signed_ints"] --> DecodePred["DecodePredictionData()"]
    DecodePred --> PredictionAlgorithm["ComputePredictedValue()"]
    PredictionAlgorithm --> PredictedVals["predicted_value_"]
    EncodedData --> ResidualVals["corr_vals"]
    PredictedVals --> CombineStep["PredictionSchemeTransform_ComputeOriginalValue"]
    ResidualVals --> CombineStep
    CombineStep --> OriginalVals["seq_int_att_dec_original_values"]
```

Sources: [docs/spec/prediction.decoder.md:183-198](), [docs/spec/prediction.decoder.md:203-218](), [docs/spec/sequential.integer.attribute.decoder.md:57-61]()

## Core Prediction Schemes

### Difference Prediction
Implemented in `PredictionSchemeDifference_ComputeOriginalValues`, this predicts each value based on the preceding component. It is effectively a delta encoding where `Predicted[i] = Original[i-1]` [docs/spec/prediction.decoder.md:222-238]().

### Parallelogram Prediction
Uses the parallelogram rule to predict values for vertices in mesh triangles. It calls `ComputeParallelogramPrediction()` which looks for an opposite corner `oci = Opposite(ci)` to find the three vertices of the neighbor triangle [docs/spec/prediction.parallelogram.decoder.md:17-38]().

Title: Parallelogram Rule Logic
```mermaid
flowchart TD
    subgraph "Parallelogram Prediction"
        A["Vertex A (v_opp)"] --- B["Vertex B (v_next)"]
        A --- C["Vertex C (v_prev)"]
        B --- D["Vertex D (Predicted)"]
        C --- D
        
        P["out_prediction = (B + C) - A"]
    end
```

Sources: [docs/spec/prediction.parallelogram.decoder.md:17-38]()

### Constrained Multi-Parallelogram Prediction
An extension that uses multiple surrounding triangles. It iterates through available parallelograms using `SwingLeft` and `SwingRight` around a vertex [docs/spec/prediction.multi.parallelogram.decoder.md:23-42](). It uses a RANS-encoded `is_crease_edge` bitstream to decide which parallelograms are valid for averaging [docs/spec/prediction.decoder.md:112-129]().

Sources: [src/draco/compression/attributes/prediction_schemes/mesh_prediction_scheme_constrained_multi_parallelogram_decoder.h:1-20](), [docs/spec/prediction.multi.parallelogram.decoder.md:3-74]()

### Texture Coordinates Prediction
Specialized for UV mapping. It handles orientation flips using a `last_orientation` bit [docs/spec/prediction.decoder.md:144-160](). The portable version `MeshPredictionSchemeTexCoordsPortablePredictor_ComputePredictedValue` uses position data (`GetPositionForEntryId`) to perform a projection-based prediction [docs/spec/prediction.texcoords.decoder.md:52-124]().

Sources: [src/draco/compression/attributes/prediction_schemes/mesh_prediction_scheme_tex_coords_decoder.h:30-59](), [docs/spec/prediction.texcoords.decoder.md:129-149]()

### Geometric Normal Prediction
Predicts normals based on the area-weighted average of surrounding face normals.
1. `MeshPredictionSchemeGeometricNormalPredictorArea_ComputePredictedValue` traverses neighbors using `SwingLeft`/`SwingRight` [docs/spec/prediction.normal.decoder.md:31-80]().
2. The result is canonicalized using `CanonicalizeIntegerVector` [docs/spec/prediction.normal.decoder.md:85-101]().
3. Finally, it is mapped to quantized octahedral coordinates [docs/spec/prediction.normal.decoder.md:131-152]().

Sources: [src/draco/compression/attributes/prediction_schemes/mesh_prediction_scheme_geometric_normal_decoder.h:1-20](), [docs/spec/prediction.normal.decoder.md:157-188]()

## Boundary Handling

Vertices on boundaries or attribute seams are identified using the `BoundaryDecoder` [docs/spec/boundary.decoder.md:1-6](). 

Title: Boundary Condition Logic
```mermaid
flowchart TD
    V["IsOnBoundary(vert_id)"] --> Pos["IsOnPositionBoundary()"]
    V --> Att["IsOnAttributeBoundary()"]
    Pos --> Seam{"IsCornerOnAttributeSeam?"}
    Seam -- "Yes" --> Fallback["Fallback to Difference/None"]
    Seam -- "No" --> Standard["Apply Mesh Prediction"]
```

Sources: [docs/spec/boundary.decoder.md:58-143]()

## Transform Application

The final reconstruction step in `PredictionSchemeTransform_ComputeOriginalValue` applies the inverse of the selected transform [docs/spec/prediction.decoder.md:203-217]().

Title: Transform Branching in Code
```mermaid
flowchart LR
    Start["ComputeOriginalValue"] --> Type{"transform_type"}
    Type -- "PREDICTION_TRANSFORM_WRAP" --> Wrap["PredictionSchemeWrapDecodingTransform_ComputeOriginalValue"]
    Type -- "NORMAL_OCTAHEDRON_CANONICALIZED" --> Norm["PredictionSchemeNormalOctahedronCanonicalizedDecodingTransform_ComputeOriginalValue"]
    
    Wrap --> Res["out_original_vals[i] = clamped_vals[i] + corr_vals[i]"]
```

Sources: [docs/spec/prediction.decoder.md:203-217](), [docs/spec/prediction.wrap.transform.md:24-42]()

---

# Page: EdgeBreaker Algorithm

# EdgeBreaker Algorithm

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/spec/edgebreaker.decoder.md
- docs/spec/edgebreaker.traversal.md
- docs/spec/edgebreaker.traversal.prediction.degree.md
- docs/spec/edgebreaker.traversal.valence.md
- docs/spec/images/attributes.png
- docs/spec/images/draco_file.png
- docs/spec/images/edgebreaker_connectivity.png
- docs/spec/images/edgebreaker_valence_connectivity.png
- docs/spec/images/sequential_connectivity.png
- docs/spec/rans.decoding.md
- docs/spec/sequential.decoder.md
- docs/spec/variable.descriptions.md
- src/draco/compression/attributes/prediction_schemes/mesh_prediction_scheme_constrained_multi_parallelogram_encoder.h
- src/draco/compression/attributes/prediction_schemes/mesh_prediction_scheme_parallelogram_shared.h
- src/draco/compression/attributes/prediction_schemes/prediction_scheme_decoder_factory.h
- src/draco/compression/config/compression_shared.h
- src/draco/compression/mesh/mesh_edgebreaker_decoder_impl.cc
- src/draco/compression/mesh/mesh_edgebreaker_traversal_predictive_decoder.h
- src/draco/compression/mesh/mesh_edgebreaker_traversal_valence_decoder.h
- src/draco/tools/draco_encoder.cc

</details>



The EdgeBreaker algorithm is a key component of Draco's mesh compression system, specifically responsible for encoding and decoding mesh connectivity information. This document explains the EdgeBreaker algorithm implementation in Draco, including its symbol encoding system, traversal strategies, and decoding process.

For information about other compression techniques used in Draco, such as attribute prediction schemes, see [Prediction Schemes](#6.1).

## Overview

EdgeBreaker is a state-of-the-art mesh connectivity encoding algorithm that traverses a triangle mesh in a deterministic order, encoding the local connectivity using a small set of symbols. The algorithm provides high compression ratios for mesh connectivity while maintaining full topology information.

```mermaid
flowchart LR
    subgraph "EdgeBreaker Algorithm Position"
        Input["Input Mesh Data"] --> MeshPrep["Mesh Preparation"]
        MeshPrep --> ConnEncoding["Connectivity Encoding"]
        ConnEncoding --> EB["EdgeBreaker\nConnectivity Encoding"]
        ConnEncoding --> Sequential["Sequential\nConnectivity Encoding"]
        EB --> AttrEncoding["Attribute Encoding"]
        Sequential --> AttrEncoding
        AttrEncoding --> Output["Compressed Draco File"]
    end

    classDef focus stroke-width:3px,stroke-dasharray: 5 5;
    class EB focus
```

Sources: [docs/spec/variable.descriptions.md:4-7](), [docs/spec/edgebreaker.decoder.md]()

## EdgeBreaker Symbol Types

The core of the EdgeBreaker algorithm is its symbolic representation of mesh traversal operations. The algorithm uses five fundamental symbols to encode different topological operations:

| Symbol | Value | Description |
|--------|-------|-------------|
| C (Center) | 0 | Continue traversal from current face to an adjacent face |
| S (Split) | 1 | Split traversal into two paths |
| L (Left) | 3 | Traversal moves to the left adjacent face |
| R (Right) | 5 | Traversal moves to the right adjacent face |
| E (End) | 7 | End traversal for current component, start a new one |

These symbols are efficiently encoded in the bitstream. The C symbol is encoded with 1 bit, while the other symbols require 3 bits (1 bit to indicate it's not C, plus 2 bits to specify which of the remaining symbols it is).

```mermaid
graph TD
    subgraph "EdgeBreaker Symbol Processing"
        Start["Start"] --> Parse["ParseEdgebreakerStandardSymbol()"]
        Parse --> SymbolCheck{"Symbol = C?"}
        SymbolCheck -->|"Yes (1 bit)"| SetC["Set symbol = TOPOLOGY_C"]
        SymbolCheck -->|"No (1+2 bits)"| ReadMore["Read 2 additional bits\nfor symbol suffix"]
        ReadMore --> Combine["Combine with first bit\nto determine symbol"]
        Combine --> SetSymbol["Set last_symbol_"]
        SetC --> SetSymbol
        SetSymbol --> Process["Process Symbol in\nNewActiveCornerReached()"]
        Process --> NextSymbol["Process next symbol"]
    end
```

Sources: [docs/spec/edgebreaker.decoder.md:321-332](), [docs/spec/variable.descriptions.md:54-59]()

## Traversal Types

Draco implements three variants of the EdgeBreaker traversal strategy:

### Standard EdgeBreaker Traversal
The standard traversal follows a straightforward path through the mesh, encoding each encountered face with one of the five symbols. This is the baseline implementation of EdgeBreaker. It is initialized via `EdgebreakerTraversalStart()` when `edgebreaker_traversal_type` is set to `STANDARD_EDGEBREAKER`.

Sources: [docs/spec/edgebreaker.traversal.md:53-64](), [docs/spec/variable.descriptions.md:113-114]()

### Valence-based EdgeBreaker Traversal
The valence-based traversal uses vertex valence (number of connected edges) to guide the traversal and improve compression. It maintains context information based on vertex valences to better predict the next symbol. The implementation tracks valences in `vertex_valences_` and uses context counters to manage symbols for different valence states.

```mermaid
flowchart TD
    subgraph "Valence-Based EdgeBreaker"
        VStart["EdgeBreakerTraversalValenceStart()"] --> ParseFace["Parse Face Data"]
        ParseFace --> ParseAttr["Parse Attribute Connectivity"]
        ParseAttr --> InitVal["Initialize vertex_valences_"]
        InitVal --> ParseContexts["ParseValenceContextCounters()"]
        ParseContexts --> DecodeContextSymbols["DecodeSymbols() for Contexts"]
        
        Active["Active Vertex"] --> GetValence["Get vertex_valences_"]
        GetValence --> ClampValence["Clamp Valence (MIN_VALENCE to MAX_VALENCE)"]
        ClampValence --> ComputeContext["Compute active_context_"]
        ComputeContext --> UseContext["EdgebreakerValenceDecodeSymbol()"]
    end
```

Sources: [docs/spec/edgebreaker.traversal.valence.md:15-48](), [docs/spec/variable.descriptions.md:178-187](), [docs/spec/edgebreaker.decoder.md:201-208]()

### Prediction Degree-based Traversal
This traversal strategy prioritizes corners based on the prediction degree of vertices, which guides the algorithm to process vertices that have higher potential for prediction accuracy first. It uses `traversal_stacks_` with priorities to determine the processing order.

```mermaid
flowchart TD
    subgraph "Prediction Degree-Based Traversal"
        PStart["PredictionDegree_TraverseFromCorner()"] --> InitStack["Initialize traversal_stacks_"]
        InitStack --> ProcessFirst["Process First Corner"]
        ProcessFirst --> Loop["Main Traversal Loop"]
        Loop --> PopCorner["PopNextCornerToTraverse()"]
        PopCorner --> CheckFace["IsFaceVisited()"]
        CheckFace -->|"Not Visited"| Process["OnNewVertexVisited()"]
        Process --> ProcessNeighbors["Process Neighbor Faces"]
        ProcessNeighbors --> PriorityCheck["ComputePriority()"]
        PriorityCheck -->|"High Priority"| Traverse["Traverse Immediately"]
        PriorityCheck -->|"Low Priority"| AddToStack["AddCornerToTraversalStack()"]
        Traverse --> Process
        AddToStack --> Loop
        CheckFace -->|"Already Visited"| Loop
    end
```

Sources: [docs/spec/edgebreaker.traversal.prediction.degree.md:1-111](), [src/draco/compression/mesh/mesh_edgebreaker_decoder_impl.cc:190-196]()

## EdgeBreaker Encoding and Decoding Process

### Connectivity Data Structure
The EdgeBreaker algorithm uses a corner-based data structure for representing mesh connectivity. A corner is the junction between a vertex and a face, and each triangle has three corners. Operations like `Next()`, `Previous()`, and `SwingLeft()` are used to navigate this structure.

```mermaid
graph TD
    subgraph "Mesh Connectivity Data Structure"
        Mesh["Triangle Mesh"] --> Face["face_to_vertex"]
        Mesh --> Corner["Corner Indices"]
        Mesh --> Vertex["vertex_corners_"]
        
        Face --- Corner
        Corner --- Vertex
        
        subgraph "Corner Operations"
            C1["Corner Index"] --> Next["Next()"]
            C1 --> Prev["Previous()"]
            C1 --> Opp["PosOpposite()"]
            C1 --> SwingL["SwingLeft()"]
        end
    end
```

Sources: [docs/spec/edgebreaker.decoder.md:129-141](), [docs/spec/edgebreaker.decoder.md:112-123]()

### Decoding Process
The EdgeBreaker decoding process reconstructs the mesh connectivity from the compressed bitstream. The entry point is `DecodeEdgebreakerConnectivityData()`.

1.  **Parse connectivity data**: Read the traversal type, number of vertices, faces, and other metadata via `ParseEdgebreakerConnectivityData()`.
2.  **Decode topology split events**: Handle special topology split cases using `DecodeTopologySplitEvents()`.
3.  **Initialize traversal**: Set up the traversal via `EdgebreakerTraversalStart()`.
4.  **Decode connectivity**: Process symbols in `DecodeEdgeBreakerConnectivity()`.
5.  **Update Mesh**: Map corners to vertices and set opposite corners.

Sources: [docs/spec/edgebreaker.decoder.md:36-46](), [docs/spec/edgebreaker.decoder.md:6-13]()

### Symbol Processing with NewActiveCornerReached
The `NewActiveCornerReached()` function is the state machine for the decoding process. It processes each decoded symbol and updates the mesh connectivity.

| Symbol | Logic Summary in `NewActiveCornerReached` |
| :--- | :--- |
| **TOPOLOGY_C** | Connects `corner_a` to `new_corner + 1` and `corner_b` to `new_corner + 2`. |
| **TOPOLOGY_S** | Pops `corner_b` from `active_corner_stack`, merges vertices, and updates corners. |
| **TOPOLOGY_L** | Increments `last_vert_added`, sets opposite corners, and pushes to stack. |
| **TOPOLOGY_R** | Increments `last_vert_added`, sets opposite for `new_corner + 2`. |
| **TOPOLOGY_E** | Creates a new component with three new vertices and starts a new stack entry. |

Sources: [docs/spec/edgebreaker.decoder.md:146-316]()

### Topology Split Handling
Topology splits occur when the mesh traversal needs to follow multiple paths. These are parsed into `source_symbol_id` and `split_symbol_id` and checked during traversal using `IsTopologySplit()`.

Sources: [docs/spec/edgebreaker.decoder.md:18-32](), [docs/spec/edgebreaker.decoder.md:93-104](), [docs/spec/variable.descriptions.md:131-143]()

## Integration with Draco Pipeline

The EdgeBreaker algorithm is selected via the `MESH_EDGEBREAKER_ENCODING` method in the `MeshEncoderMethod` enum.

```mermaid
graph LR
    subgraph "Draco Code Entities"
        Encoder["draco_encoder.cc"] --> MeshEnc["MeshEncoderMethod"]
        MeshEnc --> EB_Enc["MESH_EDGEBREAKER_ENCODING"]
        EB_Enc --> EB_Impl["MeshEdgebreakerDecoderImpl"]
        EB_Impl --> Trav["TraversalDecoder"]
        Trav --> PD["MeshEdgebreakerTraversalPredictiveDecoder"]
        Trav --> VD["MeshEdgebreakerTraversalValenceDecoder"]
    end
```

Sources: [src/draco/tools/draco_encoder.cc:173-175](), [src/draco/compression/config/compression_shared.h:55-58](), [src/draco/compression/mesh/mesh_edgebreaker_decoder_impl.cc:15-28]()

## Performance and Constraints
*   **Valence Range**: Valence-based decoding uses a range defined by `MIN_VALENCE` (2) and `MAX_VALENCE` (7).
*   **Split Symbols**: The bitstream tracks `num_encoded_split_symbols` to handle topology complexity.
*   **Entropy Coding**: Symbols are often compressed using ANS (Asymmetric Numeral Systems) via `DecodeSymbols()`.

Sources: [docs/spec/variable.descriptions.md:61-64](), [docs/spec/edgebreaker.decoder.md:12](), [docs/spec/rans.decoding.md:4-14]()

---

# Page: Transcoder and Scene Graph

# Transcoder and Scene Graph

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/draco/core/constants.h
- src/draco/io/gltf_decoder.cc
- src/draco/io/gltf_decoder_test.cc
- src/draco/io/gltf_encoder.cc
- src/draco/io/gltf_encoder_test.cc
- src/draco/io/gltf_utils.h
- src/draco/scene/light.cc
- src/draco/scene/light_test.cc
- src/draco/scene/scene.h
- src/draco/scene/scene_utils.cc
- src/draco/scene/scene_utils.h
- testdata/one_face_123_cesium_rtc.gltf

</details>



The Draco Transcoder is a high-level pipeline designed to handle complex 3D scenes, specifically targeting the glTF format. Unlike the core Draco encoder which operates on individual meshes or point clouds, the Transcoder manages a complete `draco::Scene` [src/draco/scene/scene.h:43-43](), including node hierarchies, animations, materials, and textures.

## Scene Graph Architecture

The `draco::Scene` class is the central entity of the transcoder. It aggregates all geometry, material, and animation data required to represent a full 3D environment.

### Core Components
*   **Meshes**: Stored as a collection of `draco::Mesh` objects in their local coordinate space [src/draco/scene/scene.h:38-40]().
*   **Scene Nodes**: Represented by `draco::SceneNode`, these create a hierarchy that transforms local mesh coordinates into scene space [src/draco/scene/scene.h:39-41]().
*   **Mesh Groups**: A logical grouping of meshes (often representing a glTF "mesh" which contains multiple "primitives") [src/draco/scene/scene.h:39-39]().
*   **Material Library**: A `draco::MaterialLibrary` containing all materials and textures used across the scene [src/draco/scene/scene.h:41-42]().
*   **Lights**: Supports `draco::Light` objects (Point, Spot, and Directional) [src/draco/scene/light.h:25-31]().

### Scene Data Flow
The following diagram illustrates how the `draco::Scene` organizes internal entities to represent a glTF structure.

**Diagram: Scene Entity Relationships**
```mermaid
graph TD
    subgraph "Scene Container [draco::Scene]"
        SCENE["Scene"] --> ROOT_NODES["Root Node Indices"]
        SCENE --> NODES["nodes_ (std::vector<unique_ptr<SceneNode>>)"]
        SCENE --> MESH_GROUPS["mesh_groups_ (std::vector<unique_ptr<MeshGroup>>)"]
        SCENE --> MESHES["meshes_ (std::vector<unique_ptr<Mesh>>)"]
        SCENE --> MAT_LIB["material_library_ (MaterialLibrary)"]
    end

    NODES --> NODE_ENTITY["draco::SceneNode"]
    NODE_ENTITY --> TRS["draco::TrsMatrix"]
    NODE_ENTITY --> MG_INDEX["MeshGroupIndex"]

    MESH_GROUPS --> MG_ENTITY["draco::MeshGroup"]
    MG_ENTITY --> MI["MeshInstance"]
    MI --> M_INDEX["MeshIndex"]
    MI --> MAT_INDEX["Material Index"]

    MAT_LIB --> MATS["draco::Material"]
```
Sources: [src/draco/scene/scene.h:43-195](), [src/draco/scene/scene_node.h:1-50](), [src/draco/scene/mesh_group.h:1-50]()

## glTF Transcoding Pipeline

The transcoder uses `draco::GltfDecoder` and `draco::GltfEncoder` to move between the glTF format and the internal `draco::Scene` representation.

### Decoding (glTF to Scene)
The `GltfDecoder` parses a glTF file (using `tinygltf`) and populates the `draco::Scene`.
1.  **Geometry**: glTF primitives are converted to `draco::Mesh` objects. Attributes like `POSITION`, `NORMAL`, and `TEXCOORD` are mapped to `draco::GeometryAttribute` types [src/draco/io/gltf_decoder.cc:69-96]().
2.  **Materials**: glTF PBR materials are converted to `draco::Material` objects.
3.  **Hierarchy**: The glTF node tree is reconstructed using `draco::SceneNode` and `draco::TrsMatrix`.
4.  **Extensions**: Supports extensions such as `CESIUM_RTC` (Relative To Center) for high-precision coordinates [src/draco/io/gltf_decoder_test.cc:117-145]().

### Encoding (Scene to glTF)
The `GltfEncoder` converts the internal scene back to glTF, applying Draco compression to meshes.
1.  **Mesh Splitting**: If a mesh has multiple materials, it may be split during the encoding process to align with glTF primitive requirements [src/draco/io/gltf_encoder.cc:46-47]().
2.  **Compression**: `draco::ExpertEncoder` is used to apply specific compression options to each mesh attribute [src/draco/io/gltf_encoder.cc:38-38]().
3.  **Buffer Management**: The encoder manages the creation of `bufferViews` and `accessors` for the output glTF/GLB [src/draco/io/gltf_encoder.cc:208-222]().

**Diagram: Transcoder Code Entity Mapping**
```mermaid
graph LR
    subgraph "Input Space (glTF)"
        GLTF_FILE["*.gltf / *.glb"]
        TINY_GLTF["tinygltf::Model"]
    end

    subgraph "Transcoder Logic"
        DECODER["draco::GltfDecoder"]
        ENCODER["draco::GltfEncoder"]
        UTILS["draco::SceneUtils"]
    end

    subgraph "Internal Scene Space"
        SCENE_OBJ["draco::Scene"]
        MESH_OBJ["draco::Mesh"]
        ANIM_OBJ["draco::Animation"]
    end

    GLTF_FILE --> DECODER
    DECODER -->|DecodeFromFileToScene| SCENE_OBJ
    SCENE_OBJ --> ENCODER
    ENCODER -->|EncodeToBuffer / EncodeToFile| GLTF_FILE
    
    UTILS -->|MeshToScene| SCENE_OBJ
    UTILS -->|ComputeAllInstances| SCENE_OBJ
```
Sources: [src/draco/io/gltf_decoder.h:15-50](), [src/draco/io/gltf_encoder.h:15-50](), [src/draco/scene/scene_utils.h:27-158]()

## Animation and Skinning

The transcoder supports complex skeletal animations and skinning.

*   **Animations**: Stored in `draco::Animation`, containing `draco::AnimationSampler` and channels [src/draco/scene/scene.h:160-175]().
*   **Skins**: Managed via `draco::Skin`, which defines inverse bind matrices and joint hierarchies [src/draco/scene/scene.h:178-189]().
*   **Accessors**: During glTF encoding, animation data is packed into accessors. Draco tracks "input" (time) and "output" (transformation) accessors separately [src/draco/io/gltf_encoder_test.cc:114-147]().

## Material and Texture Subsystems

The transcoder maintains a comprehensive material system that supports glTF 2.0 PBR properties.

| Feature | Code Entity | Description |
| :--- | :--- | :--- |
| **Material** | `draco::Material` | Holds PBR factors (base color, metallic, roughness) and texture maps. |
| **Texture Map** | `draco::TextureMap` | Links a material property to a specific texture and defines wrapping/filtering. |
| **Texture** | `draco::Texture` | Represents the image data. |
| **Sampler** | `draco::TextureSampler` | Defines `min_filter`, `mag_filter`, and `wrapping_mode` [src/draco/io/gltf_encoder.cc:173-193](). |

### Texture Filtering and Wrapping
The transcoder maps glTF sampler values to internal Draco types:
*   **Filtering**: Supports `NEAREST`, `LINEAR`, and various `MIPMAP` modes [src/draco/io/gltf_decoder.cc:112-131]().
*   **Wrapping**: Supports `CLAMP_TO_EDGE`, `MIRRORED_REPEAT`, and `REPEAT` [src/draco/io/gltf_decoder.cc:98-110]().

## Scene Utilities

`draco::SceneUtils` provides static helper functions for scene manipulation and analysis [src/draco/scene/scene_utils.h:27-27]():

*   **Instancing**: `ComputeAllInstances()` traverses the node hierarchy to find every occurrence of a mesh and its global transform [src/draco/scene/scene_utils.cc:37-49]().
*   **Validation**: `Cleanup()` removes unused meshes, materials, and nodes to optimize the scene [src/draco/scene/scene_utils.h:134-135]().
*   **Bounding Boxes**: `ComputeBoundingBox()` calculates the axis-aligned bounding box for the entire scene, accounting for all instances [src/draco/scene/scene_utils.cc:189-198]().
*   **Conversion**: `MeshToScene()` converts a single `draco::Mesh` into a `draco::Scene` structure, automatically handling material-based splitting [src/draco/scene/scene_utils.h:113-114]().

Sources: [src/draco/scene/scene_utils.cc:37-200](), [src/draco/scene/scene_utils.h:27-158](), [src/draco/io/gltf_encoder.cc:59-92]()

---

# Page: Developer Information

# Developer Information

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .clang-format
- .cmake-format.py
- CONTRIBUTING.md
- SECURITY.md

</details>



This page provides essential information for developers who want to contribute to the Draco 3D compression library. It covers development workflow, contribution guidelines, security models, and the internal documentation systems.

## Development Workflow

The following diagram illustrates the typical development workflow for contributing to Draco, from forking to merging.

```mermaid
flowchart LR
    subgraph "Setup"
        [Fork] --> [Clone]
        [Clone] --> [Remote]
    end
    
    subgraph "Development"
        [Branch] --> [Code]
        [Code] --> [Test]
    end
    
    subgraph "Contribution"
        [Push] --> [PR]
        [PR] --> [Review]
        [PR] --> [CI]
        [PR] --> [CLA]
        [Review] --> [Merge]
        [CI] --> [Merge]
        [CLA] --> [Merge]
    end
    
    [Remote] --> [Branch]
    [Test] --> [Push]
```

Sources: [CONTRIBUTING.md:1-27]()

## Security Model

Draco maintains a distinction between hardened components safe for untrusted input and components intended for trusted environments.

*   **Hardened (Safe for Untrusted Data):** The `draco::Decoder` class [SECURITY.md:8-9]() and the `draco_decoder` binary [SECURITY.md:8-9]() are designed to be robust against malicious or malformed input data [SECURITY.md:9-11]().
*   **Non-Hardened (Trusted Input Only):** All other components, including `draco::Encoder`, `draco_encoder`, and `draco_transcoder`, are not hardened and should only be used on trusted data to avoid memory corruption or crashes [SECURITY.md:13-17]().

Vulnerabilities should be reported via [https://g.co/vulnz](https://g.co/vulnz) [SECURITY.md:21-21]().

Sources: [SECURITY.md:1-29]()

## Contributing Guidelines

For detailed requirements, see [Contributing Guidelines](#7.1).

### Contributor License Agreement (CLA)
Before code can be merged, contributors must sign the Google Individual Contributor License Agreement [CONTRIBUTING.md:4-6](). Corporate contributions require the Software Grant and Corporate Contributor License Agreement [CONTRIBUTING.md:25-27]().

### Code Review and Style
All submissions, including those from project members, require a GitHub Pull Request review [CONTRIBUTING.md:18-20](). Draco follows the **Google C++ Style Guide** [CONTRIBUTING.md:21-22](). 

Formatting is enforced/assisted via:
*   `.clang-format`: Based on Google style with right-aligned pointers [ .clang-format:1-5]().
*   `.cmake-format.py`: Configures structure for custom CMake functions like `draco_add_library` and `draco_add_executable` [.cmake-format.py:22-53]().

Sources: [CONTRIBUTING.md:1-27](), [.clang-format:1-5](), [.cmake-format.py:1-138]()

## Continuous Integration

Draco utilizes an extensive CI system to verify builds across platforms and configurations. For details, see [Continuous Integration](#7.2).

The build system is driven by CMake, and the CI matrix tests various combinations of:
*   **Compilers:** MSVC, Clang, GCC.
*   **Platforms:** Windows, macOS, Ubuntu, and Emscripten for WebAssembly.
*   **Build Types:** Static vs. Shared libraries (`BUILD_SHARED_LIBS`).

The `.cmake-format.py` file defines the structure for specialized CI-related CMake commands, such as `draco_add_emscripten_executable` [.cmake-format.py:4-21]().

Sources: [.cmake-format.py:4-67]()

## Documentation System

Draco's documentation system manages both general project info and the technical bitstream specification. For details, see [Documentation System](#7.3).

The system uses a Jekyll-based static site generator. The specification authoring process involves specific formatting rules for syntax tables to ensure consistency across the bitstream documentation.

### Code-to-System Mapping: Documentation and Build Tools

The following diagram maps high-level developer tasks to the specific code entities and files that manage them.

```mermaid
flowchart TD
    subgraph "Build System Configuration"
        ["CMakeLists.txt"]
        ["draco_add_library"]
        ["draco_add_executable"]
        ["draco_option"]
    end

    subgraph "Coding Standards"
        [".clang-format"]
        [".cmake-format.py"]
    end

    subgraph "Contribution Logic"
        ["CONTRIBUTING.md"]
        ["SECURITY.md"]
    end

    ["Developer"] --> |"Defines Build Rules"| ["draco_add_library"]
    ["Developer"] --> |"Formats Code"| [".clang-format"]
    ["Developer"] --> |"Checks Policy"| ["CONTRIBUTING.md"]
    
    ["draco_add_library"] -.-> |"Validated by"| [".cmake-format.py"]
    ["draco_option"] -.-> |"Parsed by"| [".cmake-format.py"]
```

Sources: [.cmake-format.py:22-75](), [.clang-format:1-5](), [CONTRIBUTING.md:1-27]()

### Component Hardening Map

This diagram associates system components with their security status as defined in the project security model.

```mermaid
flowchart TD
    subgraph "Untrusted Input (Safe)"
        ["draco::Decoder"]
        ["draco_decoder (binary)"]
    end

    subgraph "Trusted Input Only (Unsafe)"
        ["draco::Encoder"]
        ["draco_encoder (binary)"]
        ["draco_transcoder (binary)"]
    end

    ["Input Data"] --> |"Safe Path"| ["draco::Decoder"]
    ["Input Data"] --> |"Unsafe Path"| ["draco::Encoder"]
```

Sources: [SECURITY.md:8-17]()

---

# Page: Contributing Guidelines

# Contributing Guidelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/dependabot.yml
- CONTRIBUTING.md
- SECURITY.md

</details>



This page outlines the process and requirements for contributing to the Draco 3D compression library. It provides guidance for developers who wish to submit code to the project, including legal requirements and security considerations.

## Overview

Draco welcomes contributions from the community. Before contributing, it is important to understand the project's requirements and processes to ensure a smooth experience and successful integration of your code. The library focuses on efficient compression and decompression of 3D geometric meshes and point clouds [SECURITY.md:3-6]().

Sources: [CONTRIBUTING.md:1-1](), [SECURITY.md:3-6]()

## Before Contributing

Before submitting your contribution to Draco, there are several important prerequisites to address:

### Google Contributor License Agreement

All contributors must sign the Google Individual Contributor License Agreement (CLA) before their code can be incorporated into the Draco codebase [CONTRIBUTING.md:4-6](). This requirement exists because:

- You retain copyright ownership of your contributions [CONTRIBUTING.md:6-8]().
- The project needs your permission to use and distribute your code [CONTRIBUTING.md:8-8]().
- Protection from potential patent infringement claims is necessary [CONTRIBUTING.md:9-10]().

You do not have to sign the CLA until after your code has been submitted for review and a member has approved it, but it must be completed before the code is merged [CONTRIBUTING.md:10-12]().

### Planning Larger Contributions

For substantial contributions, contact the Draco team through the GitHub issue tracker before beginning work [CONTRIBUTING.md:13-14](). This preliminary discussion:

- Facilitates coordination with the core team [CONTRIBUTING.md:14-15]().
- Provides guidance on implementation approaches [CONTRIBUTING.md:15-15]().
- Helps avoid frustration and duplicate efforts [CONTRIBUTING.md:15-16]().

Sources: [CONTRIBUTING.md:3-16]()

## Contribution Workflow

The following diagram illustrates the typical workflow for contributing to Draco, from initial discussion to the final merge:

**Draco Contribution Pipeline**
```mermaid
flowchart TD
    A["Contribution Idea"] --> B["Issue Tracker Discussion"]
    B --> C["Implement Changes"]
    C --> D["Submit GitHub Pull Request"]
    D --> E["Code Review Process"]
    E -->|"Changes Requested"| F["Update Implementation"]
    F --> E
    E -->|"Approved"| G["Sign Google CLA"]
    G --> H["Code Merged"]
    
    subgraph "Security Hardening"
        I["draco::Decoder"]
        J["draco_decoder binary"]
    end
    
    H -.->|"Affects Decoder?"| I
```

Sources: [CONTRIBUTING.md:3-20](), [SECURITY.md:8-11]()

## Code Reviews and Style

All submissions to Draco require code review, including those from project members [CONTRIBUTING.md:18-19](). The review process uses GitHub pull requests to facilitate discussion and feedback [CONTRIBUTING.md:19-20]().

### Coding Style Requirements

Contributed code must conform to the [Google C++ Style Guide](https://google.github.io/styleguide/cppguide.html) [CONTRIBUTING.md:21-22](). Following these guidelines ensures consistency across the codebase and makes it easier for all developers to understand and maintain the code.

| Aspect | Requirement |
|--------|-------------|
| Style Guide | Google C++ Style Guide |
| Review Tool | GitHub Pull Requests |
| Enforcement | Required for all contributions |

Sources: [CONTRIBUTING.md:18-22]()

## Security Considerations for Contributors

When contributing, it is vital to understand Draco's security model. The project distinguishes between hardened components and those intended for trusted data.

- **Hardened Components:** The `draco::Decoder` class and the `draco_decoder` binary are designed to be robust against malicious or malformed input data [SECURITY.md:8-11](). Contributions to these areas must maintain this robustness.
- **Trusted Data Components:** The encoder API, `draco_encoder`, and `draco_transcoder` are not hardened and should only be used on trusted input data [SECURITY.md:13-17]().

### Vulnerability Reporting
If you discover a security vulnerability, do not report it via a public issue. Instead, use [https://g.co/vulnz](https://g.co/vulnz) for intake and triage [SECURITY.md:19-23]().

Sources: [SECURITY.md:1-29]()

## Contribution to Codebase Relationship

The following diagram maps the contribution requirements to the specific code entities and binaries within the Draco repository.

**Contribution Requirements to Code Entities Mapping**
```mermaid
graph TD
    subgraph "Legal & Style"
        ICLA["Individual CLA"]
        CCLA["Corporate CLA"]
        Style["Google C++ Style Guide"]
    end

    subgraph "Code Entities"
        Decoder["draco::Decoder Class"]
        Encoder["draco::Encoder Class"]
        Transcoder["draco_transcoder Binary"]
        DecoderBin["draco_decoder Binary"]
    end

    subgraph "Security Standards"
        Hardened["Hardened against malicious input"]
        TrustedOnly["Trusted input only"]
    end

    ICLA & CCLA & Style --> Decoder
    ICLA & CCLA & Style --> Encoder
    ICLA & CCLA & Style --> Transcoder
    ICLA & CCLA & Style --> DecoderBin

    Decoder --> Hardened
    DecoderBin --> Hardened
    Encoder --> TrustedOnly
    Transcoder --> TrustedOnly
```

Sources: [CONTRIBUTING.md:1-27](), [SECURITY.md:8-17]()

## Corporate Contributions

For contributions made by corporations, a different agreement applies. Corporate contributors must sign the **Software Grant and Corporate Contributor License Agreement** instead of the individual CLA [CONTRIBUTING.md:24-27]().

| Contributor Type | Required Agreement |
|------------------|-------------------|
| Individual | Google Individual Contributor License Agreement |
| Corporation | Software Grant and Corporate Contributor License Agreement |

Sources: [CONTRIBUTING.md:24-27]()

---

# Page: Continuous Integration

# Continuous Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/ci.yml
- .github/workflows/gemini-cli.yml
- .github/workflows/gemini-issue-automated-triage.yml
- .github/workflows/gemini-issue-scheduled-triage.yml
- .github/workflows/gemini-pr-review.yml
- cmake/draco-config.cmake.template
- cmake/draco_tests.cmake
- docs/_includes/footer.html
- docs/_layouts/home.html
- docs/_layouts/spec-page.html
- docs/assets/css/spec-style.sass
- docs/spec/README.md
- src/draco/io/stl_decoder.cc
- src/draco/io/stl_decoder.h
- src/draco/io/stl_decoder_test.cc
- src/draco/io/stl_encoder.cc
- src/draco/io/stl_encoder.h
- src/draco/io/stl_encoder_test.cc
- src/draco/tools/fuzz/build.sh
- src/draco/tools/fuzz/draco_mesh_decoder_fuzzer.cc
- src/draco/tools/fuzz/draco_mesh_decoder_without_dequantization_fuzzer.cc
- src/draco/tools/fuzz/draco_pc_decoder_fuzzer.cc
- src/draco/tools/fuzz/draco_pc_decoder_without_dequantization_fuzzer.cc
- src/draco/tools/install_test/CMakeLists.txt
- src/draco/tools/install_test/main.cc
- src/draco/tools/install_test/test.py
- testdata/STL/bunny.stl

</details>



## Introduction

This document provides a detailed explanation of the Continuous Integration (CI) system used in the Draco 3D Compression Library. It covers the CI workflow, test matrix, job structure, installation testing processes, and fuzzing infrastructure that ensure code quality across multiple platforms and build configurations.

The CI system automatically builds and tests Draco on various platforms whenever code changes are proposed, ensuring that new contributions maintain compatibility and functionality across supported environments.

Sources: [.github/workflows/ci.yml:1-15]()

## CI Workflow Triggers

The Draco CI system automatically runs in response to specific events:

1. **Pull Requests**: Triggered on all pull requests to verify changes before merging [.github/workflows/ci.yml:2-3]().
2. **Push Events**: Runs when changes are pushed to the `main` branch [.github/workflows/ci.yml:5-8]().
3. **Scheduled Runs**: Executes daily at midnight (00:08 UTC) for ongoing verification [.github/workflows/ci.yml:10-12]().

```mermaid
flowchart TD
    subgraph "Trigger Events"
        PR["Pull Request"]
        Push["Push to main"]
        Schedule["Daily Schedule<br>(00:08 UTC)"]
    end
    
    subgraph "GitHub Actions Workflow"
        Runner["GitHub Actions Runner"]
        Matrix["Test Matrix<br>(OS/Config combinations)"]
        Tests["Draco Tests"]
        InstallTests["Installation Tests"]
    end
    
    PR --> Runner
    Push --> Runner
    Schedule --> Runner
    Runner --> Matrix
    Matrix --> Tests
    Matrix --> InstallTests
    
    Tests --> Results["Test Results"]
    InstallTests --> Results
```

Sources: [.github/workflows/ci.yml:1-13]()

## Test Matrix Structure

The CI system employs a comprehensive test matrix that combines multiple dimensions:

1. **Operating Systems**:
   - macOS (`macos-latest`) [.github/workflows/ci.yml:23]()
   - Ubuntu Linux (`ubuntu-latest`) [.github/workflows/ci.yml:103]()
   - Windows (`windows-latest`) [.github/workflows/ci.yml:151]()

2. **Build Systems**:
   - Unix Makefiles [.github/workflows/ci.yml:25]()
   - Xcode (macOS) [.github/workflows/ci.yml:65]()
   - Visual Studio 17 2022 (Windows) [.github/workflows/ci.yml:153]()

3. **Library Types**:
   - Shared libraries (`-DBUILD_SHARED_LIBS=ON`) [.github/workflows/ci.yml:26]()
   - Static libraries (`-DBUILD_SHARED_LIBS=OFF`) [.github/workflows/ci.yml:46]()

4. **Feature Sets**:
   - Standard build
   - With transcoder support (`-DDRACO_TRANSCODER_SUPPORTED=ON`) [.github/workflows/ci.yml:38]()

```mermaid
flowchart TD
    subgraph "Test Matrix Dimensions"
        subgraph "OS [os]"
            macOS["macos-latest"]
            Ubuntu["ubuntu-latest"]
            Windows["windows-latest"]
        end
        
        subgraph "Generator [-G]"
            Make["Unix Makefiles"]
            Xcode["Xcode"]
            MSVC["Visual Studio 17 2022"]
        end
        
        subgraph "Configuration"
            Shared["BUILD_SHARED_LIBS=ON"]
            Static["BUILD_SHARED_LIBS=OFF"]
            Transcoder["DRACO_TRANSCODER_SUPPORTED=ON"]
        end
    end

    macOS --> Make & Xcode
    Ubuntu --> Make
    Windows --> MSVC
    
    Make & Xcode & MSVC --> Shared & Static
    Shared & Static --> Transcoder
```

Sources: [.github/workflows/ci.yml:19-236]()

## CI Job Structure

Each CI job follows a standardized workflow defined in the `draco-tests` job [.github/workflows/ci.yml:18]():

1. **Repository Checkout**: Uses `actions/checkout` with submodules [.github/workflows/ci.yml:242-244]().
2. **Build Directory Creation**: Create a directory for build artifacts [.github/workflows/ci.yml:246]().
3. **CMake Configuration**: Executes `cmake_configure_command` from the matrix [.github/workflows/ci.yml:248-251]().
4. **Build Process**: Executes `cmake_build_command` [.github/workflows/ci.yml:253-255]().
5. **Test Execution**: Runs the `draco_test_command` (typically `./draco_tests`) [.github/workflows/ci.yml:257-259]().

### Test Targets
The `draco_tests` executable is defined in the CMake configuration, aggregating tests across the codebase including `mesh`, `point_cloud`, and `compression` modules [cmake/draco_tests.cmake:34-77](). If `DRACO_TRANSCODER_SUPPORTED` is enabled, additional tests for `animation`, `material`, and `scene` are included [cmake/draco_tests.cmake:79-107]().

Sources: [.github/workflows/ci.yml:241-264](), [cmake/draco_tests.cmake:34-107]()

## Installation Tests

The installation tests verify that Draco can be properly installed and linked by external projects using `find_package(draco REQUIRED CONFIG)` [src/draco/tools/install_test/CMakeLists.txt:20]().

### test.py Implementation
The script `src/draco/tools/install_test/test.py` automates this verification:
1. **Build/Install Draco**: Builds Draco in both shared and static configurations [src/draco/tools/install_test/test.py:18-21]().
2. **Link Verification**: Compiles a simple application `install_check` [src/draco/tools/install_test/CMakeLists.txt:22]() that includes `draco/core/decoder_buffer.h` [src/draco/tools/install_test/main.cc:24]().
3. **Transcoder Check**: If enabled, it also verifies scene support by instantiating `draco::Scene` [src/draco/tools/install_test/main.cc:37]().

```mermaid
sequenceDiagram
    participant GH as "GitHub Actions"
    participant Py as "test.py"
    participant CMake as "CMake (Draco)"
    participant App as "install_check (main.cc)"
    
    GH->>Py: Run draco-install-tests
    Py->>CMake: Build & Install Draco (Shared/Static)
    Py->>CMake: Configure install_test project
    Note over CMake: find_package(draco REQUIRED CONFIG)
    Py->>App: Build install_check
    App->>App: Link against draco::draco
    Py->>App: Run install_check
    App-->>Py: "Partial sanity test passed."
    Py-->>GH: Job Success
```

Sources: [src/draco/tools/install_test/test.py:16-30](), [src/draco/tools/install_test/CMakeLists.txt:15-26](), [src/draco/tools/install_test/main.cc:16-44]()

## Fuzzing Infrastructure

Draco integrates with OSS-Fuzz to detect memory safety issues and crashes. The fuzzing setup is located in `src/draco/tools/fuzz`.

### Fuzz Targets
Draco provides several specialized fuzzer targets:
- `draco_pc_decoder_fuzzer.cc`: Fuzzes the point cloud decoder.
- `draco_mesh_decoder_fuzzer.cc`: Fuzzes the mesh decoder.
- `draco_pc_decoder_without_dequantization_fuzzer.cc`: Specialized fuzzer for raw decoding paths.

### Build Script
The `src/draco/tools/fuzz/build.sh` script handles the compilation of these fuzzers within the OSS-Fuzz environment:
1. **Library Build**: Builds the Draco static library `libdraco.a` [src/draco/tools/fuzz/build.sh:19-22]().
2. **Fuzzer Compilation**: Iterates through `.cc` files in the fuzz directory and links them against `$LIB_FUZZING_ENGINE` and `libdraco.a` [src/draco/tools/fuzz/build.sh:25-35]().

Sources: [src/draco/tools/fuzz/build.sh:1-36](), [src/draco/tools/fuzz/draco_mesh_decoder_fuzzer.cc:1-20]()

## Scheduled Triage and Maintenance

In addition to build tests, Draco utilizes automated triage for GitHub issues via Google's Gemini API [.github/workflows/gemini-issue-scheduled-triage.yml:1-6]().

- **Frequency**: Runs every hour via cron [.github/workflows/gemini-issue-scheduled-triage.yml:5]().
- **Action**: Identifies issues without labels or marked with `status/needs-triage` and applies appropriate `kind/*`, `area/*`, and `priority/*` labels [.github/workflows/gemini-issue-scheduled-triage.yml:49-113]().

Sources: [.github/workflows/gemini-issue-scheduled-triage.yml:1-124]()

---

# Page: Documentation System

# Documentation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/ci.yml
- .gitignore
- docs/.ruby-version
- docs/Gemfile
- docs/Gemfile.lock
- docs/_config.yml
- docs/_includes/analytics.html
- docs/_includes/footer.html
- docs/_layouts/home.html
- docs/_layouts/spec-page.html
- docs/_layouts/spec.html
- docs/assets/css/spec-style.sass
- docs/index.md
- docs/package-lock.json
- docs/spec/README.md

</details>



The Draco documentation system provides technical documentation for the Draco 3D compression library. This page explains how the documentation is structured, authored, and published. The documentation system uses GitHub Pages with Jekyll to generate a static website from markdown files containing the technical specifications, API documentation, and usage guides.

## Documentation Architecture

The Draco documentation is built using Jekyll, a static site generator that transforms markdown files into a structured website. The system uses GitHub Pages for hosting, which automatically builds and deploys the documentation when changes are pushed to the repository.

### System Component Overview

The documentation system bridges high-level markdown authoring with the final rendered HTML output through a Ruby-based build pipeline.

```mermaid
flowchart TD
    subgraph "Natural Language Space (Authoring)"
        MD["Markdown Files (.md)"]
        YAML["_config.yml"]
        SASS["spec-style.sass"]
        Layouts["_layouts/ (HTML Templates)"]
    end
    
    subgraph "Code Entity Space (Build Pipeline)"
        Jekyll["jekyll (3.10.0)"]
        Bundler["bundler"]
        Gemfile["Gemfile.lock"]
        Kramdown["kramdown (2.4.0)"]
    end
    
    subgraph "Output Space (Deployment)"
        HTML["Static HTML"]
        CSS["Compressed CSS"]
        GHP["GitHub Pages"]
    end
    
    MD --> Jekyll
    YAML --> Jekyll
    SASS --> Jekyll
    Layouts --> Jekyll
    
    Gemfile --> Bundler
    Bundler --> Jekyll
    Jekyll --> Kramdown
    Kramdown --> HTML
    HTML --> GHP
    CSS --> GHP
```

Sources: [docs/_config.yml:28-35](), [docs/Gemfile:1-2](), [docs/Gemfile.lock:53-53](), [docs/Gemfile.lock:88-88](), [docs/spec/README.md:27-29]()

### Directory Structure

The documentation system is organized in a hierarchical structure where all documentation files are located in the `docs/` directory of the Draco repository.

```mermaid
flowchart TD
    Root["docs/"]
    Config["_config.yml"]
    Gemfile["Gemfile"]
    Assets["assets/"]
    CSS["assets/css/"]
    SpecStyle["spec-style.sass"]
    Spec["spec/"]
    SpecAuthor["spec/README.md"]
    Index["index.md"]
    Layouts["_layouts/"]
    Includes["_includes/"]
    
    Root --> Config
    Root --> Gemfile
    Root --> Assets
    Root --> Spec
    Root --> Index
    Root --> Layouts
    Root --> Includes
    Assets --> CSS
    CSS --> SpecStyle
    Spec --> SpecAuthor
```

Sources: [docs/_config.yml:30-33](), [docs/spec/README.md:31-37](), [docs/assets/css/spec-style.sass:1-5]()

## Jekyll Configuration

The Jekyll configuration defines the site-wide settings and build parameters. The main configuration file (`_config.yml`) specifies the site identity and technical constraints.

### Key Configuration Properties

| Property | Value | Purpose |
|----------|-------|---------|
| `title` | Draco 3D Data Compression | Site title used in `{{ site.title }}` tags [docs/_config.yml:16]() |
| `baseurl` | /draco | URL path prefix for all site pages [docs/_config.yml:21]() |
| `markdown` | kramdown | Markdown processor for rendering [docs/_config.yml:28]() |
| `sass: style` | compressed | Minifies output CSS from SASS [docs/_config.yml:34-35]() |
| `exclude` | [Gemfile, Gemfile.lock, docs/_site] | Files ignored during the build process [docs/_config.yml:30-33]() |

Sources: [docs/_config.yml:11-36]()

## Bitstream Specification Authoring

A significant portion of Draco's documentation is the Bitstream Specification, which requires precise technical formatting.

### Specification Syntax Formatting

The documentation system includes special formatting for bitstream syntax and algorithms. The `.draco-syntax` class is applied to code blocks to trigger specific CSS styling that mimics technical spec tables.

```mermaid
flowchart LR
    subgraph "Input (.md)"
        Fenced["Fenced Code Block (~~~)"]
        Attribute["{:.draco-syntax}"]
    end
    
    subgraph "Styling (spec-style.sass)"
        Gradient["linear-gradient (Grid)"]
        TypeHead["&:before (Type Header)"]
        Mono["Inconsolata Font"]
    end
    
    Fenced --> Attribute
    Attribute --> Gradient
    Attribute --> TypeHead
    Attribute --> Mono
    Mono --> Rendered["Rendered Spec Table"]
```

Authors are instructed to position type annotations (e.g., `UI8`) at column **86** within these blocks [docs/spec/README.md:191-193](). The CSS uses a linear gradient to create a vertical separator at the 600px mark to align these types [docs/assets/css/spec-style.sass:29-32]().

Sources: [docs/spec/README.md:181-206](), [docs/assets/css/spec-style.sass:29-48]()

### Automatic Section Numbering

The specification uses CSS-based automatic section numbering to maintain consistency across the document without manual intervention. This is implemented via CSS counters in the `spec-style.sass` file.

| Level | CSS Implementation | Output Format |
|-------|-------------------|---------------|
| h2 | `counter-increment: h2` | "X. " |
| h3 | `counter-increment: h3` | "X.Y. " |
| h4 | `counter-increment: h4` | "X.Y.Z. " |

Sources: [docs/assets/css/spec-style.sass:75-108](), [docs/_layouts/spec-page.html:47-59]()

## Local Development Setup

To maintain documentation quality, contributors are encouraged to build the site locally using a Ruby environment.

### Environment Requirements
- **Ruby:** Version 2.3.0 is specified as the project dependency [docs/spec/README.md:51-53]().
- **rbenv:** Used to manage the local Ruby version within the `docs/` directory [docs/spec/README.md:141-150]().
- **Bundler:** Manages gem dependencies listed in `Gemfile.lock` [docs/spec/README.md:153-162]().

### Build Commands
1. **Initialize:** `bundle install` within the `docs/` directory [docs/spec/README.md:158]().
2. **Serve:** `bundle exec jekyll serve` [docs/spec/README.md:171]().
3. **Access:** The site is typically served at `http://127.0.0.1:4000/draco/` [docs/spec/README.md:174-175]().

Sources: [docs/spec/README.md:40-70](), [docs/spec/README.md:141-178](), [docs/.ruby-version:1]()

## Layouts and Templates

The system uses Liquid templates to maintain a consistent UI across different types of documentation.

| Layout | File | Purpose |
|--------|------|---------|
| `home` | `_layouts/home.html` | The landing page with Jumbotron and links [docs/_layouts/home.html:86-100]() |
| `spec-page` | `_layouts/spec-page.html` | Individual specification sections with MathJax support [docs/_layouts/spec-page.html:20-29]() |
| `spec` | `_layouts/spec.html` | Simplified layout for spec viewing [docs/_layouts/spec.html:1-41]() |

Sources: [docs/_layouts/home.html](), [docs/_layouts/spec-page.html](), [docs/_layouts/spec.html]()

## CI Integration

While documentation is primarily handled by GitHub Pages, the overall health of the Draco repository is monitored by GitHub Actions.

```mermaid
graph LR
    Push["git push origin main"] --> CI["draco-ci (.github/workflows/ci.yml)"]
    Push --> GHP["GitHub Pages Deployment"]
    
    subgraph "CI Verification"
        Tests["draco-tests"]
        Matrix["OS Matrix (Ubuntu, MacOS, Windows)"]
    end
    
    CI --> Matrix
    Matrix --> Tests
```

Sources: [.github/workflows/ci.yml:14-18](), [docs/spec/README.md:224-245]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CMakeLists.txt
- README.md
- cmake/draco_install.cmake
- cmake/draco_options.cmake
- cmake/draco_targets.cmake
- docs/spec/04.00.00.conventions.md
- docs/spec/boundary.decoder.md
- docs/spec/core.functions.md
- docs/spec/edgebreaker.decoder.md
- docs/spec/metadata.decoder.md
- docs/spec/prediction.decoder.md
- docs/spec/prediction.multi.parallelogram.decoder.md
- docs/spec/prediction.normal.decoder.md
- docs/spec/prediction.parallelogram.decoder.md
- docs/spec/prediction.texcoords.decoder.md
- docs/spec/prediction.wrap.transform.md
- docs/spec/rans.decoding.md
- docs/spec/sequential.decoder.md
- docs/spec/sequential.integer.attribute.decoder.md
- docs/spec/variable.descriptions.md
- javascript/npm/draco3d/README.md
- javascript/npm/draco3dgltf/README.md
- src/draco/attributes/geometry_attribute.h
- src/draco/compression/attributes/prediction_schemes/mesh_prediction_scheme_geometric_normal_predictor_base.h
- src/draco/core/decoder_buffer.h

</details>



This page provides definitions for codebase-specific terms, jargon, and domain concepts used throughout the Draco library. It serves as a technical reference for onboarding engineers to understand the implementation details and data flow within the Draco compression engine.

## Core Concepts

### 1. Geometry Attribute
A `GeometryAttribute` is a generic container for data associated with a point cloud or mesh. Common types include positions, normals, colors, and texture coordinates.
*   **Implementation**: Defined in `GeometryAttribute` class [src/draco/attributes/geometry_attribute.h:102-103]().
*   **Unique ID**: Each attribute is assigned a `unique_id` to identify it during the encoding/decoding process [docs/spec/variable.descriptions.md:210-211]().

### 2. EdgeBreaker
A high-efficiency mesh connectivity compression algorithm that traverses the mesh and encodes its topology using a set of symbols (C, S, L, R, E).
*   **Symbols**:
    *   `TOPOLOGY_C`: Closing a hole [docs/spec/variable.descriptions.md:55]().
    *   `TOPOLOGY_S`: Split [docs/spec/variable.descriptions.md:56]().
    *   `TOPOLOGY_L`: Left [docs/spec/variable.descriptions.md:57]().
    *   `TOPOLOGY_R`: Right [docs/spec/variable.descriptions.md:58]().
    *   `TOPOLOGY_E`: End [docs/spec/variable.descriptions.md:59]().
*   **Valence EdgeBreaker**: An extension that uses vertex valences to improve compression ratios [docs/spec/04.00.00.conventions.md:34-36]().

### 3. Prediction Scheme
A mechanism used to reduce the entropy of attribute data by predicting values based on previously decoded information.
*   **Parallelogram Prediction**: Predicts a vertex position based on the other three vertices of a parallelogram formed by adjacent faces [docs/spec/variable.descriptions.md:25]().
*   **Multi-Parallelogram**: Uses multiple parallelograms for a single vertex to improve accuracy [docs/spec/prediction.decoder.md:112-115]().
*   **TexCoords Portable**: A specific predictor for texture coordinates that accounts for mapping discontinuities [docs/spec/prediction.texcoords.decoder.md:52-55]().

### 4. rANS (Range Asymmetric Numeral Systems)
The entropy coder used by Draco to compress symbols and residuals into a bitstream.
*   **Implementation**: Logic found in `rans_decoding.md` [docs/spec/rans.decoding.md:2-4]().
*   **Precision**: Configurable bit precision (e.g., `rabs_ans_p8_precision`) [docs/spec/variable.descriptions.md:67]().

---

## Code Entity Space Mapping

The following diagrams bridge natural language concepts to specific classes and functions within the Draco codebase.

### Attribute Decoding Pipeline
This diagram shows the flow of data from a `DecoderBuffer` through the specific attribute decoders.

```mermaid
graph TD
    "DecoderBuffer"["DecoderBuffer [src/draco/core/decoder_buffer.h]"] --> "AttributesDecoder"["AttributesDecoder [src/draco/compression/attributes/attributes_decoder.h]"]
    "AttributesDecoder" --> "SequentialAttributeDecoder"["SequentialAttributeDecoder [src/draco/compression/attributes/sequential_attribute_decoder.h]"]
    
    subgraph "Specialized Decoders"
        "SequentialAttributeDecoder" --> "SeqIntDecoder"["SequentialIntegerAttributeDecoder [docs/spec/sequential.integer.attribute.decoder.md]"]
        "SequentialAttributeDecoder" --> "SeqNormalDecoder"["SequentialNormalAttributeDecoder [src/draco/compression/attributes/sequential_normal_attribute_decoder.h]"]
    end

    "SeqIntDecoder" --> "PredictionScheme"["PredictionScheme [docs/spec/prediction.decoder.md]"]
    "PredictionScheme" --> "ComputeOriginalValue()"["ComputeOriginalValue() [docs/spec/prediction.decoder.md:203]"]
```
**Sources**: [src/draco/compression/attributes/attributes_decoder.h:111-112](), [src/draco/compression/attributes/sequential_attribute_decoder.h:120-121](), [docs/spec/prediction.decoder.md:203-207]().

### EdgeBreaker Connectivity Flow
This diagram maps the EdgeBreaker traversal logic to the specification functions.

```mermaid
graph LR
    "DecodeEdgeBreaker"["DecodeEdgebreakerConnectivityData() [docs/spec/edgebreaker.decoder.md:36]"] --> "ParseSplit"["ParseTopologySplitEvents() [docs/spec/edgebreaker.decoder.md:18]"]
    "DecodeEdgeBreaker" --> "Traversal"["EdgebreakerTraversalStart() [docs/spec/edgebreaker.decoder.md:44]"]
    
    subgraph "Traversal Symbols"
        "Traversal" --> "TOPOLOGY_S"["NewActiveCornerReached(TOPOLOGY_S) [docs/spec/edgebreaker.decoder.md:179]"]
        "Traversal" --> "TOPOLOGY_C"["NewActiveCornerReached(TOPOLOGY_C) [docs/spec/edgebreaker.decoder.md:152]"]
    end
    
    "TOPOLOGY_S" --> "UpdateCorners"["UpdateCornersAfterMerge() [docs/spec/edgebreaker.decoder.md:129]"]
```
**Sources**: [docs/spec/edgebreaker.decoder.md:18-21](), [docs/spec/edgebreaker.decoder.md:36-46](), [docs/spec/edgebreaker.decoder.md:129-132](), [docs/spec/edgebreaker.decoder.md:146-152]().

---

## Technical Terms Table

| Term | Definition | Code Reference |
| :--- | :--- | :--- |
| **Quantization** | The process of mapping a large set of values to a smaller set, used for lossy compression of floats. | `attribute_quantization_transform.h` [CMakeLists.txt:96-97]() |
| **Octahedron Transform** | A method for compressing normals by mapping them to a 2D octahedron surface. | `attribute_octahedron_transform.h` [CMakeLists.txt:94-95]() |
| **Corner** | In a mesh, a corner represents the association of a face with one of its vertices. | `kInvalidCornerIndex` [docs/spec/variable.descriptions.md:47]() |
| **LEB128** | Variable-length integer encoding (Little Endian Base 128). | `varUI32` / `LEB128()` [docs/spec/04.00.00.conventions.md:63]() |
| **Bitstream Version** | Versioning for the Draco encoded format to ensure backward compatibility. | `major_version`, `minor_version` [docs/spec/variable.descriptions.md:85-88]() |
| **Transcoder** | A tool to convert between 3D formats (e.g., glTF to Draco-compressed glTF). | `draco_transcoder` [README.md:71-72]() |

---

## File Format Structure

A Draco file is logically divided into four main sections as defined in the specification:

1.  **Header**: Contains the "DRACO" string, versioning, and encoder type (Mesh vs. Point Cloud) [docs/spec/04.00.00.conventions.md:5-6](), [docs/spec/variable.descriptions.md:82-84]().
2.  **Metadata**: (Optional) Key-value pairs associated with the geometry or specific attributes [docs/spec/04.00.00.conventions.md:6]().
3.  **Connectivity**: Data defining how points are connected (e.g., EdgeBreaker symbols or sequential indices) [docs/spec/04.00.00.conventions.md:6]().
4.  **Attributes**: The actual vertex data (positions, normals, etc.) after prediction and entropy coding [docs/spec/04.00.00.conventions.md:6]().

**Sources**: [docs/spec/04.00.00.conventions.md:5-13](), [docs/spec/variable.descriptions.md:82-95]().