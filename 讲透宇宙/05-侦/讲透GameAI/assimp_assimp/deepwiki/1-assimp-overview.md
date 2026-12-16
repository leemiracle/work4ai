<!-- source: DeepWiki mcp.deepwiki.com · repo assimp/assimp · page 1 Assimp Overview · fetched 2026-11-12 -->

# Assimp Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Build.md
- CMakeLists.txt
- CREDITS
- INSTALL
- LICENSE
- Readme.md
- cmake-modules/FindDirectX.cmake
- cmake-modules/FindPkgMacros.cmake
- cmake-modules/FindZLIB.cmake
- code/CMakeLists.txt
- code/Common/assbin_chunks.h
- code/res/assimp.rc
- contrib/zlib/CMakeLists.txt
- contrib/zlib/zconf.h.included
- doc/dox.h
- samples/SimpleOpenGL/CMakeLists.txt
- samples/SimpleOpenGL/Sample_SimpleOpenGL.c
- samples/SimpleTexturedDirectx11/CMakeLists.txt
- samples/SimpleTexturedOpenGL/CMakeLists.txt
- samples/SimpleTexturedOpenGL/SimpleTexturedOpenGL/SimpleTexturedOpenGL.vcproj
- samples/SimpleTexturedOpenGL/SimpleTexturedOpenGL/src/model_loading.cpp
- test/CMakeLists.txt
- tools/assimp_cmd/CMakeLists.txt
- tools/assimp_view/CMakeLists.txt

</details>



## Introduction

The Open Asset Import Library (Assimp) is a portable, open-source library designed to import and export various 3D model formats. It serves as a powerful middleware for 3D applications, providing a unified interface to load, process, and export 3D assets. Assimp acts as a translation layer between your application and the wide variety of 3D file formats in the industry.

This page provides a high-level overview of Assimp's architecture, core components, and key features. For specific details about building the library, see [Build System](#2), and for more detailed information on individual components, see [Core Architecture](#3).

Sources: [Readme.md:4-17](), [CMakeLists.txt:1-24]()

## Key Features

- Support for **40+ 3D file formats** for import
- Growing set of file formats for export
- Scene post-processing pipeline to prepare data for rendering
- Mesh processing tools (normal/tangent generation, triangulation, etc.)
- Cross-platform compatibility (Windows, Linux, macOS, Android, iOS)
- C and C++ APIs with bindings for other languages
- BSD 3-clause license

Sources: [Readme.md:4-17](), [doc/dox.h:10-21]()

## High-Level Architecture

```mermaid
flowchart TD
    subgraph "Core Components"
        CoreAPI["Core API Layer"]
        ImportSys["Import System"]
        ExportSys["Export System"]
        SceneRep["Scene Representation (aiScene)"]
        PostProc["Post-Processing Pipeline"]
        MathLib["Math Library"]
    end

    User["Application"] --> CoreAPI
    CoreAPI --> ImportSys
    CoreAPI --> ExportSys
    ImportSys --> SceneRep
    SceneRep --> ExportSys
    SceneRep --- PostProc
    MathLib --> SceneRep
    
    subgraph "Format-Specific Modules"
        FBX["FBX Module"]
        GLTF["glTF/glTF2 Module"]
        Collada["Collada Module"]
        OBJ["OBJ Module"]
        OtherFormats["40+ Other Formats"]
    end
    
    ImportSys --> FBX & GLTF & Collada & OBJ & OtherFormats
    FBX & GLTF & Collada & OBJ & OtherFormats --> SceneRep
    
    subgraph "Utilities and Bindings"
        PyAssimp["Python Bindings"]
        JAssimp["Java Bindings"]
        AssimpView["Assimp Viewer"]
        AssimpCmd["Command-line Tool"]
    end
    
    CoreAPI --> PyAssimp & JAssimp & AssimpView & AssimpCmd
```

Assimp's architecture is organized around a central Scene Representation (`aiScene` and related structures). The library provides both Import and Export systems that convert between file formats and this internal representation. The Math Library provides essential vector/matrix operations needed throughout the system, while the Post-Processing pipeline improves imported models before they're used in applications.

Sources: [code/CMakeLists.txt:39-89](), [code/CMakeLists.txt:149-165](), [Readme.md:62-84]()

## Data Flow in Import/Export Process

```mermaid
flowchart LR
    Input["Input File\n(.fbx, .obj, etc)"] --> Parser["Format Parser"]
    Parser --> SceneBuilder["Scene Builder"]
    SceneBuilder --> InternalScene["Internal Scene\n(aiScene)"]
    InternalScene --> PostProcess["Post-Processing Steps"]
    PostProcess --> ProcessedScene["Processed Scene"]
    
    ProcessedScene --> Application["Application\n(Rendering, Editing)"]
    
    ProcessedScene --> Exporter["Format Exporter"]
    Exporter --> OutputFile["Output File\n(.fbx, .obj, etc)"]
    
    subgraph "Assimp Library"
        Parser
        SceneBuilder
        InternalScene
        PostProcess
        ProcessedScene
        Exporter
    end
```

This diagram illustrates the typical data flow when using Assimp. An input file is parsed by a format-specific parser, then converted into Assimp's internal scene representation. Post-processing steps can be applied to prepare the data for optimal use in applications. The processed scene can then be used by applications or exported to another file format.

Sources: [code/Common/Importer.cpp:187](), [code/Common/BaseProcess.cpp:103](), [code/Common/ScenePreprocessor.cpp:194]()

## Core Components

### Scene Representation

At the heart of Assimp is the scene representation system, centered around the `aiScene` structure. This data structure holds all components of a 3D scene:

- Meshes (vertices, faces, normals, etc.)
- Materials
- Textures
- Scene hierarchy (nodes)
- Animations
- Cameras and lights
- Metadata

The scene representation uses a node-based hierarchy to organize geometric entities spatially.

Sources: [code/CMakeLists.txt:86](), [include/assimp/scene.h]()

### Import System

The import system is responsible for reading various file formats and converting them into Assimp's internal scene representation. Key components include:

- `Importer` class: Main entry point for importing models
- Format-specific importers (FBX, OBJ, GLTF, etc.)
- IO system for file access abstraction
- Scene builder to construct the internal representation

Assimp supports over 40 different import formats, making it a versatile solution for 3D applications.

Sources: [include/assimp/Importer.hpp:98](), [code/Common/BaseImporter.cpp:173]()

### Export System

The export system converts the internal scene representation to various file formats. It includes:

- `Exporter` class: Main entry point for exporting models
- Format-specific exporters
- Preprocessing steps for export compatibility

Not all formats supported for import are available for export, but the list is growing with each release.

Sources: [include/assimp/Exporter.hpp:107](), [include/assimp/cexport.h:106]()

### Post-Processing

Assimp's post-processing system applies various transformations to the imported data to prepare it for rendering or other uses. Common post-processing operations include:

| Post-Process Step | Description |
|-------------------|-------------|
| Triangulation | Convert all faces to triangles |
| Normal Generation | Compute normals if missing |
| Tangent Space Generation | Compute tangents/bitangents for normal mapping |
| Join Identical Vertices | Optimize mesh by merging duplicate vertices |
| Improve Cache Locality | Reorder vertices for better GPU cache usage |
| Fix Invalid Data | Fix or remove invalid or degenerate data |
| Calculate Bounding Boxes | Generate bounding boxes for meshes |

Post-processing steps can be chained together to create a customized processing pipeline.

Sources: [code/CMakeLists.txt:201](), [code/Common/BaseProcess.cpp:103]()

### Math Library

Assimp includes a comprehensive math library for 3D graphics operations:

- Vector operations (2D, 3D, 4D)
- Matrix operations (3x3, 4x4)
- Quaternions for rotations
- Color handling
- Bounding box calculations

These math utilities are used throughout the library and are also available for application use.

Sources: [include/assimp/vector3.h:92](), [include/assimp/matrix4x4.h:77](), [include/assimp/quaternion.h:84]()

## File Format Support

Assimp supports a wide range of file formats, including but not limited to:

| Category | Formats |
|----------|---------|
| Common 3D | FBX, OBJ, GLTF/GLB, Collada, 3DS, PLY, STL |
| CAD | STEP, IFC, DXF |
| Game Engines | MDL, MD2, MD3, X, B3D, MS3D |
| Motion Capture | BVH |
| 3D Printing | 3MF, AMF |
| Scene | BLEND (Blender), LWO/LWS (LightWave) |

Support for each format varies in completeness, with some formats having more features supported than others.

Sources: [code/CMakeLists.txt:245-790](), [doc/dox.h:24-61]()

## Tools and Utilities

Assimp comes with several tools to help with model inspection and processing:

### Assimp Command-Line Tool

A versatile command-line utility (`assimp_cmd`) that provides various operations:

- Model information display
- Model conversion between formats
- Extracting embedded textures
- Model validation
- Batch processing

```
assimp <command> [options] <file>
```

Sources: [tools/assimp_cmd/CMakeLists.txt:50-59]()

### Assimp Viewer

A visual tool for Windows (`assimp_viewer`) that allows for:

- Loading and viewing 3D models
- Inspecting scene hierarchy
- Examining materials and textures
- Testing various post-processing options

Sources: [tools/assimp_view/CMakeLists.txt:62-87]()

## Language Bindings

Assimp provides bindings for multiple programming languages:

- **Python** (PyAssimp): Complete Python wrapper for Assimp
- **Java** (Jassimp): Java bindings for JVM languages
- **.NET**: Bindings for C# and other .NET languages
- **Pascal**: Interface for Pascal/Delphi
- **JavaScript**: Node.js interface and WebAssembly ports
- **Rust**: Rust bindings

These bindings make Assimp accessible from various programming environments.

Sources: [Readme.md:44-56](), [port/PyAssimp/README.md]()

## API Usage Examples

The Assimp library can be accessed through both C++ class interface and C function interface.

### C++ Interface Example

```cpp
#include <assimp/Importer.hpp>  // C++ importer interface
#include <assimp/scene.h>       // Output data structure
#include <assimp/postprocess.h> // Post processing flags

// Create an instance of the Importer class
Assimp::Importer importer;

// Read the file with some post-processing
const aiScene* scene = importer.ReadFile("model.obj",
  aiProcess_Triangulate            |
  aiProcess_JoinIdenticalVertices  |
  aiProcess_CalcTangentSpace);

// Access the file's contents
if(scene) {
  // Process scene nodes, meshes, materials, etc.
}
```

Sources: [samples/SimpleTexturedOpenGL/SimpleTexturedOpenGL/src/model_loading.cpp:40-43](), [samples/SimpleTexturedOpenGL/SimpleTexturedOpenGL/src/model_loading.cpp:82-83](), [samples/SimpleTexturedOpenGL/SimpleTexturedOpenGL/src/model_loading.cpp:125]()

### C Interface Example

```cpp
#include <assimp/cimport.h>     // C interface
#include <assimp/scene.h>       // Output data structure
#include <assimp/postprocess.h> // Post processing flags

// Import the model file
const aiScene* scene = aiImportFile("model.obj",
  aiProcess_Triangulate            |
  aiProcess_JoinIdenticalVertices  |
  aiProcess_CalcTangentSpace);

// Work with the model data
if(scene) {
  // Process scene nodes, meshes, materials, etc.
  
  // Clean up when done
  aiReleaseImport(scene);
}
```

Sources: [samples/SimpleOpenGL/Sample_SimpleOpenGL.c:24-26](), [samples/SimpleOpenGL/Sample_SimpleOpenGL.c:62]()

## Build Configuration Options

Assimp provides numerous build configuration options through CMake. Some key options include:

| Option | Description | Default |
|--------|-------------|---------|
| `BUILD_SHARED_LIBS` | Build as shared library (.dll/.so) | ON |
| `ASSIMP_BUILD_TESTS` | Build unit tests | ON |
| `ASSIMP_BUILD_ASSIMP_TOOLS` | Build command-line tools | OFF |
| `ASSIMP_NO_EXPORT` | Disable export functionality | OFF |
| `ASSIMP_BUILD_ALL_IMPORTERS_BY_DEFAULT` | Enable all importers | ON |
| `ASSIMP_BUILD_ALL_EXPORTERS_BY_DEFAULT` | Enable all exporters | ON |
| `ASSIMP_DOUBLE_PRECISION` | Use double precision | OFF |

Sources: [CMakeLists.txt:110-178](), [Build.md:57-83]()

## License

Assimp is licensed under the BSD 3-clause license, allowing for both commercial and non-commercial use. The license permits:

- Use in commercial applications
- Modification of the source code
- Distribution as part of your application
- Static linking with the library

The main requirement is to include the Assimp license text with your product.

Sources: [LICENSE](), [Readme.md:128-130]()

## Getting Started

To begin using Assimp, you can either obtain pre-built binaries or build the library from source. The library provides both C++ and C APIs for integration into your projects. Sample code demonstrating minimal import examples can be found in the `samples/` directory.

For detailed instructions on how to obtain, build, and integrate Assimp into your development environment, see [Getting Started](#1.1).

Sources: [Readme.md:24-31](), [samples/SimpleTexturedOpenGL/SimpleTexturedOpenGL/src/model_loading.cpp:1-14](), [samples/SimpleOpenGL/Sample_SimpleOpenGL.c:1-11]()

## Repository Layout

The Assimp codebase is organized into several top-level directories, each serving a specific purpose. Understanding this layout helps in navigating the source code and contributing to the project.

```mermaid
graph TD
    A[assimp/] --> B[code/]
    A --> C[include/]
    A --> D[contrib/]
    A --> E[port/]
    A --> F[tools/]
    A --> G[test/]
    A --> H[fuzz/]
    A --> I[packaging/]
    A --> J[scripts/]
    A --> K[doc/]
```

- `code/`: Contains the core implementation of Assimp, including importers, exporters, and post-processing steps.
- `include/`: Public header files for the Assimp library.
- `contrib/`: Third-party libraries that Assimp depends on, such as `zlib`.
- `port/`: Language bindings and ports to other platforms.
- `tools/`: Supplementary tools like `assimp_cmd` and `assimp_view`.
- `test/`: Unit tests, regression tests, and model corpus for testing.
- `fuzz/`: Fuzzing harnesses for security testing.
- `packaging/`: Files related to packaging and distribution.
- `scripts/`: Code generation and utility scripts.
- `doc/`: Documentation source files.

For a detailed map of the source tree and its contents, refer to [Repository Layout](#1.2).

Sources: [Readme.md:73-98](), [code/CMakeLists.txt:46](), [contrib/zlib/CMakeLists.txt:1](), [port/PyAssimp/README.md](), [tools/assimp_cmd/CMakeLists.txt:1](), [test/CMakeLists.txt:1](), [doc/dox.h:1]()

---

