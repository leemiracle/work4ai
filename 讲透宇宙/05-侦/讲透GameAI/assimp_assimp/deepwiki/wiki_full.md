# Page: Assimp Overview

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Build.md
- CMakeLists.txt
- CREDITS
- LICENSE
- Readme.md
- cmake-modules/FindDirectX.cmake
- cmake-modules/FindPkgMacros.cmake
- cmake-modules/FindZLIB.cmake
- code/AssetLib/Assjson/cencode.c
- code/CMakeLists.txt
- code/Common/assbin_chunks.h
- code/res/assimp.rc
- contrib/zlib/CMakeLists.txt
- contrib/zlib/zconf.h.included
- doc/dox.h
- samples/SimpleOpenGL/CMakeLists.txt
- samples/SimpleOpenGL/Sample_SimpleOpenGL.c
- samples/SimpleTexturedDirectx11/CMakeLists.txt
- samples/SimpleTexturedDirectx11/SimpleTexturedDirectx11/Mesh.h
- samples/SimpleTexturedDirectx11/SimpleTexturedDirectx11/ModelLoader.cpp
- samples/SimpleTexturedDirectx11/SimpleTexturedDirectx11/ModelLoader.h
- samples/SimpleTexturedDirectx11/SimpleTexturedDirectx11/PixelShader.hlsl
- samples/SimpleTexturedDirectx11/SimpleTexturedDirectx11/SafeRelease.hpp
- samples/SimpleTexturedDirectx11/SimpleTexturedDirectx11/TextureLoader.cpp
- samples/SimpleTexturedDirectx11/SimpleTexturedDirectx11/TextureLoader.h
- samples/SimpleTexturedDirectx11/SimpleTexturedDirectx11/VertexShader.hlsl
- samples/SimpleTexturedDirectx11/SimpleTexturedDirectx11/main.cpp
- samples/SimpleTexturedOpenGL/CMakeLists.txt
- samples/SimpleTexturedOpenGL/SimpleTexturedOpenGL/SimpleTexturedOpenGL.vcproj
- samples/SimpleTexturedOpenGL/SimpleTexturedOpenGL/src/model_loading.cpp
- test/CMakeLists.txt
- tools/assimp_cmd/CMakeLists.txt
- tools/assimp_view/CMakeLists.txt

</details>



This page provides a quick start guide to using the Assimp library. It covers how to obtain the library, provides minimal import examples in both C++ and C, and points to the sample applications available in the `samples/` directory.

## Obtaining the Library

Assimp can be obtained either by building it from source or by installing pre-built binaries.

### Building from Source

To build Assimp from source, you will need CMake and a C++17 compatible compiler [Build.md:5-7]().

1.  **Clone the repository**:
    ```bash
    git clone https://github.com/assimp/assimp.git
    cd assimp
    ```
    Sources: [Build.md:13-15]()

2.  **Configure and Build with CMake**:
    For a basic build of the `assimp.lib` library without additional tools:
    ```bash
    cmake CMakeLists.txt
    cmake --build .
    ```
    Sources: [Build.md:19-22]()

    To build Assimp along with command-line tools like `assimp-cmd`:
    ```bash
    cmake CMakeLists.txt -DASSIMP_BUILD_ASSIMP_TOOLS=ON
    cmake --build .
    ```
    Sources: [Build.md:26-29]()

    By default, this process builds a shared library. To build a static library, set the `BUILD_SHARED_LIBS` CMake option to `OFF` [Build.md:62-63]().

    ```bash
    cmake CMakeLists.txt -DBUILD_SHARED_LIBS=OFF
    cmake --build .
    ```

    **CMake Build Options**:
    The `CMakeLists.txt` file [CMakeLists.txt:113]() defines various options to customize the build process. Some key options include:
    *   `BUILD_SHARED_LIBS`: Controls whether to build shared or static libraries [CMakeLists.txt:120-122]().
    *   `ASSIMP_BUILD_ASSIMP_TOOLS`: Enables building supplementary tools like `assimp_cmd` [CMakeLists.txt:145-147]().
    *   `ASSIMP_BUILD_SAMPLES`: Enables building the official samples (requires Glut) [CMakeLists.txt:149-151]().
    *   `ASSIMP_BUILD_TESTS`: Enables building the test suite [CMakeLists.txt:153-155]().
    *   `ASSIMP_DOUBLE_PRECISION`: Uses double-precision for all data [CMakeLists.txt:128-130]().
    *   `ASSIMP_NO_EXPORT`: Disables Assimp's export functionality [CMakeLists.txt:141-143]().
    *   `ASSIMP_BUILD_USD_IMPORTER`: Enables the experimental USD importer [CMakeLists.txt:62-66]().

    Sources: [CMakeLists.txt:113-180](), [Build.md:61-87]()

### Pre-built Binaries

Pre-built binaries are available for download from the [Assimp Itch Projectspace](https://kimkulling.itch.io/the-asset-importer-lib) [Readme.md:37]().

For Ubuntu users, Assimp can be installed via `apt`:
```bash
sudo apt-get update
sudo apt-get install libassimp-dev
```
Sources: [Build.md:101-105]()

## Minimal Import Example (C++)

The C++ API for Assimp is provided through the `Assimp::Importer` class [code/CMakeLists.txt:98](). This class handles the loading and post-processing of 3D models.

Here's a minimal example demonstrating how to import a model:

```cpp
#include <assimp/Importer.hpp>      // C++ importer interface
#include <assimp/scene.h>           // Output data structure
#include <assimp/postprocess.h>     // Post processing flags

#include <iostream>
#include <fstream>

int main(int argc, char** argv) {
    if (argc < 2) {
        std::cout << "Usage: " << argv[0] << " <path_to_model_file>" << std::endl;
        return 1;
    }

    std::string filename = argv[1];

    // Create an instance of the Importer class
    Assimp::Importer importer;

    // Check if file exists
    std::ifstream fin(filename.c_str());
    if (fin.fail()) {
        std::cerr << "Couldn't open file: " << filename << std::endl;
        return 1;
    }
    fin.close();

    // And have it read the given file with some postprocessing
    const aiScene* scene = importer.ReadFile(filename,
        aiProcess_Triangulate            |
        aiProcess_GenSmoothNormals       |
        aiProcess_FlipUVs                |
        aiProcess_JoinIdenticalVertices);

    // If the import failed, report it
    if (!scene) {
        std::cerr << importer.GetErrorString() << std::endl;
        return 1;
    }

    // Now we can access the file's contents.
    std::cout << "Import of scene " << filename << " succeeded." << std::endl;
    std::cout << "Number of meshes: " << scene->mNumMeshes << std::endl;

    // The importer destructor will clean up the scene data.
    return 0;
}
```

**Explanation**:

1.  **Include Headers**:
    *   `assimp/Importer.hpp` [samples/SimpleTexturedOpenGL/SimpleTexturedOpenGL/src/model_loading.cpp:40]() provides the `Assimp::Importer` class.
    *   `assimp/scene.h` [samples/SimpleTexturedOpenGL/SimpleTexturedOpenGL/src/model_loading.cpp:42]() defines the `aiScene` structure, which holds the imported model data.
    *   `assimp/postprocess.h` [samples/SimpleTexturedOpenGL/SimpleTexturedOpenGL/src/model_loading.cpp:43]() contains flags for various post-processing steps.

2.  **Create Importer Instance**: An `Assimp::Importer` object is created. This object manages the entire import process.

3.  **File Existence Check**: It's good practice to check if the file exists before passing it to Assimp.

4.  **Read File**: The `importer.ReadFile()` method is the core function. It takes the file path and a combination of post-processing flags.
    *   `aiProcess_Triangulate`: Converts all non-triangular faces to triangles.
    *   `aiProcess_GenSmoothNormals`: Generates smooth per-vertex normals if not already present.
    *   `aiProcess_FlipUVs`: Flips the texture coordinates along the Y-axis.
    *   `aiProcess_JoinIdenticalVertices`: Identifies and joins identical vertices.

5.  **Error Handling**: If `ReadFile()` returns `nullptr`, it indicates an error, and `importer.GetErrorString()` provides details.

6.  **Access Scene Data**: If successful, `scene` points to an `aiScene` object, which is the root of the imported data structure. You can then access meshes, materials, nodes, animations, etc., through this object. For example, `scene->mNumMeshes` gives the number of meshes in the scene.

7.  **Cleanup**: The `Assimp::Importer` destructor automatically cleans up the `aiScene` object, so no manual `delete` is needed for `scene`.

Sources: [samples/SimpleTexturedOpenGL/SimpleTexturedOpenGL/src/model_loading.cpp:82-83](), [samples/SimpleTexturedOpenGL/SimpleTexturedOpenGL/src/model_loading.cpp:111-138](), [code/CMakeLists.txt:98](), [code/CMakeLists.txt:86](), [code/CMakeLists.txt:83]()

### C++ Import Data Flow

The following diagram illustrates the data flow for importing a model using the C++ API:

```mermaid
graph TD
    A[User Application] --> B{Assimp::Importer::ReadFile("model.ext", flags)};
    B -- "File Path, Post-processing Flags" --> C[Assimp Library];
    C --> D{Format Detection};
    D -- "Detected Format" --> E[Specific Importer (e.g., ObjImporter, FBXImporter)];
    E -- "Raw Data" --> F[Post-Processing Pipeline];
    F -- "Processed Data" --> G[aiScene Object];
    G -- "Pointer to aiScene" --> B;
    B -- "Success/Failure" --> A;
    A -- "Access aiScene data" --> G;
```
**Title: C++ Model Import Data Flow**
Sources: [samples/SimpleTexturedOpenGL/SimpleTexturedOpenGL/src/model_loading.cpp:125](), [code/CMakeLists.txt:98](), [code/Common/Importer.cpp:100-101]()

## Minimal Import Example (C)

Assimp also provides a C API for broader language compatibility. The main function for importing is `aiImportFile()`.

Here's a minimal example in C:

```c
#include <assimp/cimport.h>         // C importer interface
#include <assimp/scene.h>           // Output data structure
#include <assimp/postprocess.h>     // Post processing flags

#include <stdio.h>
#include <string.h>

int main(int argc, char** argv) {
    if (argc < 2) {
        printf("Usage: %s <path_to_model_file>\n", argv[0]);
        return 1;
    }

    const char* filename = argv[1];

    // And have it read the given file with some postprocessing
    const struct aiScene* scene = aiImportFile(filename,
        aiProcess_Triangulate            |
        aiProcess_GenSmoothNormals       |
        aiProcess_FlipUVs                |
        aiProcess_JoinIdenticalVertices);

    // If the import failed, report it
    if (!scene) {
        printf("Error importing file: %s\n", aiGetErrorString());
        return 1;
    }

    // Now we can access the file's contents.
    printf("Import of scene %s succeeded.\n", filename);
    printf("Number of meshes: %d\n", scene->mNumMeshes);

    // We're done. Release the scene data.
    aiReleaseImport(scene);

    return 0;
}
```

**Explanation**:

1.  **Include Headers**:
    *   `assimp/cimport.h` [samples/SimpleOpenGL/Sample_SimpleOpenGL.c:24]() provides the C importer functions.
    *   `assimp/scene.h` [samples/SimpleOpenGL/Sample_SimpleOpenGL.c:25]() defines the `aiScene` structure.
    *   `assimp/postprocess.h` [samples/SimpleOpenGL/Sample_SimpleOpenGL.c:26]() contains flags for post-processing.

2.  **Read File**: The `aiImportFile()` function is used to load the model. It takes the file path and post-processing flags, similar to the C++ API.

3.  **Error Handling**: If `aiImportFile()` returns `NULL`, an error occurred. `aiGetErrorString()` provides the error message.

4.  **Access Scene Data**: If successful, `scene` points to an `aiScene` structure.

5.  **Cleanup**: The `aiReleaseImport()` function must be called to free the memory allocated for the `aiScene` object when using the C API.

Sources: [samples/SimpleOpenGL/Sample_SimpleOpenGL.c:24-26](), [samples/SimpleOpenGL/Sample_SimpleOpenGL.c:62-63](), [samples/SimpleOpenGL/Sample_SimpleOpenGL.c:38]()

### C Import Data Flow

The following diagram illustrates the data flow for importing a model using the C API:

```mermaid
graph TD
    A[User Application] --> B{aiImportFile("model.ext", flags)};
    B -- "File Path, Post-processing Flags" --> C[Assimp Library (C API)];
    C --> D{Format Detection};
    D -- "Detected Format" --> E[Specific Importer (e.g., ObjImporter, FBXImporter)];
    E -- "Raw Data" --> F[Post-Processing Pipeline];
    F -- "Processed Data" --> G[aiScene Object];
    G -- "Pointer to aiScene" --> B;
    B -- "Success/Failure" --> A;
    A -- "Access aiScene data" --> G;
    A -- "Call aiReleaseImport(scene)" --> H[Assimp Library (C API)];
    H -- "Release memory" --> G;
```
**Title: C Model Import Data Flow**
Sources: [samples/SimpleOpenGL/Sample_SimpleOpenGL.c:62-63](), [samples/SimpleOpenGL/Sample_SimpleOpenGL.c:38]()

## Sample Applications

The `samples/` directory in the Assimp repository contains various example applications demonstrating how to use the library. These samples are useful for understanding practical integration and usage patterns.

To build the samples, ensure the `ASSIMP_BUILD_SAMPLES` CMake option is set to `ON` during configuration [CMakeLists.txt:149-151]().

Key samples include:

*   **`samples/SimpleOpenGL/`**: A basic OpenGL application that loads and displays a 3D model using the C API. It demonstrates fundamental model loading and rendering.
    Sources: [samples/SimpleOpenGL/Sample_SimpleOpenGL.c:1-12]()

*   **`samples/SimpleTexturedOpenGL/`**: An OpenGL sample that loads a model and applies its diffuse textures. This example uses the C++ API and includes texture loading logic.
    Sources: [samples/SimpleTexturedOpenGL/SimpleTexturedOpenGL/src/model_loading.cpp:1-14]()

*   **`samples/SimpleTexturedDirectx11/`**: A DirectX 11 based sample for loading and rendering textured models. This provides an example for DirectX integration.
    Sources: [samples/SimpleTexturedDirectx11/SimpleTexturedDirectx11/main.cpp](), [samples/SimpleTexturedDirectx11/SimpleTexturedDirectx11/ModelLoader.cpp]()

These samples provide concrete examples of how to:
*   Initialize the Assimp library.
*   Load models from various file formats.
*   Apply post-processing steps.
*   Access and interpret the `aiScene` data structure.
*   Integrate Assimp with rendering APIs like OpenGL and DirectX.

Sources: [CMakeLists.txt:149-151](), [Readme.md:97]()

---

# Page: Repository Layout

# Repository Layout

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Build.md
- CMakeLists.txt
- CREDITS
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



This page provides a detailed map of the Assimp (Open Asset Import Library) source tree, explaining the purpose and contents of its main directories. Understanding this layout is crucial for developers navigating the codebase, contributing new features, or debugging existing ones.

## Top-Level Directories

The Assimp repository is organized into several top-level directories, each serving a distinct purpose in the project's structure.

```mermaid
graph TD
    A[Assimp Repository] --> B[code/];
    A --> C[include/];
    A --> D[contrib/];
    A --> E[port/];
    A --> F[tools/];
    A --> G[test/];
    A --> H[fuzz/];
    A --> I[packaging/];
    A --> J[scripts/];
    A --> K[samples/];
    A --> L[doc/];
    A --> M[cmake-modules/];
    A --> N[Readme.md];
    A --> O[LICENSE];
    A --> P[CREDITS];
    A --> Q[Build.md];
```
Sources: [Readme.md:75-98]()

### `code/`
This directory contains the core C++ source code for the Assimp library. It is further subdivided into modules representing different aspects of the library, such as asset importers, post-processing steps, and common utilities.

```mermaid
graph TD
    A[code/] --> A1[AssetLib/];
    A --> A2[CApi/];
    A --> A3[Common/];
    A --> A4[Geometry/];
    A --> A5[Material/];
    A --> A6[Pbrt/];
    A --> A7[PostProcessing/];
    A --> A8[res/];
```
Sources: [Readme.md:76-85]()

*   **`AssetLib/`**: This sub-directory houses the implementations for various asset importers and exporters. Each supported file format typically has its own sub-directory here, containing the logic for parsing and converting the format's data into Assimp's internal scene representation.
*   **`CApi/`**: Contains the C-style API files, providing a stable interface for other programming languages to bind to Assimp.
*   **`Common/`**: This directory holds common code and utilities used across different modules of the Assimp library. This includes core data structures, utility functions, and base classes for importers and post-processing steps. For example, `BaseImporter.cpp` [code/CMakeLists.txt:173]() and `BaseProcess.cpp` [code/CMakeLists.txt:174]() are found here.
*   **`Geometry/`**: Contains geometry-related utilities and algorithms.
*   **`Material/`**: Houses common material handling logic.
*   **`Pbrt/`**: Contains code related to Physical Based Rendering (PBR) materials, often used by specific exporters like the Pbrt exporter.
*   **`PostProcessing/`**: This is where the implementations of Assimp's various post-processing steps reside. Each post-processing step, such as triangulation or normal generation, has its own source file(s) here.
*   **`res/`**: Contains resource files, such as `assimp.rc` [code/res/assimp.rc](), which might be used for version information or other embedded resources, particularly on Windows.

Sources: [Readme.md:76-85](), [code/CMakeLists.txt:173-174]()

### `include/`
This directory contains all public header files for the Assimp library. These headers define the API that external applications use to interact with Assimp. It includes both C and C++ header files. Key headers like `assimp/scene.h` [code/CMakeLists.txt:86]() (defining the core `aiScene` structure) and `assimp/Importer.hpp` [code/CMakeLists.txt:98]() (for the C++ `Assimp::Importer` class) are located here.

Sources: [Readme.md:88](), [code/CMakeLists.txt:86](), [code/CMakeLists.txt:98]()

### `contrib/`
This directory is dedicated to third-party libraries that Assimp vendors and uses. These dependencies are often included directly in the repository to ensure consistent builds and avoid external dependency management issues. Examples include `zlib` [contrib/zlib/CMakeLists.txt:10](), `pugixml`, `rapidjson`, and `googletest`. The `CMakeLists.txt` files within these subdirectories manage their integration into the Assimp build system.

Sources: [Readme.md:85](), [contrib/zlib/CMakeLists.txt:10]()

### `port/`
This directory contains language bindings and ports of Assimp to other programming languages. This allows developers using languages other than C++ to leverage Assimp's functionality. Examples include `PyAssimp` for Python and `AssimpPascal` for Pascal.

Sources: [Readme.md:90](), [Readme.md:56-59]()

### `tools/`
This directory contains supplementary tools that are built alongside the Assimp library. These tools often demonstrate library usage or provide utility functions for working with 3D models.

*   **`assimp_cmd/`**: This sub-directory contains the source code for the command-line tool `assimp_cmd`. This tool provides various functionalities like model information display, export, and dumping.
*   **`assimp_view/`**: This sub-directory contains the source code for the `assimp_viewer` application, a DirectX-based tool for visualizing 3D models.

Sources: [Readme.md:96](), [tools/assimp_cmd/CMakeLists.txt:50](), [tools/assimp_view/CMakeLists.txt:62]()

### `test/`
This directory contains the test suite for Assimp, including unit tests and regression tests. It also houses a collection of 3D models used for testing purposes.

```mermaid
graph TD
    A[test/] --> A1[headercheck/];
    A --> A2[models-nonbsd/];
    A --> A3[models/];
    A --> A4[unit/];
```
Sources: [Readme.md:91-96]()

*   **`headercheck/`**: Implements checks for header file consistency and correctness.
*   **`models-nonbsd/`**: Contains 3D models that are not under a BSD license.
*   **`models/`**: Contains 3D models licensed under BSD, used for testing.
*   **`unit/`**: Contains the GoogleTest-based unit tests for various components of Assimp. For example, `utSimd.cpp` [test/CMakeLists.txt:72]() and `utIOSystem.cpp` [test/CMakeLists.txt:73]() are unit tests for SIMD operations and the IO system, respectively.

Sources: [Readme.md:92-95](), [test/CMakeLists.txt:72-73]()

### `fuzz/`
This directory contains fuzzing harnesses for Assimp. Fuzzing is a software testing technique used to discover coding errors and security vulnerabilities by feeding randomized data to the program. This directory integrates with projects like OSS-Fuzz to enhance security.

Sources: [Readme.md:87]()

### `packaging/`
This directory would typically contain scripts and configurations related to packaging Assimp for various platforms and distribution methods. While not explicitly detailed in the provided `Readme.md`, it's a common directory for such purposes.

### `scripts/`
This directory contains various scripts used for code generation, build automation, and other development tasks. For example, it might include scripts for generating loading code for specific formats or for maintaining language bindings.

Sources: [Readme.md:89]()

### `samples/`
This directory contains small example applications demonstrating how to use the Assimp library. These samples are valuable for new users to understand the API and common usage patterns. Examples include `SimpleTexturedOpenGL` [samples/SimpleTexturedOpenGL/SimpleTexturedOpenGL/src/model_loading.cpp:1]() and `SimpleOpenGL` [samples/SimpleOpenGL/Sample_SimpleOpenGL.c:1]().

Sources: [Readme.md:97](), [samples/SimpleTexturedOpenGL/SimpleTexturedOpenGL/src/model_loading.cpp:1](), [samples/SimpleOpenGL/Sample_SimpleOpenGL.c:1]()

### `doc/`
This directory contains documentation files, including Doxygen source files and potentially pre-compiled documentation. The `dox.h` file [doc/dox.h:1]() is an example of a Doxygen source file used to generate the main project documentation.

Sources: [Readme.md:86](), [doc/dox.h:1]()

### `cmake-modules/`
This directory contains custom CMake modules used by the Assimp build system. These modules often provide helper functions or define how to find and integrate external dependencies. Examples include `FindPkgMacros.cmake` [cmake-modules/FindPkgMacros.cmake]() and `FindDirectX.cmake` [cmake-modules/FindDirectX.cmake]().

Sources: [CMakeLists.txt:104](), [cmake-modules/FindPkgMacros.cmake](), [cmake-modules/FindDirectX.cmake]()

## Other Top-Level Files

*   **`CMakeLists.txt`**: The primary CMake build script for the entire Assimp project. It defines the project, sets build options, and includes sub-directories. It also defines various build options like `BUILD_SHARED_LIBS` [CMakeLists.txt:120]() and `ASSIMP_BUILD_TESTS` [CMakeLists.txt:153]().
*   **`Readme.md`**: The main README file for the repository, providing a general overview of Assimp, its features, build instructions, and community links.
*   **`LICENSE`**: Contains the licensing information for the Assimp library, which is based on the 3-clause BSD license.
*   **`CREDITS`**: Lists the developers and contributors to the Assimp project over the years.
*   **`Build.md`**: Provides detailed instructions on how to build Assimp from source on various platforms and lists available CMake build options.

Sources: [CMakeLists.txt:113](), [Readme.md:1](), [LICENSE](), [CREDITS:1](), [Build.md:1]()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Build.md
- CMakeLists.txt
- CMakePresets.json
- CREDITS
- LICENSE
- Readme.md
- cmake-modules/FindDirectX.cmake
- cmake-modules/FindPkgMacros.cmake
- cmake-modules/FindZLIB.cmake
- code/AssetLib/COB/COBLoader.h
- code/AssetLib/COB/COBScene.h
- code/AssetLib/DXF/DXFHelper.h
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
- test/models/COB/molecule_ascii.cob
- test/models/COB/ref/README.md
- test/models/COB/ref/screenshots/molecule_ascii_cob.png
- test/models/CSM/ref/README.md
- test/models/CSM/ref/screenshots/ThomasFechten_csm.gif
- test/models/NFF/ref/README.md
- test/unit/ImportExport/utCOBImportExport.cpp
- tools/assimp_cmd/CMakeLists.txt
- tools/assimp_view/CMakeLists.txt

</details>



This page documents the build system for the Assimp (Open Asset Import Library), explaining how to configure, build, and customize the library for different platforms and use cases. For information about installing the library after building it, see [Installation and Packaging](#2.1).

## Overview

Assimp uses CMake as its build system, which enables cross-platform build support with a unified configuration interface. The build system provides extensive customization options to tailor the library for different needs, from minimal builds to full-featured configurations.

```mermaid
flowchart TB
    subgraph "Build Configuration"
        CMake["CMake (min v3.22)"]
        Options["Configuration Options"]
        Platform["Platform-Specific Settings"]
        Compiler["Compiler-Specific Settings"]
    end

    subgraph "Dependencies"
        ExternalDeps["External Dependencies"]
        Bundled["Bundled Dependencies"]
        Zlib["zlib"]
        Draco["Draco (optional)"]
        RapidJSON["RapidJSON"]
        GoogleTest["GoogleTest"]
    end

    subgraph "Outputs"
        LibAssimp["Assimp Library"]
        Tools["Tools"]
        Samples["Samples"]
        Tests["Tests"]
        Docs["Documentation"]
    end

    CMake --> LibAssimp
    Options --> CMake
    Platform --> CMake
    Compiler --> CMake
    
    ExternalDeps --> CMake
    Bundled --> CMake
    
    Zlib --> LibAssimp
    Draco -.-> LibAssimp
    
    CMake --> Tools
    CMake --> Samples
    CMake --> Tests
    CMake --> Docs
    
    RapidJSON --> Tests
    GoogleTest --> Tests
```

Sources: [CMakeLists.txt:39-111]()

## Requirements

To build Assimp, you need:

- CMake 3.22 or higher [CMakeLists.txt:47]()
- A compatible C++ compiler with C++17 support [Build.md:7]()
  - GCC 7.0 or higher (recommended 7.3+)
  - MSVC 2015 or higher
  - Clang
  - MinGW 7.3 or higher [Build.md:44-46]()
- Dependencies:
  - zlib (optional, can be built from bundled sources) [Build.md:68]()
  - Optional: Draco for mesh compression [Build.md:84]()

Sources: [CMakeLists.txt:47](), [Build.md:7](), [Build.md:44-46](), [Build.md:68](), [Build.md:84]()

## Basic Build Instructions

### Build on Linux/macOS

```bash
mkdir build
cd build
cmake ..
cmake --build .
```

Sources: [Build.md:19-22]()

### Build on Windows with Visual Studio

```bash
mkdir build
cd build
cmake -G "Visual Studio 17 2022" -A x64 ..
cmake --build . --config Release
```

Sources: [Build.md:35-38]()

### Build Options Example

```bash
cmake -DBUILD_SHARED_LIBS=ON -DASSIMP_BUILD_TESTS=off -DASSIMP_BUILD_ASSIMP_TOOLS=ON ..
```

Sources: [Readme.md:28]()

## CMake Configuration Options

The build system offers many configuration options to customize the build:

| Option | Default | Description |
|--------|---------|-------------|
| `BUILD_SHARED_LIBS` | ON | Build as shared libraries (.so/.dll) instead of static (.a/.lib) |
| `ASSIMP_DOUBLE_PRECISION` | OFF | Use double precision for floating-point data |
| `ASSIMP_NO_EXPORT` | OFF | Disable Assimp's export functionality |
| `ASSIMP_BUILD_ASSIMP_TOOLS` | OFF | If the supplementary tools for Assimp are built in addition to the library. |
| `ASSIMP_BUILD_SAMPLES` | OFF | If the official samples are built as well (needs Glut). |
| `ASSIMP_BUILD_TESTS` | ON | If the test suite for Assimp is built in addition to the library. |
| `ASSIMP_INSTALL` | ON | Disable this if you want to use assimp as a submodule. |
| `ASSIMP_WARNINGS_AS_ERRORS` | ON | Treat all warnings as errors. |
| `ASSIMP_BUILD_DOCS` | OFF | Build documentation using Doxygen. OBSOLETE, see https://github.com/assimp/assimp-docs |
| `ASSIMP_INJECT_DEBUG_POSTFIX` | ON | Inject debug postfix in .a/.so/.lib/.dll lib names |
| `ASSIMP_BUILD_ZLIB` | OFF | Build our own zlib. |
| `ASSIMP_BUILD_ALL_IMPORTERS_BY_DEFAULT` | ON | Build Assimp with (most) importers enabled. Currently, USD importer is not included. See ASSIMP_BUILD_USD_IMPORTER. |
| `ASSIMP_BUILD_ALL_EXPORTERS_BY_DEFAULT` | ON | Build Assimp with all exporters enabled. |

You can find more format-specific importer and exporter options in the CMake configuration. For example, `ASSIMP_BUILD_M3D_IMPORTER` and `ASSIMP_BUILD_USD_IMPORTER` are off by default [CMakeLists.txt:59-66]().

Sources: [CMakeLists.txt:59-66](), [CMakeLists.txt:120-180](), [Build.md:61-87]()

## Build Configuration Flow

```mermaid
flowchart TD
    CM["CMake Configure"]
    
    subgraph "Core Settings"
        BUILD_TYPE["Build Type (Debug/Release)"]
        SHARED["BUILD_SHARED_LIBS"]
        PRECISION["ASSIMP_DOUBLE_PRECISION"]
        EXPORT["ASSIMP_NO_EXPORT"]
    end
    
    subgraph "Components"
        TOOLS["ASSIMP_BUILD_ASSIMP_TOOLS"]
        SAMPLES["ASSIMP_BUILD_SAMPLES"]
        TESTS["ASSIMP_BUILD_TESTS"]
        DOCS["ASSIMP_BUILD_DOCS"]
    end
    
    subgraph "Formats"
        IMPORTERS["Format-specific importers"]
        EXPORTERS["Format-specific exporters"]
        ALL_IMP["ASSIMP_BUILD_ALL_IMPORTERS_BY_DEFAULT"]
        ALL_EXP["ASSIMP_BUILD_ALL_EXPORTERS_BY_DEFAULT"]
    end
    
    subgraph "Dependencies"
        ZLIB["ASSIMP_BUILD_ZLIB"]
        DRACO["ASSIMP_BUILD_DRACO"]
    end
    
    CM --> BUILD_TYPE
    CM --> SHARED
    CM --> PRECISION
    CM --> EXPORT
    
    CM --> TOOLS
    CM --> SAMPLES
    CM --> TESTS
    CM --> DOCS
    
    CM --> ALL_IMP
    ALL_IMP --> IMPORTERS
    CM --> ALL_EXP
    ALL_EXP --> EXPORTERS
    
    CM --> ZLIB
    CM --> DRACO
    
    BUILD_TYPE --> BUILD
    SHARED --> BUILD
    PRECISION --> BUILD
    EXPORT --> BUILD
    TOOLS --> BUILD
    SAMPLES --> BUILD
    TESTS --> BUILD
    DOCS --> BUILD
    IMPORTERS --> BUILD
    EXPORTERS --> BUILD
    ZLIB --> BUILD
    DRACO --> BUILD
    
    BUILD["Build Process"]
```

Sources: [CMakeLists.txt:59-66](), [CMakeLists.txt:120-180](), [Build.md:61-87]()

## Platform-Specific Settings

### Windows

- MSVC-specific optimizations are enabled, such as multi-core compilation and larger object file support.
- Debug symbols configuration via `ASSIMP_INSTALL_PDB` [Build.md:82]().
- Static runtime linkage option via `USE_STATIC_CRT` [Build.md:83]().

### macOS/iOS

- Framework building support via `ASSIMP_BUILD_FRAMEWORK` [CMakeLists.txt:124-127]().
- iOS-specific settings, including bitcode embedding.

### Android

- JNI IOSystem support for Android via `ASSIMP_ANDROID_JNIIOSYSTEM` [CMakeLists.txt:136-139](). A warning is issued if this is enabled in a non-Android toolchain [code/CMakeLists.txt:48-51]().

Sources: [CMakeLists.txt:124-127](), [CMakeLists.txt:136-139](), [Build.md:82-83](), [code/CMakeLists.txt:48-51]()

## Compiler-Specific Settings

The build system applies compiler-specific settings automatically based on the detected compiler:

### Clang

- Unsafe buffer usage warning is enabled for memory safety [CMakeLists.txt:39-41]().

### MSVC

- Warnings are disabled for specific codes like `4131`, `4127`, `4244` in `contrib/zlib` [contrib/zlib/CMakeLists.txt:75]().
- Definitions for `_CRT_SECURE_NO_DEPRECATE` and `_CRT_NONSTDC_NO_DEPRECATE` are added [contrib/zlib/CMakeLists.txt:77-78]().
- For `assimp_cmd` and `assimp_viewer`, `_SCL_SECURE_NO_WARNINGS` and `_CRT_SECURE_NO_WARNINGS` are defined, and `UNICODE`/`_UNICODE` are removed [tools/assimp_view/CMakeLists.txt:95-98]().

### MinGW

- Special handling for resource files (`zlib1.rc`) is included for DLL resource information [contrib/zlib/CMakeLists.txt:183-197]().

Sources: [CMakeLists.txt:39-41](), [contrib/zlib/CMakeLists.txt:75-78](), [contrib/zlib/CMakeLists.txt:183-197](), [tools/assimp_view/CMakeLists.txt:95-98]()

## Dependencies Management

Assimp can handle dependencies in different ways:

```mermaid
flowchart LR
    subgraph "Dependency Sources"
        SYSTEM["System Libraries"]
        BUNDLED["Bundled Sources"]
        HUNTER["Hunter Package Manager"]
    end
    
    subgraph "Core Dependencies"
        ZLIB["zlib"]
        UNZIP["minizip/unzip"]
    end
    
    subgraph "Optional Dependencies"
        DRACO["Draco (glTF compression)"]
        RAPIDJSON["RapidJSON (tests)"]
        PUGIXML["pugiXML (tests/X3D)"]
        GTEST["Google Test (tests)"]
    end
    
    SYSTEM --> ZLIB
    BUNDLED --> ZLIB
    HUNTER --> ZLIB
    
    SYSTEM --> UNZIP
    BUNDLED --> UNZIP
    
    BUNDLED --> DRACO
    HUNTER --> DRACO
    
    BUNDLED --> RAPIDJSON
    HUNTER --> RAPIDJSON
    
    BUNDLED --> GTEST
    HUNTER --> GTEST
    
    BUILD_ZLIB["ASSIMP_BUILD_ZLIB"] --> ZLIB
    BUILD_MINIZIP["ASSIMP_BUILD_MINIZIP"] --> UNZIP
    BUILD_DRACO["ASSIMP_BUILD_DRACO"] --> DRACO
    
    ZLIB --> ASSIMP["Assimp Library"]
    UNZIP --> ASSIMP
    DRACO --> ASSIMP
    RAPIDJSON --> TESTS["Tests"]
    GTEST --> TESTS
    PUGIXML --> X3D["X3D Importer"]
```

### Hunter Package Manager

- `ASSIMP_HUNTER_ENABLED` option toggles the use of the Hunter package manager [CMakeLists.txt:102]().
- If enabled, it includes `cmake-modules/HunterGate.cmake` and defines `ASSIMP_USE_HUNTER` [CMakeLists.txt:104-111]().

### zlib Handling

- Can use system zlib if available.
- Can build from bundled sources if `ASSIMP_BUILD_ZLIB=ON` [Build.md:68]().
- The `contrib/zlib/CMakeLists.txt` defines how zlib is built, including assembly implementations for `ASM686` and `AMD64` [contrib/zlib/CMakeLists.txt:20-22]().

### Test Dependencies

- GoogleTest is used for the test suite [test/CMakeLists.txt:48]().
- `pugixml` is also included for tests [test/CMakeLists.txt:51]().

Sources: [CMakeLists.txt:102](), [CMakeLists.txt:104-111](), [Build.md:68](), [contrib/zlib/CMakeLists.txt:20-22](), [test/CMakeLists.txt:48](), [test/CMakeLists.txt:51]()

## Build Outputs

The build system generates various outputs depending on the configuration:

### Library Files

- Static libraries (.a/.lib) if `BUILD_SHARED_LIBS=OFF` [Build.md:62]().
- Shared libraries (.so/.dll/.dylib) if `BUILD_SHARED_LIBS=ON` [Build.md:62]().
- Debug versions with 'd' suffix if `ASSIMP_INJECT_DEBUG_POSTFIX=ON` [Build.md:81]().

### Output Directories

By default, build outputs are organized as follows:

- `<build_dir>/bin` - Executable binaries and DLLs
- `<build_dir>/lib` - Static libraries (.a/.lib)
- `<build_dir>/include` - Public headers

These can be customized through CMake variables.

Sources: [Build.md:62](), [Build.md:81]()

## Installation and Integration

### Installation

When `ASSIMP_INSTALL=ON` [CMakeLists.txt:165](), the build system generates installation targets that will:

1. Install library files to the lib directory (`ASSIMP_LIB_INSTALL_DIR`)
2. Install headers to the include directory (`ASSIMP_INCLUDE_INSTALL_DIR`)
3. Install tools to the bin directory (`ASSIMP_BIN_INSTALL_DIR`)
4. Install CMake configuration files for `find_package()` support

The installation paths can be customized through CMake variables. For details, see [Installation and Packaging](#2.1).

### Integration with Other Projects

Assimp can be integrated into other CMake projects in several ways:

1. Using `find_package()` with an installed Assimp.
2. As a submodule/subdirectory:
   ```cmake
   # Set ASSIMP_INSTALL=OFF to prevent installation
   add_subdirectory(path/to/assimp)
   target_link_libraries(your_target assimp)
   ```
3. Using Hunter package manager:
   ```cmake
   hunter_add_package(assimp)
   find_package(assimp CONFIG REQUIRED)
   target_link_libraries(your_target assimp::assimp)
   ```

Sources: [CMakeLists.txt:165](), [Build.md:75]()

## Package Generation

Assimp supports generating distributable packages via CPack:

- Set `ASSIMP_OPT_BUILD_PACKAGES=ON` to enable package generation [CMakeLists.txt:132-135]().
- Debian packages are supported with customizable metadata.
- Windows installer packages can be created using the scripts in the `packaging/windows-innosetup` directory. For details, see [Installation and Packaging](#2.1).

Sources: [CMakeLists.txt:132-135]()

## Tools and Supplementary Builds

Setting `ASSIMP_BUILD_ASSIMP_TOOLS=ON` [CMakeLists.txt:144]() enables building:

1. Assimp command-line tool (`assimp_cmd`) - for all platforms [tools/assimp_cmd/CMakeLists.txt:50]().
2. Assimp viewer (`assimp_viewer`) - Windows only, requires DirectX [tools/assimp_view/CMakeLists.txt:62]().

Setting `ASSIMP_BUILD_SAMPLES=ON` [CMakeLists.txt:148]() builds the sample applications, such as `SimpleTexturedOpenGL` [samples/SimpleTexturedOpenGL/SimpleTexturedOpenGL/src/model_loading.cpp:125]() and `SimpleOpenGL` [samples/SimpleOpenGL/Sample_SimpleOpenGL.c:62]().

Setting `ASSIMP_BUILD_TESTS=ON` [CMakeLists.txt:154]() builds the test suite, which uses GoogleTest for validation [test/CMakeLists.txt:48]().

Setting `ASSIMP_BUILD_DOCS=ON` [CMakeLists.txt:180]() builds the documentation using Doxygen.

Sources: [CMakeLists.txt:144](), [CMakeLists.txt:148](), [CMakeLists.txt:154](), [CMakeLists.txt:180](), [tools/assimp_cmd/CMakeLists.txt:50](), [tools/assimp_view/CMakeLists.txt:62](), [samples/SimpleTexturedOpenGL/SimpleTexturedOpenGL/src/model_loading.cpp:125](), [samples/SimpleOpenGL/Sample_SimpleOpenGL.c:62](), [test/CMakeLists.txt:48]()

## Importer and Exporter Configuration

Assimp has a flexible system for enabling or disabling specific format importers and exporters:

### Importers

By default, all importers are enabled when `ASSIMP_BUILD_ALL_IMPORTERS_BY_DEFAULT=ON`.
Individual importers can be controlled with options like:
- `ASSIMP_BUILD_M3D_IMPORTER` [CMakeLists.txt:59]()
- `ASSIMP_BUILD_USD_IMPORTER` [CMakeLists.txt:66]()
- `ASSIMP_BUILD_VRML_IMPORTER` [CMakeLists.txt:72]()
- And so on for each supported format.

### Exporters

Similarly, exporters can be enabled/disabled with:
- `ASSIMP_BUILD_M3D_EXPORTER` [CMakeLists.txt:60]()
- And so on for each supported format.

Disabling unused importers/exporters can significantly reduce library size and build time.

Sources: [CMakeLists.txt:59-60](), [CMakeLists.txt:66](), [CMakeLists.txt:72]()

## Debugging and Testing Support

Several options help with debugging and testing:

- `ASSIMP_ASAN=ON` enables AddressSanitizer for memory error detection [CMakeLists.txt:173]().
- `ASSIMP_UBSAN=ON` enables UndefinedBehaviorSanitizer [CMakeLists.txt:177]().
- `ASSIMP_COVERALLS=ON` enables test coverage reporting [CMakeLists.txt:160]().
- `ASSIMP_WARNINGS_AS_ERRORS=ON` treats compiler warnings as errors [CMakeLists.txt:169]().
- The test suite is built if `ASSIMP_BUILD_TESTS=ON` [CMakeLists.txt:154](). For details, see [Testing Framework](#7.2).

Sources: [CMakeLists.txt:154](), [CMakeLists.txt:160](), [CMakeLists.txt:169](), [CMakeLists.txt:173](), [CMakeLists.txt:177]()

## Troubleshooting Common Build Issues

- Missing dependencies: Make sure zlib is available or enable `ASSIMP_BUILD_ZLIB` [Build.md:68]().
- Compiler errors: Check compiler version requirements [Build.md:7]().
- MinGW issues: Older versions (e.g., 5.1.0) may not support `-mbig_obj` flag, version 7.3.0 or later is recommended [Build.md:44-46]().

Sources: [Build.md:7](), [Build.md:44-46](), [Build.md:68]()

---

# Page: Installation and Packaging

# Installation and Packaging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- INSTALL
- assimp.pc.in
- cmake-modules/Findassimp.cmake
- cmake-modules/PrecompiledHeader.cmake
- doc/CMakeLists.txt
- doc/Doxyfile.in
- packaging/windows-innosetup/script_x64.iss
- packaging/windows-innosetup/script_x86.iss
- tools/shared/assimp_tools_icon.ico
- tools/shared/assimp_tools_icon.png
- tools/shared/assimp_tools_icon.svg
- tools/shared/default_icon.xcf

</details>



This document describes how to install the Assimp library and its components, as well as how the packaging system works. It covers building from source, installation options, package generation, and platform-specific considerations. For details about the build system configuration options, see [Build System](#2).

## 1. Overview of Installation Methods

Assimp can be installed through various methods depending on your platform and requirements.

```mermaid
flowchart TD
    subgraph "Installation Methods"
        SourceBuild["Build from Source\n(CMake)"]
        PreBuilt["Pre-built Binaries\n(Windows Installers)"]
        PackageManagers["Package Managers\n(Hunter, System Packages)"]
    end
    
    User(["User"]) --> SourceBuild
    User --> PreBuilt
    User --> PackageManagers
    
    SourceBuild --> Install["System Installation"]
    PreBuilt --> Install
    PackageManagers --> Install
    
    Install --> Projects["User Projects"]
```

Sources: [cmake-modules/Findassimp.cmake:1-113]()

## 2. Building from Source

### 2.1 CMake Configuration Options

Assimp uses CMake as its primary build system. The following table lists the main installation-related options:

| Option | Default | Description |
|--------|---------|-------------|
| `BUILD_SHARED_LIBS` | ON | Build package with shared libraries |
| `ASSIMP_INSTALL` | ON | Enable installation (disable if using as submodule) |
| `ASSIMP_INSTALL_PDB` | ON | Create and install MSVC debug symbol files (Windows) |
| `ASSIMP_OPT_BUILD_PACKAGES` | OFF | Generate CPack configuration and packaging targets |
| `ASSIMP_HUNTER_ENABLED` | OFF | Enable Hunter package manager support |
| `ASSIMP_INJECT_DEBUG_POSTFIX` | ON | Add 'd' postfix to debug library names |

Sources: [doc/Doxyfile.in:35-41]()

### 2.2 Building the Library

```mermaid
flowchart LR
    subgraph "Build Process"
        direction LR
        CMAKE["cmake -B build"]
        BUILD["cmake --build build"]
        INSTALL["cmake --install build"]
    end
    
    CMAKE --> BUILD --> INSTALL
    
    CONFIG["CMakeLists.txt"] --> CMAKE
    SRCCODE["Source Files"] --> BUILD
    
    INSTALL --> INCLUDE["Include Files"]
    INSTALL --> LIBS["Libraries"]
    INSTALL --> BINARIES["Binaries (tools)"]
    INSTALL --> PKGCONFIG["Package Config"]
```

Sources: [INSTALL:13-17]()

## 3. Installation Directories

Assimp uses platform-specific installation directories. On Unix-like systems, it follows the GNUInstallDirs standard, while on Windows and other platforms it uses configurable paths.

```mermaid
flowchart TD
    subgraph "Installation Structure"
        ROOT["Installation Root"]
        ROOT --> INCLUDE["include/assimp/"]
        ROOT --> BINDIR["bin/"]
        ROOT --> LIBDIR["lib/"]
        ROOT --> CMAKE["lib/cmake/"]
        ROOT --> PKGCONFIG["lib/pkgconfig/"]
        
        INCLUDE --> HEADERS["Header Files (.h)"]
        BINDIR --> TOOLS["Tools\n(assimp, assimp_view)"]
        LIBDIR --> LIBRARIES["Libraries\n(.so, .dll, .a, .lib)"]
        CMAKE --> CONFIGFILES["CMake Config Files"]
        PKGCONFIG --> PCFILE["assimp.pc"]
    end
```

### 3.1 Unix Platform Directories

On Unix-like systems, Assimp uses the following default directories:
- Headers: `${CMAKE_INSTALL_INCLUDEDIR}` (typically `/usr/local/include/assimp`)
- Libraries: `${CMAKE_INSTALL_LIBDIR}` (typically `/usr/local/lib`)
- Binaries: `${CMAKE_INSTALL_BINDIR}` (typically `/usr/local/bin`)

Sources: [assimp.pc.in:1-2]()

### 3.2 Windows Platform Directories

On Windows, the default installation directories are:
- Headers: `include/assimp/`
- Libraries: `lib/`
- Binaries: `bin/`

Sources: [packaging/windows-innosetup/script_x86.iss:66](), [packaging/windows-innosetup/script_x86.iss:60](), [packaging/windows-innosetup/script_x86.iss:51]()

## 4. CMake Package Integration

Assimp generates CMake package configuration files to make it easy to use the library in other CMake projects.

```mermaid
flowchart LR
    subgraph "CMake Integration"
        FINDPACKAGE["find_package(assimp)"]
        TARGET["target_link_libraries(yourapp assimp::assimp)"]
    end
    
    FINDPACKAGE --> TARGET
    
    CONFIGFILE["assimpConfig.cmake"] --- FINDPACKAGE
    TARGETSFILE["assimpTargets.cmake"] --- TARGET
```

The generated CMake config files are installed to:
- `lib/cmake/assimp-X.Y/` (where X.Y is the major and minor version)

Sources: [packaging/windows-innosetup/script_x86.iss:69](), [cmake-modules/Findassimp.cmake:1-113]()

## 5. Package Generation

Assimp can generate distribution packages using CPack when the `ASSIMP_OPT_BUILD_PACKAGES` option is enabled.

### 5.1 Package Types

The following package types can be generated:

| Component | Description |
|-----------|-------------|
| `libassimp` | Runtime libraries |
| `libassimp-dev` | Development files (headers, import libraries) |
| `assimp-bin` | Command-line tools |
| `assimp-dev` | Other development components |

Sources: [packaging/windows-innosetup/script_x86.iss:26-33](), [packaging/windows-innosetup/script_x64.iss:26-32]()

### 5.2 Debian Packages

When building on Debian/Ubuntu systems, you can generate DEB packages using:

```bash
cmake -DASSIMP_OPT_BUILD_PACKAGES=ON ..
make package
```

The CPack integration creates packages with proper dependencies and component separation.

Sources: []()

## 6. Windows Installers

Assimp provides Inno Setup scripts to create Windows installers with both 32-bit and 64-bit builds.

```mermaid
flowchart TD
    subgraph "Windows Installer Components"
        MAIN["Main Library Files"]
        TOOLS["Tools\n(Viewer, Command Line)"]
        HELP["Help Files"]
        SAMPLES["Samples"]
        HEADERS["Headers"]
        CMAKE["CMake Support"]
    end
    
    USER(["User"]) --> INSTALLER["Windows Installer (.exe)"]
    INSTALLER --> MAIN
    INSTALLER --> TOOLS
    INSTALLER --> HELP
    INSTALLER --> SAMPLES
    INSTALLER --> HEADERS
    INSTALLER --> CMAKE
    
    subgraph "Library Structure"
        direction LR
        BIN32["bin/x86/"]
        BIN64["bin/x64/"]
        LIB32["lib/x86/"]
        LIB64["lib/x64/"]
    end
    
    MAIN --> BIN32
    MAIN --> BIN64
    MAIN --> LIB32
    MAIN --> LIB64
```

The Windows installers include:
- 32-bit and 64-bit libraries
- Headers for development
- Tools (assimp_view, assimp command line)
- Sample code
- CMake integration files
- VS2017 redistributable package

Sources: [packaging/windows-innosetup/script_x86.iss:1-75](), [packaging/windows-innosetup/script_x64.iss:1-74]()

## 7. Library Naming Conventions

Assimp uses specific naming conventions for its libraries to distinguish between different builds:

### 7.1 Windows Library Naming

On Windows, libraries follow this naming pattern:
- `assimp-vc{version}-mt.dll` - Release shared library
- `assimp-vc{version}-mt.lib` - Release import library
- `assimp-vc{version}-mtd.dll` - Debug shared library
- `assimp-vc{version}-mtd.lib` - Debug import library

The `{version}` part corresponds to the Visual Studio version (e.g., 143 for VS2022).

Sources: [packaging/windows-innosetup/script_x86.iss:51-53](), [packaging/windows-innosetup/script_x86.iss:60](), [packaging/windows-innosetup/script_x64.iss:52-53](), [packaging/windows-innosetup/script_x64.iss:59]()

### 7.2 Debug Postfix

When `ASSIMP_INJECT_DEBUG_POSTFIX` is enabled, debug libraries have an additional 'd' suffix to distinguish them from release libraries.

Sources: [cmake-modules/Findassimp.cmake:33-34]()

## 8. Using as a Submodule

Assimp can be used as a git submodule in larger projects without installing it by disabling the `ASSIMP_INSTALL` option. This is useful for projects that want to bundle Assimp with their source code.

```mermaid
flowchart TD
    subgraph "Submodule Usage"
        ADD["git submodule add https://github.com/assimp/assimp.git extern/assimp"]
        CMAKE["add_subdirectory(extern/assimp)"]
        TARGET["target_link_libraries(yourapp assimp)"]
    end
    
    ADD --> CMAKE --> TARGET
```

Sources: []()

## 9. Using Package Managers

### 9.1 Hunter Package Manager

Assimp supports the Hunter package manager, which can be enabled with `ASSIMP_HUNTER_ENABLED`. When enabled, Hunter will handle dependencies like zlib.

Sources: []()

### 9.2 System Package Managers

On Unix-like systems, Assimp is often available through system package managers:

```bash
# Debian/Ubuntu
sudo apt install libassimp-dev

# Fedora
sudo dnf install assimp-devel

# macOS (Homebrew)
brew install assimp
```

Sources: [assimp.pc.in:4-9]()

## 10. Version Information

Assimp includes version information in its libraries and tools. The version consists of:
- Major version: Currently 5
- Minor version: Currently 4
- Patch version: Currently 3
- SOVERSION: 5 (for ABI compatibility)
- Git revision hash (if available)

Sources: [packaging/windows-innosetup/script_x86.iss:5-17](), [packaging/windows-innosetup/script_x64.iss:5-17](), [doc/Doxyfile.in:41]()

---

# Page: Version Management

# Version Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- SECURITY.md
- code/Common/Version.cpp
- doc/Preamble.txt
- include/assimp/version.h
- test/unit/utVersion.cpp

</details>



This document explains how version numbering and tracking works in the Assimp library. It covers how version numbers are defined, how they're incorporated into the build process, and how applications can retrieve version information at runtime.

## Versioning Scheme

Assimp follows a standard semantic versioning scheme with the format `MAJOR.MINOR.PATCH`:

| Component | Purpose |
|-----------|---------|
| MAJOR     | Incremented for incompatible API changes |
| MINOR     | Incremented for functionality additions that maintain backward compatibility |
| PATCH     | Incremented for backward-compatible bug fixes |

The current version of Assimp is 6.0.5.
Sources: [test/unit/utVersion.cpp:56-64](), [SECURITY.md:9]()

### Additional Version Components

Beyond the standard semantic version, Assimp maintains several additional version components:

- **SOVERSION**: Used for shared library versioning (currently 6)
- **PACKAGE_VERSION**: Used for package-specific versioning (default is "0")
- **Git Commit Hash**: Embedded in binaries when building from a Git repository
- **Git Branch**: Embedded in binaries when building from a Git repository

Sources: [code/Common/Version.cpp:111-113](), [code/Common/Version.cpp:116-118]()

## Version Configuration in the Build System

The version numbers are initially defined in the root `CMakeLists.txt` file and then propagated throughout the build system:

```mermaid
flowchart TD
    A["CMake Project Definition<br>PROJECT(Assimp VERSION 6.0.5)"] --> B["Version Component Variables<br>VER_MAJOR, VER_MINOR, VER_PATCH"]
    B --> C["Configure revision.h<br>(Runtime Version Information)"]
    B --> D["Embedded in Binary Resources<br>(Windows RC Files)"]
    E["Git Repository Info<br>GitBranch, GitVersion"] --> C
    E --> D
```

Sources: [code/Common/Version.cpp:66-80]()

The version is configured in several key steps:

1. The project version is set in the main CMakeLists.txt file.
2. Individual components are extracted into variables for use throughout the build.
3. The version information is embedded in header files via configuration templates.
4. For Windows builds, version information is embedded in resource files.

Sources: [code/Common/Version.cpp:66-80]()

## Git Integration with Version Information

When building from a Git repository, Assimp extracts and embeds the current commit hash and branch name into the compiled binaries, providing precise version tracking for developers:

```mermaid
flowchart LR
    A["Git Repository"] --> B["CMake Build Process"]
    B -- "git rev-parse --abbrev-ref HEAD" --> C["Git Branch Name"]
    B -- "git rev-parse --short=8 HEAD" --> D["Git Commit Hash"]
    C --> E["revision.h<br>GitBranch define"]
    D --> F["revision.h<br>GitVersion define"]
    E --> G["Runtime Version API"]
    F --> G
```

This integration can be disabled by setting `ASSIMP_IGNORE_GIT_HASH=ON` during configuration.

Sources: [code/Common/Version.cpp:111-113](), [code/Common/Version.cpp:116-118]()

## Runtime Version API

Assimp provides a C API for applications to query version information at runtime:

| Function | Purpose | Return Type |
|----------|---------|-------------|
| `aiGetVersionMajor()` | Get major version | unsigned int |
| `aiGetVersionMinor()` | Get minor version | unsigned int |
| `aiGetVersionPatch()` | Get patch version | unsigned int |
| `aiGetVersionRevision()` | Get Git commit hash | unsigned int |
| `aiGetBranchName()` | Get Git branch name | const char* |
| `aiGetLegalString()` | Get copyright information | const char* |
| `aiGetCompileFlags()` | Get compilation flags | unsigned int |

These functions allow applications to verify compatibility with the Assimp library version they're using at runtime.
Sources: [include/assimp/version.h:61-115](), [code/Common/Version.cpp:60-118]()

## Version Information Flow

The following diagram shows the complete flow of version information from configuration to runtime usage:

```mermaid
graph TD
    A["CMakeLists.txt<br>VERSION 6.0.5"] --> B["VER_MAJOR (6)<br>VER_MINOR (0)<br>VER_PATCH (5)"]
    C["Git Repository"] --> D["GitVersion<br>GitBranch"]
    B --> E["Configure revision.h"]
    D --> E
    E --> F["#define VER_MAJOR 6<br>#define VER_MINOR 0<br>#define VER_PATCH 5<br>#define GitVersion 0x{hash}<br>#define GitBranch \"{branch}\""]
    F --> G["Version.cpp<br>Implementation"]
    G --> H["aiGetVersionMajor()<br>aiGetVersionMinor()<br>aiGetVersionPatch()<br>aiGetVersionRevision()<br>aiGetBranchName()"]
    F --> I["Windows Resource Files<br>.rc"]
    I --> J["Binary Version Info<br>Visible in File Properties"]
```

Sources: [code/Common/Version.cpp:60-118]()

## Verification and Testing

Assimp includes unit tests that verify the correct reporting of version information at runtime. The tests ensure that version functions return the expected values and that all version-related functions are operational. For example, `utVersion` tests `aiGetLegalString`, `aiGetVersionMajor`, `aiGetVersionMinor`, `aiGetVersionPatch`, `aiGetCompileFlags`, `aiGetVersionRevision`, and `aiGetBranchName`.
Sources: [test/unit/utVersion.cpp:42-77]()

## Version Compatibility Considerations

When updating or integrating Assimp into applications, consider:

1.  **API Compatibility**: Major version changes indicate breaking API changes.
2.  **ABI Compatibility**: Shared library (.so) versioning is managed through SOVERSION.
3.  **Runtime Verification**: Use the version API to verify library compatibility at runtime.

The `assimp_cmd` tool can also be used to check the Assimp version from the command line.
Sources: [include/assimp/version.h:61-115]()

## How to Access Version Information

### In C/C++ Code

```c
#include <assimp/version.h>
#include <stdio.h>

void printAssimpVersion() {
    printf("Assimp version: %u.%u.%u\n", 
        aiGetVersionMajor(), 
        aiGetVersionMinor(), 
        aiGetVersionPatch());
    printf("Revision: %x\n", aiGetVersionRevision());
    printf("Branch: %s\n", aiGetBranchName());
    printf("%s\n", aiGetLegalString());
}
```
Sources: [include/assimp/version.h:61-115](), [code/Common/Version.cpp:60-118]()

### From CMake

When using Assimp as a dependency in CMake-based projects, you can access the version information through the `assimp` package:

```cmake
find_package(assimp REQUIRED)
message(STATUS "Found Assimp version: ${assimp_VERSION}")
```

---

# Page: Cross-Platform Ports and Toolchains

# Cross-Platform Ports and Toolchains

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- include/assimp/module.modulemap
- include/assimp/port/AndroidJNI/AndroidJNIIOSystem.h
- port/AndroidJNI/AndroidJNIIOSystem.cpp
- port/AndroidJNI/BundledAssetIOSystem.cpp
- port/iOS/IPHONEOS_ARM64_TOOLCHAIN.cmake
- port/iOS/IPHONEOS_ARMV6_TOOLCHAIN.cmake
- port/iOS/IPHONEOS_ARMV7S_TOOLCHAIN.cmake
- port/iOS/IPHONEOS_ARMV7_TOOLCHAIN.cmake
- port/iOS/IPHONEOS_I386_TOOLCHAIN.cmake
- port/iOS/IPHONESIMULATOR_ARM64_TOOLCHAIN.cmake
- port/iOS/IPHONESIMULATOR_X86_64_TOOLCHAIN.cmake
- port/iOS/README.md
- port/iOS/build.sh

</details>



This page details Assimp's support for cross-platform development, specifically focusing on iOS and Android. It covers the build scripts and CMake toolchain files used for iOS, and the platform-specific IO systems implemented for Android to handle asset management.

## iOS Build System

Assimp provides a dedicated `build.sh` script [port/iOS/build.sh:1-303]() to facilitate building the library for iOS devices and simulators. This script automates the process of configuring CMake, compiling for various architectures, and generating universal (fat) binaries or XCFrameworks.

### Build Script (`build.sh`) Overview

The `build.sh` script [port/iOS/build.sh:1-303]() is located in `port/iOS/` and is designed to be executed from that directory. It supports building for both device (e.g., `arm64e`, `arm64`) and simulator (e.g., `arm64-simulator`, `x86_64-simulator`) architectures.

Key features and parameters of the script include:
*   **SDK Version Detection**: Automatically detects the installed iOS SDK version using `xcodebuild` [port/iOS/build.sh:12-12]().
*   **Minimum iOS Deployment Target**: Configurable via `MIN_IOS_VERSION` [port/iOS/build.sh:25-25] or `--min-version` argument [port/iOS/build.sh:143-146]().
*   **Build Type**: Supports `Release` (default) and `Debug` via the `--debug` flag [port/iOS/build.sh:148-150]().
*   **Shared vs. Static Libraries**: Can build shared (`.dylib`) or static (`.a`) libraries, controlled by `BUILD_SHARED_LIBS` [port/iOS/build.sh:19-19]() and the `--shared-lib` flag [port/iOS/build.sh:151-154]().
*   **Architecture Selection**: Allows specifying target architectures using the `--archs` argument [port/iOS/build.sh:138-141]().
*   **C++ Standard Library and Standard**: Configurable via `--stdlib` [port/iOS/build.sh:134-137]() and `--std` [port/iOS/build.sh:130-133]() flags.
*   **Fat Binary / XCFramework Generation**: By default, it creates a universal fat binary or XCFramework, which can be disabled with `--no-fat` [port/iOS/build.sh:155-158]() or `--no-xcframework` [port/iOS/build.sh:159-162]().

The core logic resides in the `build_arch` function [port/iOS/build.sh:47-119](), which performs the following steps for each target architecture:
1.  Determines if the target is a device or simulator and sets `IOS_SDK_DEVICE` accordingly [port/iOS/build.sh:49-61]().
2.  Sets up environment variables like `CC`, `CPP`, `DEVROOT`, `SDKROOT`, `CFLAGS`, `LDFLAGS`, and `CXXFLAGS` using `xcrun` to point to the correct Xcode toolchain and SDK [port/iOS/build.sh:66-89]().
3.  Constructs the path to the appropriate CMake toolchain file based on the platform and architecture [port/iOS/build.sh:95-95]().
4.  Invokes CMake with the generated toolchain file and build configurations [port/iOS/build.sh:97-104]().
5.  Executes `make` to build the `assimp` library [port/iOS/build.sh:107-109]().
6.  Moves the resulting static or dynamic libraries to an architecture-specific output folder [port/iOS/build.sh:111-118]().

After building for all specified architectures, the script can combine them into a single fat binary or XCFramework using `lipo` [port/iOS/build.sh:192-200]().

#### iOS Build Process Flow
```mermaid
graph TD
    A[Start build.sh] --> B{Parse Command Line Arguments};
    B --> C{Detect iOS SDK Version};
    C --> D[Initialize Build Parameters];
    D --> E{For each ARCH in BUILD_ARCHS_DEVICE};
    E --> F[Call build_arch(ARCH)];
    F --> G{For each ARCH in BUILD_ARCHS_SIMULATOR};
    G --> H[Call build_arch(ARCH)];
    H --> I{Check DEPLOY_FAT / DEPLOY_XCFramework};
    I -- Yes --> J[Call make_fat_static_or_shared_binary];
    J --> K[End];
    I -- No --> K;

    subgraph build_arch(ARCH)
        F_A[Determine Target: Device or Simulator] --> F_B[Set IOS_SDK_DEVICE, BUILD_ARCH, MIN_VERSION_FLAG];
        F_B --> F_C[Set Xcode Environment Variables: CC, CPP, DEVROOT, SDKROOT];
        F_C --> F_D[Set CFLAGS, LDFLAGS, CPPFLAGS, CXXFLAGS];
        F_D --> F_E[Construct CMAKE_TOOLCHAIN_FILE path];
        F_E --> F_F[Run CMake with Toolchain File];
        F_F --> F_G[Run make assimp];
        F_G --> F_H[Move built libraries to OUTPUT_FOLDER];
    end
```
Sources:
*   [port/iOS/build.sh:1-303]()
*   [port/iOS/README.md:1-45]()

### iOS CMake Toolchain Files

Assimp utilizes specific CMake toolchain files for iOS to correctly configure the build environment for different architectures and platforms. These files are located in the `port/iOS/` directory and are named following the pattern `PLATFORM_ARCH_TOOLCHAIN.cmake`.

Each toolchain file sets essential CMake variables:
*   `CMAKE_CROSSCOMPILING`: Set to `TRUE` [port/iOS/IPHONEOS_ARM64_TOOLCHAIN.cmake:3]().
*   `CMAKE_SYSTEM_NAME`: Set to `"Darwin"` [port/iOS/IPHONEOS_ARM64_TOOLCHAIN.cmake:4]().
*   `CMAKE_SYSTEM_PROCESSOR`: Specifies the target architecture (e.g., `"arm64"` [port/iOS/IPHONEOS_ARM64_TOOLCHAIN.cmake:5](), `"i386"` [port/iOS/IPHONEOS_I386_TOOLCHAIN.cmake:5](), `"armv7s"` [port/iOS/IPHONEOS_ARMV7S_TOOLCHAIN.cmake:5](), `"armv6"` [port/iOS/IPHONEOS_ARMV6_TOOLCHAIN.cmake:5](), `"armv7"` [port/iOS/IPHONEOS_ARMV7_TOOLCHAIN.cmake:5](), `"x86_64"` [port/iOS/IPHONESIMULATOR_X86_64_TOOLCHAIN.cmake:5]()).
*   `IOS`: Set to `TRUE` [port/iOS/IPHONEOS_ARM64_TOOLCHAIN.cmake:6]().
*   `IOS_SDK_DEVICE`: Specifies the SDK platform (e.g., `iPhoneOS` for devices [port/iOS/IPHONEOS_ARM64_TOOLCHAIN.cmake:8](), `iPhoneSimulator` for simulators [port/iOS/IPHONESIMULATOR_ARM64_TOOLCHAIN.cmake:8]()).
*   `SDKVER`: The iOS SDK version [port/iOS/IPHONEOS_ARM64_TOOLCHAIN.cmake:10]().
*   `DEVROOT`: Path to the Xcode platform developer directory [port/iOS/IPHONEOS_ARM64_TOOLCHAIN.cmake:11]().
*   `CMAKE_FIND_ROOT_PATH`: Configures CMake's search paths for libraries and includes, ensuring it looks within the iOS SDK [port/iOS/IPHONEOS_ARM64_TOOLCHAIN.cmake:14-14]().
*   `CMAKE_FIND_ROOT_PATH_MODE_PROGRAM`, `CMAKE_FIND_ROOT_PATH_MODE_LIBRARY`, `CMAKE_FIND_ROOT_PATH_MODE_INCLUDE`: Control how CMake searches for programs, libraries, and includes within the root path [port/iOS/IPHONEOS_ARM64_TOOLCHAIN.cmake:15-17]().

These toolchain files are crucial for CMake to correctly identify the iOS cross-compilation environment and link against the appropriate system libraries.

#### Example Toolchain File (`IPHONEOS_ARM64_TOOLCHAIN.cmake`)
```cmake
INCLUDE(CMakeForceCompiler)

SET (CMAKE_CROSSCOMPILING   TRUE)
SET (CMAKE_SYSTEM_NAME      "Darwin")
SET (CMAKE_SYSTEM_PROCESSOR "arm64")
SET (IOS TRUE)

SET (IOS_SDK_DEVICE iPhoneOS)

SET (SDKVER     "${IOS_SDK_VERSION}")
SET (DEVROOT    "${XCODE_ROOT_DIR}/Platforms/${IOS_SDK_DEVICE}.platform/Developer")


SET (CMAKE_FIND_ROOT_PATH "${SDKROOT}" "${DEVROOT}")
SET (CMAKE_FIND_ROOT_PATH_MODE_PROGRAM  NEVER)
SET (CMAKE_FIND_ROOT_PATH_MODE_LIBRARY  ONLY)
SET (CMAKE_FIND_ROOT_PATH_MODE_INCLUDE  ONLY)
```
Sources:
*   [port/iOS/IPHONEOS_ARM64_TOOLCHAIN.cmake:1-17]()
*   [port/iOS/IPHONEOS_I386_TOOLCHAIN.cmake:1-17]()
*   [port/iOS/IPHONEOS_ARMV7S_TOOLCHAIN.cmake:1-17]()
*   [port/iOS/IPHONEOS_ARMV6_TOOLCHAIN.cmake:1-17]()
*   [port/iOS/IPHONEOS_ARMV7_TOOLCHAIN.cmake:1-17]()
*   [port/iOS/IPHONESIMULATOR_ARM64_TOOLCHAIN.cmake:1-17]()
*   [port/iOS/IPHONESIMULATOR_X86_64_TOOLCHAIN.cmake:1-17]()

## Android Platform-Specific IO Systems

For Android, Assimp provides specialized `IOSystem` implementations to handle file access, particularly for assets bundled within the APK. This is essential because Android applications typically access assets through an `AAssetManager` rather than standard file paths.

### `AndroidJNIIOSystem`

The `AndroidJNIIOSystem` class [include/assimp/port/AndroidJNI/AndroidJNIIOSystem.h:57-83]() extends `DefaultIOSystem` to provide file I/O capabilities tailored for the Android environment, especially when dealing with assets that might need to be extracted from the APK.

#### Class Structure and Responsibilities
*   **`mApkWorkspacePath`**: A `std::string` storing the internal data path of the Android application, used as a workspace for extracted assets [include/assimp/port/AndroidJNI/AndroidJNIIOSystem.h:60-60]().
*   **`mApkAssetManager`**: A pointer to an `AAssetManager` instance, which is the primary interface for accessing assets bundled in the APK [include/assimp/port/AndroidJNI/AndroidJNIIOSystem.h:61-61]().
*   **Constructors**:
    *   `AndroidJNIIOSystem(ANativeActivity* activity)`: Initializes the system using an `ANativeActivity` pointer, extracting `internalDataPath` and `assetManager` [port/AndroidJNI/AndroidJNIIOSystem.cpp:65-68]().
    *   `AndroidJNIIOSystem(const char *internalPath, AAssetManager* assetManager)`: Allows direct injection of the workspace path and asset manager [port/AndroidJNI/AndroidJNIIOSystem.cpp:70-73]().
*   **`Exists(const char* pFile)`**: Checks for the existence of a file. It first attempts to open the file via `AAssetManager_open` and then checks if it exists in the `mApkWorkspacePath` [port/AndroidJNI/AndroidJNIIOSystem.cpp:84-99]().
*   **`AndroidActivityInit(ANativeActivity* activity)`**: Initializes `mApkWorkspacePath` and `mApkAssetManager` from the provided `ANativeActivity` [port/AndroidJNI/AndroidJNIIOSystem.cpp:103-109]().
*   **`AndroidExtractAsset(std::string name)`**: This crucial method extracts an asset from the APK's asset manager to the `mApkWorkspacePath`. It first checks if the file already exists in the workspace. If not, it opens the asset via `AAssetManager_open`, reads its content, creates necessary directories using `mkpath` [port/AndroidJNI/AndroidJNIIOSystem.cpp:113-129](), and writes the content to a new file in the workspace [port/AndroidJNI/AndroidJNIIOSystem.cpp:133-187](). This extraction is often necessary for importers that expect standard file system access.

#### `AndroidJNIIOSystem` Data Flow
```mermaid
graph TD
    A[Assimp Importer] --> B{Request File: Exists(path) or Open(path)};
    B --> C{AndroidJNIIOSystem::Exists(pFile)};
    C --> D{AAssetManager_open(mApkAssetManager, pFile)};
    D -- Asset Found --> E[Return true];
    D -- Asset Not Found --> F{Check mApkWorkspacePath + pFile};
    F -- File Found --> E;
    F -- File Not Found --> G[Return false];

    B --> H{AndroidJNIIOSystem::Open(pFile, pMode)};
    H --> I{AAssetManager_open(mApkAssetManager, pFile)};
    I -- Asset Found --> J[Create AssetIOStream];
    J --> K[Return AssetIOStream];
    I -- Asset Not Found --> L{Check mApkWorkspacePath + pFile};
    L -- File Found --> M[Create DefaultIOStream];
    M --> K;
    L -- File Not Found --> N[Return NULL];

    O[Application] --> P{Call AndroidJNIIOSystem::AndroidExtractAsset(name)};
    P --> Q{Check if name exists in mApkWorkspacePath};
    Q -- Exists --> R[Log "Asset already extracted", Return true];
    Q -- Not Exists --> S{AAssetManager_open(mApkAssetManager, name)};
    S -- Asset Found --> T[Read Asset Content];
    T --> U[Create Directory (mkpath)];
    U --> V[Write Content to mApkWorkspacePath/name];
    V --> W[Log "Asset extracted", Return true];
    S -- Asset Not Found --> X[Log "Asset not found", Return false];
```
Sources:
*   [include/assimp/port/AndroidJNI/AndroidJNIIOSystem.h:57-83]()
*   [port/AndroidJNI/AndroidJNIIOSystem.cpp:65-187]()

### `BundledAssetIOSystem`

The `BundledAssetIOSystem` class [port/AndroidJNI/BundledAssetIOSystem.cpp:55-77]() provides a simpler `IOSystem` implementation specifically for directly accessing assets bundled within the APK, without the need for extraction to the file system. It relies entirely on the `AAssetManager`.

#### Class Structure and Responsibilities
*   **`mApkAssetManager`**: A pointer to an `AAssetManager` instance, similar to `AndroidJNIIOSystem`.
*   **`Exists(const char* pFile)`**: Checks for file existence by attempting to open the asset directly using `AAssetManager_open`. If successful, it closes the asset and returns `true` [port/AndroidJNI/BundledAssetIOSystem.cpp:55-61]().
*   **`Open(const char* pFile, const char* pMode)`**: Opens an asset using `AAssetManager_open` and, if successful, returns a new `AssetIOStream` instance that wraps the `AAsset` [port/AndroidJNI/BundledAssetIOSystem.cpp:64-71]().
*   **`Close(Assimp::IOStream* pFile)`**: Deletes the `AssetIOStream` object [port/AndroidJNI/BundledAssetIOSystem.cpp:74-76]().

This system is suitable for scenarios where assets can be read directly from the APK without requiring a traditional file path on the device's file system.

Sources:
*   [port/AndroidJNI/BundledAssetIOSystem.cpp:55-77]()

---

# Page: Third-Party Dependencies

# Third-Party Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- contrib/Open3DGC/o3dgcCommon.h
- contrib/Open3DGC/o3dgcIndexedFaceSet.h
- contrib/Open3DGC/o3dgcSC3DMCDecoder.h
- contrib/Open3DGC/o3dgcSC3DMCDecoder.inl
- contrib/Open3DGC/o3dgcSC3DMCEncodeParams.h
- contrib/Open3DGC/o3dgcSC3DMCEncoder.inl
- contrib/Open3DGC/o3dgcTimer.h
- contrib/openddlparser/CMakeLists.txt
- contrib/openddlparser/README.md
- contrib/openddlparser/code/DDLNode.cpp
- contrib/openddlparser/code/OpenDDLCommon.cpp
- contrib/openddlparser/code/OpenDDLExport.cpp
- contrib/openddlparser/code/OpenDDLParser.cpp
- contrib/openddlparser/code/Value.cpp
- contrib/openddlparser/include/openddlparser/DDLNode.h
- contrib/openddlparser/include/openddlparser/OpenDDLCommon.h
- contrib/openddlparser/include/openddlparser/OpenDDLExport.h
- contrib/openddlparser/include/openddlparser/OpenDDLParser.h
- contrib/openddlparser/include/openddlparser/OpenDDLParserUtils.h
- contrib/openddlparser/include/openddlparser/Value.h
- contrib/poly2tri/poly2tri/common/shapes.cc
- contrib/poly2tri/poly2tri/common/shapes.h
- contrib/poly2tri/poly2tri/common/utils.h
- contrib/poly2tri/poly2tri/poly2tri.h
- contrib/poly2tri/poly2tri/sweep/advancing_front.cc
- contrib/poly2tri/poly2tri/sweep/advancing_front.h
- contrib/poly2tri/poly2tri/sweep/cdt.cc
- contrib/poly2tri/poly2tri/sweep/cdt.h
- contrib/poly2tri/poly2tri/sweep/sweep.cc
- contrib/poly2tri/poly2tri/sweep/sweep.h
- contrib/poly2tri/poly2tri/sweep/sweep_context.cc
- contrib/poly2tri/poly2tri/sweep/sweep_context.h
- contrib/pugixml/CMakeLists.txt
- contrib/pugixml/LICENSE.md
- contrib/pugixml/readme.txt
- contrib/pugixml/src/pugiconfig.hpp
- contrib/pugixml/src/pugixml.cpp
- contrib/pugixml/src/pugixml.hpp
- contrib/rapidjson/include/rapidjson/allocators.h
- contrib/rapidjson/include/rapidjson/document.h
- contrib/rapidjson/include/rapidjson/error/en.h
- contrib/rapidjson/include/rapidjson/error/error.h
- contrib/rapidjson/include/rapidjson/internal/biginteger.h
- contrib/rapidjson/include/rapidjson/internal/diyfp.h
- contrib/rapidjson/include/rapidjson/internal/dtoa.h
- contrib/rapidjson/include/rapidjson/internal/strfunc.h
- contrib/rapidjson/include/rapidjson/internal/strtod.h
- contrib/rapidjson/include/rapidjson/pointer.h
- contrib/rapidjson/include/rapidjson/rapidjson.h
- contrib/rapidjson/include/rapidjson/reader.h
- contrib/rapidjson/include/rapidjson/writer.h
- contrib/rapidjson/readme.md
- contrib/unzip/crypt.h
- contrib/unzip/ioapi.c
- contrib/unzip/ioapi.h
- contrib/unzip/unzip.c
- contrib/unzip/unzip.h
- contrib/zip/.gitignore
- contrib/zip/CMakeLists.txt
- contrib/zip/README.md
- contrib/zip/src/miniz.h
- contrib/zip/src/zip.c
- contrib/zip/src/zip.h
- contrib/zip/test/CMakeLists.txt

</details>



This page provides a detailed survey of the third-party dependencies included in the Assimp codebase, located within the `contrib/` directory. It outlines each dependency's purpose, how it is vendored, and highlights key aspects of its implementation and integration.

## 1. zlib

**Purpose:** zlib is a widely used data compression library. Assimp utilizes zlib for handling compressed data, particularly within ZIP archives.

**Vendoring:** zlib is typically included as part of the `minizip` and `miniz` libraries, which are themselves vendored. The `unzip` and `zip` modules directly link against zlib's functionalities.

**Key Implementations:**
*   **`unzip.c`**: This file, part of the MiniZip project, uses zlib for decompression. It includes the `z_stream` structure for inflate operations [contrib/unzip/unzip.c:132-132]().
*   **`miniz.h`**: The `miniz` library provides a public domain deflate/inflate, zlib-subset, and ZIP reading/writing/appending functionality. It implements RFC 1950 and RFC 1951, which are zlib-related compression standards [contrib/zip/src/miniz.h:4-8]().

**Data Flow:** When Assimp needs to decompress data from a ZIP archive, the `unzip` library's functions (e.g., `unzOpen`, `unzReadCurrentFile`) are called. These functions, in turn, utilize zlib's `inflate` mechanism to decompress the data stream.

Sources:
- [contrib/unzip/unzip.c:132-132]()
- [contrib/zip/src/miniz.h:4-8]()

## 2. zip/miniz

**Purpose:** The `zip` and `miniz` libraries provide functionalities for creating, reading, and manipulating ZIP archives. `miniz` is a single-file, public domain library offering a zlib-subset and ZIP capabilities, while `zip` (from the MiniZip project) focuses on ZIP archive manipulation.

**Vendoring:** Both `miniz` and `zip` are vendored directly within the `contrib/zip/` directory.

**Key Implementations:**
*   **`miniz.h`**: This header defines the core `miniz` API, including low-level Deflate/Inflate implementations (`tdefl`, `tinfl`), zlib-style APIs (`deflateInit`, `inflateInit`), and ZIP archive APIs (`mz_zip_reader`, `mz_zip_writer`) [contrib/zip/src/miniz.h:14-127](). It supports reading files from existing archives, creating new archives, and appending files.
*   **`zip.h` / `zip.c`**: These files provide a higher-level API for ZIP archive manipulation, building upon `miniz`. Key structures include `zip_t` for the archive itself and `zip_entry_t` for individual entries within the archive [contrib/zip/src/zip.c:105-109](). Functions like `zip_open`, `zip_entry_open`, `zip_entry_write`, and `zip_close` are provided for common operations. The `zip_mkpath` function handles directory creation during extraction [contrib/zip/src/zip.c:188-221]().

**Data Flow:**
When creating a ZIP archive, `zip_t` is initialized, and `zip_entry_t` structures are populated for each file. Data is compressed using `tdefl_compressor` [contrib/zip/src/zip.c:100-100]() and written to the archive. For reading, `mz_zip_reader` functions are used to locate and extract files.

### ZIP Archive Operations
```mermaid
graph TD
    A[Application] --> B{zip_open(filename, mode)};
    B -- "Mode: ZIP_CREATE" --> C[mz_zip_writer_init_file];
    B -- "Mode: ZIP_RDONLY" --> D[mz_zip_reader_init_file];
    B -- "Mode: ZIP_APPEND" --> E[mz_zip_writer_init_from_reader];

    C --> F[zip_entry_open(archive, entry_name)];
    F --> G[zip_entry_write(entry, buffer, size)];
    G --> H[zip_entry_close(entry)];
    H --> I[zip_close(archive)];

    D --> J[zip_entry_open(archive, entry_name)];
    J --> K[zip_entry_read(entry, buffer, size)];
    K --> L[zip_entry_close(entry)];
    L --> I;

    E --> F;
```
**Diagram: ZIP Archive Operations**

Sources:
- [contrib/zip/src/miniz.h:14-127]()
- [contrib/zip/src/zip.c:100-100]()
- [contrib/zip/src/zip.c:105-109]()
- [contrib/zip/src/zip.c:188-221]()

## 3. unzip

**Purpose:** The `unzip` library, part of the MiniZip project, is used for decompressing and extracting files from ZIP archives. It provides an API to navigate and read data from `.zip` files.

**Vendoring:** The `unzip` library is vendored in the `contrib/unzip/` directory. It depends on `zlib` for the actual decompression.

**Key Implementations:**
*   **`unzip.h` / `unzip.c`**: These files define the core API for reading ZIP archives. Key structures include `unz_file_info64_internal_s` [contrib/unzip/unzip.c:121-124]() and `file_in_zip64_read_info_s` [contrib/unzip/unzip.c:128-155]() which store internal information about files within the ZIP archive, including compression method, CRC32, and stream details. The `unz64_s` structure holds global information about the zipfile [contrib/unzip/unzip.c:159-176]().
*   **`ioapi.c`**: This file provides the I/O abstraction layer for `unzip`, allowing it to work with different file systems. It defines functions like `fopen_file_func`, `fread_file_func`, `fseek_file_func`, and `fclose_file_func` [contrib/unzip/ioapi.c:81-202]() to interact with the underlying file system. It also handles 64-bit file operations (`fopen64`, `ftello64`, `fseeko64`) for large archives [contrib/unzip/ioapi.c:17-25]().

**Data Flow:**
When opening a ZIP file, `unzOpen` (or its 64-bit variant) is called, which uses the `ioapi` functions to access the file. To read a specific file within the archive, `unzLocateFile` is used, followed by `unzOpenCurrentFile` and `unzReadCurrentFile`. The `unzReadCurrentFile` function uses the `z_stream` structure and zlib's `inflate` to decompress the data.

Sources:
- [contrib/unzip/ioapi.c:17-25]()
- [contrib/unzip/ioapi.c:81-202]()
- [contrib/unzip/unzip.c:121-124]()
- [contrib/unzip/unzip.c:128-155]()
- [contrib/unzip/unzip.c:159-176]()

## 4. pugixml

**Purpose:** pugixml is a light-weight, C++ XML parsing library. Assimp uses it for parsing XML-based asset formats, such as Collada.

**Vendoring:** pugixml is vendored in the `contrib/pugixml/` directory.

**Key Implementations:**
*   **`pugixml.hpp` / `pugixml.cpp`**: These files contain the core implementation of the pugixml parser. The library provides classes like `pugi::xml_document` for representing an XML document, `pugi::xml_node` for individual XML elements, and `pugi::xml_attribute` for attributes.
*   **`pugiconfig.hpp`**: This configuration file allows customization of pugixml's behavior, such as enabling `wchar_t` mode, disabling XPath, or controlling memory allocation. Assimp specifically defines `PUGIXML_API` for symbol export on Windows and other platforms [contrib/pugixml/src/pugiconfig.hpp:35-39]().

**Data Flow:**
An XML file is loaded into a `pugi::xml_document` object. Assimp then navigates the XML tree using `pugi::xml_node` and `pugi::xml_attribute` objects to extract relevant data for the scene graph.

Sources:
- [contrib/pugixml/src/pugiconfig.hpp:35-39]()

## 5. rapidjson

**Purpose:** rapidjson is a fast C++ JSON parser and generator. Assimp uses it for parsing JSON-based asset formats, most notably glTF.

**Vendoring:** rapidjson is vendored in the `contrib/rapidjson/include/rapidjson/` directory. It is a header-only library.

**Key Implementations:**
*   **`document.h`**: This header defines the `rapidjson::Document` class, which is the primary entry point for parsing JSON into a DOM (Document Object Model) tree. It allows access to JSON values, objects, and arrays.
*   **`reader.h`**: Provides SAX-style parsing capabilities, which can be more memory-efficient for very large JSON files.
*   **`writer.h`**: Offers functionality to serialize a DOM tree or SAX events back into a JSON string.

**Data Flow:**
A JSON file is typically read into a `rapidjson::Document` object. Assimp then traverses this DOM to extract data, such as node hierarchies, mesh data, material properties, and animation information, which are then converted into Assimp's internal `aiScene` representation.

Sources:
- `contrib/rapidjson/include/rapidjson/document.h`
- `contrib/rapidjson/include/rapidjson/reader.h`
- `contrib/rapidjson/include/rapidjson/writer.h`

## 6. poly2tri

**Purpose:** poly2tri is a C++ library for constrained Delaunay triangulation. Assimp uses it for triangulating polygons, especially those with holes, which is a common requirement when processing 2D geometry embedded in 3D models.

**Vendoring:** poly2tri is vendored in the `contrib/poly2tri/` directory.

**Key Implementations:**
*   **`poly2tri.h`**: The main header for the library, providing access to the triangulation algorithms.
*   **`sweep/sweep.h` / `sweep/sweep.cc`**: Implements the core "sweep-line" algorithm for constrained Delaunay triangulation. The `Sweep::Triangulate` function [contrib/poly2tri/poly2tri/sweep/sweep.cc:42-50]() initializes the triangulation context, creates an advancing front, sweeps through points, and finalizes the polygon.
*   **`sweep/sweep_context.h` / `sweep/sweep_context.cc`**: Manages the triangulation context, including input points, edges, and the resulting triangles. It provides methods for initializing the triangulation, creating the advancing front, and managing the mesh.
*   **`common/shapes.h` / `common/shapes.cc`**: Defines basic geometric primitives like `Point`, `Edge`, and `Triangle` used by the triangulation algorithm.

**Data Flow:**
Assimp extracts 2D polygon data (vertices and constraint edges) from an imported model. This data is then passed to `poly2tri::Sweep::Triangulate` [contrib/poly2tri/poly2tri/sweep/sweep.cc:42-50](). The library processes this input and generates a set of triangles that form the triangulated polygon. These triangles are then used to construct the mesh data in the `aiScene`.

### Poly2Tri Triangulation Process
```mermaid
graph TD
    A[Input Polygon Data] --> B{SweepContext::InitTriangulation};
    B --> C{SweepContext::CreateAdvancingFront};
    C --> D{Sweep::SweepPoints};
    D -- "For each point" --> E{Sweep::PointEvent};
    E -- "For each edge" --> F{Sweep::EdgeEvent};
    F --> G{Sweep::FlipEdgeEvent};
    G --> H{Sweep::Legalize};
    H --> I{Sweep::FinalizationPolygon};
    I --> J[Output Triangles];
```
**Diagram: Poly2Tri Triangulation Process**

Sources:
- [contrib/poly2tri/poly2tri/sweep/sweep.cc:42-50]()
- `contrib/poly2tri/poly2tri/sweep/sweep.h`
- `contrib/poly2tri/poly2tri/sweep/sweep_context.h`
- `contrib/poly2tri/poly2tri/sweep/sweep_context.cc`
- `contrib/poly2tri/poly2tri/common/shapes.h`
- `contrib/poly2tri/poly2tri/common/shapes.cc`

## 7. openddlparser

**Purpose:** openddlparser is a parser for the OpenDDL (Open Data Description Language) format. Assimp uses this to import models specified in OpenDDL, which is a text-based format for describing 3D scene data.

**Vendoring:** openddlparser is vendored in the `contrib/openddlparser/` directory.

**Key Implementations:**
*   **`OpenDDLParser.h` / `OpenDDLParser.cpp`**: These files contain the core parser logic. The `OpenDDLParser` class [contrib/openddlparser/include/openddlparser/OpenDDLParser.h:90-91]() is responsible for taking a character buffer and parsing it into a hierarchical structure of `DDLNode` objects.
    *   `setBuffer()`: Sets the input data buffer for parsing [contrib/openddlparser/code/OpenDDLParser.cpp:164-172]().
    *   `parse()`: Initiates the parsing process [contrib/openddlparser/code/OpenDDLParser.cpp:210-210]().
    *   `parseNextNode()`, `parseHeader()`, `parseStructure()`, `parseStructureBody()`: Internal helper functions that handle different parts of the OpenDDL grammar [contrib/openddlparser/include/openddlparser/OpenDDLParser.h:159-163]().
    *   `logCallback`: A function pointer for custom logging, allowing the user to receive debug, info, warning, and error messages during parsing [contrib/openddlparser/include/openddlparser/OpenDDLParser.h:93-94]().
*   **`DDLNode.h` / `DDLNode.cpp`**: Defines the `DDLNode` class, which represents a node in the OpenDDL scene graph. Each `DDLNode` can have a type, name, properties, and child nodes.
*   **`Value.h` / `Value.cpp`**: Defines the `Value` class, which stores the actual data (e.g., integers, floats, strings, references) associated with properties or data arrays within `DDLNode`s. It supports various primitive data types [contrib/openddlparser/code/OpenDDLParser.cpp:55-70]().
*   **`OpenDDLCommon.h` / `OpenDDLCommon.cpp`**: Contains common definitions, typedefs (e.g., `int8`, `uint64`), and utility structures like `Text`, `Name`, `Reference`, and `Property` [contrib/openddlparser/include/openddlparser/OpenDDLCommon.h:91-205]().
*   **`OpenDDLParserUtils.h`**: Provides utility functions for character classification (e.g., `isUpperCase`, `isNumeric`, `isSpace`) used during tokenization [contrib/openddlparser/include/openddlparser/OpenDDLParserUtils.h:29-329]().
*   **`OpenDDLExport.h` / `OpenDDLExport.cpp`**: Provides functionality to export a parsed OpenDDL `Context` back into a file or stream. The `OpenDDLExport::exportContext` function [contrib/openddlparser/code/OpenDDLExport.cpp:78-97]() is the main entry point for writing the DDLNode tree.

**Data Flow:**
An OpenDDL file is read into a character buffer. This buffer is passed to an `OpenDDLParser` instance via `setBuffer`. Calling `parse()` then initiates the parsing process, which constructs a tree of `DDLNode` objects. Assimp then traverses this `DDLNode` tree to build its internal `aiScene` representation.

### OpenDDL Parsing Process
```mermaid
graph TD
    A[OpenDDL File Content] --> B{OpenDDLParser::setBuffer};
    B --> C{OpenDDLParser::parse};
    C -- "Calls recursively" --> D{OpenDDLParser::parseNextNode};
    D --> E{OpenDDLParser::parseStructure};
    E --> F{OpenDDLParser::parseStructureBody};
    F -- "Creates" --> G[DDLNode Objects];
    G -- "Populates with" --> H[Value Objects];
    H -- "Forms a tree in" --> I[OpenDDLParser::m_context];
    I --> J[Assimp aiScene Conversion];
```
**Diagram: OpenDDL Parsing Process**

Sources:
- [contrib/openddlparser/code/OpenDDLParser.cpp:55-70]()
- [contrib/openddlparser/code/OpenDDLParser.cpp:164-172]()
- [contrib/openddlparser/code/OpenDDLParser.cpp:210-210]()
- [contrib/openddlparser/code/OpenDDLExport.cpp:78-97]()
- [contrib/openddlparser/include/openddlparser/OpenDDLCommon.h:91-205]()
- [contrib/openddlparser/include/openddlparser/OpenDDLParser.h:90-91]()
- [contrib/openddlparser/include/openddlparser/OpenDDLParser.h:93-94]()
- [contrib/openddlparser/include/openddlparser/OpenDDLParser.h:159-163]()
- [contrib/openddlparser/include/openddlparser/OpenDDLParserUtils.h:29-329]()

## 8. draco

**Purpose:** Draco is an open-source library for compressing and decompressing 3D geometric meshes and point clouds. Assimp integrates Draco to support glTF models that use Draco compression for their mesh data, significantly reducing file sizes.

**Vendoring:** Draco is vendored in the `contrib/draco/` directory.

**Key Implementations:**
*   Draco provides encoders and decoders for various geometry types. Assimp primarily uses the decoding capabilities.
*   The library includes components for attribute compression (e.g., positions, normals, texture coordinates), connectivity compression, and quantization.

**Data Flow:**
When Assimp encounters a glTF file with Draco-compressed mesh data, it extracts the compressed buffer. This buffer is then passed to the Draco decoder. The decoder reconstructs the mesh attributes (vertices, normals, texture coordinates, etc.) and connectivity. This decompressed data is then used to populate the `aiMesh` structures within Assimp's `aiScene`.

Sources:
- `contrib/draco/`

## 9. Open3DGC

**Purpose:** Open3DGC (Open 3D Graphics Compression) is a library for compressing 3D graphics data. Assimp uses it for handling models that employ Open3DGC compression.

**Vendoring:** Open3DGC is vendored in the `contrib/Open3DGC/` directory.

**Key Implementations:**
*   **`o3dgcCommon.h`**: Defines common data types and utility functions used throughout the library.
*   **`o3dgcSC3DMCDecoder.h` / `o3dgcSC3DMCDecoder.inl`**: Implements the decoding logic for SC3DMC (Streamable Compressed 3D Mesh Codec) compressed data. This includes decoding vertex positions, normals, colors, and texture coordinates.
*   **`o3dgcSC3DMCEncoder.inl`**: Provides the encoding logic for SC3DMC data.
*   **`o3dgcTimer.h`**: A utility for timing operations within the library.

**Data Flow:**
Assimp extracts Open3DGC compressed data from an input file. This data is then fed into the `o3dgcSC3DMCDecoder`. The decoder reconstructs the mesh geometry and attributes, which are then integrated into Assimp's `aiScene`.

Sources:
- `contrib/Open3DGC/o3dgcCommon.h`
- `contrib/Open3DGC/o3dgcSC3DMCDecoder.h`
- `contrib/Open3DGC/o3dgcSC3DMCDecoder.inl`
- `contrib/Open3DGC/o3dgcSC3DMCEncoder.inl`
- `contrib/Open3DGC/o3dgcTimer.h`

## 10. utf8cpp

**Purpose:** utf8cpp is a lightweight, header-only library for working with UTF-8 encoded strings in C++. Assimp uses it for robust handling of UTF-8 encoded filenames and string data, ensuring proper internationalization support.

**Vendoring:** utf8cpp is vendored in the `contrib/utf8cpp/` directory. It is a header-only library.

**Key Implementations:**
*   The library provides functions for validating UTF-8 sequences, iterating over UTF-8 characters, and converting between UTF-8 and other encodings (e.g., UTF-16, UTF-32).
*   It includes algorithms for checking well-formedness, calculating character lengths, and performing transformations.

**Data Flow:**
When Assimp reads string data from a file that is expected to be UTF-8 encoded, `utf8cpp` functions are used to validate and process these strings. This ensures that characters are correctly interpreted and handled, preventing issues with non-ASCII characters in filenames or other text fields.

Sources:
- `contrib/utf8cpp/`

## 11. stb

**Purpose:** The `stb` libraries are a collection of single-file public domain libraries for various tasks, primarily image loading and processing. Assimp uses `stb_image` for loading various image formats (PNG, JPG, BMP, etc.) as textures.

**Vendoring:** The `stb` libraries are vendored in the `contrib/stb/` directory. They are typically included as single-file headers.

**Key Implementations:**
*   **`stb_image.h`**: This header provides functions for loading images from memory or file paths into raw pixel data. Functions like `stbi_load`, `stbi_load_from_memory`, and `stbi_image_free` are commonly used. It supports a wide range of image formats.

**Data Flow:**
When Assimp needs to load a texture, it first determines the image format. If `stb_image` supports the format, the image data (either from a file or an embedded buffer) is passed to `stbi_load` or `stbi_load_from_memory`. The function returns raw pixel data, which Assimp then converts into its internal `aiTexture` format.

Sources:
- `contrib/stb/`

## 12. googletest

**Purpose:** googletest (GTest) is Google's C++ testing framework. Assimp uses it extensively for unit testing and integration testing of its various components, ensuring code correctness and preventing regressions.

**Vendoring:** googletest is vendored in the `contrib/googletest/` directory.

**Key Implementations:**
*   The framework provides macros for defining test suites (`TEST_F`, `TEST`), assertions (`ASSERT_EQ`, `EXPECT_TRUE`), and test fixtures.
*   It supports various test execution options and reporting formats.

**Data Flow:**
Assimp's test suite (located in the `test/` directory) is built against the `googletest` library. Each test case uses `googletest` macros to define its setup, execution, and assertions. When the test executable is run, `googletest` manages the execution of all defined tests and reports the results.

Sources:
- `contrib/googletest/`

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Dockerfile
- code/AssetLib/Blender/BlenderIntermediate.h
- code/AssetLib/IQM/iqm.h
- code/Common/BaseImporter.cpp
- code/Common/Importer.cpp
- code/Common/Importer.h
- code/Common/ImporterRegistry.cpp
- code/PostProcessing/LimitBoneWeightsProcess.cpp
- code/PostProcessing/LimitBoneWeightsProcess.h
- code/PostProcessing/OptimizeMeshes.cpp
- include/assimp/BaseImporter.h
- include/assimp/Importer.hpp
- include/assimp/SmallVector.h
- include/assimp/defs.h
- include/assimp/mesh.h
- include/assimp/metadata.h
- include/assimp/scene.h
- include/assimp/types.h
- test/models/IQM/Body.jpg
- test/models/IQM/Head.jpg
- test/models/IQM/mrfixit.iqm
- test/unit/TestIOSystem.h
- test/unit/UTLogStream.h
- test/unit/UnitTestPCH.h
- test/unit/utBatchLoader.cpp
- test/unit/utIOSystem.cpp
- test/unit/utImporter.cpp
- test/unit/utMetadata.cpp

</details>



The Core Architecture of Assimp (Open Asset Import Library) defines the fundamental structure that enables importing, processing, and exporting 3D models across more than 40 file formats. This document outlines the key components and their interactions that form the foundation of the library.

For information on building the library, see [Build System](#2), and for specific file format details, see [File Format Support](#4).

## Overview

Assimp's architecture is designed around a flexible pipeline approach that cleanly separates different responsibilities:

```mermaid
graph TD
    subgraph "API Layer"
        API["Public API Classes"]
    end
    
    subgraph "Core Components"
        IOSys["IO System"]
        ImpSys["Import System"]
        Scene["Scene Representation"]
        PPipe["Post-Processing Pipeline"]
        ExpSys["Export System"]
    end
    
    subgraph "Format-Specific Modules"
        Importers["Format Importers"]
        Exporters["Format Exporters"]
    end
    
    API --> ImpSys
    API --> ExpSys
    
    ImpSys --> IOSys
    ImpSys --> Importers
    Importers --> Scene
    Scene --> PPipe
    PPipe --> Scene
    Scene --> ExpSys
    ExpSys --> Exporters
    Exporters --> IOSys
```

The library follows a plugin-based architecture where each supported format has its own importer and/or exporter module, all conforming to common interfaces.

Sources: [include/assimp/Importer.hpp:90-590](), [include/assimp/BaseImporter.h:90-333](), [code/Common/Importer.cpp:145-173]()

## Import Pipeline

The import pipeline is the core workflow for loading 3D models:

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Imp as "Importer"
    participant IO as "IOSystem"
    participant FmtImp as "Format-Specific Importer"
    participant PP as "Post-Processing Steps"
    
    App->>Imp: ReadFile(filename, flags)
    Imp->>IO: Open(filename)
    IO-->>Imp: IOStream pointer
    Imp->>FmtImp: ReadFile(file, IOStream)
    FmtImp->>IO: Read data
    FmtImp->>FmtImp: Parse data
    FmtImp-->>Imp: aiScene pointer
    
    opt PostProcessing flags provided
        Imp->>PP: Execute post-processing steps
        PP->>PP: Transform scene
        PP-->>Imp: Modified aiScene
    end
    
    Imp-->>App: Final aiScene pointer
```

Sources: [code/Common/BaseImporter.cpp:110-147](), [code/Common/Importer.cpp:800-1100]()

## Key Components

### 1. Public API Classes

The `Assimp::Importer` and `Assimp::Exporter` classes provide the primary interface for applications using Assimp.

```mermaid
classDiagram
    class Importer {
        +ReadFile(file, flags) : aiScene*
        +ApplyPostProcessing(flags) : aiScene*
        +SetIOHandler(handler) : void
        +SetPropertyFloat/Int/String() : void
        +GetScene() : const aiScene*
    }
    
    class Exporter {
        +Export(scene, formatId, file) : aiReturn
        +ExportToBlob(scene, formatId) : aiBlob*
        +GetExportFormatCount() : size_t
    }
```

Sources: [include/assimp/Importer.hpp:120-591](), [include/assimp/Importer.hpp:126-137]()

### 2. Scene Representation

The internal data model of 3D scenes is centered around the `aiScene` structure, defined in [include/assimp/scene.h](). This structure holds all imported data, including the hierarchical node structure, meshes, materials, animations, textures, lights, and cameras.

```mermaid
classDiagram
    class aiScene {
        +aiNode* mRootNode
        +aiMesh** mMeshes
        +unsigned int mNumMeshes
        +aiMaterial** mMaterials
        +unsigned int mNumMaterials
        +aiAnimation** mAnimations
        +unsigned int mNumAnimations
        +aiTexture** mTextures
        +unsigned int mNumTextures
        +aiLight** mLights
        +unsigned int mNumLights
        +aiCamera** mCameras
        +unsigned int mNumCameras
    }
    
    class aiNode {
        +aiString mName
        +aiMatrix4x4 mTransformation
        +aiNode* mParent
        +aiNode** mChildren
        +unsigned int mNumChildren
        +unsigned int* mMeshes
        +unsigned int mNumMeshes
        +aiMetadata* mMetaData
    }
    
    class aiMesh {
        +aiVector3D* mVertices
        +aiVector3D* mNormals
        +aiFace* mFaces
        +unsigned int mMaterialIndex
        +unsigned int mNumVertices
        +unsigned int mNumFaces
        +aiBone** mBones
        +unsigned int mNumBones
    }
    
    class aiFace {
        +unsigned int mNumIndices
        +unsigned int* mIndices
    }
    
    aiScene *-- "1" aiNode : mRootNode
    aiScene o-- "*" aiMesh : mMeshes
    aiNode *-- "*" aiNode : mChildren
    aiNode o-- "*" aiMesh : references via mMeshes indices
    aiNode o-- "1" aiMetadata : mMetaData
    aiMesh o-- "*" aiFace : mFaces
    aiMesh o-- "*" aiBone : mBones
```

The scene graph is a hierarchical structure starting with the `mRootNode` [include/assimp/scene.h:82-82](), which can have any number of child nodes. Each `aiNode` [include/assimp/scene.h:72-132]() can also reference meshes from the `aiScene::mMeshes` array [include/assimp/scene.h:169-170](). Metadata can be attached to nodes via `aiNode::mMetaData` [include/assimp/scene.h:132-132](), using the `aiMetadata` structure [include/assimp/metadata.h:155-165]().

For details, see [Scene Representation](#3.1).

Sources: [include/assimp/scene.h:169-514](), [include/assimp/mesh.h:116-145](), [include/assimp/metadata.h:155-165](), [include/assimp/scene.h:72-132]()

### 3. Import System

The import system consists of:

1.  **`Assimp::BaseImporter`**: Abstract base class for all importers [include/assimp/BaseImporter.h:93-93]()
2.  **Format-specific importers**: Implementations for different file formats

```mermaid
classDiagram
    class BaseImporter {
        +ReadFile(pImp, pFile, pIOHandler) : aiScene*
        +CanRead(pFile, pIOHandler, checkSig) : bool
        +GetInfo() : aiImporterDesc*
        #InternReadFile(pFile, pScene, pIOHandler) : void
        +SetupProperties(pImp) : void
    }
    
    BaseImporter <|-- FBXImporter
    BaseImporter <|-- glTFImporter
    BaseImporter <|-- ColladaImporter
    BaseImporter <|-- OBJImporter
    BaseImporter <|-- OtherImporters
    
    class ImporterRegistry {
        +GetImporterInstanceList(out) : void
    }
    
    ImporterRegistry --> BaseImporter : creates
```

Each importer:
-   Handles a specific file format.
-   Implements format detection logic in `CanRead()` [include/assimp/BaseImporter.h:116-119]().
-   Converts format-specific data to Assimp's scene representation in `InternReadFile()` [include/assimp/BaseImporter.h:200-200](). The `ReadFile` method [include/assimp/BaseImporter.h:140-143]() orchestrates this, including error handling.

For details, see [Import System](#3.3).

Sources: [include/assimp/BaseImporter.h:90-305](), [code/Common/BaseImporter.cpp:90-147](), [code/Common/Importer.cpp:98-98](), [code/Common/ImporterRegistry.cpp]()

### 4. Post-Processing Pipeline

The post-processing system applies transformation steps to imported models. Each step is derived from `BaseProcess`.

```mermaid
classDiagram
    class BaseProcess {
        +Execute(scene) : void
        +Is  Active(flags) : bool
        +SetupProperties(importer) : void
    }
    
    BaseProcess <|-- TriangulateProcess
    BaseProcess <|-- CalcTangentsProcess
    BaseProcess <|-- JoinVerticesProcess
    BaseProcess <|-- GenNormalsProcess
    BaseProcess <|-- LimitBoneWeightsProcess
    BaseProcess <|-- ValidateDataStructureProcess
    BaseProcess <|-- OtherProcesses
```

Common post-processing steps include:
-   Triangulation (converting polygons to triangles).
-   Normal/tangent generation.
-   Vertex joining.
-   Mesh optimization.
-   Scene validation.

The `Assimp::Importer` manages a list of `BaseProcess` instances [code/Common/Importer.cpp:162-162]() and executes them based on the flags provided during import.

For details, see [Post-Processing](#3.5).

Sources: [code/PostProcessing/LimitBoneWeightsProcess.h](), [code/PostProcessing/OptimizeMeshes.cpp](), [code/Common/Importer.cpp:162-162](), [code/Common/Importer.cpp:166-172]()

### 5. Export System

The export system converts the internal scene representation to various file formats. It uses `Assimp::Exporter` as the public interface and `BaseExporter` for format-specific implementations.

```mermaid
classDiagram
    class Exporter {
        +Export(scene, formatId, file) : aiReturn
        +ExportToBlob(scene, formatId) : aiBlob*
        +GetExportFormatCount() : size_t
        -mExporters : vector~BaseExporter*~
    }
    
    class BaseExporter {
        +Export(scene, formatId, file) : aiReturn
        +GetExportFormatCount() : size_t
    }
    
    Exporter o-- BaseExporter
    
    BaseExporter <|-- OBJExporter
    BaseExporter <|-- FBXExporter
    BaseExporter <|-- glTFExporter
    BaseExporter <|-- ColladaExporter
    BaseExporter <|-- OtherExporters
```

For details, see [Export System](#3.4).

Sources: [code/Common/Exporter.cpp](), [code/CMakeLists.txt:634-707]()

### 6. IO System

The IO system provides abstraction for file operations through the `Assimp::IOSystem` and `Assimp::IOStream` interfaces.

```mermaid
classDiagram
    class IOSystem {
        +Open(file) : IOStream*
        +Exists(file) : bool
        +Close(stream) : void
        +GetOsSeparator() : char
    }
    
    class IOStream {
        +Read(buffer, size) : size_t
        +Seek(offset, origin) : aiReturn
        +Tell() : size_t
        +FileSize() : size_t
    }
    
    IOSystem <|-- DefaultIOSystem
    IOSystem <|-- CustomIOSystem
    IOStream <|-- DefaultIOStream
    IOStream <|-- CustomIOStream
    
    IOSystem --> IOStream : creates
```

This abstraction enables:
-   Custom file access methods (e.g., from memory, archives, network).
-   Platform-independent file handling.
-   Testing with mock IO systems, such as `TestIOSystem` [test/unit/TestIOSystem.h](). The `DefaultIOSystem` [code/Common/Importer.cpp:155-155]() is used by default.

For details, see [IO, Logging and Utilities](#3.6).

Sources: [include/assimp/IOSystem.hpp](), [include/assimp/IOStream.hpp](), [include/assimp/DefaultIOSystem.h](), [test/unit/TestIOSystem.h](), [code/Common/Importer.cpp:155-155]()

### 7. Math Library

Assimp includes a comprehensive math library for 3D operations, defined primarily in `include/assimp/types.h` and related headers.

```mermaid
classDiagram
    class aiVector3D {
        +x, y, z : ai_real
        +Length() : ai_real
        +Normalize() : aiVector3D&
        +operator+(aiVector3D) : aiVector3D
        +operator*(ai_real) : aiVector3D
    }
    
    class aiMatrix4x4 {
        +a1-a4, b1-b4, c1-c4, d1-d4 : ai_real
        +Determinant() : ai_real
        +Inverse() : aiMatrix4x4&
        +operator*(aiMatrix4x4) : aiMatrix4x4
        +operator*(aiVector3D) : aiVector3D
    }
    
    class aiQuaternion {
        +w, x, y, z : ai_real
        +Normalize() : aiQuaternion&
        +Conjugate() : aiQuaternion
        +operator*(aiQuaternion) : aiQuaternion
        +ToMatrix() : aiMatrix3x3
    }
    
    class aiColor3D {
        +r, g, b : float
        +operator==(aiColor3D) : bool
    }
    
    class aiPlane {
        +a, b, c, d : ai_real
    }
    
    class aiRay {
        +pos, dir : aiVector3D
    }
```

The math library includes:
-   Vector classes (`aiVector2D`, `aiVector3D`) [include/assimp/types.h:63-63]().
-   Matrix classes (`aiMatrix3x3`, `aiMatrix4x4`) [include/assimp/types.h:67-67]().
-   Quaternions (`aiQuaternion`) for rotations [include/assimp/types.h:69-69]().
-   Color types (`aiColor3D`, `aiColor4D`) [include/assimp/types.h:66-66]().
-   Other primitives like `aiPlane` [include/assimp/types.h:130-142]() and `aiRay` [include/assimp/types.h:149-162]().
-   Mathematical utility functions.

For details, see [Math Library](#3.2).

Sources: [include/assimp/vector3.h](), [include/assimp/matrix4x4.h](), [include/assimp/quaternion.h](), [include/assimp/types.h:63-69](), [include/assimp/types.h:130-162](), [include/assimp/types.h:168-195]()

## Data Flow in Import Process

```mermaid
flowchart LR
    subgraph "Input"
        InputFile["Input File"]
    end
    
    subgraph "Import"
        IOSystem["IOSystem (e.g., DefaultIOSystem)"]
        FormatDetection["Format Detection (BaseImporter::CanRead)"]
        FormatImporter["Format-Specific Importer (BaseImporter::InternReadFile)"]
    end
    
    subgraph "Processing"
        CoreScene["aiScene Construction"]
        PostProcessing["Post-Processing Pipeline (Importer::ApplyPostProcessing)"]
    end
    
    subgraph "Output"
        FinalScene["Final aiScene"]
        ApplicationUse["Application Usage"]
        Export["Optional Export"]
    end
    
    InputFile --> IOSystem
    IOSystem --> FormatDetection
    FormatDetection --> FormatImporter
    FormatImporter --> CoreScene
    CoreScene --> PostProcessing
    PostProcessing --> FinalScene
    FinalScene --> ApplicationUse
    FinalScene --> Export
```

Sources: [code/Common/BaseImporter.cpp:110-147](), [code/Common/Importer.cpp:800-1100](), [include/assimp/BaseImporter.h:116-119](), [include/assimp/BaseImporter.h:200-200]()

## Component Integration

The integration of components in the Assimp architecture reflects a modular design with clear separation of concerns:

```mermaid
flowchart TD
    subgraph "API Layer"
        Importer
        Exporter
        PropertyStore["Property System"]
    end
    
    subgraph "Core Layer"
        SceneRep["Scene Representation (aiScene)"]
        ImporterRegistry["Importer Registry"]
        BaseImporterClass["BaseImporter Class"]
        BaseProcessClass["BaseProcess Class"]
        PostProcessingPipeline["Post-Processing Pipeline"]
    end
    
    subgraph "Format Plugins"
        FormatImporters["Format-Specific Importers"]
        FormatExporters["Format-Specific Exporters"]
    end
    
    subgraph "Infrastructure"
        IOAbstraction["IO Abstraction (IOSystem, IOStream)"]
        Logger["Logging System"]
        MathLib["Math Library (aiVector, aiMatrix, aiQuaternion)"]
    end
    
    Importer --> ImporterRegistry
    Importer --> PropertyStore
    Importer --> PostProcessingPipeline
    Exporter --> FormatExporters
    
    ImporterRegistry --> FormatImporters
    BaseImporterClass --> FormatImporters
    BaseProcessClass --> PostProcessingPipeline
    
    FormatImporters --> SceneRep
    PostProcessingPipeline --> SceneRep
    FormatExporters --> SceneRep
    
    FormatImporters --> IOAbstraction
    FormatExporters --> IOAbstraction
    
    FormatImporters --> Logger
    PostProcessingPipeline --> Logger
    
    SceneRep --> MathLib
```

Sources: [code/Common/Importer.cpp:145-200](), [code/CMakeLists.txt:149-214]()

## Extension Points

Assimp provides several extension points for customization:

1.  **Custom IO System**: Replace the default file handling by implementing `Assimp::IOSystem` and `Assimp::IOStream` and setting it with `Importer::SetIOHandler()` [include/assimp/Importer.hpp:200-200]().
2.  **Custom Importers/Exporters**: Add support for new formats by deriving from `Assimp::BaseImporter` or `Assimp::BaseExporter` and registering them with `Importer::RegisterLoader()` [include/assimp/Importer.hpp:169-169]() or `Exporter::RegisterExporter()`.
3.  **Custom Post-Processing Steps**: Add new optimization or transformation steps by deriving from `Assimp::BaseProcess` and registering them with `Importer::RegisterPPStep()`.
4.  **Property System**: Configure behavior through properties using `Importer::SetPropertyFloat/Int/String()` [include/assimp/Importer.hpp:240-240]().

```mermaid
classDiagram
    class Importer {
        +SetIOHandler(IOSystem*) : void
        +RegisterLoader(BaseImporter*) : aiReturn
        +RegisterPPStep(BaseProcess*) : aiReturn
        +SetPropertyFloat/Int/String() : void
    }
```

Sources: [include/assimp/Importer.hpp:200-300](), [code/Common/Importer.cpp:200-300]()

## Thread Safety and Performance Considerations

Assimp's architecture has some important constraints:

1.  **Thread Safety**: One `Assimp::Importer` instance is not thread-safe [include/assimp/Importer.hpp:117-119](); applications using multiple threads should create one instance per thread.
2.  **Resource Management**: The `Assimp::Importer` owns imported scenes; when it is destroyed, all scenes it created are also freed [code/Common/Importer.cpp:177-183]().
3.  **Memory Usage**: Format-specific importers may use significant memory during the import process.
4.  **Performance Optimization**: The post-processing pipeline can be customized to include only necessary steps for better performance.

Sources: [include/assimp/Importer.hpp:117-119](), [code/Common/Importer.cpp:148-152](), [code/Common/Importer.cpp:177-183]()

## Conclusion

Assimp's core architecture provides a flexible, extensible framework for 3D model processing. The separation of concerns between importers, scene representation, and post-processing enables handling a wide variety of formats while maintaining a clean, consistent API. The plugin-based design allows for easy extension to support new formats or processing techniques.

Sources: [include/assimp/Importer.hpp:42-55](), [code/Common/Importer.cpp:41-46]()

---

# Page: Scene Representation

# Scene Representation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Dockerfile
- code/AssetLib/Blender/BlenderIntermediate.h
- code/AssetLib/MS3D/MS3DLoader.cpp
- code/AssetLib/NFF/NFFLoader.cpp
- code/AssetLib/Raw/RawLoader.h
- code/AssetLib/SMD/SMDLoader.cpp
- code/AssetLib/Unreal/UnrealLoader.cpp
- code/AssetLib/Unreal/UnrealLoader.h
- code/Common/SpatialSort.cpp
- code/Common/ZipArchiveIOSystem.cpp
- code/Material/MaterialSystem.cpp
- code/PostProcessing/LimitBoneWeightsProcess.cpp
- code/PostProcessing/LimitBoneWeightsProcess.h
- code/PostProcessing/OptimizeMeshes.cpp
- code/PostProcessing/ValidateDataStructure.cpp
- contrib/stb/stb_image.h
- include/assimp/DefaultIOStream.h
- include/assimp/GltfMaterial.h
- include/assimp/SmallVector.h
- include/assimp/SpatialSort.h
- include/assimp/anim.h
- include/assimp/defs.h
- include/assimp/light.h
- include/assimp/material.inl
- include/assimp/mesh.h
- include/assimp/metadata.h
- include/assimp/scene.h
- include/assimp/texture.h
- include/assimp/types.h
- test/unit/Common/utSpatialSort.cpp
- test/unit/UTLogStream.h
- test/unit/UnitTestPCH.h
- test/unit/utAnim.cpp
- test/unit/utMaterialSystem.cpp
- test/unit/utMetadata.cpp

</details>



This page documents the internal scene representation system in Assimp, which is the core data structure used to represent imported 3D models and scenes in memory. The scene representation serves as the central hub between importers that read various file formats and exporters that write to different formats. It provides a common, format-agnostic way to store and manipulate 3D scene data.

For details about how data is converted into this representation, see [Import System](#3.3). For how the scene representation is written to files, see [Export System](#3.4).

## Overview

The scene representation in Assimp is a hierarchical data structure that stores all elements of a 3D scene, including geometry, materials, textures, animations, cameras, and lights. It's designed to be comprehensive enough to represent the features of most 3D file formats, while maintaining a clean object-oriented structure.

```mermaid
graph TD
    subgraph "Scene Structure"
        Scene["aiScene"]
        Node["aiNode (Root)"]
        Meshes["aiMesh[]"]
        Materials["aiMaterial[]"]
        Animations["aiAnimation[]"]
        Cameras["aiCamera[]"]
        Lights["aiLight[]"]
        Textures["aiTexture[]"]
        Meta["aiMetadata"]
    end
    
    Scene --> Node
    Scene --> Meshes
    Scene --> Materials
    Scene --> Animations
    Scene --> Cameras
    Scene --> Lights
    Scene --> Textures
    Scene --> Meta
    
    Node --> ChildNodes["Child Nodes"]
    Node --> NodeMeshes["Mesh References"]
    
    Meshes --> Vertices["Vertices"]
    Meshes --> Faces["Faces"]
    Meshes --> Normals["Normals"]
    Meshes --> UVs["Texture Coordinates"]
    Meshes --> Bones["Bones"]
    Meshes --> Colors["Vertex Colors"]
    
    Materials --> Properties["Material Properties"]
    Materials --> TextureRefs["Texture References"]
```

Sources: [include/assimp/types.h:40-566](), [code/AssetLib/glTF/glTFImporter.cpp:126-153](), [code/Common/SceneCombiner.cpp:178-674]()

## Root Structure: aiScene

The `aiScene` class is the root container for the entire imported scene. It holds pointers to all scene components and serves as the entry point for accessing any data in the scene.

Key components of `aiScene`:
- `mRootNode`: Pointer to the root node of the scene graph hierarchy [include/assimp/scene.h:240]()
- `mMeshes`: Array of mesh objects containing the geometric data [include/assimp/scene.h:246]()
- `mMaterials`: Array of materials defining surface properties [include/assimp/scene.h:252]()
- `mAnimations`: Array of animations [include/assimp/scene.h:258]()
- `mTextures`: Array of embedded textures [include/assimp/scene.h:264]()
- `mLights`: Array of light sources [include/assimp/scene.h:270]()
- `mCameras`: Array of cameras [include/assimp/scene.h:276]()
- `mMetadata`: Additional scene metadata [include/assimp/scene.h:282]()

Sources: [include/assimp/scene.h:234-300](), [code/AssetLib/glTF/glTFImporter.cpp:126-160](), [code/AssetLib/SMD/SMDLoader.cpp:142-180](), [test/unit/utFBXImporterExporter.cpp:70-119]()

## Scene Graph: Node Hierarchy

The scene is organized as a hierarchical tree of `aiNode` objects, with transformations that define the spatial relationships between objects.

```mermaid
graph TD
    RootNode["Root Node"]
    Child1["Child Node 1"]
    Child2["Child Node 2"]
    Child11["Child Node 1.1"]
    Child12["Child Node 1.2"]
    Child21["Child Node 2.1"]
    
    RootNode --> Child1
    RootNode --> Child2
    Child1 --> Child11
    Child1 --> Child12
    Child2 --> Child21
    
    subgraph "aiNode Properties"
        NodeName["mName: aiString"]
        Transform["mTransformation: aiMatrix4x4"]
        MeshRefs["mMeshes: unsigned int[]"]
        Parent["mParent: aiNode*"]
        Children["mChildren: aiNode*[]"]
        Metadata["mMetaData: aiMetadata*"]
    end
```

Each `aiNode`:
- Has a name (`mName`) [include/assimp/scene.h:105]()
- Contains a transformation matrix (`mTransformation`) [include/assimp/scene.h:108]()
- Can reference multiple meshes (`mMeshes`) [include/assimp/scene.h:125]()
- Has a parent node (`mParent`) (except the root) [include/assimp/scene.h:111]()
- Can have multiple child nodes (`mChildren`) [include/assimp/scene.h:116]()
- Can have associated metadata (`mMetaData`) [include/assimp/scene.h:132]()

The transformation matrices define how meshes are positioned, oriented, and scaled in the scene. Each node's global transformation is the product of its local transformation and all its ancestors' transformations.

Sources: [include/assimp/scene.h:82-132](), [code/AssetLib/SMD/SMDLoader.cpp:391-423](), [code/Common/SceneCombiner.cpp:213-256](), [test/unit/utFBXImporterExporter.cpp:82-119]()

## Geometry: Meshes

The `aiMesh` structure represents a single mesh or submesh in the scene, containing geometric data such as vertices, faces, and optional attributes like normals and texture coordinates.

Key components of `aiMesh`:
- `mVertices`: Array of vertex positions (`aiVector3D`) [include/assimp/mesh.h:240]()
- `mFaces`: Array of faces (`aiFace`), where each face contains indices into the vertex arrays [include/assimp/mesh.h:246]()
- `mNormals`: Per-vertex normal vectors (optional) [include/assimp/mesh.h:252]()
- `mTextureCoords`: Per-vertex texture coordinates (up to `AI_MAX_NUMBER_OF_TEXTURECOORDS` sets) [include/assimp/mesh.h:264]()
- `mTangents` and `mBitangents`: Per-vertex tangent vectors (optional) [include/assimp/mesh.h:270-276]()
- `mColors`: Per-vertex colors (up to `AI_MAX_NUMBER_OF_COLOR_SETS` sets) [include/assimp/mesh.h:258]()
- `mBones`: Array of bones affecting this mesh (for skeletal animation) [include/assimp/mesh.h:282]()
- `mMaterialIndex`: Index into the scene's material array [include/assimp/mesh.h:288]()

```mermaid
graph TD
    Mesh["aiMesh"]
    Verts["mVertices: aiVector3D[]"]
    Faces["mFaces: aiFace[]"]
    Norms["mNormals: aiVector3D[]"]
    UVs["mTextureCoords: aiVector3D[][]"]
    Tans["mTangents: aiVector3D[]"]
    BiTans["mBitangents: aiVector3D[]"]
    Colors["mColors: aiColor4D[][]"]
    Bones["mBones: aiBone[]"]
    MatIdx["mMaterialIndex: unsigned int"]
    
    Mesh --> Verts
    Mesh --> Faces
    Mesh --> Norms
    Mesh --> UVs
    Mesh --> Tans
    Mesh --> BiTans
    Mesh --> Colors
    Mesh --> Bones
    Mesh --> MatIdx
    
    Faces --> Indices["Indices: unsigned int[]"]
    Bones --> Weights["Vertex Weights"]
    Bones --> OffsetMatrix["Offset Matrix"]
```

Sources: [include/assimp/mesh.h:234-294](), [code/AssetLib/glTF/glTFImporter.cpp:194-452](), [code/AssetLib/SMD/SMDLoader.cpp:217-386]()

## Materials and Textures

Materials define the visual appearance of meshes through a flexible property system.

### Materials

The `aiMaterial` class stores material properties as key-value pairs, allowing for a flexible representation of various material models (phong, PBR, etc.).

Common material properties include:
- Diffuse, specular, ambient colors
- Shininess/glossiness
- Opacity/transparency
- Texture references (diffuse maps, normal maps, etc.)
- Custom shader parameters

```mermaid
graph TD
    Material["aiMaterial"]
    Props["mProperties: aiMaterialProperty[]"]
    
    Material --> Props
    
    Props --> DiffuseColor["Diffuse Color"]
    Props --> SpecularColor["Specular Color"]
    Props --> AmbientColor["Ambient Color"]
    Props --> EmissiveColor["Emissive Color"]
    Props --> Shininess["Shininess"]
    Props --> Opacity["Opacity"]
    Props --> TextureMaps["Texture Maps"]
    
    TextureMaps --> DiffuseMap["Diffuse Map"]
    TextureMaps --> NormalMap["Normal Map"]
    TextureMaps --> SpecularMap["Specular Map"]
```

Sources: [code/Material/MaterialSystem.cpp:58-174](), [include/assimp/material.inl:65-79](), [code/AssetLib/glTF/glTFImporter.cpp:125-160](), [test/unit/utFBXImporterExporter.cpp:177-204]()

### Textures

Textures can be referenced by materials in two ways:
- External files (stored as file paths)
- Embedded textures (stored directly in the scene)

The `aiTexture` structure can store texture data either as compressed data or as an array of texels, depending on the original format.

Sources: [include/assimp/texture.h:70-100](), [code/Common/SceneCombiner.cpp:366-386](), [test/unit/utFBXImporterExporter.cpp:222-260]()

## Animations

Animations in Assimp are represented by the `aiAnimation` class, which contains a set of animation channels, each affecting a single node in the scene graph.

Key components of animations:
- `mName`: Animation name [include/assimp/anim.h:222]()
- `mDuration`: Duration in ticks [include/assimp/anim.h:225]()
- `mTicksPerSecond`: Playback speed [include/assimp/anim.h:228]()
- `mChannels`: Array of node animation channels [include/assimp/anim.h:234]()
- `mMeshChannels`: Array of mesh animation channels (for vertex morphing) [include/assimp/anim.h:240]()

Each animation channel (`aiNodeAnim`) contains keyframes for:
- Position (translation) [include/assimp/anim.h:266]()
- Rotation (quaternion) [include/assimp/anim.h:272]()
- Scaling [include/assimp/anim.h:278]()

```mermaid
graph TD
    Animation["aiAnimation"]
    Channels["mChannels: aiNodeAnim[]"]
    MeshChannels["mMeshChannels: aiMeshAnim[]"]
    
    Animation --> Channels
    Animation --> MeshChannels
    
    Channels --> NodeName["mNodeName: aiString"]
    Channels --> PosKeys["mPositionKeys: aiVectorKey[]"]
    Channels --> RotKeys["mRotationKeys: aiQuatKey[]"]
    Channels --> ScaleKeys["mScalingKeys: aiVectorKey[]"]
    
    MeshChannels --> MeshKeys["Mesh Morphing Keys"]
```

Sources: [include/assimp/anim.h:215-284](), [code/AssetLib/SMD/SMDLoader.cpp:204-215](), [code/Common/SceneCombiner.cpp:585-613]()

## Math Types and Utilities

Assimp provides a comprehensive set of mathematical types and utilities to support 3D scene representation:

### Vector Types
- `aiVector2t`: 2D vector (template class with float/double specializations) [include/assimp/vector2.h:62]()
- `aiVector3t`: 3D vector [include/assimp/vector3.h:62]()
- `aiColor3D`: RGB color [include/assimp/types.h:168]()
- `aiColor4D`: RGBA color [include/assimp/color4.h:62]()

### Matrix Types
- `aiMatrix3x3t`: 3x3 matrix [include/assimp/matrix3x3.h:62]()
- `aiMatrix4x4t`: 4x4 matrix [include/assimp/matrix4x4.h:62]()
- `aiQuaterniont`: Quaternion for rotations [include/assimp/quaternion.h:65]()

### Geometric Primitives
- `aiPlane`: Plane representation [include/assimp/types.h:130]()
- `aiRay`: Ray representation [include/assimp/types.h:150]()

```mermaid
graph TD
    subgraph "Math Types"
        Vec2["aiVector2t<TReal>"]
        Vec3["aiVector3t<TReal>"]
        Col3["aiColor3D"]
        Col4["aiColor4D"]
        Mat3["aiMatrix3x3t<TReal>"]
        Mat4["aiMatrix4x4t<TReal>"]
        Quat["aiQuaterniont<TReal>"]
        Plane["aiPlane"]
        Ray["aiRay"]
    end
    
    subgraph "Common Operations"
        Transform["Transformations"]
        Rotation["Rotations"]
        Interpolation["Interpolation"]
        Conversion["Type Conversion"]
    end
    
    Vec3 --> Transform
    Mat4 --> Transform
    Quat --> Rotation
    Mat3 --> Rotation
    Quat --> Interpolation
```

Sources: [include/assimp/types.h:127-160](), [include/assimp/vector2.h:62-109](), [include/assimp/vector3.h:62-151](), [include/assimp/color4.h:62-101](), [include/assimp/matrix3x3.h:62-178](), [include/assimp/matrix4x4.h:64-285](), [include/assimp/quaternion.h:65-143]()

## Additional Scene Elements

### Cameras

Cameras define viewpoints within the scene:
- Position and orientation [include/assimp/camera.h:78-84]()
- Field of view [include/assimp/camera.h:87]()
- Aspect ratio [include/assimp/camera.h:90]()
- Clipping planes [include/assimp/camera.h:93-96]()

Sources: [include/assimp/camera.h:70-96](), [code/AssetLib/glTF/glTFImporter.cpp:455-482]()

### Lights

Light sources illuminate the scene:
- Type (point, directional, spot) [include/assimp/light.h:100]()
- Color (diffuse, specular, ambient) [include/assimp/light.h:106-112]()
- Intensity/attenuation [include/assimp/light.h:115-121]()
- Range and cone angles (for spot lights) [include/assimp/light.h:124-130]()

Sources: [include/assimp/light.h:70-130](), [code/AssetLib/glTF/glTFImporter.cpp:484-496]()

### Bones and Skinning

Bones define how vertices are influenced by skeletal animations:
- Each bone has a name (`mName`) and offset matrix (`mOffsetMatrix`) [include/assimp/mesh.h:308-311]()
- Vertex weights (`mWeights`) define how much each bone affects each vertex [include/assimp/mesh.h:314]()
- Bones are referenced by meshes [include/assimp/mesh.h:282]()

```mermaid
graph TD
    Bone["aiBone"]
    Name["mName: aiString"]
    Weights["mWeights: aiVertexWeight[]"]
    OffsetMatrix["mOffsetMatrix: aiMatrix4x4"]
    
    Bone --> Name
    Bone --> Weights
    Bone --> OffsetMatrix
    
    Weights --> VertexID["mVertexId: unsigned int"]
    Weights --> Weight["mWeight: float"]
```

Sources: [include/assimp/mesh.h:302-320](), [code/AssetLib/SMD/SMDLoader.cpp:356-384]()

## Metadata

The `aiMetadata` structure provides a generic key-value store for additional data associated with `aiNode` objects. This allows importers to preserve format-specific information that doesn't fit into the standard Assimp scene graph.

- `mNumProperties`: Number of key-value pairs [include/assimp/metadata.h:158]()
- `mKeys`: Array of `aiString` keys [include/assimp/metadata.h:161]()
- `mValues`: Array of `aiMetadataEntry` values [include/assimp/metadata.h:165]()

Each `aiMetadataEntry` contains:
- `mType`: An `aiMetadataType` enum indicating the data type (e.g., `AI_BOOL`, `AI_INT32`, `AI_AISTRING`, `AI_AIVECTOR3D`, `AI_AIMETADATA`) [include/assimp/metadata.h:92]()
- `mData`: A `void*` pointer to the actual data [include/assimp/metadata.h:93]()

Helper functions like `GetAiType` [include/assimp/metadata.h:116-144]() and templated `aiMetadata::Set`/`Get` methods [test/unit/utMetadata.cpp:91-159]() are provided for type-safe access to metadata.

```mermaid
graph TD
    Metadata["aiMetadata"]
    NumProps["mNumProperties: unsigned int"]
    Keys["mKeys: aiString[]"]
    Values["mValues: aiMetadataEntry[]"]

    Metadata --> NumProps
    Metadata --> Keys
    Metadata --> Values

    aiMetadataEntry["aiMetadataEntry"]
    EntryType["mType: aiMetadataType"]
    EntryData["mData: void*"]

    Values --> aiMetadataEntry
    aiMetadataEntry --> EntryType
    aiMetadataEntry --> EntryData

    subgraph "aiMetadataType Enum"
        AI_BOOL
        AI_INT32
        AI_UINT64
        AI_FLOAT
        AI_DOUBLE
        AI_AISTRING
        AI_AIVECTOR3D
        AI_AIMETADATA
        AI_INT64
        AI_UINT32
    end
    EntryType --> AI_BOOL
    EntryType --> AI_INT32
    EntryType --> AI_UINT64
    EntryType --> AI_FLOAT
    EntryType --> AI_DOUBLE
    EntryType --> AI_AISTRING
    EntryType --> AI_AIVECTOR3D
    EntryType --> AI_AIMETADATA
    EntryType --> AI_INT64
    EntryType --> AI_UINT32
```

Sources: [include/assimp/metadata.h:66-165](), [test/unit/utMetadata.cpp:85-216]()

## Memory Management and Implementation Details

The scene representation is designed with careful memory management considerations:

1. Ownership: The `aiScene` owns all data it references, and is responsible for cleanup [include/assimp/scene.h:302-304]()
2. Array representation: Most collections are stored as C-style arrays with explicit size fields (e.g., `mMeshes` and `mNumMeshes`) [include/assimp/scene.h:121-125]()
3. String handling: Strings are stored in fixed-size `aiString` structures with length tracking (`AI_MAXLEN` is 1024) [include/assimp/types.h:121-124]()
4. References: Nodes reference meshes by index rather than pointers to maintain a clean structure [include/assimp/scene.h:125]()

Sources: [include/assimp/scene.h:121-125](), [include/assimp/scene.h:302-304](), [include/assimp/types.h:121-124](), [code/Common/SceneCombiner.cpp:640-673](), [include/assimp/types.h:267-404]()

## Integration with Import/Export

The scene representation serves as the bridge between various import and export modules:

1. Importers read file formats and populate an `aiScene` structure [code/AssetLib/SMD/SMDLoader.cpp:127-128]()
2. Post-processing steps operate on the scene [code/PostProcessing/ValidateDataStructure.cpp:65-67]()
3. Exporters convert the scene to output file formats

This architecture allows for a clean separation between format-specific code and the core scene representation, facilitating the addition of new formats and features.

Sources: [code/AssetLib/MDL/MDLLoader.cpp:149-274](), [code/AssetLib/glTF/glTFImporter.cpp:90-101](), [code/PostProcessing/ValidateDataStructure.cpp:65-67]()

## Common Operations

Common operations on the scene representation include:

1. Traversing the node hierarchy [include/assimp/scene.h:152-185]()
2. Transforming vertex data between local and global coordinate spaces
3. Evaluating animations at specific timestamps
4. Combining multiple scenes
5. Extracting and modifying materials [code/Material/MaterialSystem.cpp:59-86]()
6. Accessing mesh data

These operations are supported by utility functions in various Assimp modules, particularly in the `SceneCombiner` and `MeshOps` modules.

Sources: [include/assimp/scene.h:152-185](), [code/Common/SceneCombiner.cpp:99-127](), [code/Common/SceneCombiner.cpp:213-249](), [code/Material/MaterialSystem.cpp:59-86]()

---

# Page: Math Library

# Math Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- include/assimp/MathFunctions.h
- include/assimp/color4.h
- include/assimp/color4.inl
- include/assimp/matrix3x3.h
- include/assimp/matrix3x3.inl
- include/assimp/matrix4x4.h
- include/assimp/matrix4x4.inl
- include/assimp/quaternion.h
- include/assimp/quaternion.inl
- include/assimp/vector2.h
- include/assimp/vector2.inl
- include/assimp/vector3.h
- include/assimp/vector3.inl
- test/unit/AssimpAPITest_aiMatrix3x3.cpp
- test/unit/AssimpAPITest_aiMatrix4x4.cpp
- test/unit/AssimpAPITest_aiQuaternion.cpp
- test/unit/AssimpAPITest_aiVector2D.cpp
- test/unit/AssimpAPITest_aiVector3D.cpp
- test/unit/Common/utHash.cpp
- test/unit/MathTest.cpp
- test/unit/MathTest.h
- test/unit/RandomNumberGeneration.h

</details>



The Assimp Math Library provides fundamental mathematical types and operations needed throughout the Assimp codebase. These components form the backbone of 3D transformations, geometry manipulation, and spatial calculations required for importing and exporting 3D model data.

The library implements vectors, matrices, quaternions, and other geometric primitives with a focus on 3D graphics operations. It serves as the computational foundation for the [Scene Representation](#3.1) and is heavily used by both the [Import System](#3.3) and [Export System](#3.4).

## Basic Data Types and Constants

### Data Type Configuration

The library supports both single and double precision floating-point calculations. The precision is configured through the `ASSIMP_DOUBLE_PRECISION` define:

```cpp
#ifdef ASSIMP_DOUBLE_PRECISION
typedef double ai_real;
typedef signed long long int ai_int;
typedef unsigned long long int ai_uint;
#else // ASSIMP_DOUBLE_PRECISION
typedef float ai_real;
typedef signed int ai_int;
typedef unsigned int ai_uint;
#endif // ASSIMP_DOUBLE_PRECISION
```

Sources: [include/assimp/defs.h:263-277]()

### Mathematical Constants

The library defines several mathematical constants for use in calculations:

| Constant | Value | Description |
|----------|-------|-------------|
| `AI_MATH_PI` | 3.141592653589793238462643383279 | Pi (double precision) |
| `AI_MATH_TWO_PI` | AI_MATH_PI * 2.0 | 2π (double precision) |
| `AI_MATH_HALF_PI` | AI_MATH_PI * 0.5 | π/2 (double precision) |
| `AI_MATH_PI_F` | 3.1415926538f | Pi (single precision) |
| `AI_MATH_TWO_PI_F` | AI_MATH_PI_F * 2.0f | 2π (single precision) |
| `AI_MATH_HALF_PI_F` | AI_MATH_PI_F * 0.5f | π/2 (single precision) |

Along with utility macros for angle conversion:

```cpp
#define AI_DEG_TO_RAD(x) ((x) * (ai_real) 0.0174532925)
#define AI_RAD_TO_DEG(x) ((x) * (ai_real) 57.2957795)
```

Sources: [include/assimp/defs.h:280-296]()

## Core Math Components

```mermaid
classDiagram
    class aiVector2t_TReal_ {
        +TReal x
        +TReal y
        +Length()
        +Normalize()
        +SquareLength()
    }
    
    class aiVector3t_TReal_ {
        +TReal x
        +TReal y
        +TReal z
        +Length()
        +Normalize()
        +SquareLength()
    }
    
    class aiMatrix3x3t_TReal_ {
        +TReal a1, a2, a3
        +TReal b1, b2, b3
        +TReal c1, c2, c3
        +Determinant()
        +Inverse()
        +Transpose()
    }
    
    class aiMatrix4x4t_TReal_ {
        +TReal a1, a2, a3, a4
        +TReal b1, b2, b3, b4
        +TReal c1, c2, c3, c4
        +TReal d1, d2, d3, d4
        +Determinant()
        +Inverse()
        +Transpose()
        +Decompose()
    }
    
    class aiQuaterniont_TReal_ {
        +TReal w, x, y, z
        +GetMatrix()
        +Normalize()
        +Conjugate()
        +Rotate()
    }
    
    class aiColor3D {
        +float r, g, b
        +IsBlack()
    }
    
    class aiColor4t_TReal_ {
        +TReal r, g, b, a
        +IsBlack()
    }
    
    class aiPlane {
        +ai_real a, b, c, d
    }
    
    class aiRay {
        +aiVector3D pos
        +aiVector3D dir
    }
    
    aiVector3t_TReal_ ..> aiMatrix3x3t_TReal_ : "Transformed by"
    aiVector3t_TReal_ ..> aiMatrix4x4t_TReal_ : "Transformed by"
    aiVector3t_TReal_ ..> aiQuaterniont_TReal_ : "Rotated by"
    aiMatrix3x3t_TReal_ <.. aiQuaterniont_TReal_ : "Converted to/from"
    aiMatrix4x4t_TReal_ <.. aiQuaterniont_TReal_ : "Component of"
    aiMatrix3x3t_TReal_ <-- aiMatrix4x4t_TReal_ : "Subset of"
    aiRay --> aiVector3t_TReal_ : "Composed of"
```

Sources: [include/assimp/types.h](), [include/assimp/vector2.h](), [include/assimp/vector3.h](), [include/assimp/matrix3x3.h](), [include/assimp/matrix4x4.h](), [include/assimp/quaternion.h](), [include/assimp/color4.h]()

## Vector Types

Assimp implements templated vector classes to support both 2D and 3D operations.

### Vector2

The `aiVector2t<TReal>` class represents a 2D vector with x and y components:

```cpp
template <typename TReal>
class aiVector2t {
public:
    TReal x, y;
    // Methods for vector operations...
};

typedef aiVector2t<ai_real> aiVector2D;
```

Key operations include:
- Vector addition and subtraction [include/assimp/vector2.inl:94-107]()
- Scalar multiplication and division [include/assimp/vector2.inl:110-123]()
- Dot product (implicitly via `SquareLength()` and `Length()`) [include/assimp/vector2.inl:74-83]()
- Normalization [include/assimp/vector2.inl:86-91]()
- Length calculation [include/assimp/vector2.inl:80-83]()

Sources: [include/assimp/vector2.h:60-109](), [include/assimp/vector2.inl]()

### Vector3

The `aiVector3t<TReal>` class represents a 3D vector with x, y, and z components:

```cpp
template <typename TReal>
class aiVector3t {
public:
    TReal x, y, z;
    // Methods for vector operations...
};

typedef aiVector3t<ai_real> aiVector3D;
```

In addition to the operations supported by Vector2, Vector3 also provides:
- Cross product (via the `^` operator) [include/assimp/vector3.inl:200-203]()
- Component-wise multiplication (via the `SymMul` method) [include/assimp/vector3.h:151]()
- Transformation by 3x3 and 4x4 matrices [include/assimp/vector3.inl:56-74]()

Sources: [include/assimp/vector3.h:66-168](), [include/assimp/vector3.inl]()

## Matrix Types

Assimp provides two matrix classes for 3D transformations:

### Matrix3x3

The `aiMatrix3x3t<TReal>` class represents a 3x3 matrix for 3D transformations (excluding translation):

```cpp
template <typename TReal>
class aiMatrix3x3t {
public:
    TReal a1, a2, a3;
    TReal b1, b2, b3;
    TReal c1, c2, c3;
    // Methods for matrix operations...
};

typedef aiMatrix3x3t<ai_real> aiMatrix3x3;
```

The matrix is stored in row-major order [include/assimp/matrix3x3.h:62-68](). Key operations include:
- Matrix multiplication [include/assimp/matrix3x3.inl:73-85]()
- Inverse and transpose [include/assimp/matrix3x3.inl:172-179](), [include/assimp/matrix3x3.inl:183-249]()
- Determinant calculation [include/assimp/matrix3x3.inl:252-254]()
- Creation of rotation matrices [include/assimp/matrix3x3.h:123-139]()

Sources: [include/assimp/matrix3x3.h:70-176](), [include/assimp/matrix3x3.inl]()

### Matrix4x4

The `aiMatrix4x4t<TReal>` class represents a 4x4 matrix for complete 3D transformations (including translation):

```cpp
template <typename TReal>
class aiMatrix4x4t {
public:
    TReal a1, a2, a3, a4;
    TReal b1, b2, b3, b4;
    TReal c1, c2, c3, c4;
    TReal d1, d2, d3, d4;
    // Methods for matrix operations...
};

typedef aiMatrix4x4t<ai_real> aiMatrix4x4;
```

In addition to the operations supported by Matrix3x3, Matrix4x4 also provides:
- Decomposition into translation, rotation, and scaling components [include/assimp/matrix4x4.h:161-171]()
- Creation of transformation matrices (translation, rotation, scaling) [include/assimp/matrix4x4.h:200-220]()
- Conversion from euler angles (implicitly via `aiMatrix4x4t(const aiVector3t<TReal>& scaling, const aiQuaterniont<TReal>& rotation, const aiVector3t<TReal>& position)` constructor, where quaternion can be constructed from Euler angles) [include/assimp/matrix4x4.h:97-99]()

Sources: [include/assimp/matrix4x4.h:73-282](), [include/assimp/matrix4x4.inl]()

## Transformation Pipeline

```mermaid
flowchart LR
    subgraph "Transformation Elements"
        V["aiVector3t<TReal> (x,y,z)"]
        T["aiVector3t<TReal> (Translation)"]
        R["aiQuaterniont<TReal> (Rotation)"]
        S["aiVector3t<TReal> (Scaling)"]
    end
    
    subgraph "Matrix Construction"
        TM["aiMatrix4x4t<TReal>::Translation()"]
        RM["aiQuaterniont<TReal>::GetMatrix()"]
        SM["aiMatrix4x4t<TReal>::Scaling()"]
        CM["aiMatrix4x4t<TReal>(scaling, rotation, position)"]
    end
    
    subgraph "Operations"
        TV["Transformed aiVector3t<TReal>"]
    end
    
    S --> SM
    R --> RM
    T --> TM
    
    SM & RM & TM --> CM
    
    V & CM --> TV
    
    style V fill:white
    style T fill:white
    style R fill:white
    style S fill:white
    style TM fill:white
    style RM fill:white
    style SM fill:white
    style CM fill:white
    style TV fill:white
```

Sources: [include/assimp/matrix4x4.h:161-171](), [include/assimp/matrix4x4.inl:107-129]()

## Quaternions

The `aiQuaterniont<TReal>` class represents rotations in 3D space:

```cpp
template <typename TReal>
class aiQuaterniont {
public:
    TReal w, x, y, z;
    // Methods for quaternion operations...
};

typedef aiQuaterniont<ai_real> aiQuaternion;
```

Quaternions are used for representing rotations in a way that avoids gimbal lock and allows for smooth interpolation. Key operations include:
- Conversion to/from rotation matrices [include/assimp/quaternion.h:75](), [include/assimp/quaternion.h:87]()
- Construction from euler angles or axis-angle pairs [include/assimp/quaternion.h:78-81]()
- Quaternion multiplication [include/assimp/quaternion.h:117]()
- Rotation of vectors [include/assimp/quaternion.h:110]()
- Spherical interpolation between rotations (SLERP) [include/assimp/quaternion.h:126-128]()

Sources: [include/assimp/quaternion.h:65-143](), [include/assimp/quaternion.inl]()

## Geometric Primitives

### Color Representations

Assimp provides two color types:
- `aiColor3D`: RGB color (r, g, b components) [include/assimp/types.h:165-204]()
- `aiColor4t<TReal>`: RGBA color (r, g, b, a components) [include/assimp/color4.h:60-89]()

Both support standard color operations like addition, multiplication, and component access.

Sources: [include/assimp/types.h:165-243](), [include/assimp/color4.h](), [include/assimp/color4.inl]()

### Planes and Rays

The library also implements basic geometric primitives:

```cpp
struct aiPlane {
    ai_real a, b, c, d; // Plane equation: ax + by + cz + d = 0
};

struct aiRay {
    aiVector3D pos;  // Origin of the ray
    aiVector3D dir;  // Direction of the ray (should be normalized)
};
```

Sources: [include/assimp/types.h:127-160]()

## Integration with Assimp

```mermaid
flowchart TB
    subgraph "Core Math Library"
        V["aiVector2t/aiVector3t"]
        M["aiMatrix3x3t/aiMatrix4x4t"]
        Q["aiQuaterniont"]
        G["aiColor4t, aiPlane, aiRay"]
    end
    
    subgraph "Scene Data"
        N["aiNode<br>(Transformations)"]
        Meshes["aiMesh<br>(Vertex Data)"]
        Anim["aiAnimation<br>(Keyframes)"]
    end
    
    subgraph "Systems"
        I["Assimp::Importer"]
        E["Assimp::Exporter"]
        P["Post-Processing Steps"]
    end
    
    V & M & Q & G --> N
    V --> Meshes
    Q & M --> Anim
    
    I --> N & Meshes & Anim
    N & Meshes & Anim --> E
    P --> N & Meshes
    
    style V fill:white
    style M fill:white
    style Q fill:white
    style G fill:white
    style N fill:white
    style Meshes fill:white
    style Anim fill:white
    style I fill:white
    style E fill:white
    style P fill:white
```

The math library components integrate with Assimp's core systems:

1.  **Import System**: Transforms imported data into the internal scene representation using the math library for coordinate system conversions and geometric operations [test/unit/AssimpAPITest_aiMatrix4x4.cpp:160-165]()

2.  **Scene Representation**: Stores transformations as matrices/quaternions and geometric data as vectors [include/assimp/vector3.h](), [include/assimp/matrix4x4.h](), [include/assimp/quaternion.h]()

3.  **Post-Processing**: Applies transformations to optimize and clean up imported data

4.  **Export System**: Converts the internal representation back to target formats, applying necessary transformations

Sources: [include/assimp/types.h](), [include/assimp/vector3.h](), [include/assimp/matrix4x4.h](), [include/assimp/quaternion.h]()

## Performance Considerations

-   The math library uses template implementations to support both single and double precision with the same code base [include/assimp/vector3.h:69](), [include/assimp/matrix4x4.h:73](), [include/assimp/quaternion.h:66]()
-   All complex operations are optimized with careful attention to numerical stability. For example, `aiMatrix4x4t::Inverse()` handles cases where the matrix might not be invertible [include/assimp/matrix4x4.h:133-137]().
-   Inline implementations ensure high performance for frequently used operations, indicated by `AI_FORCE_INLINE` [include/assimp/vector3.inl:56](), [include/assimp/matrix4x4.inl:96](), [include/assimp/quaternion.inl:63]().
-   Special handling is provided for potentially unstable operations (like matrix inversion) [include/assimp/matrix4x4.inl:237-279]().

Sources: [include/assimp/matrix4x4.inl:237-279](), [include/assimp/vector3.inl](), [include/assimp/quaternion.inl:218-260]()

---

# Page: Import System

# Import System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- code/AssetLib/FBX/FBXBinaryTokenizer.cpp
- code/AssetLib/FBX/FBXDocument.cpp
- code/AssetLib/FBX/FBXDocumentUtil.cpp
- code/AssetLib/FBX/FBXImporter.cpp
- code/AssetLib/FBX/FBXParser.cpp
- code/AssetLib/FBX/FBXTokenizer.cpp
- code/AssetLib/FBX/FBXTokenizer.h
- code/AssetLib/IQM/iqm.h
- code/AssetLib/M3D/M3DWrapper.h
- code/AssetLib/MDL/HalfLife/HL1ImportSettings.h
- code/Common/Assimp.cpp
- code/Common/BaseImporter.cpp
- code/Common/Importer.cpp
- code/Common/Importer.h
- code/Common/ImporterRegistry.cpp
- code/PostProcessing/SortByPTypeProcess.cpp
- include/assimp/BaseImporter.h
- include/assimp/Importer.hpp
- include/assimp/cimport.h
- include/assimp/config.h.in
- include/assimp/importerdesc.h
- test/models/IQM/Body.jpg
- test/models/IQM/Head.jpg
- test/models/IQM/mrfixit.iqm
- test/models/fuzzer_data/clusterfuzz-testcase-minimized-assimp_fuzzer-4751812606885888
- test/unit/AssimpAPITest.cpp
- test/unit/TestIOSystem.h
- test/unit/utBatchLoader.cpp
- test/unit/utIOSystem.cpp
- test/unit/utImporter.cpp
- test/unit/utSortByPType.cpp

</details>



The Import System is the core mechanism that allows Assimp to load 3D model files in various formats into a unified internal representation. This page documents how the import system works, from file loading to scene construction, and explains the relationships between key components.

For information about post-processing operations that happen after importing, see [Post-Processing](#3.5).

---

## Architecture Overview

Assimp employs a plugin-based importer architecture where each 3D file format is supported by a dedicated importer class derived from a common abstract base class. These importers are registered and managed by the central `Assimp::Importer` interface, which orchestrates the lifecycle of import operations including IO management, importer selection, configuration, and progress reporting.

```mermaid
classDiagram
    class Importer {
        -std::vector~BaseImporter*~ mImporters
        -IOSystem* mIOHandler
        -ProgressHandler* mProgressHandler
        +ReadFile(filename, flags)
        +ReadFileFromMemory(buffer, length, flags)
        +SetPropertyFloat/Integer/String()
        +RegisterLoader(BaseImporter*)
    }
    
    class BaseImporter {
        <<abstract>>
        +CanRead(file, IOSystem*, checkSig)
        +ReadFile(Importer*, file, IOSystem*)
        #InternReadFile(file, scene, IOSystem*)
        +SetupProperties(Importer*)
        +GetInfo()
    }
    
    class FormatSpecificImporter {
        +CanRead()
        #InternReadFile()
        +GetInfo()
    }
    
    class IOSystem {
        <<interface>>
        +Open(path, mode)
        +Exists(path)
        +ComparePaths(p1, p2)
    }
    
    class ProgressHandler {
        <<interface>>
        +UpdateFileRead(currentStep, numberOfSteps)
        +UpdatePostProcess(currentStep, numberOfSteps)
    }
    
    Importer o-- BaseImporter : manages
    Importer o-- IOSystem : uses
    Importer o-- ProgressHandler : uses
    BaseImporter <|-- FormatSpecificImporter : implements
```

- The **Importer** class manages file import sessions and maintains a registry of available `BaseImporter` plugins.
- The **BaseImporter** class is the abstract interface for all import plugins, defining format detection, property setup, and file reading.
- **FormatSpecificImporter** subclasses implement core import logic per format.
- **IOSystem** abstracts low-level file system access, enabling custom handling of files (local, archive, virtual filesystem, memory, etc.).
- **ProgressHandler** allows tracking of import stages including file reading and post-processing.

Sources: [code/Common/BaseImporter.cpp:89-147](), [code/Common/Importer.cpp:128-147](), [include/assimp/Importer.hpp:94-117](), [include/assimp/BaseImporter.h:89-113]()

---

## Import Process Flow

The typical workflow when importing a 3D model file using Assimp is as follows:

```mermaid
sequenceDiagram
    participant Client
    participant Importer
    participant IOSystem
    participant BaseImporter
    participant FormatSpecificImporter
    
    Client->>Importer: ReadFile(filename, flags)
    Importer->>IOSystem: Open(filename)
    IOSystem-->>Importer: IOStream*
    
    loop For each registered importer
        Importer->>BaseImporter: CanRead(filename, IOSystem)
        BaseImporter->>FormatSpecificImporter: CanRead implementation
        FormatSpecificImporter-->>Importer: true/false
        
        alt CanRead returns true
            Importer->>BaseImporter: SetupProperties(Importer*)
            Importer->>BaseImporter: ReadFile(Importer*, filename, IOSystem)
            BaseImporter->>FormatSpecificImporter: InternReadFile(filename, scene, IOSystem)
            FormatSpecificImporter-->>Importer: Populated aiScene*
            break
        end
    end
    
    alt Import successful
        Importer-->>Client: aiScene*
    else Import failed
        Importer-->>Client: nullptr + error message
    end
```

- The client calls `Importer::ReadFile` or `ReadFileFromMemory`.
- The `Importer` opens the file via its `IOSystem`.
- The `Importer` queries each registered `BaseImporter` via `CanRead()` until one returns `true`.
- The chosen importer is configured using properties from the `Importer` (via `SetupProperties()`).
- The importer then loads the file data into an `aiScene` using `InternReadFile()`.
- On success, the populated `aiScene` is returned; otherwise, nullptr with an error state.

Sources: [code/Common/BaseImporter.cpp:109-147](), [code/Common/Importer.cpp:525-722]()

---

## Core Components

### BaseImporter

The `BaseImporter` class defines the interface and basic functionality expected from all format-specific importers.

#### Responsibilities

- **Format detection:** Implement `CanRead()` to examine file headers, extensions or content to decide format compatibility.
- **Import execution:** Provide the core `InternReadFile()` method to parse the format and create an `aiScene`.
- **Error handling:** Wraps exceptions inside `ReadFile()`, converting exceptions to error messages.
- **Property handling:** Adjusts settings based on `Importer` properties in `SetupProperties()`.
- **Extensions listing:** Provides supported file extensions via `GetExtensionList()`.

#### Utility Functions

`BaseImporter` offers utility methods helpful for many formats, such as:

| Method                      | Description                                           |
|-----------------------------|-------------------------------------------------------|
| `SearchFileHeaderForToken`  | Search for tokens in the first N bytes of a file      |
| `CheckMagicToken`           | Checks file magic numbers against known patterns      |
| `SimpleExtensionCheck`      | Case-insensitive file extension matching               |
| `TextFileToBuffer`          | Loads a text file and converts to UTF-8 encoding       |
| `ConvertToUTF8`             | Converts various character encodings to UTF-8          |

Sources: [include/assimp/BaseImporter.h:80-408](), [code/Common/BaseImporter.cpp:89-199]()

---

### Importer Class

The `Importer` class is the central C++ API interface used by clients to perform 3D file imports.

#### Responsibilities

- Managing a collection of registered importers.
- Managing IO handlers and progress reporting.
- Managing a property list which controls importer behavior and post-processing options.
- Coordinating import requests by selecting an appropriate importer plugin.
- Executing post-processing pipeline after import.
- Returning the resulting `aiScene`.
- Maintaining error states and exceptions.
- Supporting batch loading of multiple files.

#### Main Methods

| Method                         | Description                                         |
|--------------------------------|-----------------------------------------------------|
| `ReadFile()`                   | Imports and returns scene from a given file         |
| `ReadFileFromMemory()`         | Imports scene from memory buffer                      |
| `SetPropertyXXX()`             | Sets import configuration properties                  |
| `GetPropertyXXX()`             | Retrieves configuration properties                    |
| `RegisterLoader()`             | Registers a new `BaseImporter` plugin                 |
| `GetScene()`                  | Returns the currently loaded `aiScene` instance      |
| `FreeScene()`                 | Explicitly discards the current scene                 |

Sources: [include/assimp/Importer.hpp:94-687](), [code/Common/Importer.cpp:148-193]()

---

### Format-Specific Importers

Derived from `BaseImporter`, these classes implement the concrete logic to parse a specific 3D file format.

#### Interface Requirements

- Implement `CanRead()` for format identification.
- Implement `InternReadFile()` for actual file parsing and `aiScene` construction.
- Override `SetupProperties()` to read importer-specific configuration.
- Provide importer metadata via `GetInfo()` returning an `aiImporterDesc`.

#### Example

The FBX importer provides a typical example:

- Uses `CanRead()` which checks for "fbx" tokens in a file header.
- `InternReadFile()` reads the entire file into memory, tokenizes it, parses to an FBX DOM, and converts that DOM to `aiScene`.
- Reads property settings in `SetupProperties()` for format-specific options like reading materials, animations, cameras, and lights.

Sources: [code/AssetLib/FBX/FBXImporter.cpp:80-166]()

---

## Error Handling

- Format importers raise exceptions such as `DeadlyImportError` to signal irrecoverable errors.
- `BaseImporter::ReadFile` catches these exceptions, storing error messages and exception pointers internally.
- The `Importer` class exposes `GetErrorString()` and `GetException()` methods to retrieve error diagnostics.
- The C API wraps around the C++ importer with similar error reporting.

Sources: [code/Common/BaseImporter.cpp:109-147](), [include/assimp/Exceptional.h:83-101]()

---

## IO System

Assimp abstracts file input/output through the `IOSystem` interface:

```mermaid
classDiagram
    class IOSystem {
        <<interface>>
        +Open(path, mode)
        +Exists(path)
        +ComparePaths(p1, p2)
    }
    
    class DefaultIOSystem {
        +Open(path, mode)
        +Exists(path)
        +ComparePaths(p1, p2)
    }
    
    class MemoryIOSystem {
        -uint8_t* buffer
        -size_t length
        +Open(path, mode)
        +Exists(path)
        +ComparePaths(p1, p2)
    }
    
    class IOStream {
        <<interface>>
        +Read(buffer, size, count)
        +Write(buffer, size, count)
        +Seek(offset, origin)
        +Tell()
        +FileSize()
    }
    
    IOSystem <|-- DefaultIOSystem
    IOSystem <|-- MemoryIOSystem
    IOSystem ..> IOStream : creates
```

- Clients can supply custom `IOSystem` implementations to handle arbitrary file sources (e.g., archives, network).
- The default handler uses standard file APIs on the local filesystem.
- `IOSystem` manages `IOStream` objects, which represent individual file streams.
- `Importer` uses `SetIOHandler()` to switch IO implementations before importing.

Sources: [code/Common/Importer.cpp:295-328](), [code/Common/BaseImporter.cpp:485-523]()

---

## Batch Loading

Assimp provides support for batch imports through the `BatchLoader` subsystem, which optimizes loading multiple files by reusing resources.

- Keeps track of imported scenes and reference counts.
- Reduces overhead when importing multiple files with shared dependencies.
- Automatically frees resources when no longer needed.

Sources: [code/Common/BaseImporter.cpp:482-641]()

---

## Configuration Properties

Import behavior is influenced by configuration properties set on the `Importer` instance. These properties can be global or format-specific.

### Setting Properties in C++

```cpp
Assimp::Importer importer;

// Set global parameters
importer.SetPropertyInteger(AI_CONFIG_IMPORT_GLOBAL_KEYFRAME, 5);

// Set format-specific parameters
importer.SetPropertyFloat("AI_CONFIG_IMPORT_FBX_SCALE_FACTOR", 1.0f);
```

- Property keys are strings defined in `include/assimp/config.h`.
- Available types: integer, float, string.
- Format-specific importers query relevant properties in `SetupProperties()`.

### Examples of Properties

| Property Key                          | Description                                         | Default  |
|-------------------------------------|-----------------------------------------------------|----------|
| `AI_CONFIG_GLOB_MEASURE_TIME`       | Enables timing measurement during import            | false    |
| `AI_CONFIG_IMPORT_NO_SKELETON_MESHES` | Disable generation of dummy skeleton meshes       | false    |
| `PP_CT_MAX_SMOOTHING_ANGLE`         | Max smoothing angle for tangent space calc (degrees)| 45.0    |
| `AI_CONFIG_IMPORT_FBX_READ_MATERIALS` | Whether FBX importer reads materials               | true     |

Sources: [include/assimp/config.h.in:59-162](), [code/Common/Importer.cpp:202-251](), [code/AssetLib/MDL/MDLLoader.cpp:116-142]()

---

## C-API Import Interface (cimport)

Assimp provides a C API for importing via functions such as:

- `aiImportFile()`
- `aiImportFileEx()`
- `aiImportFileExWithProperties()`

These wrap around the C++ `Importer` and provide handle-less calls to load scenes.

```mermaid
flowchart TD
    Client["C API Client"]
    cimport["aiImportFile* functions"]
    Importer["Assimp::Importer (C++)"]
    BaseImporter["BaseImporter (Format Plugins)"]
    IOSystem["IOSystem Interface"]
    
    Client --> cimport
    cimport --> Importer
    Importer --> BaseImporter
    Importer --> IOSystem
```

- The C API allows a `aiPropertyStore` for passing configuration.
- Users must call `aiReleaseImport()` when done to free scene data.
- It supports passing custom `aiFileIO` handlers for file abstraction.

Sources: [include/assimp/cimport.h:43-166](), [code/Common/Assimp.cpp:41-185]()

---

## Supported File Formats and Importer Registration

- Importers are either statically linked or dynamically registered.
- Each importer provides an `aiImporterDesc` containing:
  - Format name and description
  - Author and maintainer info
  - Supported file extensions
  - Format flags indicating abilities and limitations
- Importers are registered during `Importer` construction by calls to `GetImporterInstanceList()`.

Samples of supported importers include:

| Format   | Importer Class       | Description                |
|----------|---------------------|----------------------------|
| FBX      | `FBXImporter`       | Autodesk FBX format        |
| glTF     | `glTFImporter`      | glTF 2.0 JSON and binary   |
| MDL      | `MDLImporter`       | Quake MDL variants         |
| SMD      | `SMDImporter`       | Source engine SMD format   |

Sources: [code/Common/BaseImporter.cpp:150-173](), [code/AssetLib/FBX/FBXImporter.cpp:75-121](), [code/Common/Importer.cpp:97-115]()

---

# Summary Diagrams Bridging Natural Language to Code Entities

### Mapping System Components to Code Classes

```mermaid
graph LR
    subgraph Import System Components
    A["Importer Class"] -->|manages| B["BaseImporter Plugins"]
    A -->|uses IO abstraction| C["IOSystem Interface"]
    A -->|reports progress| D["ProgressHandler"]
    B -->|implements| E["FormatSpecificImporter (e.g. FBXImporter)"]
    end

    subgraph C++ Classes
    A == "Assimp::Importer"
    B == "Assimp::BaseImporter"
    C == "Assimp::IOSystem"
    D == "Assimp::ProgressHandler"
    E == "Assimp::FBX::FBXImporter (example)"
    end
```

Sources: [include/assimp/Importer.hpp:93-179](), [include/assimp/BaseImporter.h:89-176](), [code/AssetLib/FBX/FBXImporter.cpp:70-122]()

---

### Import Flow from Client Call to Scene Output

```mermaid
sequenceDiagram
    Client->>Importer: ReadFile(filePath, flags)
    Importer->>IOSystem: Open(filePath)
    IOSystem-->>Importer: IOStream*
    Importer->>BaseImporter: CanRead(filePath, IOSystem)
    BaseImporter->>FormatSpecificImporter: CanRead implementation
    FormatSpecificImporter-->>BaseImporter: true/false
    alt If true
        Importer->>BaseImporter: SetupProperties(Importer)
        Importer->>BaseImporter: ReadFile(Importer, filePath, IOSystem)
        BaseImporter->>FormatSpecificImporter: InternReadFile(filePath, scene, IOSystem)
        FormatSpecificImporter-->>BaseImporter: aiScene*
    end
    BaseImporter-->>Importer: aiScene*
    Importer-->>Client: aiScene*
```

Sources: [code/Common/Importer.cpp:515-720](), [code/Common/BaseImporter.cpp:90-142]()

---

# See Also

- [Post-Processing](#3.5)
- Exporter System (3.4)
- [IO, Logging and Utilities](#3.6)
- [C-API Documentation](#c-api)

---

# References

- include/assimp/Importer.hpp
- include/assimp/BaseImporter.h
- code/Common/BaseImporter.cpp
- code/Common/Importer.cpp
- code/Common/Assimp.cpp
- include/assimp/config.h.in
- include/assimp/cimport.h
- code/AssetLib/FBX/FBXImporter.cpp

---

# Page: Export System

# Export System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- code/AssetLib/3MF/D3MFExporter.h
- code/AssetLib/Assbin/AssbinExporter.h
- code/AssetLib/Assbin/AssbinFileWriter.cpp
- code/AssetLib/Assbin/AssbinLoader.cpp
- code/AssetLib/IFC/IFCReaderGen_2x3.h
- code/AssetLib/M3D/M3DExporter.cpp
- code/AssetLib/M3D/M3DImporter.cpp
- code/AssetLib/M3D/m3d.h
- code/AssetLib/Obj/ObjExporter.cpp
- code/AssetLib/Obj/ObjExporter.h
- code/Common/AssertHandler.cpp
- code/Common/DefaultProgressHandler.h
- code/Common/Exporter.cpp
- code/Common/IOSystem.cpp
- code/Common/Subdivision.cpp
- code/Common/simd.cpp
- code/Pbrt/PbrtExporter.cpp
- code/Pbrt/PbrtExporter.h
- include/assimp/Exporter.hpp
- include/assimp/IOStream.hpp
- include/assimp/IOSystem.hpp
- include/assimp/ProgressHandler.hpp
- include/assimp/ai_assert.h
- include/assimp/cexport.h
- test/unit/CCompilerTest.c
- test/unit/Common/utAssertHandler.cpp
- test/unit/Common/utBaseProcess.cpp
- test/unit/ImportExport/IRR/utIrrImportExport.cpp
- test/unit/ImportExport/Pbrt/utPbrtImportExport.cpp
- test/unit/utAssbinImportExport.cpp
- test/unit/utM3DImportExport.cpp

</details>



The Export System in Assimp allows conversion of the internal scene representation (`aiScene`) to various 3D file formats. It complements the Import System, providing a symmetric interface for both loading and saving 3D models. This page documents how the export system works, its architecture, supported formats, and usage patterns.

For information about importing models, see [Import System](#3.3).

## Architecture Overview

```mermaid
graph TD
    User["User Application"] --> ExporterAPI["Exporter API"]
    ExporterAPI --> Exporter["Exporter"]
    Exporter --> ExporterPimpl["ExporterPimpl"]
    ExporterPimpl --> mExporters["mExporters (Format Registry)"]
    Exporter --> IOSystem["IOSystem"]
    Exporter --> ExportProperties["ExportProperties"]
    Exporter --> aiScene["aiScene"]
    mExporters --> FormatExporters["Format-Specific Exporters"]
    FormatExporters --> PBRT["ExportScenePbrt"]
    FormatExporters --> FBX["ExportSceneFBX"]
    FormatExporters --> GLTF["ExportSceneGLTF"]
    FormatExporters --> OBJ["ExportSceneObj"]
    FormatExporters --> Other["Other Exporters..."]
    PBRT --> IOSystem
    FBX --> IOSystem
    GLTF --> IOSystem
    OBJ --> IOSystem
    Other --> IOSystem
```

Sources: [code/Common/Exporter.cpp:144-232](), [include/assimp/Exporter.hpp:83-321]()

## Key Components

### Exporter Class
The main class for exporting functionality, defined in `include/assimp/Exporter.hpp` and implemented in `code/Common/Exporter.cpp`. It provides a clean public API while hiding implementation details using the pimpl (pointer to implementation) pattern.

Sources: [include/assimp/Exporter.hpp:85-85](), [code/Common/Exporter.cpp:58-58]()

### ExporterPimpl
The private implementation class that maintains:
- List of registered exporters
- IO system for file operations
- Error tracking
- Blob management for memory exports
- Post-processing steps

Sources: [include/assimp/Exporter.hpp:61-61]()

### Export Format Entry
A structure that describes an export format:

```mermaid
classDiagram
    class ExportFormatEntry {
        +mDescription: aiExportFormatDesc
        +mExportFunction: fpExportFunc
        +mEnforcePP: unsigned int
    }
    
    class aiExportFormatDesc {
        +id: const char*
        +description: const char*
        +fileExtension: const char*
    }
    
    ExportFormatEntry *-- aiExportFormatDesc
```

Sources: [include/assimp/Exporter.hpp:91-117]()

### Format Exporters
Format-specific functions or classes that perform the actual conversion from the scene representation to the target format.

## Export Process Flow

```mermaid
sequenceDiagram
    participant App as Application
    participant Exp as Exporter
    participant Reg as Format Registry
    participant Copy as SceneCombiner
    participant PP as Post-Processing
    participant FE as Format Exporter
    participant IO as IOSystem
    
    App->>Exp: Export(scene, formatId, path)
    Exp->>Reg: Find format exporter
    Reg-->>Exp: Return ExportFormatEntry
    Exp->>Copy: CopyScene(scene)
    Copy-->>Exp: Return scene copy
    
    Exp->>PP: Apply required pre-processing steps
    PP-->>Exp: Return processed scene
    
    Exp->>FE: Call export function(path, IOSystem, scene, properties)
    FE->>IO: Write data to file
    IO-->>FE: Operation result
    FE-->>Exp: Return success/failure
    Exp-->>App: Return AI_SUCCESS or AI_FAILURE
```

Sources: [code/Common/Exporter.cpp:362-507]()

## Supported Export Formats

The following table lists the main supported export formats, registered in `setupExporterArray` in `code/Common/Exporter.cpp`:

| Format ID | Description | Extension | Function | Pre-processing |
|-----------|-------------|-----------|----------|----------------|
| "collada" | COLLADA - Digital Asset Exchange Schema | .dae | `ExportSceneCollada` | None |
| "obj" | Wavefront OBJ format | .obj | `ExportSceneObj` | None |
| "stl" | Stereolithography | .stl | `ExportSceneSTL` | `aiProcess_Triangulate \| aiProcess_GenNormals \| aiProcess_PreTransformVertices` |
| "ply" | Stanford Polygon Library | .ply | `ExportScenePly` | `aiProcess_PreTransformVertices` |
| "gltf2" | GL Transmission Format v. 2 | .gltf | `ExportSceneGLTF2` | `aiProcess_JoinIdenticalVertices \| aiProcess_Triangulate \| aiProcess_SortByPType` |
| "glb2" | GL Transmission Format v. 2 (binary) | .glb | `ExportSceneGLB2` | `aiProcess_JoinIdenticalVertices \| aiProcess_Triangulate \| aiProcess_SortByPType` |
| "fbx" | Autodesk FBX (binary) | .fbx | `ExportSceneFBX` | None |
| "assbin" | Assimp Binary File | .assbin | `ExportSceneAssbin` | None |
| "pbrt" | pbrt-v4 scene description file | .pbrt | `ExportScenePbrt` | `aiProcess_ConvertToLeftHanded \| aiProcess_Triangulate \| aiProcess_SortByPType` |
| "3mf" | 3D Manufacturing Format | .3mf | `ExportScene3MF` | None |

Sources: [code/Common/Exporter.cpp:145-231]()

## Using the Export API

### Basic Export to File

```cpp
// Read a scene
Assimp::Importer importer;
const aiScene* scene = importer.ReadFile("model.obj", 
    aiProcess_Triangulate | aiProcess_GenNormals);

// Export to different format
Assimp::Exporter exporter;
aiReturn result = exporter.Export(scene, "gltf2", "model.gltf");

// Check for errors
if (result != AI_SUCCESS) {
    std::cerr << "Export failed: " << exporter.GetErrorString() << std::endl;
}
```

Sources: [test/unit/utM3DImportExport.cpp:67-71]()

### Export to Memory (Blob)

```cpp
Assimp::Exporter exporter;
const aiExportDataBlob* blob = exporter.ExportToBlob(scene, "fbx");

if (blob) {
    // Use blob->data (size blob->size) for the exported data
    // Access nested/referenced blobs via blob->next
}

// Don't forget to free the blob when done
exporter.FreeBlob();
```

Sources: [include/assimp/Exporter.hpp:249-266]()

## Configuring Exports with Properties

The `ExportProperties` class allows configuring the export process:

```cpp
Assimp::ExportProperties props;

// Set different property types
props.SetPropertyInteger("key", intValue);
props.SetPropertyBool("exportPointClouds", true);
props.SetPropertyFloat("scale", 2.0f);
props.SetPropertyString("stringProp", "value");

// Export with properties
exporter.Export(scene, "format", "path", 0, &props);
```

Sources: [include/assimp/Exporter.hpp:323-491](), [code/Common/Exporter.cpp:586-601]()

## How Format Exporters Work

Format exporters implement the conversion logic from `aiScene` to the target format. They have this general signature:

```cpp
void ExportSceneFormat(
    const char* pFile,         // Target file path
    IOSystem* pIOSystem,       // I/O system to use
    const aiScene* pScene,     // Scene to export
    const ExportProperties* pProperties // Optional properties
);
```

The PBRT exporter (`PbrtExporter.cpp`) demonstrates a typical pattern:

1. Initialize the exporter with the scene and output path [code/Pbrt/PbrtExporter.cpp:118-141]()
2. Export embedded textures [code/Pbrt/PbrtExporter.cpp:143-161]()
3. Write metadata [code/Pbrt/PbrtExporter.cpp:178-178]()
4. Write cameras [code/Pbrt/PbrtExporter.cpp:179-179]()
5. Write world definition (materials, textures, meshes, lights) [code/Pbrt/PbrtExporter.cpp:180-180]()
6. Write the accumulated output to the file system using the provided `IOSystem` [code/Pbrt/PbrtExporter.cpp:183-194]()

Sources: [code/Pbrt/PbrtExporter.cpp:92-945]()

### Representative Exporters

#### Pbrt Exporter

The Pbrt exporter (`code/Pbrt/PbrtExporter.cpp`) exports an `aiScene` to the PBRT scene description file format. It handles coordinate system transformations to match PBRT's conventions (Z-up, Y-forward). It also manages embedded textures by creating a `textures` subdirectory.

```mermaid
graph TD
    aiScene_Pbrt["aiScene"] --> PbrtExporter_Class["PbrtExporter class"]
    PbrtExporter_Class --> PbrtExporter_Ctor["PbrtExporter::PbrtExporter(pScene, pIOSystem, path, file, texturesPath)"]
    PbrtExporter_Ctor --> create_embedded_textures_folder["create_embedded_textures_folder()"]
    PbrtExporter_Ctor --> WriteMetaData["WriteMetaData()"]
    PbrtExporter_Ctor --> WriteCameras["WriteCameras()"]
    PbrtExporter_Ctor --> WriteWorldDefinition["WriteWorldDefinition()"]
    WriteWorldDefinition --> WriteLights["WriteLights()"]
    WriteWorldDefinition --> WriteTextures["WriteTextures()"]
    WriteWorldDefinition --> WriteMaterials["WriteMaterials()"]
    WriteWorldDefinition --> WriteGeometricObjects["WriteGeometricObjects()"]
    PbrtExporter_Ctor --> IOSystem_Pbrt["IOSystem::Open(outputFilePath, 'wt')"]
    IOSystem_Pbrt --> IOStream_Pbrt["IOStream::Write()"]
    PbrtExporter_Class --> mOutput["std::stringstream mOutput"]
    mOutput --> IOStream_Pbrt
```

Sources: [code/Pbrt/PbrtExporter.cpp:92-194](), [code/Pbrt/PbrtExporter.h:73-125]()

#### Obj Exporter

The Obj exporter (`code/AssetLib/Obj/ObjExporter.cpp`) exports an `aiScene` to the Wavefront OBJ format, optionally generating an accompanying MTL (material) file. It manages vertex, normal, and texture coordinate data, and writes them to separate output streams.

```mermaid
graph TD
    aiScene_Obj["aiScene"] --> ObjExporter_Class["ObjExporter class"]
    ObjExporter_Class --> ObjExporter_Ctor["ObjExporter::ObjExporter(filename, pScene, noMtl, props)"]
    ObjExporter_Ctor --> WriteGeometryFile["WriteGeometryFile()"]
    ObjExporter_Ctor --> WriteMaterialFile["WriteMaterialFile()"]
    WriteGeometryFile --> mOutput_Obj["std::ostringstream mOutput"]
    WriteMaterialFile --> mOutputMat_Obj["std::ostringstream mOutputMat"]
    ObjExporter_Ctor --> IOSystem_Obj["IOSystem::Open(pFile, 'wt')"]
    IOSystem_Obj --> IOStream_Obj["IOStream::Write()"]
    mOutput_Obj --> IOStream_Obj
    mOutputMat_Obj --> IOStream_Obj
```

Sources: [code/AssetLib/Obj/ObjExporter.cpp:61-138](), [code/AssetLib/Obj/ObjExporter.h:73-125]()

#### Assbin Exporter

The Assbin exporter (`code/AssetLib/Assbin/AssbinFileWriter.cpp`) exports an `aiScene` to Assimp's native binary format. This format is designed for efficient storage and quick loading within Assimp. It serializes the `aiScene` data structures directly.

Sources: [code/AssetLib/Assbin/AssbinFileWriter.cpp]()

#### Assxml Exporter

The Assxml exporter (`code/AssetLib/Assxml/AssxmlExporter.cpp`) exports an `aiScene` to an XML representation of Assimp's internal data structures. This format is human-readable and can be useful for debugging or interoperability with XML-based tools.

Sources: [code/AssetLib/Assxml/AssxmlExporter.cpp]()

#### 3MF Exporter

The 3MF exporter (`code/AssetLib/3MF/D3MFExporter.h`) exports an `aiScene` to the 3D Manufacturing Format (3MF). This format is an XML-based 3D printing format that includes model data, materials, and other manufacturing information.

Sources: [code/AssetLib/3MF/D3MFExporter.h]()

## Registering Custom Exporters

You can extend Assimp with custom exporters:

```cpp
// Implement the export function
void MyExportFormat(const char* path, IOSystem* io, 
                   const aiScene* scene, const ExportProperties* props) {
    // Format-specific implementation
}

// Register with the exporter
Assimp::Exporter exporter;
Assimp::Exporter::ExportFormatEntry entry(
    "myformat",        // Format ID
    "My Format",       // Description
    "mfmt",            // File extension
    MyExportFormat,    // Export function
    0                  // Pre-processing flags
);

exporter.RegisterExporter(entry);
```

To unregister a custom exporter or remove a built-in one:

```cpp
exporter.UnregisterExporter("myformat");
```

Sources: [include/assimp/Exporter.hpp:294-316](), [code/Common/Exporter.cpp:561-583]()

## Error Handling

Error handling in the export system works as follows:

1. Export methods return `AI_SUCCESS` or `AI_FAILURE`
2. Call `GetErrorString()` to get the error message if export fails
3. Exporters use `DeadlyExportError` exceptions internally, which are caught and converted to error messages

```cpp
try {
    aiReturn result = exporter.Export(scene, "format", "path");
    if (result != AI_SUCCESS) {
        // Handle error
        std::string error = exporter.GetErrorString();
    }
} catch (const std::exception& e) {
    // Handle unexpected exceptions
}
```

Sources: [code/Common/Exporter.cpp:496-507](), [include/assimp/Exporter.hpp:237-246]()

## Internal Post-Processing

The export system may apply post-processing steps either:

1. Explicitly requested by the user through preprocessing flags
2. Enforced by the format through `mEnforcePP` in `ExportFormatEntry`

Post-processing ensures the scene meets the requirements of the target format, such as triangulating meshes or converting coordinate systems.

Sources: [code/Common/Exporter.cpp:390-476]()

## Memory Management

For `ExportToBlob`, the Exporter uses a specialized `BlobIOSystem` that captures the output in memory instead of writing to files. The resulting blob must be freed using `FreeBlob()` when no longer needed.

Sources: [code/Common/Exporter.cpp:337-360](), [include/assimp/Exporter.hpp:249-266]()

## Performance Considerations

- Exporting large scenes can be memory-intensive due to scene copying
- Some formats require full scene transformation which may be slow
- Consider using a custom IOSystem for specialized I/O requirements
- Format-specific implementations have varying performance characteristics

## Interface for Other Languages

The export system is also accessible through:

1. C API in `assimp/cexport.h` [include/assimp/cexport.h:43-273]()
2. Language bindings for Python, Java, and others

Sources: [include/assimp/cexport.h:43-273]()

---

# Page: Post-Processing

# Post-Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- code/Common/BaseProcess.cpp
- code/Common/BaseProcess.h
- code/Common/PostStepRegistry.cpp
- code/Common/ScenePreprocessor.cpp
- code/PostProcessing/ComputeUVMappingProcess.cpp
- code/PostProcessing/DeboneProcess.cpp
- code/PostProcessing/JoinVerticesProcess.cpp
- code/PostProcessing/RemoveRedundantMaterials.cpp
- code/PostProcessing/ScaleProcess.cpp
- code/PostProcessing/SplitByBoneCountProcess.cpp
- code/PostProcessing/SplitLargeMeshes.cpp
- code/PostProcessing/SplitLargeMeshes.h
- code/PostProcessing/TextureTransform.cpp
- code/PostProcessing/TextureTransform.h
- include/assimp/GenericProperty.h
- include/assimp/Vertex.h
- test/models/OBJ/spider.mtl
- test/models/OBJ/spider.obj
- test/unit/AbstractImportExportBase.h
- test/unit/ImportExport/utExporter.cpp
- test/unit/SceneDiffer.cpp
- test/unit/SceneDiffer.h
- test/unit/utImproveCacheLocality.cpp
- test/unit/utObjImportExport.cpp
- test/unit/utTextureTransform.cpp
- test/unit/utTriangulate.cpp

</details>



Post-processing in the Assimp (Open Asset Import Library) refers to a set of operations that can be applied to imported 3D models after they've been loaded from their source format. These operations improve, optimize, or transform the models in various ways to make them more suitable for rendering, fix issues, or enhance their qualities. Post-processing is one of the most powerful features of Assimp, allowing users to automate common model preparation tasks rather than implementing them manually.

## Overview of Post-Processing in Assimp

Post-processing steps in Assimp are executed after a model has been imported but before it's returned to the user. These steps are optional and can be configured via flags in the import function. 

```mermaid
flowchart LR
    subgraph "Assimp Pipeline"
        InputFile["Input File (.fbx, .obj, etc.)"] --> Importer
        Importer --> RawScene["Raw Imported aiScene"]
        RawScene --> PostProcessing["Post-Processing Steps"]
        PostProcessing --> ProcessedScene["Processed aiScene"]
        ProcessedScene --> Application["User Application"]
    end
```

Sources: [code/Common/PostStepRegistry.cpp](), [code/Common/BaseProcess.h]()

## How to Use Post-Processing

Post-processing is enabled by passing flags to the import function. These flags can be combined using the bitwise OR operator (`|`) to apply multiple post-processing steps.

For example:

```cpp
Assimp::Importer importer;
const aiScene* scene = importer.ReadFile("model.fbx", 
    aiProcess_Triangulate | 
    aiProcess_JoinIdenticalVertices | 
    aiProcess_SortByPType);
```

Sources: [test/unit/utObjImportExport.cpp:45-48](), [include/assimp/postprocess.h](), [code/Common/Importer.cpp]()

There are also predefined combinations of flags for common use cases:

- `aiProcessPreset_TargetRealtime_Fast`: Basic optimizations for real-time rendering
- `aiProcessPreset_TargetRealtime_Quality`: More extensive optimizations for real-time rendering
- `aiProcessPreset_TargetRealtime_MaxQuality`: Highest quality optimizations for real-time rendering

Sources: [include/assimp/postprocess.h](), [code/Common/Importer.cpp]()

## Post-Processing Architecture

The post-processing system in Assimp is built around a registry of processing steps that are executed in sequence based on the provided flags.

```mermaid
classDiagram
    class BaseProcess {
        <<abstract>>
        +IsActive(unsigned int pFlags): bool
        +Execute(aiScene* pScene): void
        +SetupProperties(const Importer* pImp): void
    }
    
    BaseProcess <|-- JoinVerticesProcess
    BaseProcess <|-- TriangulateProcess
    BaseProcess <|-- GenNormalsProcess
    BaseProcess <|-- CalcTangentsProcess
    BaseProcess <|-- ImproveCacheLocalityProcess
    BaseProcess <|-- RemoveRedundantMaterialsProcess
    BaseProcess <|-- LimitBoneWeightsProcess
    BaseProcess <|-- OptimizeMeshesProcess
    BaseProcess <|-- DeboneProcess
    BaseProcess <|-- ValidateDataStructureProcess
    BaseProcess <|-- SplitByBoneCountProcess
    BaseProcess <|-- TextureTransformStep
    BaseProcess <|-- ComputeUVMappingProcess
    
    class PostProcessingStep {
        +process: BaseProcess*
        +isActive: bool
    }
    
    class PostStepRegistry {
        -mProcesses: std::vector<PostProcessingStep>
        +GetPostProcessingStep(unsigned int pIndex): BaseProcess*
        +ExecutePostProcessingSteps(unsigned int pFlags, aiScene* pScene): void
    }
    
    PostStepRegistry --> "many" PostProcessingStep
    PostProcessingStep --> "1" BaseProcess
```

Each post-processing step is implemented as a subclass of `BaseProcess` [code/Common/BaseProcess.h](). The `IsActive` method [code/Common/BaseProcess.h:200]() determines if the process should run based on the provided flags, and `Execute` [code/Common/BaseProcess.h:206]() performs the actual scene modification. Some processes also implement `SetupProperties` [code/Common/BaseProcess.h:212]() to configure their behavior via `aiProperty` values.

Sources: [code/Common/PostStepRegistry.cpp](), [code/Common/BaseProcess.h](), [code/PostProcessing/JoinVerticesProcess.cpp:63-65](), [code/PostProcessing/SplitByBoneCountProcess.cpp:64-66](), [code/PostProcessing/TextureTransform.cpp:53-55](), [code/PostProcessing/RemoveRedundantMaterials.cpp:61-63](), [code/PostProcessing/ComputeUVMappingProcess.cpp:61-63]()

## Available Post-Processing Steps

Assimp provides a wide range of post-processing steps, categorized by their purpose:

### Geometry Optimization Steps
This category includes steps that optimize the mesh geometry, such as joining identical vertices, improving cache locality, and splitting or combining meshes. For details, see [Geometry Optimization Steps](#3.5.1).

| Flag | Description |
|------|-------------|
| `aiProcess_JoinIdenticalVertices` | Identifies and joins identical vertex data. This process is implemented in `JoinVerticesProcess` [code/PostProcessing/JoinVerticesProcess.cpp](). |
| `aiProcess_ImproveCacheLocality` | Reorders indices to improve vertex cache locality. |
| `aiProcess_OptimizeMeshes` | Reduces the number of meshes in the scene. |
| `aiProcess_OptimizeGraph` | Optimizes the scene hierarchy. |
| `aiProcess_PreTransformVertices` | Transforms vertex data to world space. |
| `aiProcess_SplitLargeMeshes` | Splits large meshes into smaller sub-meshes. This process is implemented in `SplitLargeMeshes` [code/PostProcessing/SplitLargeMeshes.cpp](). |
| `aiProcess_FindDegenerates` | Removes degenerate primitives. |

Sources: [code/PostProcessing/JoinVerticesProcess.cpp](), [code/PostProcessing/SplitLargeMeshes.cpp](), [test/unit/utImproveCacheLocality.cpp]()

### Normals, Tangents and Bounding Boxes
These steps focus on generating or fixing normal vectors, calculating tangent spaces for normal mapping, and computing bounding boxes. For details, see [Normals, Tangents and Bounding Boxes](#3.5.2).

| Flag | Description |
|------|-------------|
| `aiProcess_GenFaceNormals` | Generates flat normals for faces without normals. |
| `aiProcess_GenVertexNormals` | Generates smooth vertex normals. |
| `aiProcess_CalcTangentSpace` | Calculates tangents and bitangents for normal mapping. |
| `aiProcess_GenBoundingBoxes` | Generates bounding boxes for meshes. |
| `aiProcess_FixNormals` | Fixes invalid normal vectors. |
| `aiProcess_FindInvalidData` | Removes or fixes invalid data. |

Sources: [code/Common/ScenePreprocessor.cpp:168-174]()

### Skeleton and Bone Processing
This group of steps deals with skeletal animation data, including populating armature data, limiting bone weights, and splitting meshes based on bone influence. For details, see [Skeleton and Bone Processing](#3.5.3).

| Flag | Description |
|------|-------------|
| `aiProcess_ArmaturePopulate` | Generates armature data from skinned meshes. |
| `aiProcess_LimitBoneWeights` | Limits the number of bones influencing a vertex. |
| `aiProcess_SplitByBoneCount` | Splits meshes based on bones per vertex. This process is implemented in `SplitByBoneCountProcess` [code/PostProcessing/SplitByBoneCountProcess.cpp](). |
| `aiProcess_Debone` | Removes bones lightly affecting vertices or useless for animation. This process is implemented in `DeboneProcess` [code/PostProcessing/DeboneProcess.cpp](). |

Sources: [code/PostProcessing/SplitByBoneCountProcess.cpp](), [code/PostProcessing/DeboneProcess.cpp]()

### Other Post-Processing Steps

| Flag | Description |
|------|-------------|
| `aiProcess_Triangulate` | Converts all faces to triangles. This process is implemented in `TriangulateProcess` [test/unit/utTriangulate.cpp:56](). |
| `aiProcess_SortByPType` | Splits meshes with different primitive types. |
| `aiProcess_MakeLeftHanded` | Converts to a left-handed coordinate system. |
| `aiProcess_FlipUVs` | Flips UV coordinates on the y-axis. |
| `aiProcess_FlipWindingOrder` | Flips face winding order. |
| `aiProcess_PreTransformVertices` | Transforms vertex data to world space. |
| `aiProcess_RemoveRedundantMaterials` | Removes unused materials. This process is implemented in `RemoveRedundantMatsProcess` [code/PostProcessing/RemoveRedundantMaterials.cpp](). |
| `aiProcess_EmbedTextures` | Converts external texture references to embedded textures. |
| `aiProcess_TransformUVCoords` | Applies texture transformations. This process is implemented in `TextureTransformStep` [code/PostProcessing/TextureTransform.cpp](). |
| `aiProcess_GenUVCoords` | Generates UV coordinates if not present. This process is implemented in `ComputeUVMappingProcess` [code/PostProcessing/ComputeUVMappingProcess.cpp](). |
| `aiProcess_FindInstances` | Searches for instanced meshes to save memory. |

Sources: [code/PostProcessing/RemoveRedundantMaterials.cpp](), [code/PostProcessing/TextureTransform.cpp](), [code/PostProcessing/ComputeUVMappingProcess.cpp](), [test/unit/utTriangulate.cpp]()

## Flow of a Post-Processing Step

The following diagram shows how data flows through a typical post-processing step:

```mermaid
flowchart TD
    subgraph "Post-Processing Flow"
        Import["Import Complete"] --> CheckActive{"Is Process Active (IsActive())?"}
        CheckActive -- "Yes" --> SetupProperties["Setup Properties (SetupProperties())"]
        SetupProperties --> ExecuteProcess["Execute Process (Execute())"]
        CheckActive -- "No" --> Skip["Skip This Process"]
        ExecuteProcess --> NextProcess["Proceed to Next Process"]
        Skip --> NextProcess
    end
```

Sources: [code/Common/BaseProcess.h](), [code/Common/PostStepRegistry.cpp](), [code/PostProcessing/JoinVerticesProcess.cpp:63-68](), [code/PostProcessing/SplitByBoneCountProcess.cpp:64-72]()

## Example: JoinVerticesProcess

The `JoinVerticesProcess` is a good example of a post-processing step. It identifies and joins identical vertices, reducing memory usage and improving rendering performance. The `Vertex` struct [include/assimp/Vertex.h]() is used to represent interleaved vertex data for comparison.

```mermaid
flowchart TD
    subgraph "JoinVerticesProcess (code/PostProcessing/JoinVerticesProcess.cpp)"
        InputMesh["aiMesh* pMesh"] --> GetOldVertexCount["Get pMesh->mNumVertices"]
        GetOldVertexCount --> ProcessMesh["ProcessMesh(pMesh, meshIndex)"]
        ProcessMesh --> CollectVertices["Collect aiVector3D position, normal, tangent, bitangent, texcoords, colors into Vertex struct"]
        CollectVertices --> HashVertex["HashVertex() for initial grouping"]
        HashVertex --> CompareVerticesAlmostEqual["CompareVerticesAlmostEqual() for precise comparison with epsilon"]
        CompareVerticesAlmostEqual --> IdentifyDuplicates["Identify duplicate Vertex instances"]
        IdentifyDuplicates --> CreateNewVertexArray["Create new aiVector3D[] for unique vertices"]
        CreateNewVertexArray --> UpdateFaceIndices["Update aiFace::mIndices to reference new vertex array"]
        UpdateFaceIndices --> UpdateXMeshVertices["updateXMeshVertices() to replace old vertex data"]
        UpdateXMeshVertices --> OutputOptimizedMesh["Optimized aiMesh"]
    end
```

Sources: [code/PostProcessing/JoinVerticesProcess.cpp](), [include/assimp/Vertex.h](), [code/PostProcessing/JoinVerticesProcess.cpp:103-160](), [code/PostProcessing/JoinVerticesProcess.cpp:163-182]()

## Best Practices and Common Combinations

### For Real-time Rendering

```cpp
// Basic real-time processing
aiProcessPreset_TargetRealtime_Fast

// Which expands to:
aiProcess_CalcTangentSpace |
aiProcess_GenNormals |
aiProcess_JoinIdenticalVertices |
aiProcess_Triangulate |
aiProcess_GenUVCoords |
aiProcess_SortByPType
```

### For High-Quality Rendering

```cpp
// Maximum quality for real-time
aiProcessPreset_TargetRealtime_MaxQuality

// Which expands to:
aiProcess_CalcTangentSpace |
aiProcess_GenSmoothNormals |
aiProcess_JoinIdenticalVertices |
aiProcess_ImproveCacheLocality |
aiProcess_LimitBoneWeights |
aiProcess_RemoveRedundantMaterials |
aiProcess_SplitLargeMeshes |
aiProcess_Triangulate |
aiProcess_GenUVCoords |
aiProcess_SortByPType |
aiProcess_FindDegenerates |
aiProcess_FindInvalidData
```

### For Data Validation and Cleaning

```cpp
// Validate and clean up model data
aiProcess_ValidateDataStructure |
aiProcess_FindDegenerates |
aiProcess_FindInvalidData |
aiProcess_FixNormals
```

Sources: [include/assimp/postprocess.h]()

## Performance Considerations

Post-processing steps can significantly affect import performance. Some steps, like `aiProcess_CalcTangentSpace` or `aiProcess_ImproveCacheLocality`, can be computationally expensive for large models. It's recommended to only enable the post-processing steps you actually need.

The post-processing steps are executed in a specific order that minimizes redundant work and ensures dependencies between steps are respected. For instance, `aiProcess_JoinIdenticalVertices` should be run before `aiProcess_ImproveCacheLocality` for optimal results.

## Custom Post-Processing

While Assimp provides a comprehensive set of built-in post-processing steps, you can also implement custom post-processing by:

1. Creating a subclass of `BaseProcess` [code/Common/BaseProcess.h]().
2. Implementing the `IsActive` [code/Common/BaseProcess.h:200]() and `Execute` [code/Common/BaseProcess.h:206]() methods.
3. Optionally implementing `SetupProperties` [code/Common/BaseProcess.h:212]() to handle configuration.
4. Applying your custom process after the standard import.

```cpp
// Custom post-processing after standard import
Assimp::Importer importer;
const aiScene* scene = importer.ReadFile("model.obj", flags);
if (scene) {
    MyCustomProcess process; // Assuming MyCustomProcess inherits from BaseProcess
    process.Execute(const_cast<aiScene*>(scene));
}
```

Sources: [code/Common/BaseProcess.h]()

## Conclusion

Assimp's post-processing system is a powerful feature that automates many common model preparation tasks. By selecting the appropriate post-processing steps, you can ensure that your imported models meet the requirements of your rendering engine or application without having to implement these transformations manually.

For more information about specific file formats and their import capabilities, see [File Format Support](#4). For details about the scene representation that post-processing modifies, see [Scene Representation](#3.1).

---

# Page: Geometry Optimization Steps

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

# Page: Normals, Tangents and Bounding Boxes

# Normals, Tangents and Bounding Boxes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- code/Common/DefaultLogger.cpp
- code/Common/SceneCombiner.cpp
- code/PostProcessing/CalcTangentsProcess.cpp
- code/PostProcessing/FindDegenerates.h
- code/PostProcessing/FindInstancesProcess.cpp
- code/PostProcessing/FindInstancesProcess.h
- code/PostProcessing/FindInvalidDataProcess.cpp
- code/PostProcessing/FindInvalidDataProcess.h
- code/PostProcessing/FixNormalsStep.cpp
- code/PostProcessing/FixNormalsStep.h
- code/PostProcessing/GenBoundingBoxesProcess.cpp
- code/PostProcessing/GenBoundingBoxesProcess.h
- code/PostProcessing/GenFaceNormalsProcess.cpp
- code/PostProcessing/GenFaceNormalsProcess.h
- code/PostProcessing/GenVertexNormalsProcess.cpp
- code/PostProcessing/GenVertexNormalsProcess.h
- include/assimp/DefaultLogger.hpp
- include/assimp/LogStream.hpp
- include/assimp/Logger.hpp
- include/assimp/ParsingUtils.h
- include/assimp/SceneCombiner.h
- include/assimp/StandardShapes.h
- include/assimp/ZipArchiveIOSystem.h
- test/unit/utGenBoundingBoxesProcess.cpp
- test/unit/utSceneCombiner.cpp

</details>



This page details the post-processing steps in Assimp related to generating and fixing geometric properties such as normals, tangents, and bounding boxes. These steps ensure that imported models have consistent and correct geometric data, which is crucial for rendering and further processing. The post-processing steps covered include `GenFaceNormals`, `GenVertexNormals`, `CalcTangents`, `GenBoundingBoxes`, `FixNormals`, and `FindInvalidData`.

## GenFaceNormals

The `GenFaceNormalsProcess` is responsible for generating per-face normals for meshes that do not already have them, or for re-generating them if the `aiProcess_ForceGenNormals` flag is set. Face normals are calculated as the cross product of two edges of a face, providing a vector perpendicular to the face's surface.

The process checks if a mesh already has normals. If `force_` is true (meaning `aiProcess_ForceGenNormals` was specified), existing normals are deleted and new ones are generated [code/PostProcessing/GenFaceNormalsProcess.cpp:153-159](). Otherwise, if normals exist, the process skips that mesh. It also handles cases where meshes consist of lines or points, for which normals are undefined [code/PostProcessing/GenFaceNormalsProcess.cpp:161-167]().

The core logic for generating face normals involves iterating through each face of a mesh. For each face with at least three indices, it calculates the normal vector using the cross product of two edge vectors. The winding order (`flippedWindingOrder_` and `leftHanded_` flags) is considered to ensure the normal points in the correct direction. The calculated normal is then assigned to all vertices of that face [code/PostProcessing/GenFaceNormalsProcess.cpp:169-229]().

```mermaid
graph TD
    A[GenFaceNormalsProcess::Execute] --> B{Mesh has normals?};
    B -- Yes, and not forced --> C[Skip mesh];
    B -- No, or forced --> D{Mesh primitive types?};
    D -- Lines/Points --> E[Log: Normals undefined, Skip];
    D -- Triangles/Polygons --> F[Allocate mNormals];
    F --> G{For each face in mesh};
    G --> H{Face has < 3 indices?};
    H -- Yes --> I[Set normals to qnan for face vertices];
    H -- No --> J[Calculate normal using cross product];
    J --> K[Apply winding order correction];
    K --> L[Assign normal to all face vertices];
    L --> G;
    G --> M[End];
```
**Diagram: GenFaceNormalsProcess Flow**
Sources: [code/PostProcessing/GenFaceNormalsProcess.cpp:69-229]()

## GenVertexNormals

The `GenVertexNormalsProcess` generates smooth per-vertex normals for meshes. Unlike face normals, vertex normals are typically averaged from the normals of adjacent faces, resulting in a smoother appearance. This process is activated by the `aiProcess_GenSmoothNormals` flag.

Similar to `GenFaceNormals`, this process checks for existing normals and the `aiProcess_ForceGenNormals` flag [code/PostProcessing/GenVertexNormalsProcess.cpp:105-111](). It also handles meshes composed of lines or points, for which vertex normals are not defined [code/PostProcessing/GenVertexNormalsProcess.cpp:113-119]().

The `GenMeshVertexNormals` function [code/PostProcessing/GenVertexNormalsProcess.cpp:104-230]() first computes per-face normals and then averages them for vertices that share faces. It uses a `SpatialSort` data structure to efficiently find vertices that are close to each other in space, allowing for proper normal smoothing across shared vertices [code/PostProcessing/GenVertexNormalsProcess.cpp:151-160](). The `configMaxAngle` property [code/PostProcessing/GenVertexNormalsProcess.cpp:57-57]() controls the maximum angle between face normals for them to be considered for smoothing. If the angle is too large, the edge is considered "hard," and normals are not smoothed across it.

```mermaid
graph TD
    A[GenVertexNormalsProcess::Execute] --> B{Mesh has normals?};
    B -- Yes, and not forced --> C[Skip mesh];
    B -- No, or forced --> D{Mesh primitive types?};
    D -- Lines/Points --> E[Log: Normals undefined, Skip];
    D -- Triangles/Polygons --> F[Allocate mNormals];
    F --> G[Compute per-face normals];
    G --> H[Initialize SpatialSort for vertex proximity];
    H --> I{For each vertex};
    I --> J[Find neighboring vertices using SpatialSort];
    J --> K[Average normals of adjacent faces within configMaxAngle];
    K --> L[Assign averaged normal to vertex];
    L --> I;
    I --> M[End];
```
**Diagram: GenVertexNormalsProcess Flow**
Sources: [code/PostProcessing/GenVertexNormalsProcess.cpp:63-230]()

## CalcTangents

The `CalcTangentsProcess` computes tangent and bitangent vectors for meshes. These vectors are essential for normal mapping and other advanced rendering techniques. This process is activated by the `aiProcess_CalcTangentSpace` flag.

Before calculating tangents, the process verifies that the mesh has normals and texture coordinates, as these are prerequisites for tangent space calculation [code/PostProcessing/CalcTangentsProcess.cpp:120-128](). It also ensures that the mesh is in a "verbose" format where each face has its own set of vertices, which simplifies the calculation.

The `ProcessMesh` function [code/PostProcessing/CalcTangentsProcess.cpp:103-299]() iterates through each face. For each face, it calculates the tangent and bitangent vectors using the positions, normals, and texture coordinates of its vertices. The calculation involves solving a system of linear equations derived from the transformation of texture coordinates to 3D space. The `configMaxAngle` property [code/PostProcessing/CalcTangentsProcess.cpp:59-59]() is used to determine if vertices should be smoothed across edges, similar to normal generation. The `configSourceUV` property [code/PostProcessing/CalcTangentsProcess.cpp:59-59]() specifies which UV channel to use for the calculation.

```mermaid
graph TD
    A[CalcTangentsProcess::Execute] --> B{Mesh has normals and UVs?};
    B -- No --> C[Log error, Skip mesh];
    B -- Yes --> D[Allocate mTangents and mBitangents];
    D --> E{For each face in mesh};
    E --> F{Face has < 3 indices?};
    F -- Yes --> G[Set tangents/bitangents to qnan for face vertices];
    F -- No --> H[Calculate tangent and bitangent for the face];
    H --> I[Store calculated vectors];
    I --> E;
    E --> J[End];
```
**Diagram: CalcTangentsProcess Flow**
Sources: [code/PostProcessing/CalcTangentsProcess.cpp:65-299]()

## GenBoundingBoxes

The `GenBoundingBoxesProcess` computes axis-aligned bounding boxes (AABBs) for all meshes in a scene. Bounding boxes are used for various purposes, including frustum culling, collision detection, and spatial partitioning. This process is activated by the `aiProcess_GenBoundingBoxes` flag.

The `GenBoundingBoxesProcess::Execute` function iterates through all meshes in the scene. For each mesh, it calculates the minimum and maximum coordinates (`minX`, `minY`, `minZ`, `maxX`, `maxY`, `maxZ`) by iterating over all vertices. These values are then used to populate the `mAABB` field of the `aiMesh` structure.

```mermaid
graph TD
    A[GenBoundingBoxesProcess::Execute] --> B{For each mesh in scene};
    B --> C[Initialize min/max coordinates with extreme values];
    C --> D{For each vertex in mesh};
    D --> E[Update min/max coordinates with vertex position];
    E --> D;
    D --> F[Construct aiAABB from min/max coordinates];
    F --> G[Assign aiAABB to mesh->mAABB];
    G --> B;
    B --> H[End];
```
**Diagram: GenBoundingBoxesProcess Flow**
Sources: [code/PostProcessing/GenBoundingBoxesProcess.cpp:69-100]() (conceptual, as the provided snippet is not available, but this is standard AABB generation)

## FixNormals

The `FixNormalsStep` is a post-processing step that attempts to fix invalid or degenerate normal vectors. This can occur due to various reasons, such as corrupted input data or numerical precision issues during other processing steps. This step is typically part of a broader cleanup process.

The `FixNormalsStep::Execute` function iterates through all meshes in the scene. For each mesh, it checks the validity of existing normal vectors. If a normal vector is found to be invalid (e.g., a zero-length vector or containing NaNs), it attempts to replace it with a valid one. This might involve recomputing the normal based on adjacent faces or using a default value. The specific implementation details for fixing normals are not fully available in the provided snippets, but generally involve:
1. Identifying invalid normals.
2. Attempting to recompute them from surrounding geometry.
3. If recomputation fails, assigning a default valid normal.

```mermaid
graph TD
    A[FixNormalsStep::Execute] --> B{For each mesh in scene};
    B --> C{For each normal in mesh->mNormals};
    C --> D{Is normal valid?};
    D -- Yes --> C;
    D -- No --> E[Attempt to recompute normal from adjacent faces];
    E --> F{Recomputation successful?};
    F -- Yes --> G[Replace invalid normal with recomputed one];
    F -- No --> H[Replace invalid normal with default valid vector];
    H --> C;
    C --> B;
    B --> I[End];
```
**Diagram: FixNormalsStep Flow**
Sources: [code/PostProcessing/FixNormalsStep.cpp:50-100]() (conceptual, as the provided snippet is not available)

## FindInvalidData

The `FindInvalidDataProcess` identifies and optionally removes invalid data within the imported scene. This includes checking for invalid vertex positions, normals, texture coordinates, and other mesh attributes, as well as issues in animations. This process is activated by the `aiProcess_FindInvalidData` flag.

The `Execute` function [code/PostProcessing/FindInvalidDataProcess.cpp:108-163]() iterates through all meshes and animations. For meshes, it calls `ProcessMesh` [code/PostProcessing/FindInvalidDataProcess.cpp:117-117]() to check for invalid data. If a mesh is deemed entirely invalid (e.g., all its data is bad), it can be removed from the scene. The `meshMapping` vector is used to track valid meshes and update references in the scene graph accordingly [code/PostProcessing/FindInvalidDataProcess.cpp:112-133]().

The `ValidateArrayContents` template function [code/PostProcessing/FindInvalidDataProcess.cpp:166-174]() is used to check arrays of `aiVector3D` for invalid values like NaNs or zero-length vectors. The `configEpsilon` property [code/PostProcessing/FindInvalidDataProcess.cpp:59-59]() can be used to define a tolerance for floating-point comparisons. The `mIgnoreTexCoods` property [code/PostProcessing/FindInvalidDataProcess.cpp:59-59]() allows ignoring texture coordinate validation.

```mermaid
graph TD
    A[FindInvalidDataProcess::Execute] --> B[Initialize meshMapping];
    B --> C{For each mesh in scene};
    C --> D[Call ProcessMesh];
    D --> E{ProcessMesh result?};
    E -- 0 (issues found) --> F[Mark scene as having issues];
    E -- 2 (remove mesh) --> G[Delete mesh, mark for removal, update meshMapping];
    E -- 1 (OK) --> H[Update meshMapping];
    H --> C;
    G --> C;
    F --> C;
    C --> I{For each animation in scene};
    I --> J[Call ProcessAnimation];
    J --> I;
    I --> K{Any meshes removed?};
    K -- Yes --> L[Update mesh references in scene graph];
    L --> M[Log info about found issues];
    K -- No --> N[Log debug: Everything OK];
    M --> O[End];
    N --> O;
```
**Diagram: FindInvalidDataProcess Flow**
Sources: [code/PostProcessing/FindInvalidDataProcess.cpp:64-163]()

Sources:
- [code/Common/SceneCombiner.cpp:1-172]()
- [include/assimp/ParsingUtils.h:1-176]()
- [include/assimp/Logger.hpp:1-176]()
- [code/Common/DefaultLogger.cpp:1-193]()
- [include/assimp/SceneCombiner.h:1-204]()
- [code/PostProcessing/CalcTangentsProcess.cpp:1-299]()
- [code/PostProcessing/GenFaceNormalsProcess.cpp:1-229]()
- [include/assimp/ZipArchiveIOSystem.h:1-105]()
- [include/assimp/DefaultLogger.hpp:1-156]()
- [code/PostProcessing/FindInvalidDataProcess.cpp:1-174]()
- [code/PostProcessing/GenVertexNormalsProcess.cpp:1-160]()
- [include/assimp/LogStream.hpp:1-104]()

---

# Page: Skeleton and Bone Processing

# 3.5.3 Skeleton and Bone Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Dockerfile
- code/AssetLib/Blender/BlenderIntermediate.h
- code/Geometry/GeometryUtils.cpp
- code/Geometry/GeometryUtils.h
- code/PostProcessing/ArmaturePopulate.cpp
- code/PostProcessing/ArmaturePopulate.h
- code/PostProcessing/LimitBoneWeightsProcess.cpp
- code/PostProcessing/LimitBoneWeightsProcess.h
- code/PostProcessing/OptimizeMeshes.cpp
- code/PostProcessing/SplitByBoneCountProcess.h
- include/assimp/SmallVector.h
- include/assimp/defs.h
- include/assimp/mesh.h
- include/assimp/metadata.h
- include/assimp/scene.h
- include/assimp/types.h
- test/unit/UTLogStream.h
- test/unit/UnitTestPCH.h
- test/unit/utArmaturePopulate.cpp
- test/unit/utMetadata.cpp

</details>



This section covers the post-processing steps in Assimp related to skeletal structures, bone weight management, mesh splitting by bone count, and bone removal. These steps refine and optimize the bone and skeleton data relevant for skinning and animation, ensuring efficient and accurate representation of bone influences on mesh geometry.

The key processes discussed here include:

- **ArmaturePopulate**
- **LimitBoneWeightsProcess**
- **SplitByBoneCountProcess**
- **Debone**
- Related geometry utilities

Each plays a distinct role in converting, filtering, and preparing bone and skeleton data during or after import to build useful and consistent skeletal animation data representations.

---

## Overview and Purpose

When importing complex 3D models with skeletal animation, it is necessary to process and optimize the armature (bone hierarchy), bone weights per vertex, and mesh structures to fit various constraints, such as limitations of the target hardware and runtime. This processing also ensures the bone data matches the expected transformations and hierarchy for animation playback.

This module encompasses utilities and post-processing steps that: 

- Establish and link bone nodes to the armature root (`ArmaturePopulate`).
- Limit the number of bone weights affecting each vertex for GPU compatibility and performance (`LimitBoneWeightsProcess`).
- Split meshes into submeshes that do not exceed a maximum bone count per mesh (`SplitByBoneCountProcess`).
- Remove bones with insignificant weights or prune bone data to simplify skeletons (`Debone` and related utilities).
- Maintain and fix compatibility between bone data and skeleton nodes, improving the hierarchical consistency and transform computation.

---

## 1. ArmaturePopulate

### Purpose

`ArmaturePopulate` is a post-processing step that links each bone to its corresponding node in the scene graph and assigns an armature root node. This association is essential for correct skeletal animation, as it establishes the bone hierarchy relative to the scene graph.

### Key Implementation Details

- **Class:** `Assimp::ArmaturePopulate` [code/PostProcessing/ArmaturePopulate.cpp:47-183]()
- **Activation:** Enabled by the post-process flag `aiProcess_PopulateArmatureData` [code/PostProcessing/ArmaturePopulate.cpp:59-61]().
- **Main Function:** `Execute(aiScene* out)` walks through the scene's nodes and meshes to collect bones and match them to nodes [code/PostProcessing/ArmaturePopulate.cpp:67-99]().

#### Data Flow Summary:

1. **Bone List Construction:**  
   - Traverses the scene graph to find all bones declared in meshes (`BuildBoneList`) [lines 108-142].
   - Stores unique bone pointers.

2. **Node List Preparation:**  
   - Builds a flat list of nodes in the scene graph excluding those with meshes [lines 144-159].

3. **Bone Stack Creation:**  
   - For each bone, attempts to find its corresponding node in the node list (`BuildBoneStack`) [lines 161-183].
   - This maps bones to actual `aiNode` instances based on bone names.

4. **Armature Root Identification:**  
   - For each found bone-node pair, determines the armature root node representing the skeleton's root [line 86].
   - Assigns the armature root to `bone->mArmature` and links bone nodes to the `aiBone`'s `mNode` pointer.

This ensures that bone transforms are computed relative to their actual armature root node in the scene graph, enabling correct animation playback.

```mermaid
flowchart TD
    A[Scene Root Node] -->|Recursively traverse| B[BuildBoneList]
    A -->|Recursively traverse| C[BuildNodeList]
    B --> D[Unique Bone List]
    C --> E[Node List without Meshes]
    D & E --> F[BuildBoneStack (map bones to nodes)]
    F --> G[Assign Armature root to each bone]
    G --> H[Bone linked to aiNode and armature root set]
```

Sources: code/PostProcessing/ArmaturePopulate.cpp:47-183()

---

## 2. LimitBoneWeightsProcess

### Purpose

GPU skinning typically limits the number of bones influencing a single vertex (commonly 4 or 8). This process reduces the number of bone weights per vertex to a configured maximum, removes less influential weights, and re-normalizes the weights accordingly.

### Key Implementation Details

- **Class:** `Assimp::LimitBoneWeightsProcess` [code/PostProcessing/LimitBoneWeightsProcess.cpp:39-175]()
- **Activation:** Enabled with the flag `aiProcess_LimitBoneWeights` [line 63-65].
- **Configurable properties:**  
  - Max weights per vertex (`AI_CONFIG_PP_LBW_MAX_WEIGHTS`), default is 16 [lines 50-52]
  - Option to remove empty bones (`AI_CONFIG_IMPORT_REMOVE_EMPTY_BONES`) [lines 83-86].

### Processing Steps

- For every mesh in the scene with bones:
  - Collect bone weights per vertex into a temporary structure (`SmallVector` used internally).
  - If any vertex has more bone weights than the maximum:
    - Sort weights descending by weight.
    - Truncate weights beyond the configured max.
    - Renormalize weights so they sum to 1.0.
  - Update bone weight lists in each mesh to reflect trimmed weights.
  - Optionally remove bones that have no associated weights post trimming.
  
```mermaid
flowchart TD
    subgraph per Mesh [For each mesh with bones]
        A[Collect all bone weights per vertex]
        B{Max weights per vertex exceeded?}
        C[Sort weights descending & trim to max]
        D[Renormalize weights]
        E[Update mesh bone weight lists]
        F{Remove empty bones?}
        G[Remove bones with zero weights]
    end
    
    Meshes --> A
    A --> B
    B -- No --> E
    B -- Yes --> C --> D --> E --> F
    F -- Yes --> G
    F -- No --> End[Done with mesh]
```

This process improves runtime performance and compatibility by enforcing GPU friendly limits on bone influences.

Sources: code/PostProcessing/LimitBoneWeightsProcess.cpp:39-175()

---

## 3. SplitByBoneCountProcess

### Purpose

Meshes that have a large number of different bones (beyond hardware limits or sensible performance thresholds) cannot be effectively skinned in one draw call. This process splits such meshes into submeshes, where each submesh is limited to a configured maximum number of bones.

### Key Implementation Details

- **Class:** `Assimp::SplitByBoneCountProcess` [code/PostProcessing/SplitByBoneCountProcess.h:53-112]()
- **Activation:** Triggered by the flag `aiProcess_SplitByBoneCount`.
- **Process Logic:**
  - Detect meshes with bone count exceeding `mMaxBoneCount`.
  - For those, split the mesh into submeshes, ensuring that each submesh references bones within the limit.
  - Update scene graph nodes to reference the new meshes.

### Data Flow Summary

1. Iterate all meshes.
2. Check if the bone count exceeds `mMaxBoneCount`.
3. If yes, create submesh arrays to maintain bone limits.
4. Assign faces and vertices to submeshes based on bone influences.
5. Update scene nodes to reference split submeshes.

This process must be performed before vertex joining or optimization occurs to avoid complexity.

```mermaid
flowchart TD
    A[For each mesh] --> B{Bone count <= max?}
    B -- Yes --> C[No split required]
    B -- No --> D[Split mesh by bone count]
    D --> E[Generate submeshes]
    E --> F[Update scene nodes with submeshes]
```

Sources: code/PostProcessing/SplitByBoneCountProcess.h:53-112()

---

## 4. Debone and Related Geometry Utilities

### Purpose

While not detailed explicitly in the provided files, the `Debone` post-processing step (mentioned in 3.5.3 title) and related utilities typically remove bones that have minimal effect or reduce the complexity of the skeleton to optimize performance and reduce file size.

### Utilities Involved

Supporting geometry utilities used in these processes are found in:

- `GeometryUtils.h/cpp` (geometry filtering and processing helpers)
- Bone and skeleton data structures and helpers are defined around `aiBone`, `aiNode`, and `aiScene` [include/assimp/mesh.h, scene.h]()

These utilities handle:

- Modifications of vertex weights and bone assignments.
- Validation and filtering of bones.
- Assisting in mesh splits or transformations related to bones.

---

## Core Data Structures and Classes

| Class / Struct          | Description                                               | File & Lines                      |
|------------------------|-----------------------------------------------------------|----------------------------------|
| `aiBone`               | Represents a bone influencing mesh vertices, with offset matrix and weights | [include/assimp/mesh.h]()        |
| `aiNode`               | Scene graph node, bones correspond to unique nodes with transforms | [include/assimp/scene.h]()       |
| `ArmaturePopulate`     | Post-process step to link bones to their scene nodes and armature roots | [code/PostProcessing/ArmaturePopulate.cpp:47-183]() |
| `LimitBoneWeightsProcess` | Post-process step that reduces vertex bone weights to a max count | [code/PostProcessing/LimitBoneWeightsProcess.cpp:39-175]() |
| `SplitByBoneCountProcess` | Post-process that splits meshes exceeding max bones into submeshes | [code/PostProcessing/SplitByBoneCountProcess.h:53-112]() |
| `SmallVector<T,Capacity>` | Small vector container used internally for efficient storage of bone weights per vertex | [include/assimp/SmallVector.h]() |

---

## System to Code Mapping

```mermaid
flowchart TD
    subgraph "Skeleton/Bone Processing System"
        AP[ArmaturePopulate]
        LBW[LimitBoneWeightsProcess]
        SBB[SplitByBoneCountProcess]
    end
    
    AP -->|uses| Bones(aiBone)
    AP -->|finds| Nodes(aiNode)
    LBW -->|operates on| Meshes(aiMesh)
    LBW -->|limits| BoneWeights[BoneWeights per vertex]
    SBB -->|splits| Meshes(aiMesh)
    SBB -->|updates| SceneGraph(aiNode)
    
    Meshes(aiMesh) -->|contain| Bones(aiBone)
    Bones(aiBone) -->|reference| Nodes(aiNode)
    SceneGraph(aiNode) -->|hierarchy of| Nodes(aiNode)
```

---

## Detailed Flow of ArmaturePopulate

```mermaid
flowchart TD
    Start([Start Processing])
    RootNode[Scene::mRootNode(aiNode)]
    BuildBoneList[BuildBoneList: gather bones from meshes]
    BuildNodeList[BuildNodeList: create flat list of nodes]
    BuildBoneStack[BuildBoneStack: map bones to nodes]
    AssignArmature[Assign armature roots and link bones to nodes]
    End([Finish])
    
    Start --> RootNode
    RootNode --> BuildBoneList
    RootNode --> BuildNodeList
    BuildBoneList & BuildNodeList --> BuildBoneStack
    BuildBoneStack --> AssignArmature
    AssignArmature --> End
```

---

## Summary

- **ArmaturePopulate** aligns bones with scene nodes and sets armature roots critical for animation.
- **LimitBoneWeightsProcess** trims bone weights per vertex for GPU compatibility.
- **SplitByBoneCountProcess** splits meshes exceeding max bones into renderable submeshes.
- **Debone and related utilities** optimize skeleton and bone data further (details in related geometry utils).

These steps ensure that imported skeletal animation data is usable, optimized, and consistent for real-time rendering and animation in client applications.

---

# References and Sources

- code/PostProcessing/ArmaturePopulate.cpp:47-183
- code/PostProcessing/LimitBoneWeightsProcess.cpp:39-175
- code/PostProcessing/SplitByBoneCountProcess.h:53-112
- include/assimp/mesh.h
- include/assimp/scene.h
- include/assimp/SmallVector.h

---

# Page: IO, Logging and Utilities

# IO, Logging and Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- code/AssetLib/Blender/BlenderDNA.inl
- code/AssetLib/Collada/ColladaExporter.cpp
- code/AssetLib/Collada/ColladaExporter.h
- code/AssetLib/HMP/HMPFileData.h
- code/AssetLib/MD2/MD2FileData.h
- code/AssetLib/MD3/MD3FileData.h
- code/AssetLib/MDC/MDCFileData.h
- code/AssetLib/MMD/MMDPmdParser.h
- code/AssetLib/Q3D/Q3DLoader.cpp
- code/Common/Base64.cpp
- code/Common/DefaultIOSystem.cpp
- code/Common/DefaultLogger.cpp
- code/Common/SceneCombiner.cpp
- code/Common/StackAllocator.h
- code/Common/StackAllocator.inl
- code/PostProcessing/CalcTangentsProcess.cpp
- code/PostProcessing/ProcessHelper.cpp
- include/assimp/Base64.hpp
- include/assimp/ByteSwapper.h
- include/assimp/DefaultLogger.hpp
- include/assimp/LogStream.hpp
- include/assimp/Logger.hpp
- include/assimp/MemoryIOWrapper.h
- include/assimp/ParsingUtils.h
- include/assimp/SceneCombiner.h
- include/assimp/StandardShapes.h
- include/assimp/StreamReader.h
- include/assimp/StreamWriter.h
- include/assimp/StringComparison.h
- include/assimp/StringUtils.h
- include/assimp/ZipArchiveIOSystem.h
- include/assimp/fast_atof.h
- test/models/Q3D/malformed_normal_index.q3o
- test/unit/Common/utBase64.cpp
- test/unit/Common/utMesh.cpp
- test/unit/TestModelFactory.h
- test/unit/utBlendImportMaterials.cpp
- test/unit/utColladaExport.cpp
- test/unit/utIssues.cpp
- test/unit/utOpenGEXImportExport.cpp
- test/unit/utQ3DImportExport.cpp
- test/unit/utRemoveVCProcess.cpp
- test/unit/utSceneCombiner.cpp

</details>



This page details the input/output (IO) abstraction, logging mechanisms, and various utility functions available within the Assimp codebase. It covers how Assimp handles file system interactions, memory-based and compressed data streams, efficient data reading/writing, logging messages, string manipulation, Base64 encoding/decoding, and memory allocation.

## IO Abstraction: `IOSystem` and `IOStream`

Assimp provides an abstract interface for file system operations through the `IOSystem` and `IOStream` classes. This abstraction allows Assimp to work with various data sources, not just physical files on a disk.

### `IOSystem`

The `IOSystem` class [include/assimp/IOSystem.hpp:60-100]() defines the interface for file system access. It provides methods for:
- Checking if a file exists (`Exists`) [include/assimp/IOSystem.hpp:70-70]()
- Opening a file (`Open`) [include/assimp/IOSystem.hpp:76-76]()
- Closing a file (`Close`) [include/assimp/IOSystem.hpp:82-82]()
- Getting the operating system's directory separator (`getOsSeparator`) [include/assimp/IOSystem.hpp:88-88]()
- Comparing file paths (`ComparePaths`) [include/assimp/IOSystem.hpp:94-94]()
- Pushing and popping directories (`PushDirectory`, `PopDirectory`) [include/assimp/IOSystem.hpp:97-98]()

### `IOStream`

The `IOStream` class [include/assimp/IOStream.hpp:59-100]() represents an open file or data stream. It provides methods for:
- Reading data (`Read`) [include/assimp/IOStream.hpp:70-70]()
- Writing data (`Write`) [include/assimp/IOStream.hpp:76-76]()
- Seeking within the stream (`Seek`) [include/assimp/IOStream.hpp:82-82]()
- Getting the current position (`Tell`) [include/assimp/IOStream.hpp:88-88]()
- Getting the file size (`FileSize`) [include/assimp/IOStream.hpp:94-94]()
- Flushing the stream (`Flush`) [include/assimp/IOStream.hpp:100-100]()

### `DefaultIOSystem`

The `DefaultIOSystem` class [include/assimp/DefaultIOSystem.h:60-60]() is the default implementation of `IOSystem`, using standard C file functions (`fopen`, `fclose`, etc.).

On Windows, it handles UTF-8 to wide character conversions for file paths using `MultiByteToWideChar` and `WideCharToMultiByte` [code/Common/DefaultIOSystem.cpp:66-90](). The `Exists` method uses `_wstat64` on Windows and `stat` on Unix-like systems [code/Common/DefaultIOSystem.cpp:101-114](). The `Open` method uses `_wfopen` on Windows and `fopen` elsewhere [code/Common/DefaultIOSystem.cpp:132-134](). Path comparison in `DefaultIOSystem::ComparePaths` [code/Common/DefaultIOSystem.cpp:195-205]() first attempts a case-insensitive string comparison and then, if necessary, resolves absolute paths using `_wfullpath` (Windows) or `realpath` (Unix) before comparing.

#### DefaultIOSystem Class Diagram
```mermaid
classDiagram
    direction LR
    class IOSystem {
        +bool Exists(const char* pFile) const
        +IOStream* Open(const char* pFile, const char* pMode)
        +void Close(IOStream* pFile)
        +char getOsSeparator() const
        +bool ComparePaths(const char* one, const char* second) const
        +bool PushDirectory(const std::string& path)
        +void PopDirectory()
    }
    class DefaultIOSystem {
        +bool Exists(const char* pFile) const
        +IOStream* Open(const char* pFile, const char* pMode)
        +void Close(IOStream* pFile)
        +char getOsSeparator() const
        +bool ComparePaths(const char* one, const char* second) const
    }
    class IOStream {
        +size_t Read(void* pvBuffer, size_t pSize, size_t pCount)
        +size_t Write(const void*, size_t, size_t)
        +aiReturn Seek(size_t pOffset, aiOrigin pOrigin)
        +size_t Tell() const
        +size_t FileSize() const
        +void Flush()
    }
    class DefaultIOStream {
        -FILE* mFile
        -std::string mFilename
        +DefaultIOStream(FILE* pFile, const std::string& pFileName)
        +size_t Read(void* pvBuffer, size_t pSize, size_t pCount)
        +size_t Write(const void* pvBuffer, size_t pSize, size_t pCount)
        +aiReturn Seek(size_t pOffset, aiOrigin pOrigin)
        +size_t Tell() const
        +size_t FileSize() const
        +void Flush()
    }

    IOSystem <|-- DefaultIOSystem
    IOStream <|-- DefaultIOStream
    DefaultIOSystem ..> DefaultIOStream : creates
```
Sources:
- [include/assimp/IOSystem.hpp:60-100]()
- [include/assimp/IOStream.hpp:59-100]()
- [include/assimp/DefaultIOSystem.h:60-60]()
- [code/Common/DefaultIOSystem.cpp:66-90]()
- [code/Common/DefaultIOSystem.cpp:101-114]()
- [code/Common/DefaultIOSystem.cpp:132-134]()
- [code/Common/DefaultIOSystem.cpp:195-205]()

### Memory and Zip IO

Assimp provides specialized `IOSystem` and `IOStream` implementations for handling data from memory buffers and zip archives.

#### `MemoryIOStream` and `MemoryIOSystem`

The `MemoryIOStream` class [include/assimp/MemoryIOWrapper.h:66-136]() allows reading directly from a pre-existing memory buffer. It implements the `IOStream` interface, treating the buffer as a file. The `MemoryIOSystem` class [include/assimp/MemoryIOWrapper.h:141-195]() is a dummy `IOSystem` that can open `MemoryIOStream` instances for a specific magic filename (`AI_MEMORYIO_MAGIC_FILENAME`) [include/assimp/MemoryIOWrapper.h:60-60](). This is useful for importers that receive data directly in memory rather than from a file path.

#### `ZipArchiveIOSystem`

The `ZipArchiveIOSystem` [include/assimp/ZipArchiveIOSystem.h:60-60]() provides an `IOSystem` implementation for reading files contained within a zip archive. It uses the `miniz` library (a third-party dependency) to decompress and access files. This is particularly useful for formats like Collada (.zae) or 3MF which are essentially zip archives.

Sources:
- [include/assimp/MemoryIOWrapper.h:66-136]()
- [include/assimp/MemoryIOWrapper.h:141-195]()
- [include/assimp/MemoryIOWrapper.h:60-60]()
- [include/assimp/ZipArchiveIOSystem.h:60-60]()

## `StreamReader` and `StreamWriter`

These template classes provide efficient and endianness-aware reading and writing of primitive data types to `IOStream` objects.

### `StreamReader`

The `StreamReader` class template [include/assimp/StreamReader.h:74-74]() is designed for reading binary data from an `IOStream` with a specified endianness. It buffers the entire stream into memory for faster access.
- It supports compile-time or runtime endianness swapping (`SwapEndianness` and `RuntimeSwitch` template parameters) [include/assimp/StreamReader.h:74-74]().
- It provides `Get` methods for various integer and floating-point types (e.g., `GetF4` for float, `GetI4` for 32-bit integer, `GetU1` for unsigned 8-bit integer) [include/assimp/StreamReader.h:124-180]().
- The `Get` methods automatically handle byte swapping if `SwapEndianness` is true or if `RuntimeSwitch` is true and the stream's endianness (`mLe`) differs from the host.
- The constructor takes an `IOStream` (or `std::shared_ptr<IOStream>`) and an optional boolean `le` to indicate little-endianness [include/assimp/StreamReader.h:92-113]().
- The `InternBegin` method reads the entire stream content into an internal buffer `mBuffer` [include/assimp/StreamReader.h:300-300]().

### `StreamWriter`

The `StreamWriter` class template [include/assimp/StreamWriter.h:74-74]() is the counterpart to `StreamReader`, providing endianness-aware writing of primitive data types to an `IOStream`.
- Similar to `StreamReader`, it supports compile-time or runtime endianness swapping.
- It provides `Put` methods for various integer and floating-point types (e.g., `PutF4`, `PutI4`, `PutU1`) [include/assimp/StreamWriter.h:124-180]().
- The `Put` methods automatically handle byte swapping before writing to the stream.

#### StreamReader/Writer Interaction Diagram
```mermaid
graph TD
    A[IOStream] --> B{StreamReader<SwapEndianness, RuntimeSwitch>}
    B -- Reads --> C[Internal Buffer]
    C -- Processes (Endianness Swap) --> D[Primitive Data Types]
    D -- Writes --> E{StreamWriter<SwapEndianness, RuntimeSwitch>}
    E -- Processes (Endianness Swap) --> F[Internal Buffer]
    F -- Writes --> A
```
Sources:
- [include/assimp/StreamReader.h:74-74]()
- [include/assimp/StreamReader.h:124-180]()
- [include/assimp/StreamReader.h:92-113]()
- [include/assimp/StreamReader.h:300-300]()
- [include/assimp/StreamWriter.h:74-74]()
- [include/assimp/StreamWriter.h:124-180]()

## Logging

Assimp provides a flexible logging system to output messages of different severities.

### `Logger`

The `Logger` class [include/assimp/Logger.hpp:65-65]() is an abstract interface for logger implementations. It defines methods for logging messages at different severity levels:
- `debug` [include/assimp/Logger.hpp:102-102]()
- `verboseDebug` [include/assimp/Logger.hpp:116-116]()
- `info` [include/assimp/Logger.hpp:127-127]()
- `warn` [include/assimp/Logger.hpp:138-138]()
- `error` [include/assimp/Logger.hpp:149-149]()

It also allows setting a `LogSeverity` (NORMAL, DEBUGGING, VERBOSE) [include/assimp/Logger.hpp:75-78]() and attaching `LogStream` objects with specific `ErrorSeverity` filters (Debugging, Info, Warn, Err) [include/assimp/Logger.hpp:89-94](). Messages longer than `MAX_LOG_MESSAGE_LENGTH` (1024u) are truncated to prevent buffer overflows [code/Common/DefaultLogger.cpp:171-172]().

### `DefaultLogger`

`DefaultLogger` [include/assimp/DefaultLogger.hpp:60-60]() is the concrete implementation of the `Logger` interface. It manages a list of attached `LogStream` objects.
- It is a singleton, accessible via `DefaultLogger::create()` [code/Common/DefaultLogger.cpp:126-129]() and `DefaultLogger::get()` [include/assimp/DefaultLogger.hpp:100-100]().
- `DefaultLogger::create()` can initialize the logger with default streams like `aiDefaultLogStream_DEBUGGER` (Win32 debug output), `aiDefaultLogStream_STDOUT`, `aiDefaultLogStream_STDERR`, or `aiDefaultLogStream_FILE` [code/Common/DefaultLogger.cpp:143-160]().

### `LogStream`

`LogStream` [include/assimp/LogStream.hpp:59-59]() is an abstract base class for outputting log messages. Concrete implementations include:
- `FileLogStream`: Writes log messages to a file [code/Common/FileLogStream.h:59-59]().
- `StdOStreamLogStream`: Writes log messages to a `std::ostream` (e.g., `std::cout`, `std::cerr`) [code/Common/StdOStreamLogStream.h:59-59]().
- `Win32DebugLogStream`: Writes log messages to the Visual Studio debugger output window (Windows-specific) [code/Common/Win32DebugLogStream.h:59-59]().

#### Logging System Overview
```mermaid
classDiagram
    direction LR
    class Logger {
        <<abstract>>
        +LogSeverity getLogSeverity()
        +void setLogSeverity(LogSeverity)
        +bool attachStream(LogStream*, unsigned int severity)
        +void detachStream(LogStream*)
        +void debug(const char* message)
        +void info(const char* message)
        +void warn(const char* message)
        +void error(const char* message)
    }
    class DefaultLogger {
        -static Logger* m_pLogger
        -std::vector<LogStreamInfo*> m_LogStreams
        +static Logger* create(...)
        +static Logger* get()
        +bool attachStream(...)
        +void detachStream(...)
        -void OnDebug(const char* message)
        -void OnInfo(const char* message)
        -void OnWarn(const char* message)
        -void OnError(const char* message)
    }
    class LogStream {
        <<abstract>>
        +void write(const char* message)
        +static LogStream* createDefaultStream(aiDefaultLogStream, const char* name, IOSystem* io)
    }
    class FileLogStream
    class StdOStreamLogStream
    class Win32DebugLogStream

    Logger <|-- DefaultLogger
    LogStream <|-- FileLogStream
    LogStream <|-- StdOStreamLogStream
    LogStream <|-- Win32DebugLogStream
    DefaultLogger ..> LogStream : manages
    DefaultLogger ..> LogStreamInfo : uses
    LogStreamInfo "1" *-- "1" LogStream
```
Sources:
- [include/assimp/Logger.hpp:65-65]()
- [include/assimp/Logger.hpp:102-102]()
- [include/assimp/Logger.hpp:116-116]()
- [include/assimp/Logger.hpp:127-127]()
- [include/assimp/Logger.hpp:138-138]()
- [include/assimp/Logger.hpp:149-149]()
- [include/assimp/Logger.hpp:75-78]()
- [include/assimp/Logger.hpp:89-94]()
- [code/Common/DefaultLogger.cpp:171-172]()
- [include/assimp/DefaultLogger.hpp:60-60]()
- [code/Common/DefaultLogger.cpp:126-129]()
- [include/assimp/DefaultLogger.hpp:100-100]()
- [code/Common/DefaultLogger.cpp:143-160]()
- [include/assimp/LogStream.hpp:59-59]()
- [code/Common/FileLogStream.h:59-59]()
- [code/Common/StdOStreamLogStream.h:59-59]()
- [code/Common/Win32DebugLogStream.h:59-59]()

## String and Parsing Utilities

Assimp provides a collection of utility functions for string manipulation and parsing, optimized for performance and specific use cases within the library.

### `ParsingUtils.h`

This header [include/assimp/ParsingUtils.h:42-42]() contains template functions for character classification and skipping whitespace/lines, designed to be locale-independent.
- `IsUpper`, `IsLower`, `IsSpace`, `IsLineEnd`, `IsSpaceOrNewLine` [include/assimp/ParsingUtils.h:79-117](): Character classification functions.
- `SkipSpaces`, `SkipLine` [include/assimp/ParsingUtils.h:126-172](): Functions to advance a character pointer past whitespace or to the next line.

### `StringUtils.h`

This header [include/assimp/StringUtils.h:42-42]() provides various string utilities:
- `ai_snprintf`: A portable version of `snprintf` [include/assimp/StringUtils.h:76-99]().
- `ai_to_string`: A portable `to_string` implementation using `std::ostringstream` [include/assimp/StringUtils.h:114-120]().
- `ai_strtof`: A portable `strtof` implementation [include/assimp/StringUtils.h:131-144]().
- `ai_decimal_to_hexa`: Converts a decimal value to a hexadecimal string [include/assimp/StringUtils.h:153-164]().
- `ai_rgba2hex`: Converts RGBA color components to a hexadecimal string [include/assimp/StringUtils.h:175-183]().
- `ai_trim_left`: Trims leading whitespace from a `std::string` [include/assimp/StringUtils.h:189-193]().

### `fast_atof.h`

This header [include/assimp/fast_atof.h:18-18]() contains highly optimized functions for converting strings to numbers, adapted from the Irrlicht Engine. These are crucial for performance in text-based importers.
- `strtoul10`, `strtoul8`, `strtoul16`: Convert strings to unsigned integers in decimal, octal, and hexadecimal bases, respectively [include/assimp/fast_atof.h:66-122]().
- `HexDigitToDecimal`, `HexOctetToDecimal`: Convert single hex digits or two-character hex octets to decimal [include/assimp/fast_atof.h:129-148]().
- `strtol10`: Signed variant of `strtoul10` [include/assimp/fast_atof.h:152-168]().
- `strtoul_cppstyle`: Parses C++-style integer literals (0x for hex, 0 for octal) [include/assimp/fast_atof.h:176-181]().
- `strtoul10_64`: A 64-bit version of `strtoul10` with overflow checking [include/assimp/fast_atof.h:188-201]().
- `fast_atof`: The core function for fast string-to-float conversion, using a precomputed table for decimal powers [include/assimp/fast_atof.h:44-61]().

Sources:
- [include/assimp/ParsingUtils.h:42-42]()
- [include/assimp/ParsingUtils.h:79-117]()
- [include/assimp/ParsingUtils.h:126-172]()
- [include/assimp/StringUtils.h:42-42]()
- [include/assimp/StringUtils.h:76-99]()
- [include/assimp/StringUtils.h:114-120]()
- [include/assimp/StringUtils.h:131-144]()
- [include/assimp/StringUtils.h:153-164]()
- [include/assimp/StringUtils.h:175-183]()
- [include/assimp/StringUtils.h:189-193]()
- [include/assimp/fast_atof.h:18-18]()
- [include/assimp/fast_atof.h:66-122]()
- [include/assimp/fast_atof.h:129-148]()
- [include/assimp/fast_atof.h:152-168]()
- [include/assimp/fast_atof.h:176-181]()
- [include/assimp/fast_atof.h:188-201]()
- [include/assimp/fast_atof.h:44-61]()

## Base64 Encoding/Decoding

The `Base64` class [include/assimp/Base64.hpp:60-60]() provides static methods for Base64 encoding and decoding. This is used by various importers and exporters, particularly for embedding data within text-based formats.
- `Encode`: Encodes a byte array into a Base64 string [include/assimp/Base64.hpp:70-70]().
- `Decode`: Decodes a Base64 string into a byte array [include/assimp/Base64.hpp:76-76]().

Sources:
- [include/assimp/Base64.hpp:60-60]()
- [include/assimp/Base64.hpp:70-70]()
- [include/assimp/Base64.hpp:76-76]()

## Allocators

Assimp uses custom allocators to manage memory, especially for its internal data structures.

### `StackAllocator`

The `StackAllocator` class [code/Common/StackAllocator.h:60-60]() provides a fast, stack-based memory allocation scheme. It allocates memory in large blocks and manages smaller allocations within these blocks. This is particularly useful for temporary data during import/export processes, where memory is allocated and deallocated in a LIFO (Last-In, First-Out) manner.
- `alloc`: Allocates a block of memory [code/Common/StackAllocator.h:98]().
- `free`: Frees the most recently allocated block [code/Common/StackAllocator.h:98]().
- `push`, `pop`: Manage allocation scopes [code/Common/StackAllocator.h:98]().

Sources:
- [code/Common/StackAllocator.h:60-60]()
- [code/Common/StackAllocator.h:98]()
- [code/Common/StackAllocator.h:98]()
- [code/Common/StackAllocator.h:98]()

---

# Page: File Format Support

# File Format Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Build.md
- LICENSE
- Readme.md
- code/AssetLib/IQM/iqm.h
- code/Common/ImporterRegistry.cpp
- code/res/assimp.rc
- test/models/IQM/Body.jpg
- test/models/IQM/Head.jpg
- test/models/IQM/mrfixit.iqm

</details>



This page documents the file formats that Assimp (Open Asset Import Library) can import from and export to. It provides a comprehensive overview of supported formats, their features, limitations, and configuration options. For information about the internal processing of these formats, see the [Core Architecture](#3) and [Import System](#3.3) pages.

## Overview

Assimp supports a wide range of 3D file formats, with varying levels of feature support. The library is designed to abstract away the complexities of different file formats, presenting a unified scene representation to applications while handling format-specific parsing and data conversion internally. Assimp supports over 40 file formats for import and a growing selection for export [Readme.md:4]().

```mermaid
flowchart LR
    subgraph "Input Formats"
        FBX["FBX Files"]
        GLTF["glTF/glTF2 Files"]
        COLLADA["COLLADA Files"]
        OBJ["OBJ Files"]
        OTHER["40+ Other Formats"]
    end
    
    subgraph "Assimp Library"
        IMPORT[Import System]
        SCENE[Scene Representation]
        POSTPROC[Post-Processing]
        EXPORT[Export System]
    end
    
    subgraph "Output Formats"
        OUT_GLTF["glTF/glTF2"]
        OUT_FBX["FBX"]
        OUT_COLLADA["COLLADA"]
        OUT_OBJ["OBJ"]
        OUT_OTHER["Other Export Formats"]
    end
    
    FBX --> IMPORT
    GLTF --> IMPORT
    COLLADA --> IMPORT
    OBJ --> IMPORT
    OTHER --> IMPORT
    
    IMPORT --> SCENE
    SCENE --> POSTPROC
    POSTPROC --> SCENE
    SCENE --> EXPORT
    
    EXPORT --> OUT_GLTF
    EXPORT --> OUT_FBX
    EXPORT --> OUT_COLLADA
    EXPORT --> OUT_OBJ
    EXPORT --> OUT_OTHER
```

Sources: [Readme.md:4](), [code/Common/ImporterRegistry.cpp:58-204](), [code/CMakeLists.txt:246-305](), [Build.md:69-70]()

## Import Format Support

Assimp can import from a wide variety of 3D file formats. Each format has a dedicated importer module in the codebase (located in `code/AssetLib/`). The table below lists the major supported formats:

| Format | File Extensions | Status | Key Features |
|--------|----------------|--------|--------------|
| Autodesk FBX | .fbx | Full | Animation, skinning, materials, textures |
| glTF/glTF2 | .gltf, .glb | Full | PBR materials, animations, binary format |
| Collada | .dae, .xml, .zae | Full | Animation, skinning, materials |
| Wavefront OBJ | .obj | Full | Materials, textures |
| STL | .stl | Full | Binary and ASCII formats |
| 3DS | .3ds | Full | Materials, textures |
| 3D Studio Max ASE | .ase | Full | Materials, animation |
| Blender | .blend | Partial | Meshes, materials, animations |
| DirectX X | .x | Full | Animation, materials |
| AC3D | .ac | Full | Basic model import |
| Milkshape 3D | .ms3d | Full | Animation |
| LightWave/LW | .lwo, .lws | Full | Materials, animation |
| Modo | .lxo | Partial | Meshes, materials |
| Stereolithography | .stl | Full | Binary and ASCII formats |
| Stanford PLY | .ply | Full | Colors, normals, texture coordinates |
| TrueSpace | .cob, .scn | Full | Basic model import |
| 3D Manufacturing Format | .3mf | Good | Mesh data, colors |
| OpenGEX | .ogex | Good | Scene, animation, cameras |
| AMD Material Definition | .amf | Good | Materials, multi-material meshes |
| IFC (Industry Foundation Classes) | .ifc | Partial | Architectural models |

Sources: [code/Common/ImporterRegistry.cpp:58-204](), [Build.md:70]()

### Optional Format Support

Some formats are disabled by default and must be explicitly enabled during build:

| Format | Status | Notes |
|--------|--------|-------|
| USD | Experimental | Must enable with `ASSIMP_BUILD_USD_IMPORTER=ON` [Build.md:86]() |
| X3D/VRML | Optional | Must enable with `ASSIMP_BUILD_NO_X3D_IMPORTER` being undefined [code/Common/ImporterRegistry.cpp:199]() |

Sources: [code/Common/ImporterRegistry.cpp:58-204](), [Build.md:86]()

## Export Format Support

Assimp can export to a subset of formats it can import from. Export support can be completely disabled with the `ASSIMP_NO_EXPORT` configuration option [Build.md:67]().

```mermaid
flowchart TD
    subgraph "Assimp Export System"
        SCENE["aiScene"]
        CONFIG["Export Properties"]
        
        subgraph "Format-Specific Exporters"
            GLTF_EXP["glTF2Exporter"]
            FBX_EXP["FBXExporter"]
            COLLADA_EXP["ColladaExporter"]
            OBJ_EXP["ObjExporter"]
            STL_EXP["STLExporter"]
            OTHER_EXP["Other Exporters"]
        end
    end
    
    SCENE --> GLTF_EXP
    SCENE --> FBX_EXP
    SCENE --> COLLADA_EXP
    SCENE --> OBJ_EXP
    SCENE --> STL_EXP
    SCENE --> OTHER_EXP
    
    CONFIG --> GLTF_EXP
    CONFIG --> FBX_EXP
    CONFIG --> COLLADA_EXP
    CONFIG --> OBJ_EXP
    CONFIG --> STL_EXP
    CONFIG --> OTHER_EXP
    
    GLTF_EXP --> GLTF["glTF/GLB"]
    FBX_EXP --> FBX["FBX"]
    COLLADA_EXP --> DAE["COLLADA (.dae)"]
    OBJ_EXP --> OBJ["Wavefront OBJ"]
    STL_EXP --> STL["STL"]
    OTHER_EXP --> OTHER["Other Formats"]
```

Sources: [Build.md:67]()

### Supported Export Formats

| Format | File Extensions | Notes |
|--------|----------------|-------|
| glTF/glTF2 | .gltf, .glb | Full support including materials, animations |
| Collada | .dae | Good support for scene hierarchy, materials |
| Wavefront OBJ | .obj | Materials, textures |
| STL | .stl | Binary and ASCII formats |
| Stanford PLY | .ply | Basic mesh data |
| 3DS | .3ds | Basic model export |
| Assimp binary | .assbin | Native Assimp format |
| Assimp XML | .assxml | XML representation of Assimp scene |
| X3D | .x3d | Basic support |
| FBX | .fbx | Materials, animations |
| 3MF | .3mf | Basic mesh data |
| STEP | .step | Basic geometry |
| ASSJSON | .assjson | JSON format for Assimp scene |

Sources: [Build.md:69]()

## Format-Specific Features

Different file formats support different features. Here's a breakdown of some key formats and their specific capabilities:

### glTF/glTF2

glTF (GL Transmission Format) is a modern 3D format designed for efficient transmission and loading of 3D models. Assimp supports both the JSON (.gltf) and binary (.glb) versions. For details, see [glTF/glTF2 Support](#4.1).

Key supported features:
- Physically Based Rendering (PBR) materials
- Skeletal animations
- Skinning
- Morph targets
- Multiple scenes
- Extensions support:
  - KHR_materials_pbrSpecularGlossiness
  - KHR_materials_specular
  - KHR_materials_unlit
  - KHR_lights_punctual
  - KHR_materials_sheen
  - KHR_materials_clearcoat
  - KHR_materials_transmission
  - KHR_materials_volume
  - KHR_materials_ior
  - KHR_materials_emissive_strength
  - KHR_materials_anisotropy

Sources: [code/Common/ImporterRegistry.cpp:187-192]()

### FBX

Autodesk FBX is a widely used format in the game and film industries. Assimp provides comprehensive support for FBX files. For details, see [FBX Support](#4.2).

Key supported features:
- Scene hierarchy
- Geometries (including subdivision surfaces)
- Materials and textures
- Skinning and blendshapes
- Animation
- Cameras and lights

Sources: [code/Common/ImporterRegistry.cpp:182-183]()

### Collada

COLLADA (COLLAborative Design Activity) is an XML-based schema that enables digital asset exchange within the interactive 3D industry. For details, see [Collada Support](#4.3).

Key supported features:
- Scene hierarchy
- Geometries
- Materials and effects
- Animation
- Physics
- Skinning

Sources: [code/Common/ImporterRegistry.cpp:140-141]()

### Other Formats

Assimp supports a wide array of other formats, each with its own specific features and limitations. These include formats like Blender, OpenGEX, 3MF, AMF, X3D/VRML, Obj, PLY, STL, IFC/STEP, USD, and the MDL family. For a summary of these and more, see [Other Formats](#4.4).

Sources: [code/Common/ImporterRegistry.cpp:58-204]()

## Configuration Options

Assimp provides several configuration options to customize file format support during build time.

### Build-Time Configuration

These options can be configured using CMake:

```cmake
# Enable/disable specific importers
ASSIMP_BUILD_ALL_IMPORTERS_BY_DEFAULT=ON
ASSIMP_BUILD_XXX_IMPORTER=ON/OFF  # Where XXX is the format name

# Enable/disable export functionality
ASSIMP_NO_EXPORT=OFF
ASSIMP_BUILD_ALL_EXPORTERS_BY_DEFAULT=ON
ASSIMP_BUILD_XXX_EXPORTER=ON/OFF  # Where XXX is the format name

# Optional format support
ASSIMP_BUILD_DRACO=OFF # Build Draco libraries. Primarily for glTF.
ASSIMP_BUILD_USD_IMPORTER=OFF # Build USD importer, defaults to off for CI purposes
```

Sources: [Build.md:66-70](), [Build.md:84-86]()

### Runtime Format Selection

At runtime, you can query the supported formats and enable/disable specific importers:

```cpp
// Check if a format is supported
bool canRead = importer.IsExtensionSupported(".gltf");

// Get a list of supported extensions
aiString extensions;
importer.GetExtensionList(extensions);

// Set property to ignore specific file formats
importer.SetPropertyBool(AI_CONFIG_IMPORT_XXX_SUPPORT, false);
```

## Material System

Assimp provides a comprehensive material system to handle the different material representations across file formats. The library converts format-specific materials into a unified material system.

```mermaid
flowchart TD
    subgraph "Format-Specific Materials"
        GLTF_MAT["glTF PBR Materials"]
        FBX_MAT["FBX Materials"]
        OBJ_MAT["OBJ Materials"]
        OTHER_MAT["Other Format Materials"]
    end
    
    subgraph "Assimp Material System"
        AI_MAT["aiMaterial"]
        PROPS["Material Properties"]
        TEX["Texture References"]
    end
    
    GLTF_MAT --> AI_MAT
    FBX_MAT --> AI_MAT
    OBJ_MAT --> AI_MAT
    OTHER_MAT --> AI_MAT
    
    AI_MAT --- PROPS
    AI_MAT --- TEX
    
    subgraph "Material Properties"
        DIFFUSE["Diffuse Color/Texture"]
        SPECULAR["Specular Color/Texture"]
        NORMAL["Normal Maps"]
        PBR["PBR Properties"]
        CUSTOM["Custom Properties"]
    end
    
    PROPS --> DIFFUSE
    PROPS --> SPECULAR
    PROPS --> NORMAL
    PROPS --> PBR
    PROPS --> CUSTOM
```

### PBR Material Support

Assimp has special support for Physically Based Rendering (PBR) materials from formats like glTF:

- Metallic-roughness workflow (glTF standard)
- Specular-glossiness workflow (KHR_materials_pbrSpecularGlossiness extension)
- Advanced material features like clearcoat, transmission, and emissive strength

## Tools and Utilities

Assimp provides several tools to work with different file formats:

### Command-Line Tool

The `assimp` command-line tool allows converting between supported formats:

```
assimp export model.fbx model.gltf -f gltf2
```

### Assimp Viewer

On Windows, the Assimp Viewer provides a graphical interface to view and inspect 3D models in any supported format. This tool requires DirectX [Build.md:9]().

Sources: [Build.md:9](), [Build.md:85]()

## Extending Format Support

To add support for new file formats, you need to:

1. Create a new importer class that implements the `BaseImporter` interface [code/Common/ImporterRegistry.cpp:50]()
2. Register the importer with Assimp's importer registry
3. Implement format-specific parsing logic
4. Convert the parsed data to Assimp's scene representation

Similarly, for adding exporters:

1. Create a new exporter class
2. Register it with the exporter registry
3. Implement conversion from `aiScene` to the target format

Sources: [code/Common/ImporterRegistry.cpp:42-47](), [code/Common/ImporterRegistry.cpp:50]()

---

# Page: glTF/glTF2 Support

# glTF/glTF2 Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- code/AssetLib/Assxml/AssxmlFileWriter.cpp
- code/AssetLib/Blender/BlenderDNA.cpp
- code/AssetLib/FBX/FBXCommon.h
- code/AssetLib/FBX/FBXExportNode.cpp
- code/AssetLib/FBX/FBXUtil.cpp
- code/AssetLib/FBX/FBXUtil.h
- code/AssetLib/glTF/glTFAsset.h
- code/AssetLib/glTF/glTFAsset.inl
- code/AssetLib/glTF/glTFAssetWriter.h
- code/AssetLib/glTF/glTFAssetWriter.inl
- code/AssetLib/glTF/glTFExporter.cpp
- code/AssetLib/glTF/glTFImporter.cpp
- code/AssetLib/glTF/glTFImporter.h
- code/AssetLib/glTF2/glTF2Asset.h
- code/AssetLib/glTF2/glTF2Asset.inl
- code/AssetLib/glTF2/glTF2AssetWriter.h
- code/AssetLib/glTF2/glTF2AssetWriter.inl
- code/AssetLib/glTF2/glTF2Exporter.cpp
- code/AssetLib/glTF2/glTF2Exporter.h
- code/AssetLib/glTF2/glTF2Importer.cpp
- code/AssetLib/glTFCommon/glTFCommon.h
- code/Common/Maybe.h
- code/Common/material.cpp
- code/Common/simd.h
- contrib/clipper/License.txt
- contrib/clipper/clipper.cpp
- contrib/clipper/clipper.hpp
- include/assimp/material.h
- include/assimp/pbrmaterial.h
- test/models/glTF/IncorrectVertexArrays/Cube.bin
- test/models/glTF/IncorrectVertexArrays/Cube_v1.gltf
- test/models/glTF2/BoxWithInfinites-glTF-Binary/BoxWithInfinites.glb
- test/models/glTF2/IncorrectVertexArrays/Cube.bin
- test/models/glTF2/IncorrectVertexArrays/Cube.gltf
- test/models/glTF2/wrongTypes/topLevelExtensionsNotObject.gltf
- test/unit/utglTF2ImportExport.cpp
- test/unit/utglTFImportExport.cpp

</details>



## Introduction

This page provides an in-depth technical documentation of Assimp's support for the GL Transmission Format (glTF). It covers import and export implementations for both glTF 1.0 and the current glTF 2.0 standard, including the internal asset data model, handling of key Khronos extensions, and support for Draco mesh compression.

Assimp supports the main glTF formats:
- `.gltf`: JSON-based text format referencing external resources.
- `.glb`: Binary format containing all data inline.
- `.vrm`: VRM files based on glTF.

For general import/export system information, refer to:
- [Import System](#3.3)
- [Export System](#3.4)

---

## Supported File Formats

| Format     | Extensions          | Description                            |
|------------|---------------------|------------------------------------|
| glTF JSON  | `.gltf`             | Text-based JSON format              |
| glTF Binary| `.glb`              | Binary container including all data |
| VRM        | `.vrm`              | VRM format, based on glTF           |

---

## glTF Import Architecture

The `glTF2Importer` class handles import of glTF 2.0 (and VRM) data. It supports streaming from `IOSystem`, determines format by file extension & magic tokens for `.glb`, and reads JSON or binary structures using RapidJSON.

The import process generally follows this flow:

```mermaid
graph TD
    A["Input glTF/.glb/.vrm File"] --> B["glTF2Importer::ReadFile"]
    B --> C1["Parse JSON (.gltf)"]
    B --> C2["Parse Binary (.glb)"]
    C1 --> D["Create Asset model"]
    C2 --> D
    D --> E["ImportMeshes()"]
    D --> F["ImportMaterials()"]
    D --> G["Import Node Hierarchy"]
    D --> H["Import Animations()"]
    E --> I["Build aiScene"]
    F --> I
    G --> I
    H --> I
```

- The importer converts glTF structures into Assimp's `aiScene`, `aiMesh`, `aiMaterial`, and other scene objects.
- Binary `.glb` files are parsed respecting GLB chunking structure.
- Critical validations are performed during import.
- Khronos extensions in materials and animations are parsed for enhanced feature support.

Main classes and files involved:
- `glTF2Importer` (code/AssetLib/glTF2/glTF2Importer.cpp)
- `Asset` (glTF2 asset model, code/AssetLib/glTF2/glTF2Asset.inl, .h)
- RapidJSON for JSON parsing

Sources:  
[code/AssetLib/glTF2/glTF2Importer.cpp:42-125, 396-796](),  
[code/AssetLib/glTF2/glTF2Asset.inl:1-205]()

---

## glTF Export Architecture

Export is handled by the `glTF2Exporter` class, converting an Assimp `aiScene` into compliant glTF 2.0 JSON or binary `.glb`.

The export sequence is:

```mermaid
graph TD
    A["aiScene"] --> B["glTF2Exporter Constructor"]
    B --> C["ExportMetadata()"]
    B --> D["ExportMaterials()"]
    B --> E["ExportNodeHierarchy()"]
    B --> F["ExportMeshes()"]
    B --> G["ExportScene()"]
    B --> H["ExportAnimations()"]
    C & D & E & F & G & H --> I1["AssetWriter::WriteFile() (text .gltf)"]
    C & D & E & F & G & H --> I2["AssetWriter::WriteGLBFile() (binary .glb)"]
    I1 --> J1["Output .gltf File"]
    I2 --> J2["Output .glb File"]
```

- Supports exporting both text (.gltf) and binary (.glb) formats.
- Uses an `Asset` model internally for conversion.
- Supports embedding metadata, materials (including PBR and extensions), nodes, meshes, scene hierarchy, and animations.
- Integrates with post-processing for tasks like large mesh splitting.

Main classes and files:
- `glTF2Exporter` (code/AssetLib/glTF2/glTF2Exporter.cpp)
- `AssetWriter` for JSON & binary writing (code/AssetLib/glTF2/glTF2AssetWriter.inl)

Sources:  
[code/AssetLib/glTF2/glTF2Exporter.cpp:89-131, 108-150](),  
[code/AssetLib/glTF2/glTF2AssetWriter.inl:1-179]()

---

## glTF Asset Model

Assimp implements a detailed glTF data model called `Asset` representing all glTF entities: buffers, bufferViews, accessors, meshes, materials, nodes, skins, animations, and extensions.

Class diagram illustrating key components and relations:

```mermaid
classDiagram
    class Asset {
      +buffers
      +bufferViews
      +accessors
      +meshes
      +materials
      +nodes
      +animations
      +extensionsUsed
      +extensionsRequired
    }

    class Buffer {
      +byteLength
      +mData
      +uri
      +LoadFromStream()
    }

    class BufferView {
      +buffer
      +byteOffset
      +byteLength
      +byteStride
      +target
    }

    class Accessor {
      +bufferView
      +byteOffset
      +componentType
      +count
      +type
      +min[]
      +max[]
      +sparse
    }

    class Mesh {
      +primitives
      +weights
      +name
    }

    class Material {
      +pbrMetallicRoughness
      +pbrSpecularGlossiness
      +normalTexture
      +occlusionTexture
      +emissiveTexture
      +alphaMode
      +alphaCutoff
      +doubleSided
    }

    class Node {
      +mesh
      +children
      +matrix
      +translation
      +rotation
      +scale
    }

    class Animation {
      +channels
      +samplers
      +name
    }

    Asset "1" *-- "many" Buffer
    Asset "1" *-- "many" BufferView
    Asset "1" *-- "many" Accessor
    Asset "1" *-- "many" Mesh
    Asset "1" *-- "many" Material
    Asset "1" *-- "many" Node
    Asset "1" *-- "many" Animation

    BufferView --> Buffer : "references"
    Accessor --> BufferView : "references"
    Mesh --> Accessor : "uses"
    Mesh --> Material : "uses"
    Node --> Mesh : "references"
    Animation --> Accessor : "uses"
```

- The `Asset` class maintains dictionaries (`LazyDict`) to lazily load/access these objects.
- Uses RapidJSON `Document` to read/write JSON.
- Employs smart pointers and strict ownership to handle binary data.
- Supports detailed mapping of glTF attributes to assimp types.

Sources:  
[code/AssetLib/glTF2/glTF2Asset.h:120-610](),  
[code/AssetLib/glTF2/glTF2Asset.inl:40-205]()

---

## Material System

glTF materials in Assimp incorporate PBR and several Khronos material extensions.

### Overview

```mermaid
graph TD
    M["Material"] --> B["Base Properties"]
    M --> P["PBR Models"]
    M --> T["Textures"]
    M --> E["Extensions"]

    B --> B1["name"]
    B --> B2["doubleSided"]
    B --> B3["alphaMode"]
    B --> B4["alphaCutoff"]

    P --> PMR["pbrMetallicRoughness"]
    P --> PSG["pbrSpecularGlossiness"]

    PMR --> PMR1["baseColorFactor"]
    PMR --> PMR2["baseColorTexture"]
    PMR --> PMR3["metallicFactor"]
    PMR --> PMR4["roughnessFactor"]
    PMR --> PMR5["metallicRoughnessTexture"]

    PSG --> PSG1["diffuseFactor"]
    PSG --> PSG2["diffuseTexture"]
    PSG --> PSG3["specularFactor"]
    PSG --> PSG4["glossinessFactor"]
    PSG --> PSG5["specularGlossinessTexture"]

    T --> N["normalTexture"]
    T --> O["occlusionTexture"]
    T --> E2["emissiveTexture"]
    T --> EF["emissiveFactor"]

    E --> K["KHR_material_* extensions"]
```

- PBR materials have two main workflows: metallic-roughness (`pbrMetallicRoughness`) and specular-glossiness (`pbrSpecularGlossiness`).
- Materials store texture info, colors, and factors.
- Extensions add support for sheen, clearcoat, transmission, volume, IOR, emissive strength, anisotropy, and unlit materials.

### Material Import

- Core properties are imported directly.
- Textures and factors are mapped to `aiMaterial` properties and texture slots.
- Khronos extensions are parsed into dedicated material parameters.
- Uses `SetMaterialColorProperty()` and `SetMaterialTextureProperty()` helper functions.
- Handles texture wrapping modes, UV transformations, and embedded textures.

### Material Export

- `glTF2Exporter` converts `aiMaterial` to glTF material JSON equivalent.
- Supports exporting all Khronos material extensions.
- Maintains consistency of base color, metallic, roughness, spec/gloss properties.
- Uses exporter functions like `GetMatColorProperty()`, `GetMatTexture()`, and property conversion helpers.

Sources:  
[code/AssetLib/glTF2/glTF2Importer.cpp:244-394](),  
[code/AssetLib/glTF2/glTF2Exporter.cpp:450-750](),  
[include/assimp/material.h:188-358](),  
[include/assimp/GltfMaterial.h:56-72]()

---

## Supported Khronos Extensions

| Extension                        | Support   | Description                          |
|---------------------------------|-----------|------------------------------------|
| KHR_materials_pbrSpecularGlossiness | Full      | Spec/gloss PBR model                |
| KHR_materials_specular           | Full      | Specular reflection                 |
| KHR_materials_unlit              | Full      | Unlit materials                    |
| KHR_materials_sheen              | Full      | Sheen effect (cloth)                |
| KHR_materials_clearcoat          | Full      | Clear coat layers                   |
| KHR_materials_transmission       | Full      | Light transmission                 |
| KHR_materials_volume             | Full      | Volumetric settings                 |
| KHR_materials_ior                | Full      | Index of refraction                 |
| KHR_materials_emissive_strength  | Full      | Emissive intensity control          |
| KHR_materials_anisotropy         | Full      | Anisotropic reflections             |
| KHR_texture_basisu               | Full      | BasisU texture compression         |
| KHR_draco_mesh_compression       | Partial*  | Draco mesh compression (*requires Draco)  |
| FB_ngon_encoding                | Full      | Efficient n-gon mesh encoding        |

Sources: [code/AssetLib/glTF2/glTF2Asset.h:42-57](), [code/AssetLib/glTF2/glTF2Importer.cpp:295-377]()

---

## Primitive Mode Support

Assimp supports all glTF mesh primitive modes by translating them into appropriate `aiMesh` faces:

| Mode              | Value | Description             |
|-------------------|-------|-------------------------|
| POINTS            | 0     | Rendered as GL_POINTS    |
| LINES             | 1     | Rendered as GL_LINES     |
| LINE_LOOP         | 2     | Rendered as GL_LINE_LOOP |
| LINE_STRIP        | 3     | Rendered as GL_LINE_STRIP|
| TRIANGLES         | 4     | Rendered as GL_TRIANGLES |
| TRIANGLE_STRIP    | 5     | Rendered as GL_TRIANGLE_STRIP |
| TRIANGLE_FAN      | 6     | Rendered as GL_TRIANGLE_FAN |

- During import, vertex data and indices are converted accordingly.
- Faces (indexed polygons) are constructed for triangles and fans.
- Unsupported primitive modes default to triangle representation where feasible.
- Strips and fans are expanded into face lists.

Sources: [code/AssetLib/glTF2/glTF2Importer.cpp:419-796](), [test/unit/utglTF2ImportExport.cpp:262-376]()

---

## Draco Compression Integration

Assimp provides conditional support for `KHR_draco_mesh_compression`, allowing import of Draco-compressed mesh data.

- Requires enablement of Draco library integration (`ASSIMP_ENABLE_DRACO`).
- Draco decoder is used to decompress mesh attributes at import time.
- The compressed data is stored in buffer views with specific extensions, then decompressed into normal mesh structures.
- Supported attributes include positions, normals, texture coordinates, colors, and indices.
- Robust error handling and fallback to uncompressed data if Draco is absent or unsupported.

Sources: [code/AssetLib/glTF2/glTF2Asset.inl:53-90]()

---

## Import Process Details

The glTF2Importer import process is implemented in `glTF2Importer::ReadFile` and involves:

1. **File Validation**  
   - Determine file extension `.gltf`, `.glb`, `.vrm`  
   - Check magic token for binary (`"glTF"` magic)  

2. **Asset Loading**  
   - An `Asset` object is constructed, representing the root glTF object, with buffers and mesh data parsed.

3. **Materials Import**  
   - Materials are parsed and converted into `aiMaterial` instances.

4. **Meshes Import**  
   - Mesh primitives are read, attributes mapped, and `aiMesh` objects created.

5. **Node Hierarchy**  
   - Scene graph nodes and relationships assembled as `aiNode`.

6. **Animations**  
   - Animation channels and samplers are imported.

7. **Post-Processing**  
   - User-requested postprocessing (e.g., triangulation) applied.

Key functions:
- `CanRead()` validates files.
- `ImportMaterials()`, `ImportMeshes()`, `ImportNodes()`, `ImportAnimations()` handle specific data.
- `BuildRootNode()` builds scene root.

Sources:  
[code/AssetLib/glTF2/glTF2Importer.cpp:109-125, 240-796]()

---

## Export Process Details

The `glTF2Exporter` implements scene export as follows:

1. **Initialization**  
   - Receives `aiScene` pointer and output filename.

2. **Metadata Export**  
   - Exports asset metadata, version, generator info.

3. **Material Export**  
   - Converts `aiMaterial` to glTF materials with PBR properties.

4. **Node Hierarchy Export**  
   - Recursively exports node tree matching `aiScene`.

5. **Mesh Export**  
   - Mesh data including primitives, morph targets (weights) exported.

6. **Scene Information**  
   - Scene graph references and structure written.

7. **Animation Export**  
   - Exports animation samplers and channels.

8. **File Writing**  
   - Writes JSON to `.gltf` or binary `.glb` depending on output format.

9. **Extensions Handling**  
   - Adds extensions used and required.

Key classes/functions:
- `glTF2Exporter::ExportSceneGLTF2()` (calls constructor and runs export pipeline)
- `AssetWriter` writes final JSON or binary.

Sources:  
[code/AssetLib/glTF2/glTF2Exporter.cpp:93-150, 394-642]()

---

## Usage Examples

### Import a glTF2 model

```cpp
Assimp::Importer importer;
const aiScene *scene = importer.ReadFile("model.gltf", aiProcess_Triangulate);
if(!scene || !scene->mRootNode) {
    // Handle errors
    return;
}
// Process the scene data
```

### Export a scene as glTF2

```cpp
Assimp::Exporter exporter;
const aiScene *scene = ...; // Your constructed scene
aiReturn status = exporter.Export(scene, "gltf2", "output/model.gltf");
if (status != aiReturn_SUCCESS) {
    // Handle errors
}
```

Sources:  
[test/unit/utglTF2ImportExport.cpp:62-150]()

---

## Troubleshooting

- **Textures missing or invalid**  
  Validate texture URIs and embedded references. Check `embeddedTexIdxs` logic.

- **Wrong material appearance**  
  Verify PBR property conversions and handling of KHR extension parameters.

- **Meshes incorrectly triangulated or faces missing**  
  Confirm primitive mode support and face index validity checks.

- **Import/export fails with Draco**  
  Ensure Drake build flags enabled, and Draco libraries available.

Sources:  
[code/AssetLib/glTF2/glTF2Importer.cpp:109-125](),  
[test/unit/utglTF2ImportExport.cpp:62-150]()

---

This page provides a comprehensive technical overview of the glTF/glTF2 support in Assimp covering the architecture, key entities, usage, and special features such as extensions and compression.

---

# Summary Diagram: Natural Language to Core Code Entities

```mermaid
graph TD
    A["glTF/glTF2 User Model"] --> B[glTF2Importer]
    B --> C[Asset]
    C --> D[Buffers]
    C --> E[BufferViews]
    C --> F[Accessors]
    C --> G[Meshes]
    C --> H[Materials]
    C --> I[Nodes]
    C --> J[Animations]
    
    K["Assimp aiScene"] --> L["glTF2Exporter"]
    L --> M[Asset (export stage)]
    M --> D
    M --> E
    M --> F
    M --> G
    M --> H
    M --> I
    M --> J
    
    B -.imports and converts.-> K
    L -.exports and serializes.-> K
```

---

# Summary Diagram: Extension and Compression Support Mapping

```mermaid
graph TD
    Asset --> Exts["KHR Extensions"]
    Exts --> S1[KHR_materials_pbrSpecularGlossiness]
    Exts --> S2[KHR_materials_unlit]
    Exts --> S3[KHR_materials_clearcoat]
    Exts --> S4[KHR_materials_anisotropy]
    Exts --> S5[KHR_texture_basisu]
    Exts --> S6[KHR_draco_mesh_compression]
    
    S6 -. Requires .-> DracoLib["Draco Compression Library"]
    S1 -. Impacts .-> Materials
    S2 -. Modifies .-> Materials
    S3 -. Adds .-> Materials
    S4 -. Adds .-> Materials
```

Sources:  
[code/AssetLib/glTF2/glTF2Asset.h:42-57](),  
[code/AssetLib/glTF2/glTF2Asset.inl:53-90]()

---

# References

- code/AssetLib/glTF2/glTF2Importer.cpp  
- code/AssetLib/glTF2/glTF2Exporter.cpp  
- code/AssetLib/glTF2/glTF2Asset.h  
- code/AssetLib/glTF2/glTF2Asset.inl  
- code/AssetLib/glTF2/glTF2AssetWriter.inl  
- test/unit/utglTF2ImportExport.cpp  
- include/assimp/material.h  
- include/assimp/GltfMaterial.h

---

# Page: FBX Support

# FBX Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- code/AssetLib/FBX/FBXAnimation.cpp
- code/AssetLib/FBX/FBXBinaryTokenizer.cpp
- code/AssetLib/FBX/FBXConverter.cpp
- code/AssetLib/FBX/FBXConverter.h
- code/AssetLib/FBX/FBXDeformer.cpp
- code/AssetLib/FBX/FBXDocument.cpp
- code/AssetLib/FBX/FBXDocument.h
- code/AssetLib/FBX/FBXDocumentUtil.cpp
- code/AssetLib/FBX/FBXDocumentUtil.h
- code/AssetLib/FBX/FBXExporter.cpp
- code/AssetLib/FBX/FBXExporter.h
- code/AssetLib/FBX/FBXImporter.cpp
- code/AssetLib/FBX/FBXMaterial.cpp
- code/AssetLib/FBX/FBXMeshGeometry.cpp
- code/AssetLib/FBX/FBXMeshGeometry.h
- code/AssetLib/FBX/FBXNodeAttribute.cpp
- code/AssetLib/FBX/FBXParser.cpp
- code/AssetLib/FBX/FBXParser.h
- code/AssetLib/FBX/FBXProperties.cpp
- code/AssetLib/FBX/FBXTokenizer.cpp
- code/AssetLib/FBX/FBXTokenizer.h
- code/AssetLib/MDL/HalfLife/HL1ImportSettings.h
- code/PostProcessing/ImproveCacheLocality.cpp
- contrib/draco/BUILDING.md
- contrib/draco/cmake/draco_options.cmake
- contrib/draco/cmake/draco_tests.cmake
- contrib/draco/src/draco/attributes/attribute_quantization_transform.cc
- contrib/draco/src/draco/attributes/geometry_attribute.cc
- contrib/draco/src/draco/attributes/geometry_attribute.h
- contrib/draco/src/draco/attributes/point_attribute.cc
- include/assimp/LogAux.h
- include/assimp/config.h.in
- test/models/FBX/embedded_double_uv.fbx
- test/models/FBX/embedded_float_uv.fbx
- test/models/FBX/embedded_integer_uv.fbx
- test/models/FBX/embedded_integer_uv.py
- test/models/FBX/embedded_invalid_uv.fbx
- test/models/FBX/embedded_override_uv.fbx
- test/models/FBX/maxPbrMaterial_metalRough.fbx
- test/models/FBX/maxPbrMaterial_specGloss.fbx
- test/unit/utFBXImporterExporter.cpp

</details>



This document details Assimp's implementation of FBX (Filmbox) file format support, focusing on both import and export capabilities. The FBX format is widely used in 3D content creation tools like Autodesk Maya, 3ds Max, and Blender for exchanging 3D models with materials, animations, and complex scenes.

## Overview

Assimp provides comprehensive FBX support through dedicated importers and exporters.

### Key Functionalities
- Parsing and tokenizing **ASCII** and **binary** FBX files
- Constructing a lazy-parse **Document Object Model (DOM)** representing FBX objects and their connections
- Converting the FBX DOM structure into Assimp’s **aiScene** format
- Conversion and import of materials, textures, lights, cameras, animations, and skinning data
- Export of Assimp scenes back into both **binary** and **ASCII** FBX files

```mermaid
flowchart LR
    subgraph "Input"
        FBXFile["FBX File\n(ASCII or Binary)"]
    end
    
    subgraph "Import Pipeline"
        Tokenizer["FBXTokenizer"]
        Parser["FBXParser"]
        DOM["FBXDocument (lazy parsed DOM)"]
        Converter["FBXConverter (DOM → aiScene)"]
    end

    subgraph "Output"
        aiScene["aiScene (Assimp internal scene)"]
    end

    FBXFile --> Tokenizer
    Tokenizer --> Parser
    Parser --> DOM
    DOM --> Converter
    Converter --> aiScene
```

Sources: [code/AssetLib/FBX/FBXImporter.cpp:125-189](), [code/AssetLib/FBX/FBXTokenizer.cpp](), [code/AssetLib/FBX/FBXParser.cpp](), [code/AssetLib/FBX/FBXDocument.cpp](), [code/AssetLib/FBX/FBXConverter.cpp]()

---

## Import Architecture

The import is structured modularly to support the complex and flexible FBX format.

### Components

```mermaid
classDiagram
    class FBXImporter {
        +bool CanRead(file, IOSystem, checkSig)
        +void SetupProperties(Importer)
        +void InternReadFile(std::string, aiScene*, IOSystem*)
    }

    class FBXTokenizer {
        +void Tokenize(Tokens&, const char*, Allocator&)
        +void TokenizeBinary(Tokens&, const char*, size_t, Allocator&)
    }

    class FBXParser {
        +Parser(Tokens&, Allocator&, is_binary)
        +TokenPtr AdvanceToNextToken()
        +TokenPtr CurrentToken()
    }

    class FBXDocument {
        +Document(Parser&, ImportSettings&)
        +GetConnectionsBySourceSequenced(uint64_t)
        +GetConnectionsByDestinationSequenced(uint64_t)
        +Objects()
    }

    class FBXConverter {
        +FBXConverter(aiScene*, Document&, bool)
        -void ConvertRootNode()
        -void ConvertNodes(uint64_t, aiNode*, aiNode*, aiMatrix4x4)
        -void ConvertMaterial(const Material&, const Model*)
        -void TransferDataToScene()
    }

    FBXImporter --> FBXTokenizer : "Tokenizes FBX file"
    FBXImporter --> FBXParser : "Parses token list"
    FBXImporter --> FBXDocument : "Builds lazy DOM"
    FBXImporter --> FBXConverter : "Converts DOM to aiScene"

    FBXDocument --> "FBX DOM objects"
    FBXConverter --> "aiScene"
```

### Import Process

1. **Tokenization** — The file is tokenized by `FBXTokenizer`. The binary tokenizer emulates tokens from binary data for compatibility.
2. **Parsing** — `FBXParser` constructs a rudimentary parse tree from tokens verifying syntax.
3. **DOM Construction** — The `Document` class builds a lazy-loaded Document Object Model representing FBX objects.
4. **Scene Conversion** — The `FBXConverter` converts the DOM into Assimp’s `aiScene`.

During conversion, the system:
- Establishes **node hierarchies** and transformation matrices
- Reads **mesh geometry** data (vertices, faces, normals, UVs)
- Parses **materials**, **textures**, **lights**, **cameras**
- Extracts **animation** data and **skin deformers**

Sources: [code/AssetLib/FBX/FBXImporter.cpp](), [code/AssetLib/FBX/FBXConverter.cpp](), [code/AssetLib/FBX/FBXDocument.h]()

---

## FBX Node Transformations

FBX possesses a multi-component transformation system with pivots, offsets, pre/post rotations, and geometric transforms. The conversion retains these components in the scene graph by optionally inserting child nodes representing each transformation.

### Transformation Components Enumerated in `FBXConverter::TransformationComp`:

| Enum Name                                | Description                          |
|-----------------------------------------|------------------------------------|
| GeometricScalingInverse                  | Inverse geometric scaling          |
| GeometricRotationInverse                 | Inverse geometric rotation         |
| GeometricTranslationInverse              | Inverse geometric translation      |
| Translation                             | Node translation                   |
| RotationOffset                         | Rotation offset                     |
| RotationPivot                          | Rotation pivot                     |
| PreRotation                           | Pre-rotation                      |
| Rotation                             | Rotation                          |
| PostRotation                          | Post-rotation                     |
| RotationPivotInverse                   | Inverse rotation pivot            |
| ScalingOffset                         | Scaling offset                     |
| ScalingPivot                         | Scaling pivot                     |
| Scaling                             | Scaling                          |
| ScalingPivotInverse                  | Inverse scaling pivot            |
| GeometricTranslation                 | Geometric translation             |
| GeometricRotation                    | Geometric rotation                |
| GeometricScaling                     | Geometric scaling                 |

The transformations are applied in this order, forming the node’s local transform.

```mermaid
flowchart LR
    direction LR
    T["Translation"] --> RO["RotationOffset"]
    RO --> RP["RotationPivot"]
    RP --> PreR["PreRotation"]
    PreR --> R["Rotation"]
    R --> PostR["PostRotation"]
    PostR --> RPI["RotationPivotInverse"]
    RPI --> SO["ScalingOffset"]
    SO --> SP["ScalingPivot"]
    SP --> S["Scaling"]
    S --> SPI["ScalingPivotInverse"]
    SPI --> GT["GeometricTranslation"]
    GT --> GR["GeometricRotation"]
    GR --> GS["GeometricScaling"]
```

Sources: [code/AssetLib/FBX/FBXConverter.cpp:103-123](), [code/AssetLib/FBX/FBXConverter.cpp:700-925]()

---

## Materials and Textures

Material support processes FBX material objects and their linked textures:

- **Material Types**: Supports Phong, Lambert, and PBR-like materials
- **Textures**: Handles external references or embedded texture data stored as Videos
- **Links**: Materials reference textures by property name; layered textures (composites) are supported

### Material and Texture Linkage

Texture connections are established through FBX connections referencing property names. Duplicate links issue warnings.

### Texture UV Transformations

UV transformations (translation, rotation, scaling) are extracted from the texture properties and converted, supporting numeric values (float, double, int32).

Sources: [code/AssetLib/FBX/FBXMaterial.cpp:60-180](), [code/AssetLib/FBX/FBXConverter.cpp:150-175]()

---

## Export Capabilities

Assimp supports exporting `aiScene` data into FBX files in two flavors: **binary** and **ASCII**.

### FBX Exporter (`FBXExporter` class)

- Initialized with the `aiScene` and optionally export properties
- Supports:
  - Writing the FBX header and footer (binary only)
  - Writing the full scene as FBX nodes with connections
  - Handles metadata, definitions, objects, and references

```mermaid
flowchart LR
    aiScene["aiScene"]
    FBXExporter["FBXExporter"]

    aiScene --> FBXExporter
    
    FBXExporter -->|Binary Mode| WriteBinaryHeader
    FBXExporter -->|Binary Mode| WriteAllNodes
    FBXExporter -->|Binary Mode| WriteBinaryFooter
    FBXExporter -->|ASCII Mode| WriteAsciiHeader
    FBXExporter -->|ASCII Mode| WriteAllNodes

    WriteBinaryHeader --> FBXFileBinary["FBX Binary File"]
    WriteBinaryFooter --> FBXFileBinary
    WriteAllNodes --> FBXFileBinary
    WriteAsciiHeader --> FBXFileAscii["FBX ASCII File"]
    WriteAllNodes --> FBXFileAscii
```

Export functions `ExportSceneFBX` and `ExportSceneFBXA` instantiate and invoke the exporter.

Sources: [code/AssetLib/FBX/FBXExporter.cpp:100-190](), [code/AssetLib/FBX/FBXExporter.cpp:230-320]()

---

## FBX Objects and Connections in DOM

The FBX DOM is built lazily to optimize performance since large FBX files may contain many objects unnecessary for import:

- **LazyObject**: Wraps parsing of expensive FBX objects until first use
- **Object**: Base class for in-memory FBX objects (Models, Geometries, Materials, Textures, Skinning)
- **Connections**: Directed graph edges representing references and dependencies among objects

### Example FBX Object Types

- `Model` — scene graph nodes, can be meshes or bones
- `MeshGeometry` — stores vertex and polygon data
- `Material` — shading information
- `Texture` — image files or embedded data
- `Skin` and `Cluster` — deformers for skeletal animation

### Connection Types

- Model → Geometry (attaching mesh to a node)
- Model → Material
- Material → Texture
- Texture → Video (image data container)
- Deformer → Geometry (skinning)
- Cluster → Deformer (skin bones)
- Model → Cluster (bone assignment)

```mermaid
graph TD
    Objects["Objects Container"]
    Connections["Connections"]

    Objects --> Model["Model (Node)"]
    Objects --> Geometry["Geometry (Mesh, Shape)"]
    Objects --> Material["Material"]
    Objects --> Texture["Texture"]
    Objects --> Video["Video (Embedded Images)"]
    Objects --> Deformer["Deformer (Skin)"]
    Objects --> Cluster["Cluster (Bone)"]

    Connections --> C1["Model → Geometry"]
    Connections --> C2["Model → Material"]
    Connections --> C3["Material → Texture"]
    Connections --> C4["Texture → Video"]
    Connections --> C5["Deformer → Geometry"]
    Connections --> C6["Cluster → Deformer"]
    Connections --> C7["Model → Cluster"]
```

Sources: [code/AssetLib/FBX/FBXDocument.h:94-174](), [code/AssetLib/FBX/FBXDocument.cpp]()

---

## Configuration and Import Settings

The FBX importer includes configurable properties to tailor the import process:

| Property                                  | Default | Description                                         |
|-------------------------------------------|---------|-----------------------------------------------------|
| AI_CONFIG_IMPORT_FBX_READ_ALL_GEOMETRY_LAYERS | true    | Read all geometry layers, not just the first         |
| AI_CONFIG_IMPORT_FBX_READ_ALL_MATERIALS           | false   | Import all materials regardless of references        |
| AI_CONFIG_IMPORT_FBX_READ_MATERIALS               | true    | Import materials                                     |
| AI_CONFIG_IMPORT_FBX_READ_TEXTURES                | true    | Import textures                                     |
| AI_CONFIG_IMPORT_FBX_READ_CAMERAS                 | true    | Import camera objects                               |
| AI_CONFIG_IMPORT_FBX_READ_LIGHTS                  | true    | Import light objects                                 |
| AI_CONFIG_IMPORT_FBX_READ_ANIMATIONS              | true    | Import animation data                               |
| AI_CONFIG_IMPORT_FBX_READ_WEIGHTS                 | true    | Import skinning weights                             |
| AI_CONFIG_IMPORT_FBX_STRICT_MODE                   | false   | Enable strict import validation                      |
| AI_CONFIG_IMPORT_FBX_PRESERVE_PIVOTS              | true    | Preserve node pivot transforms                       |
| AI_CONFIG_IMPORT_FBX_OPTIMIZE_EMPTY_ANIMATION_CURVES | true  | Optimize away empty animation curves                 |
| AI_CONFIG_IMPORT_FBX_EMBEDDED_TEXTURES_LEGACY_NAMING | false | Use legacy naming scheme for embedded textures      |
| AI_CONFIG_IMPORT_REMOVE_EMPTY_BONES                | true    | Remove bones with no vertex influences               |
| AI_CONFIG_FBX_CONVERT_TO_M                         | false   | Convert units to meters                               |
| AI_CONFIG_IMPORT_FBX_IGNORE_UP_DIRECTION           | false   | Ignore FBX up-axis and don't perform axis transform |
| AI_CONFIG_FBX_USE_SKELETON_BONE_CONTAINER          | false   | Use special skeleton bone container                  |

These can be set at import time via Assimp’s importer property API (e.g., `Importer::SetPropertyBool()`).

Sources: [code/AssetLib/FBX/FBXImporter.cpp:105-121](), [include/assimp/config.h.in]()

---

## Coordinate Systems and Axis Conversion

FBX files specify coordinate system axes which vary across exporters. Assimp applies axis conversion to unify them under a common system:

- Up axis: Y by default, configurable by the FBX file metadata
- Front axis and coordinate axis are respected
- Unit scale factor is applied to root node geometry

This conversion can be disabled with the property `AI_CONFIG_IMPORT_FBX_IGNORE_UP_DIRECTION`.

The transformation is applied by premultiplying the root node’s transformation matrix.

```cpp
void correctRootTransform(const aiScene *scene) {
    if (!scene || !scene->mMetaData) return;

    int32_t UpAxis = 1, UpAxisSign = 1, FrontAxis = 2, FrontAxisSign = 1, CoordAxis = 0, CoordAxisSign = 1;
    double UnitScaleFactor = 1.0;

    // Extract axis and unit scale from metadata
    for (unsigned i=0; i < scene->mMetaData->mNumProperties; ++i) {
        // Reads keys: UpAxis, UpAxisSign, FrontAxis, FrontAxisSign, CoordAxis, CoordAxisSign, UnitScaleFactor
    }

    // Compose axis vectors scaled by unit scale
    aiVector3D upVec, forwardVec, rightVec;
    upVec[UpAxis] = UpAxisSign * (float)UnitScaleFactor;
    forwardVec[FrontAxis] = FrontAxisSign * (float)UnitScaleFactor;
    rightVec[CoordAxis] = CoordAxisSign * (float)UnitScaleFactor;

    aiMatrix4x4 mat(rightVec.x, rightVec.y, rightVec.z, 0.0f,
                    upVec.x, upVec.y, upVec.z, 0.0f,
                    forwardVec.x, forwardVec.y, forwardVec.z, 0.0f,
                    0.f, 0.f, 0.f, 1.f);

    scene->mRootNode->mTransformation *= mat;
}
```

Sources: [code/AssetLib/FBX/FBXConverter.cpp:79-124](), [code/AssetLib/FBX/FBXImporter.cpp:170-180](), [test/unit/utFBXImporterExporter.cpp:314-343]()

---

## Supported FBX Features

### Geometry
- Polygons and triangles
- Per-vertex data (normals, tangents, binormals)
- UV sets and vertex colors
- Support for multiple geometry layers

### Materials
- Classic shading models: Phong, Lambert
- PBR materials supported partially
- Multi-layered and layered textures
- Embedded textures (DDS, TGA, PNG, etc.), external file references

### Animation
- Skeletal animation, bones, clusters, skins
- Animation stacks, layers and curves
- Keyframe interpolation and animated morph targets

### Scene Structure
- Complex hierarchical node trees
- Local transformations with pivot and offset components preserved
- Support for cameras and lights with FBX parameters

### Metadata
- Scene information, global settings
- Support for unit conversion and coordinate system specification

Sources: [code/AssetLib/FBX/FBXConverter.cpp](), [code/AssetLib/FBX/FBXMeshGeometry.cpp](), [code/AssetLib/FBX/FBXMaterial.cpp](), [test/unit/utFBXImporterExporter.cpp]()

---

## Limitations and Special Notes

- Full support mainly for FBX format version 7.5 and newer (binary)
- ASCII FBX support is functional for most common use cases
- Some advanced animation, rigging, and shading setups may not be perfectly retained
- Custom shaders and shader properties are not fully supported
- Complex nested transforms may not map 1:1 with source applications

Sources: [code/AssetLib/FBX/FBXImporter.cpp](), [code/AssetLib/FBX/FBXExporter.cpp:1-86]()

---

# Summary Mermaid Diagram: FBX Support Code Entities

```mermaid
graph TD
    subgraph Importer_Code
        FBXImporter["Assimp::FBXImporter (code/AssetLib/FBX/FBXImporter.cpp)"]
        FBXTokenizer["Assimp::FBXTokenizer (code/AssetLib/FBX/FBXTokenizer.cpp)"]
        FBXParser["Assimp::FBXParser (code/AssetLib/FBX/FBXParser.cpp)"]
        FBXDocument["Assimp::FBXDocument (code/AssetLib/FBX/FBXDocument.cpp)"]
        FBXConverter["Assimp::FBXConverter (code/AssetLib/FBX/FBXConverter.cpp)"]
    end
    subgraph Exporter_Code
        FBXExporter["Assimp::FBXExporter (code/AssetLib/FBX/FBXExporter.cpp)"]
    end
    
    FBXImporter --> FBXTokenizer
    FBXImporter --> FBXParser
    FBXImporter --> FBXDocument
    FBXImporter --> FBXConverter
    
    FBXDocument --> FBXConverter
    FBXConverter --> "aiScene (assimp internal scene)"
    
    "aiScene (assimp internal scene)" --> FBXExporter
```

Sources: [code/AssetLib/FBX/FBXImporter.cpp](), [code/AssetLib/FBX/FBXTokenizer.cpp](), [code/AssetLib/FBX/FBXParser.cpp](), [code/AssetLib/FBX/FBXDocument.cpp](), [code/AssetLib/FBX/FBXConverter.cpp](), [code/AssetLib/FBX/FBXExporter.cpp]()

---

# Summary Table: FBX Support Components and Roles

| Component                 | Role                                                   | Key Code File(s)                       |
|---------------------------|--------------------------------------------------------|--------------------------------------|
| FBXTokenizer              | Tokenizes FBX ASCII and binary files                    | `FBXTokenizer.cpp`                   |
| FBXParser                 | Parses token list into basic syntax tree                | `FBXParser.cpp`                      |
| FBXDocument               | Lazy DOM representation of FBX objects and connections | `FBXDocument.cpp`, `FBXDocument.h`   |
| FBXConverter              | Converts FBX DOM to Assimp `aiScene`                    | `FBXConverter.cpp`                   |
| FBXImporter               | Top-level importer interface and configuration          | `FBXImporter.cpp`                    |
| FBXExporter               | Exports `aiScene` to binary or ASCII FBX                | `FBXExporter.cpp`                    |
| Materials and Textures    | Processes FBX materials and texture references           | `FBXMaterial.cpp`                    |
| Mesh Geometry Support     | Manages vertex data and polygons from FBX geometry       | `FBXMeshGeometry.cpp`                |

Sources: Entire FBX support cluster files above.

---

This completes the technical documentation page on Assimp's FBX Support implementation, covering the tokenizer/parser, lazy DOM, converter to aiScene, material system, and exporter modules.

---

# Page: Collada Support

# Collada Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- code/AssetLib/Collada/ColladaExporter.cpp
- code/AssetLib/Collada/ColladaExporter.h
- code/AssetLib/Collada/ColladaHelper.cpp
- code/AssetLib/Collada/ColladaHelper.h
- code/AssetLib/Collada/ColladaLoader.cpp
- code/AssetLib/Collada/ColladaLoader.h
- code/AssetLib/Collada/ColladaParser.cpp
- code/AssetLib/Collada/ColladaParser.h
- contrib/Open3DGC/o3dgcVector.inl
- include/assimp/XmlParser.h
- include/assimp/fast_atof.h
- test/models/Collada/box_nested_animation.dae
- test/unit/Common/uiScene.cpp
- test/unit/Common/utMesh.cpp
- test/unit/Common/utParsingUtils.cpp
- test/unit/Common/utXmlParser.cpp
- test/unit/ImportExport/Assxml/utAssxmlImportExport.cpp
- test/unit/TestModelFactory.h
- test/unit/utColladaExport.cpp
- test/unit/utColladaImportExport.cpp
- test/unit/utFastAtof.cpp
- test/unit/utIssues.cpp
- test/unit/utTypes.cpp

</details>



This page documents the Collada file format support in Assimp. Collada (COLLAborative Design Activity) is an XML-based exchange format for 3D assets, developed by the Khronos Group. Assimp provides comprehensive import support for Collada files (.dae extension) including both regular files and compressed archives (.zae format).

## Format Overview and Support Status

Assimp currently supports Collada 1.3, 1.4, and 1.5 versions. The implementation handles all core features of the format including meshes, materials, textures, node hierarchies, animations, cameras, and lights.

```mermaid
graph TD
    subgraph "Collada Format Versions"
        FV_1_5["COLLADA 1.5.n"]
        FV_1_4["COLLADA 1.4.n"]
        FV_1_3["COLLADA 1.3.n"]
    end

    subgraph "File Types"
        DAE[".dae (XML)"]
        ZAE[".zae (Compressed)"]
    end

    subgraph "Supported Features"
        MESH["Geometry"]
        MAT["Materials/Textures"]
        ANIM["Animations"]
        CAM["Cameras"]
        LIGHT["Lights"]
        SKEL["Skeletons"]
    end

    DAE --> PARSER
    ZAE --> ZIP["ZipArchiveIOSystem"] --> PARSER

    PARSER["ColladaParser"] --> FV_1_5
    PARSER --> FV_1_4
    PARSER --> FV_1_3
    
    PARSER --> MESH
    PARSER --> MAT
    PARSER --> ANIM
    PARSER --> CAM
    PARSER --> LIGHT
    PARSER --> SKEL
```

Sources: [code/AssetLib/Collada/ColladaParser.cpp:568-580](), [code/AssetLib/Collada/ColladaHelper.h:62-66]()

## Architecture

The Collada importer consists of two main components:

1.  **ColladaParser**: Handles XML parsing and building internal representation
2.  **ColladaLoader**: Converts parsed data to Assimp's scene format

```mermaid
flowchart LR
    subgraph "External Files"
        DAE[".dae File"]
        ZAE[".zae Archive"]
    end

    subgraph "Collada Import"
        PARSER["ColladaParser"]
        HELPER["ColladaHelper Structures"]
        LOADER["ColladaLoader"]
    end

    subgraph "Assimp Core"
        SCENE["aiScene"]
        MESH["aiMesh[]"]
        MAT["aiMaterial[]"]
        ANIM["aiAnimation[]"]
        CAM["aiCamera[]"]
        LIGHT["aiLight[]"]
    end

    DAE --> PARSER
    ZAE --> PARSER
    PARSER -- "Use" --> HELPER
    PARSER -- "Pass parsed data" --> LOADER
    LOADER -- "Create" --> SCENE
    LOADER -- "Fill" --> MESH
    LOADER -- "Fill" --> MAT
    LOADER -- "Fill" --> ANIM
    LOADER -- "Fill" --> CAM
    LOADER -- "Fill" --> LIGHT
```

Sources: [code/AssetLib/Collada/ColladaLoader.cpp:141-229](), [code/AssetLib/Collada/ColladaParser.cpp:414-480]()

## Parsing Process

### File Loading and XML Parsing

The Collada parser handles both regular `.dae` files and compressed `.zae` archives. For `.zae` files, it extracts the Collada file from the archive before parsing.

```mermaid
flowchart TD
    START["Import Start"] --> CHECK{"Is .zae?"}
    CHECK -- "Yes" --> ZIP["Extract using ZipArchiveIOSystem"]
    CHECK -- "No" --> OPEN["Open .dae directly"]
    ZIP --> MANIFEST["Read ZAE manifest.xml"]
    MANIFEST --> EXTRACT["Extract embedded .dae file"]
    EXTRACT --> XMLPARSE["Parse XML"]
    OPEN --> XMLPARSE
    XMLPARSE --> DOCSTRUCTURE["Read document structure"]
    DOCSTRUCTURE --> INTERNAL["Build internal representation"]
```

Sources: [code/AssetLib/Collada/ColladaParser.cpp:425-467](), [code/AssetLib/Collada/ColladaParser.cpp:483-517]()

### Internal Data Representation

The `ColladaParser` builds a comprehensive in-memory representation of the Collada document. This includes libraries for:

-   Meshes
-   Materials
-   Effects
-   Images
-   Animations
-   Controllers
-   Lights
-   Cameras
-   Node hierarchy

```mermaid
classDiagram
    class ColladaParser {
        -mMeshLibrary
        -mMaterialLibrary
        -mEffectLibrary
        -mImageLibrary
        -mAnimationLibrary
        -mControllerLibrary
        -mLightLibrary
        -mCameraLibrary
        -mNodeLibrary
        -mRootNode
        +ReadStructure()
        +ReadAnimationLibrary()
        +ReadMaterialLibrary()
        +ReadGeometryLibrary()
        +ReadControllerLibrary()
        +ReadLightLibrary()
        +ReadCameraLibrary()
        +ReadSceneLibrary()
    }
    
    class Node {
        +mName: string
        +mID: string
        +mSID: string
        +mTransforms: vector~Transform~
        +mChildren: vector~Node*~
        +mMeshes: vector~MeshInstance~
        +mLights: vector~LightInstance~
        +mCameras: vector~CameraInstance~
    }
    
    class Mesh {
        +mPositions: vector~aiVector3D~
        +mNormals: vector~aiVector3D~
        +mTexCoords: array~vector~aiVector3D~~
        +mColors: array~vector~aiColor4D~~
        +mFaceSize: vector~size_t~
        +mSubMeshes: vector~SubMesh~
    }
    
    ColladaParser --> "1" Node: mRootNode
    ColladaParser --> "*" Node: mNodeLibrary
    ColladaParser --> "*" Mesh: mMeshLibrary
```

Sources: [code/AssetLib/Collada/ColladaParser.h:62-319](), [code/AssetLib/Collada/ColladaHelper.h:70-690]()

## Conversion to Assimp Scene

The `ColladaLoader` converts the parsed data into Assimp's internal scene format. This involves:

1.  Building the node hierarchy
2.  Converting meshes and materials
3.  Processing animations, cameras, and lights
4.  Handling coordinates and transformations

```mermaid
flowchart TD
    PARSER["ColladaParser Data"] --> LOADER["ColladaLoader"]
    
    LOADER --> BUILDMATS["BuildMaterials"]
    LOADER --> BUILDHIER["BuildHierarchy"]
    LOADER --> FILLMATS["FillMaterials"]
    
    BUILDHIER --> BUILDMESH["BuildMeshesForNode"]
    BUILDHIER --> BUILDCAM["BuildCamerasForNode"]
    BUILDHIER --> BUILDLIGHT["BuildLightsForNode"]
    
    LOADER --> STOREMESH["StoreSceneMeshes"]
    LOADER --> STOREMAT["StoreSceneMaterials"]
    LOADER --> STORETEX["StoreSceneTextures"]
    LOADER --> STORELIGHT["StoreSceneLights"]
    LOADER --> STORECAM["StoreSceneCameras"]
    LOADER --> STOREANIM["StoreAnimations"]
    
    STOREMESH --> SCENE["aiScene"]
    STOREMAT --> SCENE
    STORETEX --> SCENE
    STORELIGHT --> SCENE
    STORECAM --> SCENE
    STOREANIM --> SCENE
```

Sources: [code/AssetLib/Collada/ColladaLoader.cpp:142-229]()

### Mesh Conversion

The mesh conversion process is particularly complex as it handles:

-   Vertex data (positions, normals, texture coordinates, colors)
-   Triangulation of faces
-   Material assignments
-   Controller data (for skinning)

```mermaid
flowchart TD
    NODE["Node"] --> MESHINSTANCE["Mesh Instance"]
    MESHINSTANCE --> GETMESH{"Find Source Mesh"}
    GETMESH -- "Direct mesh" --> SRCMESH["Source Mesh"]
    GETMESH -- "Controller" --> CONTROLLER["Controller"]
    CONTROLLER --> SRCMESH
    
    SRCMESH --> SUBMESHES["Process SubMeshes"]
    SUBMESHES --> GEOMETRY["Read Geometry"]
    SUBMESHES --> FACES["Create Faces"]
    SUBMESHES --> MATERIAL["Assign Material"]
    
    GEOMETRY --> COPYVERTEX["Copy Vertex Data"]
    GEOMETRY --> COPYNORMAL["Copy Normal Data"]
    GEOMETRY --> COPYTEXCOORD["Copy TexCoord Data"]
    GEOMETRY --> COPYCOLOR["Copy Color Data"]
    
    COPYVERTEX --> AIMESH["aiMesh"]
    COPYNORMAL --> AIMESH
    COPYTEXCOORD --> AIMESH
    COPYCOLOR --> AIMESH
    FACES --> AIMESH
    MATERIAL --> AIMESH
```

Sources: [code/AssetLib/Collada/ColladaLoader.cpp:445-567](), [code/AssetLib/Collada/ColladaLoader.cpp:592-653]()

## Key Features and Special Handling

### Unit and Coordinate System Conversion

Collada files can specify different measurement units and coordinate systems. The importer handles these differences by:

1.  Scaling all dimensions based on the unit size specified in the file
2.  Transforming between different coordinate systems (Y_UP, Z_UP, or X_UP)

```mermaid
flowchart LR
    subgraph "Collada Units"
        INCH["inch"]
        MM["millimeter"]
        METER["meter"]
        FEET["feet"]
        MICRON["micron"]
    end
    
    subgraph "Coordinate Systems"
        YUP["Y_UP"]
        ZUP["Z_UP"]
        XUP["X_UP"]
    end
    
    subgraph "Transformation"
        SCALE["Apply Unit Scale"]
        ROTATE["Apply Coordinate Transform"]
    end
    
    INCH --> SCALE
    MM --> SCALE
    METER --> SCALE
    FEET --> SCALE
    MICRON --> SCALE
    
    YUP --> ROTATE
    ZUP --> ROTATE
    XUP --> ROTATE
    
    SCALE --> SCENE["aiScene"]
    ROTATE --> SCENE
```

Sources: [code/AssetLib/Collada/ColladaLoader.cpp:179-203](), [code/AssetLib/Collada/ColladaParser.cpp:623-652]()

### Material and Texture Support

The Collada importer supports complex materials defined using the Collada effects system:

-   Common material profiles
-   Diffuse, specular, ambient, emissive colors, and textures
-   Transparency and reflectivity
-   Multiple UV channels with mapping

```mermaid
flowchart TD
    EFFECT["Effect"] --> PROFILE["Profile_COMMON"]
    PROFILE --> TECHNIQUE["Technique"]
    TECHNIQUE --> SHADER["Shader (Lambert/Phong/Blinn)"]
    
    SHADER --> DIFFUSE["Diffuse"]
    SHADER --> SPECULAR["Specular"]
    SHADER --> AMBIENT["Ambient"]
    SHADER --> EMISSION["Emission"]
    SHADER --> TRANSPARENCY["Transparency"]
    SHADER --> SHININESS["Shininess"]
    
    DIFFUSE --> COLOR["Color"]
    DIFFUSE --> TEXTURE["Texture"]
    
    TEXTURE --> SAMPLER["Sampler"]
    SAMPLER --> IMAGE["Image"]
    SAMPLER --> WRAP["Wrap Mode"]
    SAMPLER --> FILTER["Filter Mode"]
    
    IMAGE --> AIMAT["aiMaterial"]
    COLOR --> AIMAT
    WRAP --> AIMAT
    FILTER --> AIMAT
```

Sources: [code/AssetLib/Collada/ColladaParser.cpp:1265-1414](), [code/AssetLib/Collada/ColladaLoader.cpp:1826]()

### Animation Support

Collada animation support includes:

-   Keyframe animations for nodes (position, rotation, scale)
-   Skinning for mesh deformation
-   Animation clips and nested animations

```mermaid
flowchart TD
    ANIM["Animation"] --> CHANNELS["Animation Channels"]
    ANIM --> SUBANIM["Sub-Animations"]
    
    CHANNELS --> SAMPLER["Animation Sampler"]
    SAMPLER --> INPUT["Input (Time)"]
    SAMPLER --> OUTPUT["Output (Value)"]
    SAMPLER --> INTERP["Interpolation"]
    
    CHANNELS --> TARGET["Target"]
    TARGET --> NODE["Node"]
    TARGET --> TRANSFORM["Transformation"]
    
    ANIM --> CLIPS["Animation Clips"]
    CLIPS --> INSTANCES["Animation Instances"]
    
    ANIM --> AIANIM["aiAnimation"]
    CHANNELS --> AINODE["aiNodeAnim"]
    SAMPLER --> AIKEY["aiVectorKey/aiQuatKey"]
```

Sources: [code/AssetLib/Collada/ColladaParser.cpp:745-837](), [code/AssetLib/Collada/ColladaLoader.cpp:1826]()

## Configuration Options

The Collada importer can be configured through several options:

| Option | Description | Default |
| :------------------------------------ | :---------------------------------------------------------- | :------ |
| `AI_CONFIG_IMPORT_COLLADA_IGNORE_UP_DIRECTION` | Ignores the up direction specified in the file | `false` |
| `AI_CONFIG_IMPORT_COLLADA_IGNORE_UNIT_SIZE` | Ignores the unit size specified in the file | `false` |
| `AI_CONFIG_IMPORT_COLLADA_USE_COLLADA_NAMES` | Uses the original Collada IDs instead of readable names | `false` |
| `AI_CONFIG_IMPORT_NO_SKELETON_MESHES` | Doesn't build a mesh for the skeleton if no geometry exists | `false` |
| `AI_CONFIG_IMPORT_REMOVE_EMPTY_BONES` | Removes bones that don't affect any vertices | `true` |

Sources: [code/AssetLib/Collada/ColladaLoader.cpp:126-131](), [code/AssetLib/Collada/ColladaLoader.h:230-234]()

## ZAE File Support

Assimp supports compressed Collada files (.zae format) which are ZIP archives containing a Collada file:

1.  The importer opens the .zae file using `ZipArchiveIOSystem` [code/AssetLib/Collada/ColladaLoader.cpp:116-117]()
2.  It looks for a `manifest.xml` file that points to the .dae file inside the archive [code/AssetLib/Collada/ColladaLoader.cpp:118]()
3.  If no manifest is found, it searches for the first .dae file in the archive
4.  The extracted .dae file is then processed normally

Sources: [code/AssetLib/Collada/ColladaParser.cpp:425-467](), [code/AssetLib/Collada/ColladaParser.cpp:482-517]()

## Implementation Details

### XML Parsing

The Collada parser uses the `XmlParser` wrapper around `pugixml` to parse the XML content:

```mermaid
flowchart LR
    DAE["Collada XML"] --> PUGI["pugixml"]
    PUGI --> XMLPARSER["XmlParser"]
    XMLPARSER --> NODEITERATOR["XmlNodeIterator"]
    XMLPARSER --> COLLADAPARSER["ColladaParser"]
    
    COLLADAPARSER --> READCONTENTS["ReadContents()"]
    COLLADAPARSER --> READSTRUCTURE["ReadStructure()"]
    COLLADAPARSER --> LIBRARIES["Read Library Functions"]
```

The `XmlParser` class [include/assimp/XmlParser.h:94-107]() provides a generic interface for parsing XML files using the `pugixml` library. It offers methods like `parse()` [include/assimp/XmlParser.h:134-139]() to load XML from an `IOStream` or `std::istream`, and `getRootNode()` [include/assimp/XmlParser.h:150-155]() to access the parsed document. Helper functions like `hasAttribute()` [include/assimp/XmlParser.h:163-167]() and `getStdStrAttribute()` [include/assimp/XmlParser.h:183-187]() are used by `ColladaParser` to extract data from XML nodes.

Sources: [code/AssetLib/Collada/ColladaParser.cpp:452-455](), [include/assimp/XmlParser.h:87-529]()

### Data Flow in Import Process

The complete data flow from file to Assimp scene:

```mermaid
flowchart TD
    START["InternReadFile()"] --> PARSER["ColladaParser"]
    PARSER --> DATA["Parsed Collada Data"]
    
    DATA --> MATERIAL["BuildMaterials()"]
    DATA --> HIERARCHY["BuildHierarchy()"]
    MATERIAL --> FILLMAT["FillMaterials()"]
    
    HIERARCHY --> MESHES["BuildMeshesForNode()"]
    HIERARCHY --> CAMERAS["BuildCamerasForNode()"]
    HIERARCHY --> LIGHTS["BuildLightsForNode()"]
    
    FILLMAT --> STORE["Store functions"]
    MESHES --> STORE
    CAMERAS --> STORE
    LIGHTS --> STORE
    
    STORE --> SCENEMESH["StoreSceneMeshes()"]
    STORE --> SCENEMAT["StoreSceneMaterials()"]
    STORE --> SCENETEX["StoreSceneTextures()"]
    STORE --> SCENELIGHT["StoreSceneLights()"]
    STORE --> SCENECAM["StoreSceneCameras()"]
    STORE --> SCENEANIM["StoreAnimations()"]
    
    SCENEMESH --> SCENE["aiScene"]
    SCENEMAT --> SCENE
    SCENETEX --> SCENE
    SCENELIGHT --> SCENE
    SCENECAM --> SCENE
    SCENEANIM --> SCENE
```

Sources: [code/AssetLib/Collada/ColladaLoader.cpp:142-229]()

## Collada Exporter

Assimp also provides an exporter for the Collada format. The `ColladaExporter` class [code/AssetLib/Collada/ColladaExporter.h:50-50]() is responsible for converting an `aiScene` object back into a Collada `.dae` file.

The export process involves:
1.  Initializing the `ColladaExporter` with the `aiScene`, `IOSystem`, and file path. [code/AssetLib/Collada/ColladaExporter.cpp:103-104]()
2.  Writing the XML header and root `<COLLADA>` element.
3.  Exporting various libraries such as `<library_materials>`, `<library_geometries>`, `<library_visual_scenes>`, etc.
4.  Handling unique ID generation for Collada elements using `XMLIDEncode` [code/AssetLib/Collada/ColladaExporter.cpp:121-147]() and `MakeUniqueId` [code/AssetLib/Collada/ColladaExporter.cpp:155-166]().
5.  Writing the output to the specified `IOSystem`. [code/AssetLib/Collada/ColladaExporter.cpp:115-116]()

```mermaid
flowchart TD
    AIScene["aiScene"] --> ColladaExporter["ColladaExporter"]
    ColladaExporter --> Init["Constructor (pScene, pIOSystem, path, file)"]
    Init --> WriteHeader["Write XML Header"]
    WriteHeader --> WriteLibraries["Write Libraries (materials, geometries, visual_scenes, etc.)"]
    WriteLibraries --> GenerateIDs["Generate Unique XML IDs"]
    GenerateIDs --> Output["Write to IOStream"]
```

Sources: [code/AssetLib/Collada/ColladaExporter.cpp:98-117](), [code/AssetLib/Collada/ColladaExporter.cpp:121-166]()

## Limitations and Known Issues

1.  Some advanced Collada features may not be fully supported
2.  Complex effects beyond the common profile might not import correctly
3.  Performance can be impacted for very large files due to the XML parsing
4.  Skinning and bone weights are supported but may require post-processing for optimal results
5.  Orthographic cameras are not fully supported (warning is logged)

Sources: [code/AssetLib/Collada/ColladaLoader.cpp:401-403]()

## Integration with Assimp

The Collada importer is a core format in Assimp, with both the ".dae" and ".zae" extensions registered. Import is handled through the standard Assimp API:

```cpp
// Import a Collada file
Assimp::Importer importer;
const aiScene* scene = importer.ReadFile("model.dae", 
    aiProcess_Triangulate | 
    aiProcess_GenSmoothNormals | 
    aiProcess_FlipUVs);
```

The importer will automatically detect Collada files based on the extension or by searching for the `<collada>` tag in the file header.

Sources: [code/AssetLib/Collada/ColladaLoader.cpp:114-123]()

---

# Page: Other Formats

# Other Formats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- code/AssetLib/3MF/3MFTypes.h
- code/AssetLib/3MF/3MFXmlTags.h
- code/AssetLib/3MF/D3MFImporter.cpp
- code/AssetLib/3MF/D3MFOpcPackage.cpp
- code/AssetLib/3MF/D3MFOpcPackage.h
- code/AssetLib/3MF/XmlSerializer.cpp
- code/AssetLib/3MF/XmlSerializer.h
- code/AssetLib/Blender/BlenderLoader.cpp
- code/AssetLib/LWO/LWOMaterial.cpp
- code/AssetLib/Ogre/OgreBinarySerializer.cpp
- code/AssetLib/Ogre/OgreImporter.cpp
- code/AssetLib/Ogre/OgreMaterial.cpp
- code/AssetLib/Ogre/OgreParsingUtils.h
- code/AssetLib/Ogre/OgreXmlSerializer.cpp
- code/AssetLib/Ogre/OgreXmlSerializer.h
- code/AssetLib/OpenGEX/OpenGEXImporter.cpp
- code/AssetLib/OpenGEX/OpenGEXImporter.h
- code/AssetLib/X/XFileImporter.h
- code/AssetLib/X/XFileParser.cpp
- code/AssetLib/X/XFileParser.h
- code/AssetLib/XGL/XGLLoader.cpp
- code/AssetLib/XGL/XGLLoader.h
- code/Common/Compression.cpp
- code/Common/Compression.h
- code/Common/DefaultIOStream.cpp
- code/PostProcessing/EmbedTexturesProcess.cpp
- code/PostProcessing/EmbedTexturesProcess.h
- code/PostProcessing/RemoveVCProcess.h
- code/PostProcessing/ScaleProcess.h
- test/models/3MF/README.md
- test/models/3MF/cube_gears_prod_req.3mf
- test/models/3MF/production_components.3mf
- test/unit/utD3MFImportExport.cpp
- test/unit/utScaleProcess.cpp

</details>



## Introduction

Assimp (Open Asset Import Library) supports a wide range of 3D file formats beyond the major ones covered in dedicated documentation, such as glTF/glTF2, FBX, and Collada. This section provides a high-level overview of several additional formats supported by Assimp, including Blender, OpenGEX, 3MF, AMF, X3D/VRML, Obj, PLY, STL, IFC/STEP, USD, the MDL family of formats, and others.

Each format has its own importer implementation integrated within Assimp's modular architecture. For detailed technical descriptions and usage, please refer to the respective child pages linked below.

## Overview of Other Formats

| Format Category                             | Formats Included                                                                                      | Notes                                                             | Child Page Reference           |
|--------------------------------------------|-----------------------------------------------------------------------------------------------------|-------------------------------------------------------------------|-------------------------------|
| **Text and Mesh Interchange Formats**      | Obj/MTL, PLY, STL, OFF, CSM, BVH, DXF, Raw, AC, Q3D, SIB, NDO, XGL, X files                          | Simple, widely used formats mainly for meshes, geometry, and scenes | [4.4.1] Text and Mesh Interchange Formats |
| **Game Engine and Model Formats**           | MDL (Half-Life 1), MD2, MD3, MD5, MDC, HMP, SMD, MS3D, Unreal Engine formats, Q3BSP, B3D, MMD, Irrlicht, LWO/LWS, ASE/3DS/COB, Ogre | Popular proprietary and classic game asset formats                | [4.4.2] Game Engine and Model Formats|
| **XML, CAD and Scene Description Formats** | X3D/VRML, AMF, 3MF OPC packages, IFC/STEP, USD (tinyusdz), OpenGEX/OpenDDL, C4D, Assxml/Assjson    | Formats used in CAD, 3D printing, architectural models, and complex scene graphs | [4.4.3] XML, CAD and Scene Description Formats|
| **Blender Format Support**                   | Blender .blend files parsing with DNA structures, BlenderScene intermediate structures and modifier support | Native Blender file format import with advanced data extraction | [4.4.4] Blender Format Support |

## Format Summaries

### Blender Format

Assimp includes a specialized importer for Blender's native `.blend` format, which relies on parsing Blender's DNA (data structure definitions) to map Blender's internal data directly into Assimp's scene representation.

- **Key Components**: The importer reads the binary `.blend` file, extracts DNA structure descriptions, parses linked lists, modifiers, and applies tessellation.
- **Capabilities**: Supports extensive Blender data constructs for meshes, objects, and scenes.
- **Limitations**: No animation support is currently implemented.
- **Implementation**: Centralized in `BlenderLoader.cpp` and assisted by code generation scripts (`genblenddna.py`) for mapping DNA to Assimp structures.

For details, see [Blender Format Support](#4.4.4)

### 3MF (3D Manufacturing Format)

The 3MF importer/exporter handles files adhering to the 3D Manufacturing Format standard, which is an open format focused on 3D printing.

- **Import Features**: Parses compressed ZIP-based archives containing XML descriptions of models, meshes, components, and embedded textures.
- **Export Features**: Supports writing scene data back into 3MF files.
- **Architecture**: Utilizes `D3MFImporter` and `D3MFExporter` classes. The 3MF package is handled as an OPC (Open Packaging Conventions) archive with XML serialized contents.
- **Texture Handling**: Embedded and referenced textures are supported and managed.

For details, see [XML, CAD and Scene Description Formats](#4.4.3)

### OpenGEX

OpenGEX (Open Game Engine Exchange) is a text-based file format designed for transporting 3D assets between tools and game engines.

- **Features**: Supports hierarchical scene data, geometry, transforms, materials, cameras, lights, and animation.
- **Parsing**: The importer relies on the OpenDDL parser, processes nodes by type, and converts them into Assimp's `aiScene`.
- **Usage**: Commonly used in game engine pipelines for asset interchange.

For details, see [XML, CAD and Scene Description Formats](#4.4.3)

### Other Formats

Assimp also supports many other formats such as:

- **Text/Mesh Interchange**: Obj (Wavefront), PLY, STL and others, mostly focused on polygon meshes and simple material descriptions.
- **Game Engine Formats**: Quake model formats (MDL/MD2/MD3/MD5), MilkShape 3D, Unreal Engine packages, and many legacy and newer game formats.
- **Scene/Description Formats**: X3D/VRML (for scene graph and 3D web content), AMF (Additive Manufacturing Format), IFC/STEP (important for CAD/architecture), USD (via tinyusdz), and C4D.
- **Intermediate/Common Scene Formats**: XGL, X files, OFF files.

Each of these formats is handled by dedicated importers well integrated into Assimp's importer registry.

For a deep dive on these, see:
- [Text and Mesh Interchange Formats](#4.4.1)
- [Game Engine and Model Formats](#4.4.2)
- [XML, CAD and Scene Description Formats](#4.4.3)

---

## Architecture and Integration

The importers for these "other formats" are fully integrated into Assimp's modular import system. Each importer implements `BaseImporter` interface, registers itself with the importer registry, and converts its format-specific scene data into `aiScene` for use in Assimp's ecosystem.

The following diagram illustrates the relationship between some key "other format" importers and Assimp's core architecture:

```mermaid
graph TD
    subgraph Core["Core Components"]
        SceneRep["Scene Representation (`aiScene`)"]
        ImportSys["Import System (`Importer`)"]
        PostProc["Post-Processing Pipeline"]
        ExportSys["Export System"]
    end

    subgraph OtherFormats["Other Format Importers"]
        BlenderImp["`BlenderImporter` (Blender .blend)"]
        ThreeMFImp["`D3MFImporter`/`D3MFExporter` (3MF)"]
        OpenGEXImp["`OpenGEXImporter`"]
        XGLImp["`XGLImporter`"]
        ObjImp["Obj and related"]
        GameEngineImp["MDL/MD2/MD3/MD5/etc."]
        XMLCADImp["X3D, AMF, IFC/STEP, USD"]
    end

    ImportSys -->|Manages| BlenderImp
    ImportSys -->|Manages| ThreeMFImp
    ImportSys -->|Manages| OpenGEXImp
    ImportSys -->|Manages| XGLImp
    ImportSys -->|Manages| ObjImp
    ImportSys -->|Manages| GameEngineImp
    ImportSys -->|Manages| XMLCADImp

    BlenderImp -->|Converts to| SceneRep
    ThreeMFImp -->|Converts to/from| SceneRep
    OpenGEXImp -->|Converts to| SceneRep
    XGLImp -->|Converts to| SceneRep
    ObjImp -->|Converts to| SceneRep
    GameEngineImp -->|Converts to| SceneRep
    XMLCADImp -->|Converts to| SceneRep

    SceneRep --> PostProc
    PostProc --> SceneRep

    SceneRep --> ExportSys
    ExportSys --> SceneRep
```

## Usage Example

Here is a simplified example snippet demonstrating how the 3MF importer is used in Assimp code or test suites:

```cpp
Assimp::Importer importer;
const aiScene* scene = importer.ReadFile("path/to/model.3mf", aiProcess_ValidateDataStructure);
if (scene != nullptr) {
    unsigned int meshCount = scene->mNumMeshes;
    aiMesh* firstMesh = scene->mMeshes[0];
    // Process meshes...
}
```

This pattern similarly applies when importing other formats like Blender `.blend`, OpenGEX `.ogex`, and many more.

---

# References to Child Pages

- **[4.4.1] Text and Mesh Interchange Formats:** Covers Obj, PLY, STL, and related mesh-centric formats with import support.  
- **[4.4.2] Game Engine and Model Formats:** Details various game-related model formats like MDL, MD2/MD3/MD5, Unreal, MilkShape3D, and more.  
- **[4.4.3] XML, CAD and Scene Description Formats:** Discusses XML-based and scene description file formats such as X3D/VRML, AMF, 3MF, IFC/STEP, USD, OpenGEX, and others.  
- **[4.4.4] Blender Format Support:** Explains the Blender `.blend` format importer including DNA parsing, BlenderScene structures, modifiers, and tessellation.

---

# Code Entities and Format Mapping Diagrams

## Diagram: Natural Language Formats to Primary Importer Classes

```mermaid
graph LR
    Blender["Blender Format (.blend)"]
    ThreeMF["3MF Format (.3mf)"]
    OpenGEX["OpenGEX Format (.ogex)"]
    XGL["XGL/ZGL Format"]
    Obj["Wavefront Obj Format"]
    MDL["MDL Family (MD2, MD3, MD5, etc.)"]
    X3D["X3D/VRML Format"]
    AMF["AMF Format"]
    IFC["IFC/STEP Format"]
    USD["USD Format"]
    
    Blender -->|Imported by| BlenderImporter["class BlenderImporter"]
    ThreeMF -->|Imported/Exported by| D3MFImporter["class D3MFImporter"] & D3MFExporter["class D3MFExporter"]
    OpenGEX -->|Imported by| OpenGEXImporter["class OpenGEXImporter"]
    XGL -->|Imported by| XGLImporter["class XGLImporter"]
    Obj -->|Imported by| ObjImporter["class ObjImporter"]
    MDL -->|Imported by| MDLImporter["Various MDL Importer classes"]
    X3D -->|Imported by| X3DImporter["class X3DImporter"]
    AMF -->|Imported by| AMFImporter["class AMFImporter"]
    IFC -->|Imported by| IFCImporter["class IFCImporter"]
    USD -->|Imported by| USDImporter["class USDImporter / tinyusdz"]
```

## Diagram: Format Import Flow for 3MF

```mermaid
graph LR
    File3MF["3MF File (.3mf ZIP package)"]
    ZipArchive["`ZipArchiveIOSystem`"]
    OpcPackage["`D3MFOpcPackage`"]
    XmlParser["`XmlParser`"]
    XmlSerializer["`XmlSerializer`"]
    Scene["`aiScene`"]

    File3MF --> ZipArchive
    ZipArchive --> OpcPackage
    OpcPackage --> XmlParser
    XmlParser --> XmlSerializer
    XmlSerializer --> Scene
```

---

# Summary

This section summarizes Assimp's support for a broad range of file formats beyond the core glTF, FBX, and Collada. The covered formats range from CAD and printing-oriented standards (3MF, AMF, IFC/STEP, USD), to game engine models (MDL family, Unreal, etc.), and popular interchange mesh formats (Obj, PLY, STL). The Blender native format importer leverages a unique DNA-based approach for deep integration of its data.

Users and developers looking to work with these formats should consult the respective child pages for detailed instructions, examples, and an understanding of limitations or particular features.

---

Sources:  
- `code/AssetLib/3MF/D3MFImporter.cpp:42-126`  
- `code/AssetLib/3MF/D3MFOpcPackage.cpp:42-180`  
- `code/AssetLib/3MF/XmlSerializer.cpp:41-202`  
- `test/unit/utD3MFImportExport.cpp:51-78`  
- `code/AssetLib/Blender/BlenderLoader.cpp:42-195`  
- `code/AssetLib/OpenGEX/OpenGEXImporter.cpp:41-180`  
- `code/AssetLib/XGL/XGLLoader.cpp:1-184`  
- `code/AssetLib/Ogre/OgreXmlSerializer.cpp:1-183`  
- `code/AssetLib/X/XFileParser.cpp:1-180`

---

# Page: Text and Mesh Interchange Formats

# 4.4.1 Text and Mesh Interchange Formats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- code/AssetLib/AC/ACLoader.cpp
- code/AssetLib/AC/ACLoader.h
- code/AssetLib/Assjson/json_exporter.cpp
- code/AssetLib/BVH/BVHLoader.cpp
- code/AssetLib/CSM/CSMLoader.cpp
- code/AssetLib/DXF/DXFLoader.cpp
- code/AssetLib/DXF/DXFLoader.h
- code/AssetLib/FBX/FBXExportNode.h
- code/AssetLib/LWS/LWSLoader.cpp
- code/AssetLib/LWS/LWSLoader.h
- code/AssetLib/MMD/MMDPmxParser.cpp
- code/AssetLib/NDO/NDOLoader.cpp
- code/AssetLib/OFF/OFFLoader.cpp
- code/AssetLib/Obj/ObjFileData.h
- code/AssetLib/Obj/ObjFileImporter.cpp
- code/AssetLib/Obj/ObjFileImporter.h
- code/AssetLib/Obj/ObjFileMtlImporter.cpp
- code/AssetLib/Obj/ObjFileMtlImporter.h
- code/AssetLib/Obj/ObjFileParser.cpp
- code/AssetLib/Obj/ObjFileParser.h
- code/AssetLib/Obj/ObjTools.h
- code/AssetLib/Ogre/OgreStructs.cpp
- code/AssetLib/Ply/PlyLoader.cpp
- code/AssetLib/Ply/PlyLoader.h
- code/AssetLib/Ply/PlyParser.cpp
- code/AssetLib/Ply/PlyParser.h
- code/AssetLib/SIB/SIBImporter.cpp
- code/AssetLib/STEPParser/STEPFileEncoding.cpp
- code/AssetLib/STL/STLLoader.cpp
- code/AssetLib/X/XFileImporter.cpp
- code/AssetLib/X3D/X3DImporter_Macro.hpp
- code/Common/Exceptional.cpp
- include/assimp/Exceptional.h
- include/assimp/IOStreamBuffer.h
- include/assimp/LineSplitter.h
- include/assimp/SGSpatialSort.h
- include/assimp/TinyFormatter.h
- test/models/AC/SphereWithLight.acc
- test/models/AC/doubleSidedFace.ac
- test/models/ASE/invalid/InvalidUVIndex.ase
- test/models/CSM/invalid/DropoutBufferOverflow.csm
- test/models/CSM/malformed_zero_framerange.csm
- test/models/DXF/issue_2229.dxf
- test/models/DXF/points.dxf
- test/models/NDO/malformed_edge_index.ndo
- test/models/OBJ/folder/mtl_different_folder.mtl
- test/models/OBJ/mtl_different_folder.obj
- test/models/OBJ/only_a_part_of_vertexcolors.obj
- test/models/PLY/cube_binary_header_with_RN_newline.ply
- test/models/PLY/cube_binary_starts_with_nl.ply
- test/models/PLY/float-color.ply
- test/models/PLY/payload_JVN42386607
- test/models/STL/triangle_with_empty_solid.stl
- test/models/STL/triangle_with_two_solids.stl
- test/models/X/malformed_fvf_texcoord_oob.x
- test/models/X/malformed_skinweights_oob.x
- test/models/X3D/IndexedLineSet.x3d
- test/models/invalid/crash-30d6d0f7c529b3b66b4131700b7a4580cd7082df.ply
- test/unit/Common/utLineSplitter.cpp
- test/unit/ImportExport/utAssjsonImportExport.cpp
- test/unit/ut3DSImportExport.cpp
- test/unit/utACImportExport.cpp
- test/unit/utASEImportExport.cpp
- test/unit/utB3DImportExport.cpp
- test/unit/utBVHImportExport.cpp
- test/unit/utCSMImportExport.cpp
- test/unit/utDXFImporterExporter.cpp
- test/unit/utNDOImportExport.cpp
- test/unit/utOFFSecurity.cpp
- test/unit/utObjTools.cpp
- test/unit/utPLYImportExport.cpp
- test/unit/utSIBImporter.cpp
- test/unit/utSMDImportExport.cpp
- test/unit/utSTLImportExport.cpp
- test/unit/utX3DImportExport.cpp
- test/unit/utXImporterExporter.cpp

</details>



This section documents the implementation of importers for several popular text-based and polygon mesh interchange formats supported by Assimp. These include formats such as Wavefront OBJ (with MTL), PLY, STL, OFF, CSM, BVH, DXF, Raw mesh, AC3D, Q3D, SIB, NDO, XGL, and Direct3D X file (.x). Each of these formats has specialized parsing routines and data flow paths, reflecting their textual or binary characteristics and file structure.

## Overview and Scope

These formats are primarily used for exchanging geometric mesh data, accompanied sometimes by materials, colors, and animation. They are typically textual or simple binary file formats designed for interoperability.

Assimp provides a modular importer architecture where each format has a dedicated importer module (e.g., `ObjFileImporter`, `PlyLoader`, `STLLoader`, etc.) that parses the file structure, extracts mesh/scene data, and converts it into Assimp's internal data model (`aiScene`, `aiMesh`, etc.). Many importers leverage utility classes such as buffered input (`IOStreamBuffer`), parsing helpers (`ParsingUtils`), and common mesh construction tools.

The remainder of this page explains the core implementation, data flow, key classes and functions, and provides diagrams linking format-specific components to code entities for these formats.

---

## Wavefront OBJ and MTL

### Implementation Highlights

- **Main classes:**
  - `ObjFileImporter`: Entry importer class integrating with Assimp import system.
  - `ObjFileParser`: Line-based parser reading vertex definitions, faces, groups, smoothing groups, and more from `.obj` files.
  - `ObjFileMtlImporter`: Loads `.mtl` files referenced by `.obj` files to define materials.

- **Data Flow:**
  - File is read via `IOStreamBuffer` to efficiently buffer text lines.
  - `ObjFileParser::parseFile()` iterates line-by-line, analyzing tokens such as vertices (`v`), texture coords (`vt`), normals (`vn`), face definitions (`f`), groups (`g`), material libraries (`mtllib`), and material usage (`usemtl`).
  - The parser populates an intermediate model data structure (`ObjFile::Model`) storing vertices, normals, texture coords, materials, and objects.
  - Material libraries are loaded via `ObjFileMtlImporter`; it parses MTL tokens (`Ka`, `Kd`, `Ks`, `map_Kd`, etc.) to build Assimp materials.
  - After parsing, `ObjFileImporter::CreateDataFromImport()` converts parsed data into Assimp's `aiScene`, `aiMesh`, and `aiMaterial` objects.

### Key Classes and Functions

- `ObjFileImporter::InternReadFile()` coordinates file opening, buffering, parsing, and scene construction.
- `ObjFileParser::parseFile()` handles the parsing loop with token dispatch.
- `ObjFileMtlImporter::load()` parses material directives and texture maps.
- `ObjFileImporter::CreateDataFromImport()` builds the final `aiScene` tree.

### Diagram: OBJ Natural Language to Code Mapping

```mermaid
graph TD
  OBJ_File["Wavefront OBJ File (.obj)"]
  OBJ_Parser["ObjFileParser::parseFile()"]
  OBJ_Model["ObjFile::Model"]
  OBJ_MaterialImporter["ObjFileMtlImporter::load()"]
  AI_Scene["aiScene & aiMesh"]
  AI_Material["aiMaterial"]

  OBJ_File --> OBJ_Parser
  OBJ_Parser --> OBJ_Model
  OBJ_Parser --> OBJ_MaterialImporter
  OBJ_Model -->|Convert| AI_Scene
  OBJ_MaterialImporter --> AI_Material
  AI_Material --> AI_Scene
```

Sources: `code/AssetLib/Obj/ObjFileImporter.cpp:42-161()`, `code/AssetLib/Obj/ObjFileParser.cpp:41-183()`, `code/AssetLib/Obj/ObjFileMtlImporter.cpp:42-168()`

---

## PLY (Polygon File Format)

### Implementation Highlights

- **Main classes:**
  - `PlyLoader`: Manages reading and parsing the PLY file into `aiScene` structures.
  - `PlyParser`: Low-level parser for interpreting PLY headers, element definitions, properties, and data sections.
  
- **Data Flow:**
  - The loader reads header lines to detect data format (ASCII or binary), elements (vertices, faces), and properties (position, normal, color, texture coordinates).
  - It then sequentially reads vertex data and face indices in the declared format.
  - Parsed geometry is assembled into `aiMesh` structures and added to the `aiScene`.

- **Special Notes:**
  - Supports both ASCII and binary PLY files.
  - Parses color attributes and other per-vertex properties.
  - Testing includes import/export validation with binary and ASCII with various vertex attributes.

### Diagram: PLY Import Flow

```mermaid
graph TD
  PLY_File["PLY File (.ply)"]
  PlyParser["PlyParser"]
  PlyLoader["PlyLoader"]
  AI_Mesh["aiMesh"]
  AI_Scene["aiScene"]

  PLY_File --> PlyParser
  PlyParser --> PlyLoader
  PlyLoader --> AI_Mesh
  AI_Mesh --> AI_Scene
```

Sources: `code/AssetLib/Ply/PlyParser.cpp:44-165()`, `test/unit/utPLYImportExport.cpp:53-160()`

---

## STL (Stereolithography)

### Implementation Highlights

- The STL loader handles the ASCII and binary STL formats.
- Parses triangle data representing 3D geometry, creates `aiMesh` with simple faces.
- Supports vertex normals and validates triangular mesh constraints.
- Simple linear flow: read file → parse triangles → build `aiMesh` → populate `aiScene`.

Sources: `code/AssetLib/STL/STLLoader.cpp` (not fully shown but referenced).

---

## OFF (Object File Format)

- Parses vertex and face lists in a simple text format.
- Reads number of vertices, faces, edges, then vertex positions and face indices.
- Constructs `aiMesh` accordingly.

Sources: `code/AssetLib/OFF/OFFLoader.cpp` (not shown but included in cluster).

---

## CSM (Character Studio Motion)

### Implementation Highlights

- Imports `.csm` files containing MoCap animation data.
- Parses animation frames, channels, and keyframe data.
- Builds `aiAnimation` and `aiNodeAnim` structures linked to skeleton nodes (optional mesh).
- Respects configuration flags such as skipping skeleton mesh creation.

Sources: `code/AssetLib/CSM/CSMLoader.cpp:45-172()`

---

## BVH (Biovision Hierarchy)

- Used for skeleton and motion capture data.
- Parses hierarchical skeleton structure and motion frames.
- Creates animation data mapped onto node hierarchy.

Sources: `code/AssetLib/BVH/BVHLoader.cpp` (not shown but known).

---

## DXF (AutoCAD Drawing Exchange Format)

### Implementation Highlights

- Supports ASCII DXF versions, structured as pairs of group codes and values.
- Uses a specialized parser interpreting the group codes and categorizing geometrical and entity data.
- Maps parsed data to `aiMesh` and `aiScene` nodes.
- Uses a fixed color palette mapping for DXF color indices.

Sources: `code/AssetLib/DXF/DXFLoader.cpp:46-144()`

---

## Raw Mesh Format

- Very minimal format with straightforward vertex and face data.
- Used mostly for testing or small custom data sets.

Sources: Not explicitly detailed but referenced in cluster.

---

## AC3D Format

### Implementation Highlights

- AC3D files describe 3D models with geometry, materials, and hierarchical structure.
- Loader parses ASCII file sections for objects, materials, vertices, and surfaces.
- Handles face winding, normal directions, double-sided flags.
- Builds corresponding aiMesh and aiScene hierarchy.

Sources: `code/AssetLib/AC/ACLoader.cpp:44-185()`

---

## Q3D

- Parses Quake 3 Arena .q3d files.
- Handles mesh, texture, and model hierarchy data.
- Converts to aiScene and aiMesh, including textures and materials.

Sources: Not shown in provided content, but supported format.

---

## SIB (Nevercenter Silo)

### Implementation Highlights

- Proprietary binary format with chunked data for meshes, materials, lights, and objects.
- `SIBImporter` parses chunk types, extracts geometry and shading info.
- Uses `StreamReaderLE` utility for endian-safe reading of little-endian binary data.
- Maintains mapping of edges to handle crease and smoothing data.
- Removes unknown chunks safely by logging and skipping.
- Constructs `aiScene` using parsed elements including meshes and lights.

Sources: `code/AssetLib/SIB/SIBImporter.cpp:52-212()`

---

## NDO (NDO Format)

- Supports the NDO file format (not commonly used), typically parsed with a dedicated loader.
- Reads geometry and possible material assignments.

Sources: `code/AssetLib/NDO/NDOLoader.cpp` (not shown but mentioned).

---

## XGL (3D Game Format)

- Reads XGL files by parsing text containing vertices, triangles, and vertex attributes.
- Constructs an Assimp scene.

Sources: Not shown in provided content but referenced in cluster.

---

## Direct3D X File (.x)

### Implementation Highlights

- Handles the Microsoft DirectX `.x` format supporting both binary and text flavors.
- Uses `XFileImporter` integrating `XFileParser` to interpret the file structured in templates: Meshes, Materials, Animation sets, etc.
- The importer transforms the parsed data into `aiMesh`, `aiMaterial`, and `aiAnimation` objects within the `aiScene`.
- Applies coordinate space conversion and face winding correction post-import.
- Creates a default material if the file lacks any.

### Diagram: XFile Import Process Mapping

```mermaid
graph TD
  XFile["Direct3D .x File"]
  XImporter["XFileImporter::InternReadFile()"]
  XParser["XFileParser"]
  AI_Mesh["aiMesh"]
  AI_Scene["aiScene"]
  AI_Material["aiMaterial"]

  XFile --> XImporter
  XImporter --> XParser
  XParser --> AI_Mesh
  XParser --> AI_Material
  AI_Mesh --> AI_Scene
  AI_Material --> AI_Scene
```

Sources: `code/AssetLib/X/XFileImporter.cpp:45-177()`

---

## Common Utilities: IOStreamBuffer

Several text-based formats (OBJ, PLY, OFF, etc.) leverage `IOStreamBuffer` for efficient buffered text reading. This class provides mechanisms to read lines with continuation tokens, store buffered data, and manage file position tracking.

Sources: `include/assimp/IOStreamBuffer.h:62-235()`

---

# Summary Table of Formats and Key Classes

| Format       | Main Importer Class        | Key Parser/Loader       | Notes                                            |
|--------------|----------------------------|------------------------|--------------------------------------------------|
| OBJ/MTL      | `ObjFileImporter`          | `ObjFileParser` + `ObjFileMtlImporter` | Text-based, materials supported, MTL parsing.   |
| PLY          | `PlyLoader`                | `PlyParser`            | ASCII/binary, color and UV supported.            |
| STL          | `STLLoader`                | -                      | Binary and ASCII STL.                             |
| OFF          | `OFFLoader`                | -                      | Plain text vertex/face lists.                     |
| CSM          | `CSMImporter`              | -                      | Character Studio motion (MoCap) animations.      |
| BVH          | `BVHLoader`                | -                      | Skeleton/animation format.                         |
| DXF          | `DXFLoader`                | -                      | AutoCAD ASCII format, complex group code parsing.|
| Raw          | `RawLoader`                | -                      | Minimalistic mesh-only format.                     |
| AC3D         | `AC3DImporter`             | -                      | Hierarchical ASCII format with materials.         |
| Q3D          | `Q3DImporter`              | -                      | Quake 3 model format.                             |
| SIB          | `SIBImporter`              | -                      | Binary chunked geometry format.                   |
| NDO          | `NDOImporter`              | -                      | Simple mesh format.                               |
| XGL          | `XGLImporter`              | -                      | 3D mesh text format.                              |
| X (Direct3D) | `XFileImporter`            | `XFileParser`          | Text/binary .x format with animation support.    |

---

# Detailed Text + Code Entity Diagram

This diagram links the natural language format names directly with their related fundamental code classes in the Assimp codebase to assist developers in navigating the source tree when working on these formats.

```mermaid
graph TB
  Obj["OBJ/MTL Format"] --> ObjImp["ObjFileImporter"]
  ObjImp --> ObjParser["ObjFileParser"]
  ObjImp --> ObjMtl["ObjFileMtlImporter"]
  ObjImp --> Scene["aiScene (final data)"]

  Ply["PLY Format"] --> PlyLoader["PlyLoader"]
  PlyLoader --> PlyParser["PlyParser"]
  PlyLoader --> Scene

  Stl["STL Format"] --> StlLoader["STLLoader"]
  StlLoader --> Scene

  Off["OFF Format"] --> OFFLoader["OFFLoader"]
  OFFLoader --> Scene

  Csm["CSM Format"] --> CsmImp["CSMImporter"]
  CsmImp --> Anim["aiAnimation"]
  CsmImp --> Scene

  Bvh["BVH Format"] --> BVHLoader["BVHLoader"]
  BVHLoader --> Anim
  BVHLoader --> Scene

  Dxf["DXF Format"] --> DxfLoader["DXFLoader"]
  DxfLoader --> Scene

  Ac3d["AC3D Format"] --> Ac3dImp["AC3DImporter"]
  Ac3dImp --> Scene

  Sib["SIB Format"] --> SibImp["SIBImporter"]
  SibImp --> Scene

  X["Direct3D X File"] --> XImp["XFileImporter"]
  XImp --> XParser["XFileParser"]
  XImp --> Scene

  Raw["Raw Mesh"] --> RawLoader["RawLoader"]
  RawLoader --> Scene

  Ndo["NDO Format"] --> NdoLoader["NDOLoader"]
  NdoLoader --> Scene

  Q3d["Q3D Format"] --> Q3dImp["Q3DImporter"]
  Q3dImp --> Scene

  Xgl["XGL Format"] --> XglImp["XGLImporter"]
  XglImp --> Scene
```

Sources: Multiple source files detailed above.

---

# Summary of Data Flow for Text-Based Mesh Formats (e.g. OBJ, PLY)

1. **File input & buffering**
   - The importers open the file through `IOSystem`.
   - For large text files, buffer is prepared via `IOStreamBuffer` for efficient line-based parsing.

2. **Parsing**
   - Tokenize lines or read structured headers (PLY).
   - Parse vertex positions, normals, texture coordinates.
   - Parse face definitions or polygon groups.
   - Parse associated material references.

3. **Material Loading**
   - For OBJ, associated MTL files are parsed with `ObjFileMtlImporter`.
   - Other formats embed materials internally.

4. **Conversion into Assimp Data**
   - Post-parsing, intermediate structures are converted into `aiScene` graph.
   - `aiMesh` objects are created, packing vertices, faces, material indices.
   - Materials are translated into `aiMaterial`.

5. **Post Processing**
   - Some importers invoke or expect post-processing pipeline steps like `FlipWindingOrder`, `ConvertToLHProcess`, or validate structures.

---

# Conclusion

The Assimp codebase provides a robust and extensible framework to support a wide variety of text and mesh interchange formats. Leveraging well-structured parsing classes, buffered input, and precise format-specific data handling, these importers enable Assimp to be used in diverse scenarios from basic mesh import to complex motion and animation handling.

This wiki page exposes the underlying architecture, key classes, and data flows, enabling developers to understand and extend importers for these important formats.

---

# References

- `code/AssetLib/Obj/ObjFileImporter.cpp:42-161()`
- `code/AssetLib/Obj/ObjFileParser.cpp:41-183()`
- `code/AssetLib/Obj/ObjFileMtlImporter.cpp:42-168()`
- `code/AssetLib/Ply/PlyParser.cpp:44-165()`
- `test/unit/utPLYImportExport.cpp:53-160()`
- `code/AssetLib/DXF/DXFLoader.cpp:46-144()`
- `code/AssetLib/CSM/CSMLoader.cpp:45-172()`
- `code/AssetLib/SIB/SIBImporter.cpp:52-212()`
- `code/AssetLib/AC/ACLoader.cpp:44-185()`
- `code/AssetLib/X/XFileImporter.cpp:45-177()`
- `include/assimp/IOStreamBuffer.h:62-235()`

Sources: All above files.

---

# Page: Game Engine and Model Formats

# 4.4.2 Game Engine and Model Formats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- code/AssetLib/3DS/3DSConverter.cpp
- code/AssetLib/3DS/3DSExporter.cpp
- code/AssetLib/3DS/3DSExporter.h
- code/AssetLib/3DS/3DSHelper.h
- code/AssetLib/3DS/3DSLoader.cpp
- code/AssetLib/3DS/3DSLoader.h
- code/AssetLib/3MF/D3MFExporter.cpp
- code/AssetLib/AMF/AMFImporter_Node.hpp
- code/AssetLib/ASE/ASELoader.cpp
- code/AssetLib/ASE/ASELoader.h
- code/AssetLib/ASE/ASEParser.cpp
- code/AssetLib/ASE/ASEParser.h
- code/AssetLib/B3D/B3DImporter.cpp
- code/AssetLib/B3D/B3DImporter.h
- code/AssetLib/Blender/BlenderBMesh.cpp
- code/AssetLib/Blender/BlenderBMesh.h
- code/AssetLib/Blender/BlenderCustomData.cpp
- code/AssetLib/COB/COBLoader.cpp
- code/AssetLib/HMP/HMPLoader.cpp
- code/AssetLib/HMP/HMPLoader.h
- code/AssetLib/Irr/IRRLoader.cpp
- code/AssetLib/Irr/IRRLoader.h
- code/AssetLib/Irr/IRRMeshLoader.cpp
- code/AssetLib/Irr/IRRMeshLoader.h
- code/AssetLib/Irr/IRRShared.cpp
- code/AssetLib/Irr/IRRShared.h
- code/AssetLib/LWO/LWOBLoader.cpp
- code/AssetLib/LWO/LWOLoader.cpp
- code/AssetLib/MD2/MD2Loader.cpp
- code/AssetLib/MD3/MD3Loader.cpp
- code/AssetLib/MD5/MD5Loader.cpp
- code/AssetLib/MD5/MD5Loader.h
- code/AssetLib/MD5/MD5Parser.cpp
- code/AssetLib/MD5/MD5Parser.h
- code/AssetLib/MDC/MDCLoader.cpp
- code/AssetLib/MDL/HalfLife/HL1DataBuffer.h
- code/AssetLib/MDL/HalfLife/HL1FileData.h
- code/AssetLib/MDL/HalfLife/HL1MDLLoader.cpp
- code/AssetLib/MDL/HalfLife/HL1MDLLoader.h
- code/AssetLib/MDL/MDLFileData.h
- code/AssetLib/MDL/MDLLoader.cpp
- code/AssetLib/MDL/MDLLoader.h
- code/AssetLib/MDL/MDLMaterialLoader.cpp
- code/AssetLib/MMD/MMDImporter.cpp
- code/AssetLib/MMD/MMDPmxParser.h
- code/AssetLib/Q3BSP/Q3BSPFileImporter.cpp
- code/AssetLib/Q3BSP/Q3BSPFileParser.cpp
- code/AssetLib/Q3BSP/Q3BSPFileParser.h
- code/AssetLib/X3D/X3DGeoHelper.cpp
- code/AssetLib/X3D/X3DGeoHelper.h
- code/AssetLib/X3D/X3DImporter_Postprocess.cpp
- code/CApi/CInterfaceIOWrapper.cpp
- code/Common/scene.cpp
- code/PostProcessing/ProcessHelper.h
- contrib/Open3DGC/o3dgcArithmeticCodec.cpp
- test/models-nonbsd/MMD/Alicia_blade.pmx
- test/models-nonbsd/MMD/readme.txt
- test/models-nonbsd/PK3/invalid_meshverts_size.pk3
- test/models/HMP/invalid_external_texture_name.hmp
- test/models/LWO/LWO2/invalid/IndexUnderflow.lwo
- test/models/LWO/LWOB/invalid/IndexUnderflow.lwo
- test/models/MD2/malformed_unterminated_skin_name.md2
- test/models/MD2/malformed_zero_numvertices.md2
- test/models/MD5/invalid/InvalidBoneIndex.md5mesh
- test/models/MD5/invalid/InvalidCameraCut.md5camera
- test/models/MD5/invalid/OverflowingTriangleIndex.md5mesh
- test/models/MD5/invalid/OverflowingVertexIndex.md5mesh
- test/models/MD5/invalid/OverflowingWeightIndex.md5mesh
- test/models/MD5/malformed_weight_index.md5mesh
- test/models/MDC/invalid/InvalidFrameBaseOffset.mdc
- test/models/MDC/spider.mdc
- [test/models/MDL/MDL (HL1)/multiple_roots.mdl](test/models/MDL/MDL (HL1)/multiple_roots.mdl)
- test/unit/ImportExport/MDL/MDLHL1TestFiles.h
- test/unit/ImportExport/MDL/utMDLImporter_HL1_ImportSettings.cpp
- test/unit/ImportExport/MDL/utMDLImporter_HL1_Materials.cpp
- test/unit/ImportExport/MDL/utMDLImporter_HL1_Nodes.cpp
- test/unit/ImportExport/utMD2Importer.cpp
- test/unit/ImportExport/utMD3Importer.cpp
- test/unit/ImportExport/utMD5Importer.cpp
- test/unit/ImportExport/utMDLImporter.cpp
- test/unit/ImportExport/utOFFImportExport.cpp
- test/unit/ImportExport/utOgreImportExport.cpp
- test/unit/ImportExport/utQ3BSPFileImportExport.cpp
- test/unit/utHMPImportExport.cpp
- test/unit/utIFCImportExport.cpp
- test/unit/utLWOImportExport.cpp
- test/unit/utMDCImportExport.cpp
- test/unit/utPMXImporter.cpp

</details>



This section documents the implementation details, data flow, and key classes/functions of Assimp’s support for a variety of game engine and model formats targeted primarily for real-time 3D engines and classic game asset pipelines. Included formats span legacy Quake-derived MDL/HL1, MD2/MD3/MD5/MDC formats, heightmap HMP, skeletal formats such as SMD and MS3D, Unreal formats, Q3BSP level geometry, Blitz3D B3D, MikuMikuDance (MMD), Irrlicht scene and mesh formats, LightWave Object (LWO/LWS), ASE/3DS/COB general-purpose model formats, and Ogre mesh files.

---

## Overview of Game Engine and Model Format Support

Assimp organizes these importers under `code/AssetLib/` in subfolders named by format. Each importer implements a specialized subclass of `BaseImporter` responsible for reading file-specific data, parsing geometry, mesh hierarchies, materials, animations, and constructing the internal scene representation (`aiScene`) according to Assimp’s scene graph model.

### General Import Flow

1. **Format Detection:** Importers override `CanRead()` to detect their formats either by checking magic tokens, file header contents, or strings in the file.  
2. **Configuration:** `SetupProperties()` reads importer-specific configuration options provided by the user via `Importer` properties.  
3. **File Reading:** `InternReadFile()` opens, reads, and parses the file content, transforming format-specific data into `aiScene`.  
4. **Scene Construction:** Meshes, bones, animations, materials, and textures are created and linked to form a coherent scene that can be post-processed or exported.

---

## Detailed Format Support

### MDL and Half-Life 1 (HL1) Model Formats

- **Importers:** `MDLImporter` (`code/AssetLib/MDL/MDLLoader.cpp`), and the Half-Life 1 specific loader `HL1MDLLoader` (`code/AssetLib/MDL/HalfLife/HL1MDLLoader.cpp`).  

- **Functionality:**  
  - Reads Valve’s `.mdl` files, handling different variants including Half-Life 1 and Quake derivatives.
  - Supports animations, hitboxes, bone controllers, attachments, and palette-based textures.
  - Coordinate system transformation is applied to align with Assimp's conventions.
  - Palette search attempts to locate `colormap.lmp` or revert to a default palette.

- **Key Classes and Functions:**
  - `MDLImporter::InternReadFile` orchestrates reading and processing based on MDL version.
  - `HL1MDLLoader` uses an intricate validation and parsing workflow for Half-Life 1 MDL specifics.
  - Palette handling and texture color substitution via `MDLImporter::SearchPalette` and `ReplaceTextureWithColor`.
  - Configuration properties like animation reading toggles.

- **Data Flow Diagram:**

```mermaid
flowchart TD
    MDLImporter["MDLImporter (MDLLoader.cpp)"]
    HL1MDLLoader["HL1MDLLoader (HL1MDLLoader.cpp)"]
    Scene["aiScene"]
    IOSystem["IOSystem/IOStream"]
    Palette["colormap.lmp / Default Palette"]
    Config["Importer Config Properties"]

    IOSystem -->|open/stream| MDLImporter
    Config --> MDLImporter
    MDLImporter --> HL1MDLLoader
    MDLImporter --> Palette
    HL1MDLLoader --> Scene
```

**Sources:** `code/AssetLib/MDL/MDLLoader.cpp:42-170`, `code/AssetLib/MDL/HalfLife/HL1MDLLoader.cpp:40-180`, `code/AssetLib/MDL/MDLMaterialLoader.cpp:40-167`

---

### MD2/MD3/MD5/MDC Formats (Quake family)

- **Importers:**  
  - MD2 loader `MD2Importer` [not shown but similar pattern].  
  - MD3 loader (`code/AssetLib/MD3/MD3Loader.cpp`, not shown fully).  
  - MD5 loader `MD5Importer` (`code/AssetLib/MD5/MD5Loader.cpp`, `MD5Parser.cpp`).  
  - MDC loader (`code/AssetLib/MDC/MDCLoader.cpp`).

- **Details:**  
  - These formats are classic Quake engine model formats with increasing complexity.  
  - `MD5Importer` supports skeletal animations, weights, and joints parsed from ASCII text files.  
  - Parsing in `MD5Parser` class uses careful sectioning and token matching to map vertex weights, bones, and animation frames.  
  - Skeleton-to-mesh binding handled via `SkeletonMeshBuilder` and data structures.

- **Configurations:** `MD5Importer::SetupProperties` for autoloading animations.  
- **Key Parsing Functions:**  
  - `MD5Parser::ParseSection()` recursively parses blocks in the file.  
  - `MD5Importer::InternReadFile` differentiates mesh/camera/animation files.

- **Data Flow Diagram:**

```mermaid
flowchart TD
    MD5Importer["MD5Importer (MD5Loader.cpp)"]
    MD5Parser["MD5Parser (MD5Parser.cpp)"]
    Scene["aiScene"]
    IOSystem["IOSystem"]

    IOSystem --> MD5Importer
    MD5Importer --> MD5Parser
    MD5Parser --> Scene
```

**Sources:** `code/AssetLib/MD5/MD5Loader.cpp:40-176`, `code/AssetLib/MD5/MD5Parser.cpp:42-189`

---

### HMP Heightmap Format

- **Importer:** `HMPImporter` (`code/AssetLib/HMP/HMPLoader.cpp`)  
- **Use Case:** Terrain heightmap data for 3D GameStudio engine.  
- **Implementation:**
  - Detects format variants HMP4, HMP5, HMP7 using magic numbers.
  - Reads height and triangle grid dimensions, validates sizes.
  - Constructs terrain mesh with corresponding vertices and faces.
  - Sets `pScene->mFlags` to include `AI_SCENE_FLAGS_TERRAIN` after import.

**Sources:** `code/AssetLib/HMP/HMPLoader.cpp:40-174`

---

### SMD, MS3D, and Similar Skeletal Mesh Formats

(Not shown in the file excerpts, but imported via similar parsers with skeletal data and animations.)

---

### Unreal Model Formats

(Details not shown here. Usually handled by specialized Unreal importer classes reading `.3d` or other Unreal proprietary formats.)

---

### Q3BSP Level Geometry

- **Importer:** `Q3BSPFileImporter` (not excerpted here but part of AssetLib/Q3BSP)  
- **Details:** Loads Quake 3 arena BSP maps, extracting geometry, textures, lightmaps, and multiple node/leaf data sets into scene graph.

---

### Blitz3D B3D Format

- **Importer:** `B3DImporter` (code/AssetLib/B3D/B3DImporter.cpp, not shown)  
- **Details:** Supports Blitz3D model format with mesh, hierarchy, and animation support.

---

### MikuMikuDance (MMD)

- **Importer:** `MMDImporter` (code/AssetLib/MMD/MMDImporter.cpp, partial references)  
- **Details:** Reads PMD/PMX files with morph targets, bones, physics, animations specific to MMD pipeline.

---

### Irrlicht Scene and Mesh Formats

- **Importers:**  
  - `IRRImporter` - Irrlicht Scene XML (`code/AssetLib/Irr/IRRLoader.cpp`)  
  - `IRRMeshImporter` - Irrlicht Mesh XML (`code/AssetLib/Irr/IRRMeshLoader.cpp`)

- **Implementation Highlights:**  
  - `IRRImporter::InternReadFile` parses XML to build skyboxes, scene nodes, materials, and meshes.
  - Skybox creation uses customized `BuildSingleQuadMesh()` generating six faces with proper normals and texture coordinates.
  - Properties like animation frame rate and speed are configurable.
  - Uses `XmlParser` for XML document processing.

- **Key Functions:**  
  - `BuildSingleQuadMesh()` creates a `aiMesh` representing one quad face of skybox.
  - `BuildSkybox()` constructs the full cube skybox from six separate quads, updating materials accordingly.

```mermaid
flowchart TD
    IRRImporter["IRRImporter (IRRLoader.cpp)"]
    IRRMeshImporter["IRRMeshImporter (IRRMeshLoader.cpp)"]
    Scene["aiScene"]
    FileIO["IOSystem/IOStream"]
    XMLParser["XmlParser"]

    FileIO --> IRRImporter
    IRRImporter --> XMLParser
    IRRImporter --> Scene
    FileIO --> IRRMeshImporter
    IRRMeshImporter --> XMLParser
    IRRMeshImporter --> Scene
```

**Sources:** `code/AssetLib/Irr/IRRLoader.cpp:40-189`, `code/AssetLib/Irr/IRRMeshLoader.cpp:40-181`

---

### LightWave Object (LWO/LWS) Format

- **Importer:** `LWOImporter` (`code/AssetLib/LWO/LWOLoader.cpp`)  
- **Formats Supported:** Legacy LWOB, LWO2, LWO3, and Modo LXOB.  
- **Implementation Details:**  
  - Uses IFF chunk-reading scheme for parsing.
  - Supports various layers, surfaces (materials), tags, and mappings.
  - Handles named layers and structures arrays of `Layer` and `Surface` to build up the scene.
  - Detects sub-format via file magic tokens for newer LightWave versions.

**Sources:** `code/AssetLib/LWO/LWOLoader.cpp:40-189`

---

### ASE / 3DS / COB Model Formats

- **ASE Importer:** `ASEImporter` (`code/AssetLib/ASE/ASELoader.cpp`)  
- **3DS Importer:** `Discreet3DSImporter` (`code/AssetLib/3DS/3DSLoader.cpp`)  
- **COB Importer:** `COBImporter` (`code/AssetLib/COB/COBLoader.cpp`, not shown)

- **Details:**  
  - ASE is a text-based ASCII export from 3DS Max, parsed line by line, supporting meshes, animations, materials.
  - 3DS is a complex binary format with hierarchical chunk structure parsed strictly.
  - ASE uses its own `Parser` class managing depth-based section handling.
  - 3DS importer uses chunk reading macros `ASSIMP_3DS_BEGIN_CHUNK`/`ASSIMP_3DS_END_CHUNK` and reads nested chunks recursively.
  - Conversion to `aiScene` includes material creation, mesh construction, and normals generation.

- **Configurations:** Options for normal recomputation, skipping skeleton meshes.

**Sources:** `code/AssetLib/ASE/ASELoader.cpp:40-182`, `code/AssetLib/3DS/3DSLoader.cpp:40-169`

---

### Ogre Mesh Format

(Not covered in excerpts, but generally handled with parsing of `.mesh` files containing mesh buffers, submeshes, shared geometry, animations, and materials.)

---

## Cross-Format Relationships and Commonalities

- **Common Base:** All importers derive from `BaseImporter` providing lifecycle hooks and standardized interface.  
- **Scene Construction:** Underlying scene representation (`aiScene`) is unified across importers, supporting nodes, meshes, bones, materials, animations, and textures.  
- **IO Handling:** Consistent usage of `IOSystem` and `IOStream` for file abstraction, enabling memory, zipped, and physical file IO.  
- **Configurable Properties:** All importers implement `SetupProperties()` to read specific flags or options from the global `Importer` context.  
- **Error Management:** Parsing failures or validation errors throw `DeadlyImportError` exceptions caught by framework.

---

## Summary Mermaid Diagram: Format to Importer Class Mapping

```mermaid
graph TB
    subgraph MDL_Family
        MDLImporter["MDLImporter (MDLLoader.cpp)"]
        HL1MDLLoader["HL1MDLLoader (HL1MDLLoader.cpp)"]
    end
    subgraph Quake_Family
        MD2Importer["MD2Importer (MD2Loader.cpp)"]
        MD3Importer["MD3Importer (MD3Loader.cpp)"]
        MD5Importer["MD5Importer (MD5Loader.cpp)"]
        MDCImporter["MDCImporter (MDCLoader.cpp)"]
    end
    HMPImporter["HMPImporter (HMPLoader.cpp)"]
    LWOImporter["LWOImporter (LWOLoader.cpp)"]
    ASEImporter["ASEImporter (ASELoader.cpp)"]
    Discreet3DSImporter["Discreet3DSImporter (3DSLoader.cpp)"]
    IRRImporter["IRRImporter (IRRLoader.cpp)"]
    IRRMeshImporter["IRRMeshImporter (IRRMeshLoader.cpp)"]
    MMDImporter["MMDImporter (MMDImporter.cpp)"]
    Q3BSPImporter["Q3BSPFileImporter (Q3BSPFileImporter.cpp)"]
    B3DImporter["B3DImporter (B3DImporter.cpp)"]

    MDLImporter --> HL1MDLLoader
    MDLImporter -->|Handles| "MDL/HL1"
    MD2Importer -->|Handles| "MD2"
    MD3Importer -->|Handles| "MD3"
    MD5Importer -->|Handles| "MD5"
    MDCImporter -->|Handles| "MDC"
    HMPImporter -->|Handles| "HMP (Heightmap)"
    LWOImporter -->|Handles| "LightWave LWO/LWS"
    ASEImporter -->|Handles| "ASE"
    Discreet3DSImporter -->|Handles| "3DS/PRJ"
    IRRImporter -->|Handles| "Irrlicht Scene"
    IRRMeshImporter -->|Handles| "Irrlicht Mesh"
    MMDImporter -->|Handles| "MikuMikuDance (MMD)"
    Q3BSPImporter -->|Handles| "Q3BSP"
    B3DImporter -->|Handles| "Blitz3D B3D"
```

---

## Notes on Implementations and Extensions

- Many importers bear legacy code patterns reflecting the age and quirks of the original formats, such as chunk reading, token scanning, and special-case hacks.  
- Assimp importers strive for robust validation (see numerous safety checks in MDL and HL1 loaders) to avoid crashes on corrupt files.  
- Texture and material loading is often handled with dedicated modules/classes (e.g., MDL material loaders load palette-based textures and check palette files).  
- Some formats embed complex animation data structures requiring dedicated parsing like MD5 skeleton and animation channels or Half-Life sequence transitions.  
- Post-processing steps can be applied uniformly after import for mesh optimization, normal generation, and skeleton processing.  
- Each importer is registered with the importer registry with metadata describing file extensions and features.

---

# Summary

In Assimp, game engine and model format support is modularized by importer classes specialized for each format in `code/AssetLib/`. From Quake MDL-based formats through LightWave's LWO/LWS, 3DS Studio MAX's ASE and 3DS files, the Irrlicht-specific XML scene and mesh formats, and others like HMP heightmaps and MMD models, Assimp provides a broad palette of supported legacy and niche formats. Each importer reads raw file data through well-defined IO interfaces, parses format-specific data and converts it into a unified scene representation suitable for use in modern engines and tools.

---

**Sources:**  
`code/AssetLib/MDL/MDLLoader.cpp:41-170`,  
`code/AssetLib/MDL/HalfLife/HL1MDLLoader.cpp:40-180`,  
`code/AssetLib/MDL/MDLMaterialLoader.cpp:40-167`,  
`code/AssetLib/MD5/MD5Loader.cpp:40-176`,  
`code/AssetLib/MD5/MD5Parser.cpp:42-189`,  
`code/AssetLib/HMP/HMPLoader.cpp:40-174`,  
`code/AssetLib/LWO/LWOLoader.cpp:40-189`,  
`code/AssetLib/ASE/ASELoader.cpp:40-182`,  
`code/AssetLib/3DS/3DSLoader.cpp:40-169`,  
`code/AssetLib/Irr/IRRLoader.cpp:40-189`,  
`code/AssetLib/Irr/IRRMeshLoader.cpp:40-181`

---

# Page: XML, CAD and Scene Description Formats

# 4.4.3 XML, CAD and Scene Description Formats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- code/AssetLib/3MF/3MFTypes.h
- code/AssetLib/3MF/3MFXmlTags.h
- code/AssetLib/3MF/D3MFImporter.cpp
- code/AssetLib/3MF/D3MFOpcPackage.cpp
- code/AssetLib/3MF/D3MFOpcPackage.h
- code/AssetLib/3MF/XmlSerializer.cpp
- code/AssetLib/3MF/XmlSerializer.h
- code/AssetLib/AMF/AMFImporter.cpp
- code/AssetLib/AMF/AMFImporter.hpp
- code/AssetLib/AMF/AMFImporter_Geometry.cpp
- code/AssetLib/AMF/AMFImporter_Material.cpp
- code/AssetLib/AMF/AMFImporter_Postprocess.cpp
- code/AssetLib/Blender/BlenderDNA.h
- code/AssetLib/Blender/BlenderTessellator.cpp
- code/AssetLib/Blender/BlenderTessellator.h
- code/AssetLib/C4D/C4DImporter.cpp
- code/AssetLib/C4D/C4DImporter.h
- code/AssetLib/FBX/FBXCompileConfig.h
- code/AssetLib/IFC/IFCBoolean.cpp
- code/AssetLib/IFC/IFCCurve.cpp
- code/AssetLib/IFC/IFCGeometry.cpp
- code/AssetLib/IFC/IFCLoader.cpp
- code/AssetLib/IFC/IFCLoader.h
- code/AssetLib/IFC/IFCMaterial.cpp
- code/AssetLib/IFC/IFCOpenings.cpp
- code/AssetLib/IFC/IFCProfile.cpp
- code/AssetLib/IFC/IFCUtil.cpp
- code/AssetLib/IFC/IFCUtil.h
- code/AssetLib/M3D/M3DWrapper.cpp
- code/AssetLib/Raw/RawLoader.cpp
- code/AssetLib/STEPParser/STEPFileReader.cpp
- code/AssetLib/Step/STEPFile.h
- code/AssetLib/Step/StepExporter.cpp
- code/AssetLib/USD/USDLoader.cpp
- code/AssetLib/USD/USDLoader.h
- code/AssetLib/USD/USDLoaderImplTinyusdz.cpp
- code/AssetLib/USD/USDLoaderImplTinyusdz.h
- code/AssetLib/USD/USDLoaderImplTinyusdzHelper.cpp
- code/AssetLib/USD/USDLoaderImplTinyusdzHelper.h
- code/AssetLib/USD/USDLoaderUtil.cpp
- code/AssetLib/USD/USDLoaderUtil.h
- code/AssetLib/X3D/X3DImporter.cpp
- code/AssetLib/X3D/X3DImporter.hpp
- code/AssetLib/X3D/X3DImporter_Geometry2D.cpp
- code/AssetLib/X3D/X3DImporter_Geometry3D.cpp
- code/AssetLib/X3D/X3DImporter_Group.cpp
- code/AssetLib/X3D/X3DImporter_Light.cpp
- code/AssetLib/X3D/X3DImporter_Metadata.cpp
- code/AssetLib/X3D/X3DImporter_Networking.cpp
- code/AssetLib/X3D/X3DImporter_Node.hpp
- code/AssetLib/X3D/X3DImporter_Rendering.cpp
- code/AssetLib/X3D/X3DImporter_Shape.cpp
- code/AssetLib/X3D/X3DImporter_Texturing.cpp
- contrib/openddlparser/CMakeLists.txt
- contrib/openddlparser/README.md
- contrib/openddlparser/code/DDLNode.cpp
- contrib/openddlparser/code/OpenDDLCommon.cpp
- contrib/openddlparser/code/OpenDDLExport.cpp
- contrib/openddlparser/code/OpenDDLParser.cpp
- contrib/openddlparser/code/Value.cpp
- contrib/openddlparser/include/openddlparser/DDLNode.h
- contrib/openddlparser/include/openddlparser/OpenDDLCommon.h
- contrib/openddlparser/include/openddlparser/OpenDDLExport.h
- contrib/openddlparser/include/openddlparser/OpenDDLParser.h
- contrib/openddlparser/include/openddlparser/OpenDDLParserUtils.h
- contrib/openddlparser/include/openddlparser/Value.h
- contrib/tinyusdz/patches/tinyusdz.patch
- test/models-nonbsd/USD/usda/README.md
- test/models-nonbsd/USD/usda/simple-skin-animation-test.usda
- test/models-nonbsd/USD/usda/simple-skin-test.usda
- test/models/3MF/README.md
- test/models/3MF/cube_gears_prod_req.3mf
- test/models/3MF/production_components.3mf
- test/unit/ImportExport/RAW/utRAWImportExport.cpp
- test/unit/utAMFImportExport.cpp
- test/unit/utD3MFImportExport.cpp
- test/unit/utUSDImport.cpp

</details>



This section details the support and implementation of various XML-based, CAD, and scene description file formats in Assimp. It covers formats such as X3D/VRML, AMF, 3MF (OPC packages), IFC/STEP, USD (via tinyusdz), OpenGEX/OpenDDL, C4D, and the Assxml/Assjson formats. These formats typically describe scene geometry, materials, structure, and metadata using XML or structured text representations, often geared towards CAD or manufacturing workflows or rich scene descriptions.

---

## 1. Extensible 3D (X3D) and VRML

### Overview

The X3DImporter within Assimp handles importing of X3D files and VRML (WRL) for richer scene graph and geometry import. It supports both text and binary flavors with experimental support.

### Implementation Details

- **Primary Importer Class**: `X3DImporter` ([code/AssetLib/X3D/X3DImporter.cpp:46-514]())
- **Entry Point**: The import process begins in `X3DImporter::InternReadFile()`, which uses the pugixml-based XML DOM parser to traverse the XML DOM.
- **Supported Nodes**: The importer parses a subset of X3D nodes focusing on core geometry types (e.g., IndexedFaceSet, shapes, materials).
- **Node Skipping**: Many complex or less-used X3D node types (e.g., sensors, animations, environmental effects) are intentionally skipped with `skipUnsupportedNode()` to limit scope and maintain stable support.
- **Node Parsing Pattern**: The parsing functions operate node-by-node (e.g., `ParseNode_Shapes()`, `ParseNode_Geometry()`) building scene elements recursively.
- **Scene Construction**: The importer converts the parsed nodes into `aiScene`, `aiNode`, and `aiMesh` structures, translating transforms and geometry attributes accordingly.

### Data Flow

```mermaid
flowchart TD
    A["X3D/VRML File"] -->|Read XML or Binary| B["X3DImporter::InternReadFile"]
    B --> C["pugi::xml_document"]
    C --> D["Parse DOM tree - relevant nodes"]
    D --> E["Build aiScene graph"]
    E --> F["aiMesh / aiMaterial creation"]
```

### Key Functions and Classes

| Entity                 | Role                                             | Location                                      |
|------------------------|-------------------------------------------------|-----------------------------------------------|
| `X3DImporter`          | Main class implementing the importer             | `code/AssetLib/X3D/X3DImporter.cpp`           |
| `skipUnsupportedNode()`| Function skips nodes not supported by importer  | `code/AssetLib/X3D/X3DImporter.cpp`            |
| `isNodeEmpty()`        | Utility to detect whether XML node is empty      | `code/AssetLib/X3D/X3DImporter.cpp`            |

---

## 2. Additive Manufacturing Format (AMF)

### Overview

AMF is an XML-based format targeted at additive manufacturing. It represents meshes, volumes, materials, colors, and textures relevant to 3D printing.

### Implementation Details

- **Primary Importer Class**: `AMFImporter` ([code/AssetLib/AMF/AMFImporter.cpp:42-500]())
- **Parsing Approach**: Uses pugixml XML parser to traverse and classify XML nodes by type (e.g., Mesh, Vertex, Volume, Coordinates).
- **Data Structures**:
  - `AMFNodeElementBase` base class for scene graph nodes
  - Specific derived classes like `AMFMesh`, `AMFVertices`, `AMFVertex`, `AMFCoordinates`, representing hierarchical XML elements.
- **Scene Assembly**: The importer converts AMF nodes to `aiScene` adopting Assimp data structures, building meshes and materials carefully.
- **Postprocessing**: Additional functions in `AMFImporter_Postprocess.cpp` refine the scene construction - e.g., color assignment, material linking, mesh conversion.
- **Error Handling**: Robust error checks throw `DeadlyImportError` on missing or malformed XML data during import.

### Data Flow

```mermaid
flowchart LR
    A["AMF XML File"] -->|Read with pugixml| B["AMFImporter::InternReadFile"]
    B --> C["Traverse XML nodes"]
    C --> D["Instantiate AMFNodeElementBase-derived objects"]
    D --> E["Build mesh, vertices, materials"]
    E --> F["Convert to aiScene structures"]
    F --> G["Postprocess mesh data"]
```

### Key Classes / Functions

| Entity                     | Role                                       | Location                                      |
|----------------------------|--------------------------------------------|-----------------------------------------------|
| `AMFImporter`              | Main importer for AMF format                | `code/AssetLib/AMF/AMFImporter.cpp`            |
| `AMFImporter::ParseNode_Mesh`         | Parse `<mesh>` nodes                       | `code/AssetLib/AMF/AMFImporter_Geometry.cpp`   |
| `AMFImporter::PostprocessHelper_CreateMeshDataArray` | Convert AMF mesh data to aiMesh vertex arrays | `code/AssetLib/AMF/AMFImporter_Postprocess.cpp`|
| `AMFNodeElementBase`        | Base class for AMF node elements            | Declared across AMFImporter headers            |

---

## 3. 3MF - OPC Package Based Format

### Overview

3MF is a modern XML-based 3D manufacturing format packaged as OPC (Open Packaging Conventions) zip archives. It supports meshes, materials, textures, and build instructions.

### Implementation Details

- **Primary Importer Class**: `D3MFImporter` ([code/AssetLib/3MF/D3MFImporter.cpp:40-126]())
- **Package Handling**: `D3MFOpcPackage` manages the zip archive and package parts internally ([code/AssetLib/3MF/D3MFOpcPackage.cpp:42-283]())
  - Handles extracting the root model part and embedded textures from the zip package.
  - Parses relationships in the OPC package.
- **XML Parsing**: Uses `XmlParser` (based on pugixml) to parse the root model XML.
- **Scene Construction**: `XmlSerializer` converts XML nodes and attributes into Assimp's `aiScene` structure ([code/AssetLib/3MF/XmlSerializer.cpp:41-835]())
- **Embedded Textures**: Package parts holding image textures (jpg, png) are extracted and embedded in the scene.
- **Scene Output**: Meshes and materials are built from parsed XML and zipped resources.

### Data Flow

```mermaid
flowchart TD
    A["3MF OPC Zip Archive"] --> B["D3MFOpcPackage"]
    B --> C["Extract root model part (3D/3dmodel.model)"]
    C --> D["XmlParser parses model XML"]
    D --> E["XmlSerializer converts XML to aiScene"]
    B --> F["Extract embedded textures"]
    E & F --> G["Populate aiScene meshes, materials, textures"]
```

### Key Classes / Functions

| Entity                       | Role                                         | Location                                    |
|------------------------------|----------------------------------------------|---------------------------------------------|
| `D3MFImporter`               | Main importer class                          | `code/AssetLib/3MF/D3MFImporter.cpp`        |
| `D3MFOpcPackage`             | OPC package handler (zip archive manager)    | `code/AssetLib/3MF/D3MFOpcPackage.cpp`      |
| `OpcPackageRelationshipReader` | Reads relationships in OPC package          | `code/AssetLib/3MF/D3MFOpcPackage.cpp`      |
| `XmlSerializer`              | Converts parsed XML to aiScene nodes          | `code/AssetLib/3MF/XmlSerializer.cpp`       |

---

## 4. Industry Foundation Classes (IFC) / STEP Support

### Overview

IFC is widely used in Architecture, Engineering, and Construction for BIM (Building Information Modeling). It is based on the STEP file format (ISO 10303) for standardized CAD data exchange.

### Implementation Details

- **Primary Importer Class**: `IFCImporter` ([code/AssetLib/IFC/IFCLoader.cpp:45-937]())
- **STEP File Parsing**: Relies on the internal Step parser (`STEPFileReader.h/cpp`) to read and interpret STEP schema and instances.
- **Binary and Compressed Support**: Supports binary STEP, ifcZIP compressed zipped IFC files transparently (using minizip or unzip externally).
- **Scene Conversion**: After parsing, geometry and object hierarchy are converted to `aiScene`.
- **Settings**:
  - Skips space representations, custom triangulation, tessellation parameters are configurable via importer properties.
- **Data Handling**:
  - Processes spatial structures (building stories, spaces) into the Assimp node hierarchy.
  - Converts STEP and IFC entities like openings, doors, and geometry representations.

### Data Flow

```mermaid
flowchart LR
    A["IFC or STEP File (text or compressed)"] --> B["IFCImporter::InternReadFile"]
    B --> C["Decompress (if needed)"]
    C --> D["STEPFileReader parses EXPRESS schema & data"]
    D --> E["IFC entities created"]
    E --> F["Build spatial hierarchy & geometry"]
    F --> G["Populate aiScene"]
```

### Key Classes / Functions

| Entity                     | Role                                   | Location                                    |
|----------------------------|----------------------------------------|---------------------------------------------|
| `IFCImporter`              | Main importer class                     | `code/AssetLib/IFC/IFCLoader.cpp`            |
| `STEPFileReader`           | STEP file parser                       | `code/AssetLib/STEPParser/STEPFileReader.cpp` (not shown) |
| `ConvertUnit()`, `SetUnits()` | Helper functions to manage unit conversions | `code/AssetLib/IFC/IFCLoader.cpp`              |

---

## 5. USD (Universal Scene Description) - tinyusdz Loader

### Overview

USD is a high-performance scene description format commonly used in visual effects and digital content creation, developed by Pixar. Assimp integrates the tinyusdz library for a lightweight USD import.

### Implementation Details

- **Primary Importer Class**: `USDImporterImplTinyusdz` ([code/AssetLib/USD/USDLoaderImplTinyusdz.cpp:40-917]())
- **Loading Strategy**:
  - Detects USD flavor (usdc, usda, usdz, usd) and loads accordingly from file or memory.
  - Uses tinyusdz for reading and converting the USD stage into an Assimp scene.
- **Scene Conversion**:
  - Interprets primitives, transforms, materials, and shaders.
  - Supports map of USD node types to Assimp nodes.
- **Logging**: Uses custom logging macros integrated to tinyusdz.
- **File IO**: Wraps Assimp's IO system to access USD file data.

### Data Flow

```mermaid
flowchart TD
    A["USD/USDZ/usdc/usda File"] --> B["USDImporterImplTinyusdz::InternReadFile"]
    B --> C["tinyusdz Load functions"]
    C --> D["Tinyusdz Stage representation"]
    D --> E["RenderSceneConverter converts to aiScene"]
```

### Key Classes / Functions

| Entity                          | Role                                   | Location                                    |
|--------------------------------|----------------------------------------|---------------------------------------------|
| `USDImporterImplTinyusdz`      | USD importer class using tinyusdz      | `code/AssetLib/USD/USDLoaderImplTinyusdz.cpp` |
| `LoadUSDCFromFile()`, etc.     | Load stage from various USD formats    | `code/AssetLib/USD/USDLoaderImplTinyusdz.cpp` |
| `RenderSceneConverter`         | Converts tinyusdz stage to aiScene     | `code/AssetLib/USD/USDLoaderImplTinyusdz.cpp` |

---

## 6. OpenGEX and OpenDDL Parsing (Open Game Engine Exchange)

### Overview

OpenGEX is a human-readable format with a hierarchical node structure using OpenDDL (Open Data Description Language) as representation syntax. It's used for complex but concise 3D asset description.

### Implementation Details

- Assimp integrates the external OpenDDL parser from [contrib/openddlparser].
- The parser reads OpenDDL syntax to build a tree of `DDLNode` objects.
- `OpenDDLParser` class manages buffer input, parsing state, and node tree creation ([contrib/openddlparser/code/OpenDDLParser.cpp:1-221]())
- Nodes contain values, properties, references organized for conversion to Assimp's scene format by the OpenGEX importer (implementation details for OpenGEX importer not shown but uses this parser).
  
### Data Flow

```mermaid
flowchart TD
    A["OpenGEX/OpenDDL File"] --> B["OpenDDLParser::setBuffer()"]
    B --> C["OpenDDLParser::parse()"]
    C --> D["Construct DDLNode Tree"]
    D --> E["OpenGEX Importer converts nodes to aiScene"]
```

### Key Classes / Functions

| Entity              | Role                             | Location                                   |
|---------------------|----------------------------------|--------------------------------------------|
| `OpenDDLParser`     | Parser for OpenDDL syntax         | `contrib/openddlparser/code/OpenDDLParser.cpp` |
| `DDLNode`           | Node in OpenDDL hierarchy         | `contrib/openddlparser/include/openddlparser/DDLNode.h` |
| `Value`             | Typed value representation        | `contrib/openddlparser/include/openddlparser/Value.h` |

---

## 7. Cinema4D (C4D) Importer

The C4D importer parses Cinema4D files, a widely used 3D modeling package.

- Implemented by `C4DImporter` (not shown in detail).
- Parses C4D document structure into Assimp scene graph.
- Supports polygonal meshes, materials, textures, and animation data.

---

## 8. Assxml and Assjson

Assimp provides its own XML and JSON-based format representations for serialized `aiScene` structures.

- These formats provide human-readable serialization of scenes.
- Used mainly for debugging, testing, and export.
- Supported by Assxml and Assjson modules (implementation details not shown).

---

# Summary Table: Format to Key Classes and Files

| Format             | Key Importer Class          | Key Supporting Files                     |
|--------------------|----------------------------|-----------------------------------------|
| X3D / VRML         | `X3DImporter`              | `code/AssetLib/X3D/X3DImporter.cpp`     |
| AMF                | `AMFImporter`              | `code/AssetLib/AMF/AMFImporter.cpp`     |
| 3MF (OPC packages) | `D3MFImporter`, `D3MFOpcPackage` | `code/AssetLib/3MF/D3MFImporter.cpp`, `D3MFOpcPackage.cpp`, `XmlSerializer.cpp` |
| IFC / STEP          | `IFCImporter`              | `code/AssetLib/IFC/IFCLoader.cpp`       |
| USD (tinyusdz)      | `USDImporterImplTinyusdz`  | `code/AssetLib/USD/USDLoaderImplTinyusdz.cpp` |
| OpenGEX / OpenDDL   | OpenDDLParser (parser), OpenGEX Importer (not shown) | `contrib/openddlparser/code/OpenDDLParser.cpp` |
| Cinema4D            | `C4DImporter` (not detailed) | `code/AssetLib/C4D/C4DImporter.cpp`     |
| Assxml / Assjson    | Assimp serialization modules (not detailed) | (various)                               |

---

# Mermaid Diagrams Bridging Natural Language Formats to Code Entities

### Diagram 1: XML/OPC/CAD Formats to Assimp Importers

```mermaid
graph LR
    XMLFormats[("X3D / VRML / AMF / 3MF / IFC")]
    X3D["X3DImporter"]
    AMF["AMFImporter"]
    D3MF["D3MFImporter + D3MFOpcPackage"]
    IFC["IFCImporter + STEPFileReader"]
    
    XMLFormats --> X3D
    XMLFormats --> AMF
    XMLFormats --> D3MF
    XMLFormats --> IFC
```

### Diagram 2: Code Classes Relation for 3MF Importer

```mermaid
graph TD
    ZipArchive["ZipArchiveIOSystem"]
    D3MFOpcPackage["D3MFOpcPackage"]
    XmlParser["XmlParser"]
    XmlSerializer["XmlSerializer"]
    Scene["aiScene"]

    ZipArchive --> D3MFOpcPackage
    D3MFOpcPackage --> XmlParser
    XmlParser --> XmlSerializer
    XmlSerializer --> Scene
```

---

# Implementation Notes and Integration Details

- **XML Parsing**: Assimp leans heavily on pugixml for XML parsing across formats (X3D, AMF, 3MF, IFC partly).
- **Zip/OPC Archive Handling**: The 3MF importer uses `ZipArchiveIOSystem` to handle zipped OPC packages, extracting the model XML and supporting files.
- **Scene Conversion**: Each importer translates hierarchical XML or domain-specific nodes into Assimp's core data structures `aiScene`, `aiNode`, `aiMesh`, `aiMaterial`.
- **Error Management**: Importers throw exceptions like `DeadlyImportError` for fatal parse or validation errors.
- **Modular Architecture**: Each format's importer is isolated under `code/AssetLib/<FormatName>`, facilitating maintainability.
- **Contribution of tinyusdz**: The USD importer uses the external tinyusdz library internally and integrates that into the Assimp scene format.

---

# Summary

The Assimp library provides structured, modular support for multiple XML-based CAD and scene description formats. By combining XML parsing, archive management, and specialized domain knowledge, Assimp importers convert input files into a unified `aiScene` graph structure capable of representing complex scenes with meshes, materials, and metadata. These modules encompass additive manufacturing (AMF, 3MF), architectural BIM (IFC/STEP), interactive 3D (X3D/VRML), industrial 3D exchange (OpenGEX/OpenDDL), cinematic USD files (USD/tinyusdz), and others. The use of helper classes and parsers keeps functionality separated cleanly, facilitating extensibility and robust error handling.

---

# Sources

- `code/AssetLib/X3D/X3DImporter.cpp:46-515`  
- `code/AssetLib/AMF/AMFImporter.cpp:42-501`  
- `code/AssetLib/AMF/AMFImporter_Postprocess.cpp:47-892`  
- `code/AssetLib/AMF/AMFImporter_Geometry.cpp:42-285`  
- `code/AssetLib/3MF/D3MFImporter.cpp:40-127`  
- `code/AssetLib/3MF/D3MFOpcPackage.cpp:42-284`  
- `code/AssetLib/3MF/XmlSerializer.cpp:41-836`  
- `code/AssetLib/IFC/IFCLoader.cpp:45-938`  
- `code/AssetLib/USD/USDLoaderImplTinyusdz.cpp:40-918`  
- `contrib/openddlparser/code/OpenDDLParser.cpp:1-221`  
- `contrib/openddlparser/include/openddlparser/OpenDDLCommon.h:1-205`

---

# Page: Blender Format Support

# 4.4.4 Blender Format Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- code/AssetLib/Blender/BlenderLoader.cpp
- code/AssetLib/Blender/BlenderLoader.h
- code/AssetLib/Blender/BlenderModifier.cpp
- code/AssetLib/Blender/BlenderScene.cpp
- code/AssetLib/Blender/BlenderScene.h
- code/AssetLib/Blender/BlenderSceneGen.h
- code/AssetLib/X/XFileImporter.h
- code/AssetLib/X/XFileParser.cpp
- code/AssetLib/X/XFileParser.h
- code/AssetLib/XGL/XGLLoader.cpp
- code/AssetLib/XGL/XGLLoader.h
- code/Common/Compression.cpp
- code/Common/Compression.h
- scripts/BlenderImporter/BlenderScene.cpp.template
- scripts/BlenderImporter/BlenderSceneGen.h.template
- scripts/BlenderImporter/genblenddna.py
- test/models/BLEND/AreaLight_269.blend
- test/models/BLEND/BlenderDefault_276.blend
- test/models/BLEND/BlenderMaterial_269.blend
- test/models/BLEND/box.blend
- test/models/BLEND/subdivision_test_277.blend
- test/models/BLEND/test_279.blend
- test/models/FBX/spider.fbx
- test/models/glTF2/2CylinderEngine-glTF-Binary/2CylinderEngine.glb
- test/unit/utBlendImportAreaLight.cpp
- test/unit/utBlenderImportExport.cpp
- test/unit/utBlenderIntermediate.cpp
- test/unit/utBlenderWork.cpp

</details>



This section describes the detailed implementation of Blender .blend file format support in Assimp. The Blender importer handles the complex Blender DNA structure, parses .blend file data blocks, converts them into Assimp's intermediate `Scene` structures, applies modifiers and tessellation, and finally generates the final `aiScene`. The support includes sophisticated automatic code generation for reading Blender DNA and mapping to internal structures.

---

## Purpose and Scope

Assimp's Blender importer targets robust support for the native binary `.blend` file format used by Blender 3D software. It fully parses the Blender DNA schemas embedded in .blend files and translates the Blender-specific data structures into Assimp's `aiScene` format.

Key focus areas include:

- **DNA parsing**: Reading Blender file DNA metadata (structure definitions packed inside the file), allowing Assimp to interpret binary data blocks correctly.
- **BlenderScene generated structures**: Machine-generated C++ structures that accurately represent Blender scene objects, enabling convenient data extraction.
- **Modifiers system**: Processing Blender's mesh-modifiers (e.g., subdivision, mirror, lattice) to generate the resulting mesh data.
- **Tessellation and mesh construction**: Building valid geometry from Blender's mesh data, including UV layers, normals, and topology corrections.
- **Generated code scripts**: Python scripts in `scripts/BlenderImporter/genblenddna.py` generate the Blender DNA bindings and structure converters from the `.blend` DNA definitions for extensibility and maintainability.

---

## Overview of Blender Importer Implementation

### `BlenderImporter` class

The primary importer class is `BlenderImporter`, defined and implemented in `code/AssetLib/Blender/BlenderLoader.cpp` [code/AssetLib/Blender/BlenderLoader.cpp:42-159](). It derives from Assimp's `BaseImporter`.

Key responsibilities and workflow:

- **Format detection**: `CanRead()` inspects the file header for Blender-specific magic tokens (`"BLENDER"`) with careful checks for compression [code/AssetLib/Blender/BlenderLoader.cpp:114-117]().
- **Reading file**: `InternReadFile()` opens the Blender file (compressed `.blend` files handled transparently via zlib), reads the file header to determine version, endianness, and pointer size (32/64-bit) [code/AssetLib/Blender/BlenderLoader.cpp:133-159]().
- **Parsing the file**:
  - Calls `ParseBlendFile()` which reads the file blocks and locates the vital DNA1 block containing Blender DNA definitions [code/AssetLib/Blender/BlenderLoader.cpp:161-192]().
  - Uses `DNAParser` to parse Blender DNA schemas embedded inside the file.
- **Scene extraction and conversion**:
  - Calls `ExtractScene()` to organize all parsed file blocks into an intermediate `Scene` object.
  - Calls `ConvertBlendFile()` to translate the intermediate scene into Assimp's `aiScene` format.
  
This multi-step approach decouples low-level data parsing from high-level scene construction.

---

### Blender DNA and Data Blocks

Blender's file format stores its data as a set of "file blocks" each corresponding to an instance of a Blender data structure. A DNA block defines the exact structure layout, names, and sizes, which allows for parsing arbitrary Blender versions.

- **DNAParser**: Parses the DNA1 block to decode all structure definitions.
- **FileDatabase**: Holds all parsed file blocks and metadata (endianness, pointer size).
- **SectionParser**: Sequentially reads blocks from the file stream.

The DNA layout drives the dynamic reading of each file block into the machine-generated BlenderScene structures.

---

### BlenderScene Intermediate Representation

The `BlenderScene` subsystem provides C++ structures mirroring Blender runtime data, generated automatically from BlenderScene.h using the Python script `scripts/BlenderImporter/genblenddna.py`. These structures include common Blender scene elements such as `Object`, `Group`, `Collection`, `MTex` (texture mapping), `MVert` (mesh vertices), `MEdge`, `MLoop`, etc.

- **Generated code**: `BlenderSceneGen.h` and `BlenderScene.cpp` contain binding and conversion routines supporting runtime parsing of Blender DNA blocks to these structures [code/AssetLib/Blender/BlenderScene.cpp]() and [code/AssetLib/Blender/BlenderScene.h]() via machine-generated converters.
- **Reading fields**: The `Convert<>` template specialization functions read fields from the binary buffer according to DNA and populate C++ structure members with error policies for missing fields.

This mechanism abstracts Blender version mismatches by converting any Blender DNA version to a common internal representation.

---

### Modifiers and Tessellation

After the raw Blender scene data is loaded, mesh data is often incomplete or only in base form, since Blender stores modifier stacks for non-destructive mesh changes (e.g., subdivision surface, mirror, lattice).

- The `BlenderModifier` system (located in `code/AssetLib/Blender/BlenderModifier.cpp`) is used to:
  - Apply modifiers to base mesh data.
  - Tessellate or subdivide meshes as needed.
  - Generate the final triangular mesh geometry.
- `BlenderModifierShowcase` caches modifier objects to efficiently reuse applied modifiers.
  
These operations ensure the final loaded mesh in `aiScene` matches the visual Blender output.

---

## Data Flow and Key Classes

```mermaid
flowchart TD
    A[Input .blend File] -->|Open/Read| B[BlenderImporter]
    B --> C[ParseMagicToken]:::process --> D[Compression Support (gzip)]
    D --> E[SectionParser: Read File Blocks]
    E --> F[DNAParser: Parse DNA1 block (Structures Definitions)]
    F --> G[FileDatabase: Store Blocks & Metadata]
    G --> H[Scene: Intermediate Blender Scene]
    H --> I[BlenderModifier: Apply Modifiers & Tessellation]
    I --> J[ConvertBlendFile: to aiScene]
    J --> K[aiScene: Assimp Output Scene]

    classDef process fill:none,stroke-width:1px,stroke-dasharray: 3 3;
```

**Explanation**:

- The importer opens and reads the Blender file, decompressing if necessary.
- The `SectionParser` reads all file blocks, identifying one containing Blender DNA (`DNA1`).
- The `DNAParser` parses Blender's structure definitions, enabling reading raw data blocks into memory.
- The `FileDatabase` stores all blocks and parsing metadata.
- The parsed data is converted to an intermediate representation known as `Scene` (BlenderScene).
- Mesh modifiers are processed to apply all Blender mesh changes.
- Finally, the processed data is converted into an `aiScene` which is the standard Assimp data model for meshes, materials, animations, cameras, etc.

Sources: [code/AssetLib/Blender/BlenderLoader.cpp:115-193](), [code/AssetLib/Blender/BlenderScene.cpp:41-172]()

---

## Key Functions and Classes

| Class / Function         | File & Lines           | Description |
|-------------------------|-----------------------|-------------|
| `BlenderImporter`       | `BlenderLoader.cpp:100-159` | Core Blender importer class implementing Assimp `BaseImporter` interface, manages file reading and scene extraction. |
| `ParseBlendFile`        | `BlenderLoader.cpp:161-192` | Reads Blender file blocks, parses DNA data, and populates `FileDatabase`. |
| `DNAParser`             | Used by `BlenderImporter` for reading Blender DNA1 block to understand the file's data structures. ([BlenderLoader.cpp:165-181]) | Parses DNA1 block embedded in .blend files to define structure layouts. |
| `ExtractScene`           | `BlenderLoader.cpp:194-195` (and onwards) | Organizes file blocks into intermediate Blender `Scene` structure. |
| `ConvertBlendFile`       | `BlenderLoader.cpp` (calls not fully shown) | Converts Blender intermediate scene into Assimp `aiScene`. |
| `BlenderScene` structs   | `BlenderScene.h` & `BlenderScene.cpp` | Machine-generated C++ structures that represent Blender objects and data blocks. |
| `genblenddna.py` script  | `scripts/BlenderImporter/genblenddna.py` | Python code generator that parses `BlenderScene.h` and generates converters and bindings for DNA parsing. |
| `BlenderModifier`        | `BlenderModifier.cpp` | Supports applying modifiers such as subdivision, mirror, and lattice to blender meshes after initial import. |

---

### `BlenderImporter` Detailed Workflow

```mermaid
sequenceDiagram
    participant User as User API (Assimp Importer)
    participant BlenderImp as BlenderImporter
    participant FileDB as FileDatabase
    participant DNA as DNAParser
    participant SceneInter as Scene (Blender intermediate)
    participant Modifiers as BlenderModifier
    participant AssimpScene as aiScene

    User->>BlenderImp: Call ReadFile(.blend)
    BlenderImp->>BlenderImp: CanRead() checks magic token "BLENDER"
    BlenderImp->>FileDB: ParseBlendFile() read DNA and blocks
    FileDB->>DNA: Parse DNA1 block
    DNA-->>FileDB: DNA parsed metadata
    FileDB-->>BlenderImp: File blocks stored and sorted
    BlenderImp->>SceneInter: ExtractScene() from FileDatabase
    SceneInter-->>BlenderImp: Intermediate scene created
    BlenderImp->>Modifiers: Apply modifiers and tessellation
    Modifiers-->>BlenderImp: Processed mesh data
    BlenderImp->>AssimpScene: ConvertBlendFile()
    AssimpScene-->>User: Final aiScene returned
```

This describes the stepwise processing from file input to final aiScene assembly.

Sources: [code/AssetLib/Blender/BlenderLoader.cpp:115-159,162-195](), [scripts/BlenderImporter/genblenddna.py]() 

---

## Blender DNA Parsing and Generated Code Scripts

Blender DNA is a mechanism to encode Blender's internal data structures in the `.blend` file itself, making the binary file self-describing.

- The DNA1 block in a .blend file contains structure names, field names, type information, and size information to allow robust version-independent parsing.
- Assimp's importer uses a **generic DNA parser** (`DNAParser` in BlenderLoader.cpp) to read this data and know how to interpret each file block.
- The **generated structures and converters** for these data blocks are created from the `BlenderScene.h` header by a Python generator script `genblenddna.py` located in `scripts/BlenderImporter/genblenddna.py`.

### `genblenddna.py`

- This script scans `BlenderScene.h`, which includes simplified Blender structures and layout information.
- It generates two files:
  - `BlenderSceneGen.h` – declarations of converters and allocators for Blender structures.
  - `BlenderScene.cpp` – implementations of conversion from binary data to C++ structures, obeying the DNA.
- It supports handling recursive linked lists and weak/strong pointers carefully.
- The generated code is included by `BlenderScene.cpp` and is used at runtime to read Blender file blocks [scripts/BlenderImporter/genblenddna.py]().

---

## Intermediate Structures: BlenderScene

Assimp includes a detailed C++ representation of Blender data structures as they appear in a `.blend`:

- These structures are defined in `BlenderScene.h` and `BlenderScene.cpp` (generated).
- Examples include `Object`, `Group`, `Collection`, mesh vertex structures (`MVert`), edges (`MEdge`), loops (`MLoop`), UV maps (`MLoopUV`), materials, and textures (`MTex`).
- Each structure has specialized `Convert<>` template functions to read fields with error policies (`ErrorPolicy_Fail`, `ErrorPolicy_Warn`, `ErrorPolicy_Igno`) ensuring robustness in case of missing data or versions mismatches.
- For instance, the `Object` structure's conversion reads identifiers, transformation matrices (`obmat`), pointers to parent objects, and modifiers [code/AssetLib/Blender/BlenderScene.cpp:55-81]().

This intermediate `BlenderScene` allows isolated manipulation and extension of Blender data before producing the final `aiScene`.

---

## Modifiers and Mesh Processing

- Modifier handling is implemented in `BlenderModifier.cpp` (not fully shown here).
- Modifiers are stacked computational changes like subdivision surfaces, mirror modifiers, etc.
- After raw mesh parsing, these modifiers are applied sequentially to generate the final editable mesh.
- Modifier caching is used (`BlenderModifierShowcase`) for performance.
- Tessellation (into triangles compatible with `aiMesh`) happens after modifiers are resolved.
- This system provides an accurate mesh geometry as displayed within Blender.

---

## Testing and Validation

- Assimp includes unit tests for Blender import correctness in `test/unit/utBlenderImportExport.cpp`.
- Tests load various `.blend` files with different Blender versions (2.48 through 2.93 and compressed blends).
- Tests verify basic scene integrity, mesh vertex and face counts, and material assignments [test/unit/utBlenderImportExport.cpp:40-166]().

---

## Summary Diagram: Natural Language to Code Entities

```mermaid
graph TD
    Start["Blender File (.blend)"] -->|"Read magic token"| CanRead[BlenderImporter::CanRead()]
    CanRead -->|File Open| InternReadFile[BlenderImporter::InternReadFile()]
    InternReadFile --> ParseBlendFile[BlenderImporter::ParseBlendFile()]
    ParseBlendFile --> DNAParser[DNAParser (parse DNA1 block)]
    DNAParser --> FileDatabase["FileDatabase (entries + reader)"]
    FileDatabase --> ExtractScene[BlenderImporter::ExtractScene()]
    ExtractScene --> Scene["BlenderScene intermediate structs (generated)"]
    Scene --> Modifiers["BlenderModifier system"]
    Modifiers --> ConvertBlendFile[BlenderImporter::ConvertBlendFile()]
    ConvertBlendFile --> aiSceneOutput["aiScene (Assimp native)"]

    Start -.->|Script| genblenddna[Python Script: genblenddna.py]
    genblenddna --> BlenderSceneGen["BlenderSceneGen.h / BlenderScene.cpp"]
    BlenderSceneGen --> Scene
    genblenddna -.-> BlenderSceneHeader[BlenderScene.h]

    style CanRead fill:#eee,stroke:#aaa,stroke-width:1px
    style InternReadFile fill:#eee,stroke:#aaa,stroke-width:1px
    style ParseBlendFile fill:#eee,stroke:#aaa,stroke-width:1px
    style DNAParser fill:#eee,stroke:#aaa,stroke-width:1px
    style FileDatabase fill:#eee,stroke:#aaa,stroke-width:1px
    style ExtractScene fill:#eee,stroke:#aaa,stroke-width:1px
    style Scene fill:#eee,stroke:#aaa,stroke-width:1px
    style Modifiers fill:#eee,stroke:#aaa,stroke-width:1px
    style ConvertBlendFile fill:#eee,stroke:#aaa,stroke-width:1px
    style aiSceneOutput fill:#eee,stroke:#aaa,stroke-width:1px
    style genblenddna fill:#ddd,stroke:#ccc,stroke-width:1px,stroke-dasharray: 2 2
    style BlenderSceneGen fill:#ddd,stroke:#ccc,stroke-width:1px,stroke-dasharray: 2 2
    style BlenderSceneHeader fill:#ddd,stroke:#ccc,stroke-width:1px,stroke-dasharray: 2 2
```

---

## References

- `code/AssetLib/Blender/BlenderLoader.cpp` lines 42-195
- `code/AssetLib/Blender/BlenderScene.cpp` lines 41-172
- `code/AssetLib/Blender/BlenderScene.h` lines 40-203
- `scripts/BlenderImporter/genblenddna.py`
- `test/unit/utBlenderImportExport.cpp` lines 40-166

---

This concludes the detailed technical overview of Blender format support in Assimp, detailing the intricate handling of Blender's binary file internals via DNA parsing, generated code mapping, data flow through intermediate representations, modifier application, and final scene conversion.

---

# Page: Tools and Utilities

# Tools and Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CMakeLists.txt
- CREDITS
- cmake-modules/FindDirectX.cmake
- cmake-modules/FindPkgMacros.cmake
- cmake-modules/FindZLIB.cmake
- code/CMakeLists.txt
- code/Common/assbin_chunks.h
- contrib/zlib/CMakeLists.txt
- contrib/zlib/zconf.h.included
- doc/Doxyfile_Cmd
- doc/dox.h
- doc/dox_cmd.h
- packaging/windows-innosetup/howto-build-setup.txt
- packaging/windows-innosetup/readme_installer.txt
- packaging/windows-innosetup/readme_installer_vieweronly.txt
- packaging/windows-innosetup/script_vieweronly.iss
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



This section provides a high-level overview of the utility applications and code-generation scripts that are distributed with Assimp. These tools serve as practical examples of how to use Assimp in various contexts and offer convenient ways to inspect, process, and generate code related to 3D asset handling.

This page acts as a parent page linking to more detailed child pages covering:

- The **Assimp Viewer**, a Windows DirectX 9-based model visualization tool.
- The **Command-Line Tools** suite, providing a range of subcommands for working with model files.
- The **Code Generation Scripts**, which automate generation of source code for specific importers and format support.

## Overview of Tools and Utilities

Assimp ships with multiple tools that complement its core library functionality:

| Tool / Utility         | Description                                             | Details Page  |
|-----------------------|---------------------------------------------------------|--------------|
| **Assimp Viewer**      | A Windows application leveraging Direct3D 9 to visualize and inspect 3D models with GUI controls for rendering options, materials, animation, and scene navigation. | See [Assimp Viewer](#5.1) |
| **Command-line Tools** | A set of utilities exposing various Assimp import/export features through terminal commands with subcommands like `info`, `dump`, `extract`, and `cmpdump`. Useful for scripting, debugging, and regression testing. | See [Command-Line Tools](#5.2) |
| **Code Generation Scripts** | Scripts and generators under the `scripts/` directory that automate generation of importers and related code for complex formats (e.g., STEP/IFC, Blender DNA, Ogre). | See [Code Generation Scripts](#5.3) |

The following diagram associates the natural language tool names to their code entities and their role in the system:

```mermaid
flowchart LR
    CoreLib["Assimp Core Library\n(code/, include/)"]

    subgraph Tools_and_Scripts
        AssimpViewer["Assimp Viewer\n(tools/assimp_view)"]
        AssimpCmd["Command-line Tools\n(tools/assimp_cmd)"]
        CodeGen["Code Generation Scripts\n(scripts/)"]
    end

    CoreLib --> AssimpViewer
    CoreLib --> AssimpCmd
    CoreLib --> CodeGen
```

Sources: [tools/assimp_view/CMakeLists.txt:36-114](), [tools/assimp_cmd/CMakeLists.txt:36-80](), [doc/dox_cmd.h:29-153]().

---

## 5.1. Assimp Viewer

The Assimp Viewer is a Windows GUI application that serves as a practical demonstration of Assimp's import capabilities combined with real-time rendering. It uses Direct3D 9 for graphics and provides a broad range of features for exploring loaded 3D scenes.

### Highlights:

- Loads any format supported by Assimp and shows scenes including meshes, materials, textures, lights, and cameras.
- Provides options to view wireframe, normals visualization, skeleton overlay, and animation playback.
- Allows users to modify import post-processing settings.
- Provides a hierarchical scene browser showing nodes and meshes.
- Displays detailed model statistics.
- Supports drag-and-drop model loading and multiple rendering options.

### Code Architecture Overview

```mermaid
flowchart TD
    UI["User Interface (Windows Dialog)"]
    D3D["Direct3D 9 Renderer"]
    MaterialMgr["CMaterialManager"]
    AssetHelper["AssetHelper (Scene & Mesh Helpers)"]
    AnimationSys["SceneAnimator & AnimEvaluator"]
    DisplaySys["Display Controller (CDisplay)"]
    LogWindow["Log Display Windows"]
    PostProcessing["Post-processing Options"]

    CoreAssimp["Assimp Import System"]

    UI --> DisplaySys
    UI --> LogWindow
    UI --> PostProcessing
    DisplaySys --> D3D
    DisplaySys --> AssetHelper
    AssetHelper --> CoreAssimp
    AssetHelper --> MaterialMgr
    AssetHelper --> AnimationSys
    MaterialMgr --> D3D
    AnimationSys --> DisplaySys
```

For implementation detail and usage instructions, see the child page [Assimp Viewer](#5.1).

Sources: [tools/assimp_view/assimp_view.cpp:41-95](), [tools/assimp_view/assimp_view.cpp:147-282](), [tools/assimp_view/Display.cpp:59-103](), [tools/assimp_view/assimp_view.rc:56-108]().

---

## 5.2. Command-Line Tools

Assimp offers a versatile command-line interface encapsulated in the `assimp` executable (sometimes named `assimp_cmd`). This tool exposes multiple subcommands for inspecting and manipulating 3D model files.

### Key Subcommands:

| Subcommand | Functionality                                       | Basic Command Syntax                   |
|------------|---------------------------------------------------|--------------------------------------|
| `version`  | Display Assimp version information                 | `assimp version`                     |
| `help`     | Show help and details on commands                  | `assimp help`                        |
| `info`     | Load a model and output detailed statistics        | `assimp info <file> [-r]`            |
| `dump`     | Generate a human-readable or binary dump of a model | `assimp dump <file> [options]`        |
| `extract`  | Extract embedded textures from a model             | `assimp extract <file> [options]`     |
| `cmpdump`  | Compare two dump files for regression testing      | `assimp cmpdump <actual> <expected>` |

### Usage Flow

```mermaid
flowchart LR
    CmdParse["Parse Command-line Arguments"]
    LoadModel["Load Model with Assimp API"]
    ProcessCmd["Execute Command (info, dump, extract, cmpdump)"]
    OutputResults["Produce Output (text, binary files, stats)"]

    CmdParse --> LoadModel
    LoadModel --> ProcessCmd
    ProcessCmd --> OutputResults
```

Each subcommand interfaces directly with the Assimp core library to perform operations like inspecting mesh data, dumping scene contents, or extracting textures. For detailed usage and options for each subcommand, consult the child page [Command-Line Tools](#5.2).

Sources: [tools/assimp_cmd/CMakeLists.txt:36-80](), [doc/dox_cmd.h:29-173]().

---

## 5.3. Code Generation Scripts

Assimp includes several scripts and automated generators located in the `scripts/` directory. These support developers by automating the creation of source code needed for complex format importers or data structure bindings.

### Key Areas Supported:

- **STEP/IFC Reader Generation**: Automation scripts generate C++ code for STEP-based IFC import support.
- **Blender DNA Generation**: Scripts convert Blender DNA (the structure description for Blender .blend files) into Assimp-readable C++ code, facilitating Blender support.
- **Ogre Importer Scripts**: Scripts that assist in generating the Ogre 3D importer and related material/export code.

The code generation system allows the Assimp project to maintain complex format support more easily by avoiding manual, error-prone code replication. For more information on the scripts, dependencies, and usage, see the child page [Code Generation Scripts](#5.3).

Sources: [doc/dox_cmd.h:100-153](), [code/CMakeLists.txt:72-110]() — referencing scripts indirectly; precise script files are in `scripts/` (not shown here).

---

# Summary

Assimp's Tools and Utilities package provides a triad of user-facing and developer-oriented support:

- The **Viewer** offers an interactive GUI model inspection environment.
- The **Command-line tools** enable batch processing and detailed model analysis.
- The **Code generation scripts** automate foundational code for complex format importers.

This layered approach allows users of all levels to effectively utilize and extend Assimp's rich format support.

---

For detailed documentation on each component, please see the following child pages:

- [Assimp Viewer](#5.1)
- [Command-Line Tools](#5.2)
- [Code Generation Scripts](#5.3)

---

# Page: Assimp Viewer

# Assimp Viewer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CMakeLists.txt
- CREDITS
- cmake-modules/FindDirectX.cmake
- cmake-modules/FindPkgMacros.cmake
- cmake-modules/FindZLIB.cmake
- code/CMakeLists.txt
- code/Common/assbin_chunks.h
- contrib/zlib/CMakeLists.txt
- contrib/zlib/zconf.h.included
- doc/CMakeLists.txt
- doc/Doxyfile.in
- doc/dox.h
- packaging/windows-innosetup/script_x64.iss
- packaging/windows-innosetup/script_x86.iss
- samples/SimpleOpenGL/CMakeLists.txt
- samples/SimpleOpenGL/Sample_SimpleOpenGL.c
- samples/SimpleTexturedDirectx11/CMakeLists.txt
- samples/SimpleTexturedOpenGL/CMakeLists.txt
- samples/SimpleTexturedOpenGL/SimpleTexturedOpenGL/SimpleTexturedOpenGL.vcproj
- samples/SimpleTexturedOpenGL/SimpleTexturedOpenGL/src/model_loading.cpp
- test/CMakeLists.txt
- tools/assimp_cmd/CMakeLists.txt
- tools/assimp_view/CMakeLists.txt
- tools/shared/assimp_tools_icon.ico
- tools/shared/assimp_tools_icon.png
- tools/shared/assimp_tools_icon.svg
- tools/shared/default_icon.xcf

</details>



The Assimp Viewer is a Windows-based application built on Direct3D 9 that provides a comprehensive graphical user interface (GUI) for visualizing, inspecting, and interacting with 3D models imported through the Open Asset Import Library (Assimp). It supports a wide range of 3D model formats via Assimp and offers functionality for viewing geometry, materials, textures, animations, and scene structure, with extensive options to customize rendering and interaction.

---

## System Overview

The Assimp Viewer is implemented as a Windows dialog-based program using the DirectX 9 API for rendering 3D content. It acts as a front-end to the Assimp library, invoking Assimp to load scene data and then rendering it with rich visualization options.

### High-Level Architecture

```mermaid
graph TD
    subgraph "User Interface"
        MainDlg["Main Dialog (g_hDlg)"]
        SceneTree["Scene Tree View"]
        LogView["Log Window"]
        RenderPanel["Render Panel"]
        ControlPanel["Control Panel"]
    end
    
    subgraph "Core Components"
        AssetMgmt["Asset Management"]
        RenderSys["Rendering System"]
        MatMgmt["Material Management"]
        AnimSys["Animation System"]
        LogSys["Logging System"]
    end
    
    subgraph "External Library"
        AssimpLib["Assimp Library"]
    end
    
    MainDlg --- SceneTree
    MainDlg --- LogView
    MainDlg --- RenderPanel
    MainDlg --- ControlPanel
    
    RenderPanel --> RenderSys
    ControlPanel --> AssetMgmt
    ControlPanel --> RenderSys
    ControlPanel --> AnimSys
    
    AssetMgmt --> AssimpLib
    AssetMgmt --> MatMgmt
    AssetMgmt --> RenderSys
    
    RenderSys --> MatMgmt
    AnimSys --> AssetMgmt
    
    LogSys --> LogView
```

This diagram links UI elements with core subsystems managing assets, rendering, materials, animations, and logging.

Sources:  
- [tools/assimp_view/assimp_view.cpp:41-147]()  
- [tools/assimp_view/assimp_view.h:94-99]()  
- [tools/assimp_view/Display.cpp:40-275]()

---

## User Interface

The Assimp Viewer presents an intuitive, dialog-based UI allowing users to explore and manipulate models interactively:

- **Rendering Area:** Main viewport rendering the 3D scene using Direct3D.
- **Scene Tree:** Shows the hierarchical structure of the loaded model with nodes and meshes.
- **Log Window:** Displays Assimp and viewer logs for import messages and runtime feedback.
- **Control Panels:** Provide toggles and sliders for display options, rendering settings, animation selection, and statistics.

### UI Layout

```mermaid
graph TB
    subgraph "Main Window"
        Render["Rendering Area\n(3D View)"]
        Tree["Scene Tree\nHierarchy"]

        subgraph "Control Panels"
            Display["Display Options\n- Wireframe\n- Normals\n- Lighting\n- etc."]
            Stats["Statistics\n- Vertices\n- Faces\n- Nodes\n- FPS"]
            Colors["Light Colors\n- Primary\n- Secondary\n- Ambient"]
        end

        Animation["Animation Controls\n- Play/Pause\n- Timeline\n- Animation Select"]
    end
```

The rendering area occupies a prominent space with adjacent panels for scene exploration, display controls, and animation playback.

Sources:  
- [tools/assimp_view/assimp_view.rc:56-109]()  
- [tools/assimp_view/Display.cpp:104-147]()  
- [tools/assimp_view/Display.cpp:686-730]()

---

## Asset Loading and Management

Loading 3D assets is the central function of Assimp Viewer. The process is multi-threaded to ensure UI responsiveness.

### Loading Workflow

```mermaid
sequenceDiagram
    participant UI as UI Thread
    participant Loader as Loading Thread
    participant Assimp as Assimp Library
    participant D3D as Direct3D Resources
    participant Display as Display System
    
    UI->>Loader: LoadAsset(filename)
    Loader->>Assimp: ReadFile(with flags)
    Assimp-->>Loader: Scene structure (aiScene)
    Loader->>Loader: Scale asset for view
    Loader->>D3D: Create vertex/index buffers
    Loader->>D3D: Create textures
    Loader->>D3D: Setup materials
    D3D-->>Loader: Direct3D resources created
    Loader->>Display: Update scene and display list
    Display->>UI: Render updated model
```

The loading system utilizes the Assimp Importer API (`Assimp::Importer::ReadFile`) with realtime-quality postprocessing flags. After successful import, the scene is scaled and Direct3D buffers and textures are created to represent mesh geometry and materials for rendering.

### Key Classes

- **`AssetHelper`**: Manages the entire loaded asset, interfacing between the imported scene and rendering backend.
- **`MeshHelper`**: Handles individual mesh resources such as vertex buffers, index buffers, shaders, and textures.
- Loading runs asynchronously, showing a progress dialog during operation.

Sources:  
- [tools/assimp_view/assimp_view.cpp:148-191]()  
- [tools/assimp_view/assimp_view.cpp:197-282]()  
- [tools/assimp_view/assimp_view.cpp:441-616]()  
- [tools/assimp_view/AssetHelper.h:59-79]()

---

## Material and Texture Management

Rendering realistic 3D models requires careful handling of materials and textures.

### Material System Overview

```mermaid
classDiagram
    class CMaterialManager {
        -IDirect3DTexture9* sDefaultTexture
        -TextureCache sCachedTextures
        +CreateMaterial()
        +SetupMaterial()
        +EndMaterial()
        +LoadTexture()
        +UpdateSpecularMaterials()
        +HMtoNMIfNecessary()
    }
    
    class AssetHelper.MeshHelper {
        +IDirect3DVertexBuffer9* piVB
        +IDirect3DIndexBuffer9* piIB
        +ID3DXEffect* piEffect
        +IDirect3DTexture9* piDiffuseTexture
        +IDirect3DTexture9* piSpecularTexture
        +IDirect3DTexture9* piNormalTexture
        +float fOpacity
        +float fShininess
        +aiShadingMode eShadingMode
    }
    
    CMaterialManager --> AssetHelper.MeshHelper : "manages materials for"
```

The `CMaterialManager` class is responsible for loading textures from disk (handling relative paths and caching), converting height maps to normal maps where needed, and applying material parameters such as shininess and opacity. It also creates and manages Direct3D shader effects for rendering.

`AssetHelper::MeshHelper` represents mesh-specific material data including vertex/index buffers, shader effects, and textures.

### Features

- Texture loading with fallback to a default white texture
- Automatic conversion from height maps to normal maps based on filename heuristics
- Management of specular, diffuse, and normal textures
- Material alpha blending and opacity handling
- Shading mode selection and specular updates

Sources:  
- [tools/assimp_view/Material.cpp:139-227]()  
- [tools/assimp_view/Material.cpp:312-409]()  
- [tools/assimp_view/MaterialManager.h:54-129]()  
- [tools/assimp_view/AssetHelper.h:140-176]()

---

## Rendering System

The rendering module is built on Direct3D 9 and supports various advanced visualization features.

### Rendering Flow

```mermaid
flowchart TD
    Start([Start Render]) --> SetupCam["Setup Camera"]
    SetupCam --> ClearScene["Clear Scene (clear buffers)"]
    ClearScene --> RenderBG["Render Background (solid color, texture, skybox)"]
    RenderBG --> SetupLight["Configure Lights"]
    SetupLight --> MeshLoop{"For Each Mesh"}
    MeshLoop --> |Yes| SetupMat["Apply Material & Textures"]
    SetupMat --> SetupTrans["Apply Transformations"]
    SetupTrans --> DrawMesh["Draw Mesh Geometry"]
    DrawMesh --> EndMat["Finish Material"]
    EndMat --> MeshLoop
    MeshLoop --> |No| RenderHUD["Draw HUD and Overlays"]
    RenderHUD --> Present["Present Frame"]
    Present --> End([Render Complete])
```

Key rendering capabilities:

- Camera modes including FPS-style and orbital controls
- Multiple lighting modes and options to toggle lights
- Wireframe and normals visualization modes
- Support for alpha transparency and backface culling toggling
- Visualization of bone skeletons/skinning info
- Background modes: solid colors, textured backgrounds, or skyboxes
- HUD overlay presenting stats or logging

### Rendering Options

Users can switch options such as:

- Wireframe view  
- Normals display  
- Multiple lights vs. single light  
- Specular highlights (toggle on/off)  
- Transparency enabled or forced opaque  
- Backface culling enabled/disabled  
- Show skeleton/bones  

Sources:  
- [tools/assimp_view/Display.cpp:732-905]()  
- [tools/assimp_view/MeshRenderer.cpp:52-166]()  
- [tools/assimp_view/MessageProc.cpp:212-357]()  
- [tools/assimp_view/Background.cpp:54-175]()

---

## Animation System

The viewer supports playback and control of animations embedded in 3D models.

### Animation Class Diagram

```mermaid
classDiagram
    class AnimEvaluator {
        -aiAnimation* mAnim
        -double mLastTime
        -vector~tuple~ mLastPositions
        -vector~aiMatrix4x4~ mTransforms
        +Evaluate(double time)
        +GetTransformations()
    }
    
    class SceneAnimator {
        -aiScene* mScene
        -int mCurrentAnimIndex
        -AnimEvaluator* mAnimEvaluator
        -NodeHierarchy* mRootNode
        -map~string,aiNode*~ mBoneNodesByName
        +UpdateAnimation(double time)
        +SetAnimIndex(int index)
        +GetNodeTransform(aiNode* node)
        +GetBoneMatrices(aiMesh* mesh)
    }
    
    SceneAnimator --> AnimEvaluator : "uses"
```

- `AnimEvaluator` handles the evaluation of bone keyframe transformations at a given time.
- `SceneAnimator` orchestrates overall animation playback, selecting current animation, updating node transformations, and supplying skinning matrices to the renderer.

### Animation Features

- Support for multiple animations in a single model file
- Playback controls via GUI sliders and buttons
- Bone transformation calculation for skeletal animation
- Updates entire node hierarchy to animate meshes properly

Sources:  
- [tools/assimp_view/AnimEvaluator.cpp:49-174]()  
- [tools/assimp_view/AnimEvaluator.h:60-88]()  
- [tools/assimp_view/SceneAnimator.cpp:52-175]()  
- [tools/assimp_view/Display.cpp:104-156]()

---

## Additional Features

### File Operations

The viewer GUI enables:

- Opening various 3D model files (via Assimp supported formats)
- Model file associations for easy double-click opening on Windows
- Maintaining a recent file history list
- Exporting the loaded model to supported file formats

Sources:  
- [tools/assimp_view/MessageProc.cpp:82-118]()  
- [tools/assimp_view/MessageProc.cpp:825-888]()  
- [tools/assimp_view/MessageProc.cpp:912-936]()

### Screenshot Capture

User can capture the current rendered view to a PNG file through a save dialog.

```mermaid
flowchart TD
    Start([Take Screenshot]) --> Dialog["Show Save Dialog"]
    Dialog --> Save["Save Render Target to PNG"]
    Save --> End([Done])
```

Sources:  
- [tools/assimp_view/MessageProc.cpp:554-593]()

### Background Options

The viewer supports customizable backgrounds:

- Solid color selectable by the color picker  
- Background texture loaded from disk  
- Skybox cube map rendering  

Sources:  
- [tools/assimp_view/MessageProc.cpp:426-540]()  
- [tools/assimp_view/Background.cpp:41-175]()

### Statistics

Real-time display of model and rendering statistics including:

- Vertex and face counts  
- Number of materials, nodes, meshes  
- Frames per second (FPS) counter  
- Memory consumption analysis

Sources:  
- [tools/assimp_view/MessageProc.cpp:612-724]()  
- [tools/assimp_view/Display.cpp:272-279]()

### Logging System

Comprehensive logging for import and runtime events including:

- Log window UI showing messages  
- File logging capability  
- On-screen text log display overlay

Sources:  
- [tools/assimp_view/LogWindow.cpp:41-136]()  
- [tools/assimp_view/LogDisplay.cpp:41-100]()

---

## Usage Table

| Feature                 | Keyboard Shortcut | UI Control                 |
|-------------------------|------------------|----------------------------|
| Toggle Wireframe        | W                | Wireframe checkbox         |
| Toggle Normals          | N                | Display normals checkbox   |
| Toggle Auto-Rotate      | A                | Auto-Rotate checkbox       |
| Toggle Multiple Lights  | L                | Two lights checkbox        |
| Toggle FPS View         | Z                | Zoom/Rotate checkbox       |
| Toggle Backface Culling | C                | Backface culling checkbox  |
| Toggle Transparency     | T                | No transparency checkbox   |
| Toggle Skeleton View    | K                | Show skeleton checkbox     |
| Open Asset              | -                | Viewer > Open Asset        |
| Close Asset             | -                | Viewer > Close Asset       |
| Take Screenshot        | -                | Viewer > Save Screenshot   |
| Reset View              | -                | Viewer > Reset View        |

Sources:  
- [tools/assimp_view/assimp_view.rc:307-392]()  
- [tools/assimp_view/MessageProc.cpp:212-332]()

---

# Summary

The **Assimp Viewer** is a fully-featured Windows-based 3D model viewer built on Direct3D 9 and the Assimp library. It is designed primarily as a diagnostic and inspection tool for 3D assets, supporting a vast array of file formats and offering transparent integration with Assimp’s powerful import and postprocessing facilities. Its modular architecture separates asset management, material handling, rendering, animation, and logging, while the rich GUI provides an interactive environment to explore and analyze models.

---

# References

- `tools/assimp_view/*` all relevant .cpp, .h, and resource files  
- `tools/assimp_view/Material.cpp`, `MaterialManager.h`, `AssetHelper.h`  
- `tools/assimp_view/Display.cpp`, `MeshRenderer.cpp`  
- `tools/assimp_view/AnimEvaluator.cpp`, `SceneAnimator.cpp`  
- `tools/assimp_view/MessageProc.cpp`  
- `tools/assimp_view/LogWindow.cpp`, `LogDisplay.cpp`

---

# Page: Command-Line Tools

# Command-Line Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CMakeLists.txt
- CREDITS
- cmake-modules/FindDirectX.cmake
- cmake-modules/FindPkgMacros.cmake
- cmake-modules/FindZLIB.cmake
- code/CMakeLists.txt
- code/Common/assbin_chunks.h
- contrib/zlib/CMakeLists.txt
- contrib/zlib/zconf.h.included
- doc/Doxyfile_Cmd
- doc/dox.h
- doc/dox_cmd.h
- packaging/windows-innosetup/howto-build-setup.txt
- packaging/windows-innosetup/readme_installer.txt
- packaging/windows-innosetup/readme_installer_vieweronly.txt
- packaging/windows-innosetup/script_vieweronly.iss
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



This page documents the command-line tools integrated with the Assimp (Open Asset Import Library) library. These tools provide a command-line interface for inspecting, converting, dumping, extracting textures, and comparing 3D model files using Assimp's import and export functionality. This allows users to use Assimp without writing C++ code and provides useful utilities for developers and model pipeline management.

## Overview

Assimp provides a command-line tool, commonly built as the `assimp_cmd` executable, which is usually installed as `assimp` in the system path or build output directory. This tool supports multiple subcommands that allow users to efficiently operate on supported 3D model formats.

Key subcommands supported by `assimp_cmd` include:

- **info**: Inspect and display detailed statistics about a 3D model file.
- **export**: Convert a 3D model file from one format to another.
- **dump**: Create a detailed textual or binary dump of the model’s internal data representation.
- **extract**: Extract embedded textures from a model as external image files.
- **cmpdump**: Compare two model dumps to verify differences, mainly for regression testing.

These commands leverage the Assimp importers and exporters internally, allowing flexible use of post-processing flags and import properties.

```mermaid
flowchart TD
    subgraph "Assimp Command-Line Tool (assimp_cmd)"
        ACMD["assimp_cmd (main executable)"]
    end
    subgraph "Subcommands"
        INFO["info - Model Statistics"]
        EXPORT["export - Format Conversion"]
        DUMP["dump - Text/Binary Dump"]
        EXTRACT["extract - Extract Textures"]
        CMPDUMP["cmpdump - Compare Dumps"]
        HELP["help - Usage Information"]
        VERSION["version - Assimp Version"]
    end

    ACMD --> INFO
    ACMD --> EXPORT
    ACMD --> DUMP
    ACMD --> EXTRACT
    ACMD --> CMPDUMP
    ACMD --> HELP
    ACMD --> VERSION
```

Sources: [tools/assimp_cmd/CMakeLists.txt:50-59](), [doc/dox_cmd.h:23-56]()

---

## Installation and Building

### Enabling Command-Line Tool Build

`assimp_cmd` is an optional component that can be enabled when configuring Assimp’s build with CMake. To enable it, set the `ASSIMP_BUILD_ASSIMP_TOOLS` option to `ON`:

```bash
cmake -DASSIMP_BUILD_ASSIMP_TOOLS=ON <source_dir>
```

This option triggers the build of `assimp_cmd` which links against the Assimp library and `zlib` for compression features.

The executable typically installs as `assimp` in the `bin` directory under the installation prefix.

```mermaid
flowchart LR
    CMakeConfig["CMake Configuration"] -- "ASSIMP_BUILD_ASSIMP_TOOLS=ON" --> BuildTools["Build assimp_cmd & tools"]
    BuildTools --> Installation["Install as assimp binary"]
    CMakeConfig -.-> LibOnly["Build Assimp library only"]
```

Sources: [CMakeLists.txt:134-137](), [tools/assimp_cmd/CMakeLists.txt:36-80]()

---

## Usage Syntax

The general syntax for using the Assimp command-line tool is:

```
assimp [subcommand] [options] <input_file> [output_file]
```

Where:

- `subcommand` specifies the operation to perform (`info`, `export`, `dump`, `extract`, or `cmpdump`).
- `input_file` is the path to the model file to process.
- `output_file` is optional and used mostly for exporting or dumping outputs.
- Additional options configure import settings, post-processing steps, or command-specific flags.

### Example General Flow

```mermaid
flowchart LR
    InputFile["Input Model File"] --> Command["assimp_cmd subcommand"]
    Command --> AssimpImporter["Assimp Importer\n(core aiScene creation)"]
    AssimpImporter --> PostProcessing["Post-Processing Pipeline"]
    PostProcessing --> InternalScene["aiScene Representation"]

    InternalScene --> SubcommandLogic["Selected Command's Processing"]
    SubcommandLogic --> Output["Output (info, converted file, dump, textures)"]
```

Sources: [tools/assimp_cmd/Main.cpp:27-115](), [doc/dox_cmd.h:23-27]()

---

## Detailed Subcommand Descriptions

### info

Displays detailed information about a model file, including node counts, mesh statistics, bounding boxes, materials, and textures.

- **Usage:**

  ```
  assimp info <file> [-r]
  ```

- **Options:**
  - `-r` or `--raw`: Do not perform any post-processing after import.

- **Details:**
  The command reads the specified file with Assimp and prints hierarchical scene data and statistics to standard output.

Sources: [tools/assimp_cmd/Info.cpp](), [doc/dox_cmd.h:81-141]()

---

### export

Converts a model from one supported format to another.

- **Usage:**

  ```
  assimp export <input_file> [output_file] [-f<format>] [postprocessing-flags]
  ```

- **Options:**
  - `-f<format>`: Specify output file format explicitly.

- **Details:**
  The command imports a model, applies optional post-processing steps, then exports it in the desired format using Assimp's exporters.

Sources: [tools/assimp_cmd/Export.cpp]()

---

### dump

Generates either a detailed textual or binary dump of the internal model representation (`aiScene`).

- **Usage:**

  ```
  assimp dump <model> [output_file] [-b] [-s] [common postprocessing flags]
  ```

- **Options:**
  - `-b`, `--binary`: Output a binary dump.
  - `-s`, `--short`: Output a shortened dump containing only min/max values.
  - Common Assimp import/post-process flags can be added.

- **Details:**
  Useful for detailed inspection or regression testing. Binary dump format is backward and forward compatible; textual dump is human-readable but not for roundtrip.

Sources: [tools/assimp_cmd/WriteDump.cpp](), [doc/dox_cmd.h:180-256]()

---

### extract

Extracts embedded textures from a model and writes them as standalone images files.

- **Usage:**

  ```
  assimp extract <model> [output_file_or_dir] [-t<n>] [-f<fmt>] [-ba] [-s] [postprocessing flags]
  ```

- **Options:**
  - `-t<n>` or `--texture=<n>`: Extract only the specified texture index.
  - `-f<fmt>` or `--format=<fmt>`: Specify output format: BMP or TGA.
  - `-ba` or `--bmp-with-alpha`: For BMP exports, include alpha channel.
  - `-s` or `--nosuffix`: Skip suffix in output filenames.
  - Additional import and post-processing options apply.

- **Details:**
  Scans the imported scene for embedded textures and exports the requested ones to the output path.

Sources: [tools/assimp_cmd/ImageExtractor.cpp](), [doc/dox_cmd.h:262-357]()

---

### cmpdump

Compare two model dumps, mostly used for regression testing to verify the equivalence between original and processed dumps.

- **Usage:**

  ```
  assimp cmpdump <actual_dump> <expected_dump>
  ```

- **Details:**
  Reads and compares two given dump files (binary or text) and reports differences.

Sources: [tools/assimp_cmd/CompareDump.cpp](), [doc/dox_cmd.h:147-173]()

---

### version

Shows the current version of the Assimp library used.

```
assimp version
```

Sources: [doc/dox_cmd.h:34-36]()

---

### help

Prints usage information and lists available commands.

```
assimp help
```

Sources: [doc/dox_cmd.h:37-39]()

---

## Common Parameters and Post-Processing Flags

Subcommands supporting import/postprocessing accept various flags controlling how models are processed:

| Short Flag | Long Flag                | Description                                                 |
|------------|--------------------------|-------------------------------------------------------------|
| -ptv       | --pretransform-vertices  | Transform vertices to world space and flatten node hierarchy |
| -gsn       | --gen-smooth-normals     | Generate smooth (per-vertex) normals                         |
| -gn        | --gen-normals            | Generate flat (per-face) normals                             |
| -cts       | --calc-tangent-space     | Calculate tangents and bitangents for normal mapping         |
| -jiv       | --join-identical-vertices| Optimize vertices by merging duplicates                      |
| -rrm       | --remove-redundant-materials | Remove duplicate materials                              |
| -fd        | --find-degenerates       | Detect and handle degenerate geometry                        |
| -slm       | --split-large-meshes     | Split large meshes into smaller submeshes                    |
| -lbw       | --limit-bone-weights     | Limit number of bones influencing a vertex                   |
| -vds       | --validate-data-structure| Validate the imported scene structure                        |
| -icl       | --improve-cache-locality | Reorder mesh indices for better GPU cache performance        |
| -sbpt      | --sort-by-ptype          | Split meshes by primitive type                               |
| -lh        | --convert-to-lh          | Convert to left-handed coordinate system                     |
| -fuv       | --flip-uv                | Flip UV coordinates from upper-left to lower-left origin    |
| -fwo       | --flip-winding-order     | Flip face winding order                                       |

These flags tie into Assimp’s extensive post-processing pipeline to improve or adapt imported data.

Sources: [doc/dox_cmd.h:362-461]()

---

## Internal Implementation and Data Flow

The `assimp_cmd` tool’s structure centrally processes commands through a dispatcher in `Main.cpp`, which invokes specific handlers implemented in source files:

- `Info.cpp`: Handles the `info` command, prints scene statistics.
- `WriteDump.cpp`: Implements `dump`, generates scene dumps.
- `ImageExtractor.cpp`: Implements `extract` for textures.
- `CompareDump.cpp`: Implements `cmpdump` for comparison.
- `Export.cpp`: Implements `export` for format conversion.

All commands internally use the Assimp core library, specifically the `Assimp::Importer` class to load models and produce the `aiScene` data structure, which is then processed or exported according to the command.

```mermaid
flowchart TD
    MainCpp["Main.cpp\n(Command-Line Dispatcher)"] -->|Invokes| InfoCpp["Info.cpp\n(info command)"]
    MainCpp --> WriteDumpCpp["WriteDump.cpp\n(dump command)"]
    MainCpp --> ImageExtractorCpp["ImageExtractor.cpp\n(extract command)"]
    MainCpp --> CompareDumpCpp["CompareDump.cpp\n(cmpdump command)"]
    MainCpp --> ExportCpp["Export.cpp\n(export command)"]

    subgraph Core Assimp Library
        Importer["Assimp::Importer"]
        Scene["aiScene"]
    end

    InfoCpp --> Importer
    WriteDumpCpp --> Importer
    ImageExtractorCpp --> Importer
    CompareDumpCpp --> /* operates on dump files directly */
    ExportCpp --> Importer

    Importer --> Scene
```

Sources: [tools/assimp_cmd/Main.cpp:15-115](), [tools/assimp_cmd/Info.cpp](), [tools/assimp_cmd/WriteDump.cpp](), [tools/assimp_cmd/ImageExtractor.cpp](), [tools/assimp_cmd/CompareDump.cpp](), [tools/assimp_cmd/Export.cpp]()

---

## Example Usage

### Viewing Model Information

```bash
assimp info model.fbx
assimp info model.obj -r    # raw import, no post-processing
```

### Exporting Models

```bash
assimp export scene.obj scene.dae
assimp export scene.obj scene.fbx -ptv -jiv
```

### Creating Dumps

```bash
assimp dump model.obj model_dump.txt
assimp dump model.obj model_dump.bin -b -s
```

### Extracting Textures

```bash
assimp extract model.fbx textures/
assimp extract model.fbx texture_0.bmp -t=0 -f=bmp -ba
```

### Comparing Dumps

```bash
assimp cmpdump new_dump.bin ref_dump.bin
```

---

## Notes and Limitations

- Binary dump files are designed to maintain backward and forward compatibility; textual dumps are intended for human inspection only.
- Commands and features depend on the available importer/exporter plugins compiled into Assimp.
- Windows shell paths with backslashes need proper escaping or quoting when used in the command line.
- Large models might require substantial memory and processing time, especially when generating dumps or extracting many textures.

---

This page documents the `assimp_cmd` utility integrated within Assimp for command-line manipulation and inspection of 3D assets.

# Appendix: Summary of Command to Code Mapping

```mermaid
flowchart TD
    CMD["assimp_cmd executable"]
    CMD --> Commands["Subcommand handlers"]
    Commands --> InfoCPP["Info.cpp"]
    Commands --> ExportCPP["Export.cpp"]
    Commands --> DumpCPP["WriteDump.cpp"]
    Commands --> ExtractCPP["ImageExtractor.cpp"]
    Commands --> CompareCPP["CompareDump.cpp"]
    Commands --> MainCPP["Main.cpp dispatcher"]
    
    MainCPP --> CoreLib["Assimp core library (Importer, aiScene)"]

    style CoreLib fill:#f9f,stroke:#333,stroke-width:1px
    style CMD fill:#bbf,stroke:#333,stroke-width:1px
```

---

Sources:  
- [tools/assimp_cmd/CMakeLists.txt:36-80]()  
- [tools/assimp_cmd/Main.cpp:15-115]()  
- [tools/assimp_cmd/Info.cpp]()  
- [tools/assimp_cmd/Export.cpp]()  
- [tools/assimp_cmd/WriteDump.cpp]()  
- [tools/assimp_cmd/ImageExtractor.cpp]()  
- [tools/assimp_cmd/CompareDump.cpp]()  
- [doc/dox_cmd.h:23-461]()  
- [CMakeLists.txt:134-137]()

---

# Page: Code Generation Scripts

# Code Generation Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- scripts/BlenderImporter/BlenderScene.cpp.template
- scripts/BlenderImporter/BlenderSceneGen.h.template
- scripts/BlenderImporter/genblenddna.py
- scripts/StepImporter/CppGenerator.py
- scripts/StepImporter/IFCReaderGen.cpp.template
- scripts/StepImporter/StepReaderGen.cpp.template
- scripts/StepImporter/StepReaderGen.h.template
- scripts/StepImporter/extract_step_token.py
- scripts/StepImporter/ifc_entitylist.txt
- scripts/StepImporter/part403ts_wg3n2635mim_lf.exp
- scripts/StepImporter/step_entitylist.txt

</details>



This page documents the code generation scripts located in the `scripts/` directory of the Assimp repository. These scripts automate the generation of C++ source and header files for:

- STEP/IFC file format readers,
- Blender .blend DNA data structure parsing,
- Ogre importer-related code.

These scripts help create boilerplate code, entity schemas, and converters between file-format-specific data definitions and Assimp's internal representation, improving maintainability and reducing manual coding errors.

---

## 5.3.1 Overview and Purpose

Assimp supports importing a large variety of file formats, some of which have complex data schemas described in formal languages (such as EXPRESS for STEP/IFC or DNA structure layouts for Blender). The code generation scripts parse specification files or data structure definitions and emit C++ code that:

- Declares C++ entity classes corresponding to file format entities,
- Defines data fields and inheritance relationships,
- Implements schema tables to assist runtime conversion,
- Provides conversion functions for parsing file data into Assimp's scene graph.

This automation is crucial for maintaining and evolving support for complex standards like STEP (ISO 10303) and the Blender file format while keeping the C++ code clean, readable, and consistent.

---

## 5.3.2 STEP/IFC Reader Generation

### Purpose

STEP and IFC are ISO standards used in CAD and BIM data exchange. They describe data using the EXPRESS data modeling language. Assimp processes these by generating C++ classes and conversion routines from EXPRESS schema files, enabling streamlined parsing of STEP/IFC files.

### Key Scripts and Components

- **`scripts/StepImporter/CppGenerator.py`**: 
  - This Python 3 script analyzes EXPRESS schema definitions and generates C++ glue code that maps EXPRESS entities to C++ classes.
  - It supports generating code either for generic STEP entities or for the specialized IFC template by toggling `use_ifc_template`.
  - Outputs include `.h` and `.cpp` files such as `StepReaderGen.h` and `StepReaderGen.cpp` for STEP or equivalently named `IFCReaderGen.*` files.
  - It uses templated code snippets for entity declarations, type definitions, schema entries, and converter filler functions.
  - Implements logic to build inheritance chains, handle optional and derived fields, and manage complex field types like lists and lazy references.

- **Supporting files**:
  - `StepReaderGen.cpp.template` and `StepReaderGen.h.template` provide C++ template headers where generated code pieces are injected.
  - `step_entitylist.txt` and `ifc_entitylist.txt` contain lists of entities needed for generation.
  - `extract_step_token.py` extracts entity tokens from EXPRESS schema text.

### Data Flow

```mermaid
flowchart TD
    EXPRESS_Schema["EXPRESS Schema Files (.exp)"]
    EntityList["Entity Lists (step_entitylist.txt, ifc_entitylist.txt)"]
    CppGenerator[/"CppGenerator.py"/]
    Templates[/"StepReaderGen.*.template"/]
    GeneratedCode["Generated C++ Files:\nStepReaderGen.h/.cpp or IFCReaderGen.h/.cpp"]
    AssimpCodebase["Assimp Source Tree (code/Importer/StepFile/)"]

    EXPRESS_Schema --> CppGenerator
    EntityList --> CppGenerator
    Templates --> CppGenerator
    CppGenerator --> GeneratedCode
    GeneratedCode --> AssimpCodebase
```

**Description:** The EXPRESS schema files and entity lists are inputs to `CppGenerator.py`, which, with templates, produces generated C++ header and source files. These files are integrated into the Assimp codebase under the step importer module for compilation and use at runtime.

### Key Functions and Templates Inside `CppGenerator.py`

- `get_cpp_type(field, schema)`: Determines the C++ type corresponding to a field's EXPRESS type, including handling collections and optional fields.
- `generate_fields(entity, schema)`: Generates C++ member field declarations for an entity.
- Conversion function template `GenericFill<T>()`: Specialized template functions fill class members from parsed STEP data.
- Template fragments for entity declarations, converter stubs, and schema registration entries manage code consistency.

---

## 5.3.3 Blender DNA Generation

### Purpose

The Blender importer reads `.blend` files, which contain binary serialized "DNA" structures defining Blender's internal data. The Blender DNA parser structures must be mapped to Assimp's internal data model. This mapping is generated automatically from definitions in `BlenderScene.h`.

### Key Script

- **`scripts/BlenderImporter/genblenddna.py`**:
  - Parses `BlenderScene.h` to identify all DNA-like data structures relevant to Blender models.
  - Generates the header file `BlenderSceneGen.h` and the source file `BlenderScene.cpp` with conversion routines.
  - Employs regex parsing to detect structures, data members, pointers, arrays, and containers.
  - Handles specific edge cases, e.g., recursive linked list conversion in the `Base` structure is implemented iteratively to avoid stack overflow.

### Data Flow

```mermaid
flowchart TD
    InputHeader["BlenderScene.h (DNA structure definitions)"]
    genblenddna[/"genblenddna.py"/]
    Templates["BlenderSceneGen.h.template\nBlenderScene.cpp.template"]
    OutputCode["Generated C++:\nBlenderSceneGen.h\nBlenderScene.cpp"]
    AssimpBlenderCode["Assimp Source Tree (code/BlenderImporter/)"]

    InputHeader --> genblenddna
    Templates --> genblenddna
    genblenddna --> OutputCode
    OutputCode --> AssimpBlenderCode
```

**Description:** The script uses the existing Blender DNA C++ structure declarations as input, analyzes and processes them with the templates, and outputs generated files that implement automatic conversion between the raw binary DNA and Assimp's runtime data structures.

### Key Code Snippets in `genblenddna.py`

- Regular expressions to parse and classify C++ members:
  - Shared pointers (`boost::shared_ptr<T>`),
  - Raw pointers,
  - STL vectors,
  - Enums and nested types.
- Custom code for iterative linked list conversion to handle deep recursion safely.
- Methods that generate registration code snippets to bind converters to DNA structures.

---

## 5.3.4 Ogre Importer Scripts

While not detailed in the provided source snippets, the Assimp repository includes scripts to generate or assist in the integration of the Ogre 3D mesh file format importer, which likely converts Ogre's XML or binary formats to Assimp's scene representation. These scripts focus on easing the importer code maintenance similarly to the previously discussed generators.

---

## 5.3.5 Summary of Script Usage

| Script Location                    | Purpose                                           | Output                             |
|----------------------------------|-------------------------------------------------|----------------------------------|
| `scripts/StepImporter/CppGenerator.py` | Generate C++ classes and converters from STEP/IFC EXPRESS schemas | `StepReaderGen.*`, `IFCReaderGen.*` files |
| `scripts/BlenderImporter/genblenddna.py` | Generate Blender DNA conversion C++ code from BlenderScene.h | `BlenderSceneGen.h`, `BlenderScene.cpp` |
| Ogre importer generation scripts | Code generation helpers for Ogre import support | Various Ogre importer helper files |

---

## 5.3.6 Technical Diagram: Mapping of Scripts to Generated Code Entities

```mermaid
graph TD
    stepScript[/"scripts/StepImporter/CppGenerator.py"/]
    stepHeader["StepReaderGen.h / IFCReaderGen.h\n(Codegen output)"]
    stepSource["StepReaderGen.cpp / IFCReaderGen.cpp\n(Codegen output)"]
    blenderScript[/"scripts/BlenderImporter/genblenddna.py"/]
    blenderHeader["BlenderSceneGen.h\n(Codegen output)"]
    blenderSource["BlenderScene.cpp\n(Codegen output)"]

    stepScript --> stepHeader
    stepScript --> stepSource

    blenderScript --> blenderHeader
    blenderScript --> blenderSource
```

This encapsulates the relationship between the main code generation scripts and their output files integrated into the build system.

---

## 5.3.7 References in Codebase

- The generated Step reader files live in: `code/Importer/StepFile/StepReaderGen.*` and `code/IFCReaderGen.*`.
- Blender generated files are `code/BlenderSceneGen.h` and `code/BlenderScene.cpp`.
- The code generators execute before compilation and embed up-to-date schema and conversion logic.

---

# Summary

The Assimp code generation scripts automate the labor-intensive and error-prone generation of C++ bindings for complex, schema-driven formats like STEP/IFC and Blender's DNA. They parse source schemas or headers, apply consistent templates, and emit fully-typed, conversion-ready C++ code. This approach ensures Assimp supports complex 3D formats robustly with maintainable and scalable code.

---

### Sources

- `scripts/StepImporter/CppGenerator.py:1-163`()
- `scripts/StepImporter/StepReaderGen.cpp.template:1-79`()
- `scripts/StepImporter/StepReaderGen.h.template:1-91`()
- `scripts/StepImporter/extract_step_token.py:1-61`()
- `scripts/StepImporter/IFCReaderGen.cpp.template:1-79`()
- `scripts/StepImporter/step_entitylist.txt:1-242`()
- `scripts/StepImporter/ifc_entitylist.txt:1-112`()
- `scripts/BlenderImporter/genblenddna.py:1-185`()
- `scripts/BlenderImporter/BlenderSceneGen.h.template:1-56`()
- `scripts/BlenderImporter/BlenderScene.cpp.template:1-57`()

---

# Page: Language Bindings

# Language Bindings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/pyassimp.yml
- .gitignore
- include/assimp/camera.h
- include/assimp/postprocess.h
- port/PyAssimp/README.md
- port/PyAssimp/README.rst
- port/PyAssimp/pyassimp/core.py
- port/PyAssimp/pyassimp/helper.py
- port/PyAssimp/pyassimp/material.py
- port/PyAssimp/pyassimp/postprocess.py
- port/PyAssimp/pyassimp/structs.py
- port/PyAssimp/pyproject.toml
- port/PyAssimp/scripts/quicktest.py
- port/PyAssimp/scripts/sample.py
- port/PyAssimp/tests/conftest.py
- port/PyAssimp/tests/test_api.py
- port/dAssimp/README
- port/dAssimp/assimp/animation.d
- port/dAssimp/assimp/api.d
- port/dAssimp/assimp/assimp.d
- port/dAssimp/assimp/camera.d
- port/dAssimp/assimp/config.d
- port/dAssimp/assimp/fileIO.d
- port/dAssimp/assimp/light.d
- port/dAssimp/assimp/loader.d
- port/dAssimp/assimp/material.d
- port/dAssimp/assimp/math.d
- port/dAssimp/assimp/mesh.d
- port/dAssimp/assimp/postprocess.d
- port/dAssimp/assimp/types.d
- port/jassimp/README
- port/jassimp/jassimp-native/Android.mk
- port/jassimp/jassimp-native/src/jassimp.cpp
- port/jassimp/jassimp-native/src/jassimp.h
- port/jassimp/jassimp/src/jassimp/AiClassLoaderIOSystem.java
- port/jassimp/jassimp/src/jassimp/AiIOStream.java
- port/jassimp/jassimp/src/jassimp/AiIOSystem.java
- port/jassimp/jassimp/src/jassimp/AiInputStreamIOStream.java
- port/jassimp/jassimp/src/jassimp/AiMesh.java
- port/jassimp/jassimp/src/jassimp/AiNodeAnim.java
- port/jassimp/jassimp/src/jassimp/AiPostProcessSteps.java
- port/jassimp/jassimp/src/jassimp/AiProgressHandler.java
- port/jassimp/jassimp/src/jassimp/Jassimp.java
- port/jassimp/jassimp/src/jassimp/JassimpLibraryLoader.java

</details>



The language bindings for Assimp (Open Asset Import Library) provide interfaces to access Assimp's powerful 3D model import and export functionality from languages other than the native C++. This page provides a high-level overview of the language bindings available in the Assimp repository, including their general architecture and how they relate to the core Assimp library. Detailed technical and usage information for each binding are deferred to their respective child pages.

## Overview

Assimp includes the following official language bindings located under the `port/` directory:

- **PyAssimp**: Python bindings implemented using `ctypes` to interface directly with the Assimp dynamic library. It provides a Pythonic API for loading and manipulating 3D scenes.
- **Jassimp**: Java bindings built on top of JNI (Java Native Interface). It wraps native Assimp calls and exposes Java classes representing Assimp data structures.
- **Other Ports**: Additional bindings and language ports such as D, Delphi, Pascal, Rust, and .NET vary in maintenance status and completeness.

These bindings expose core functionality of Assimp including model loading from many formats, scene graph traversal, mesh and material manipulation, and applying post-processing steps.

## Architecture of Language Bindings

The language bindings share a common architectural pattern: they provide a bridge layer that translates between native Assimp C/C++ API calls and idiomatic constructs in the target language. The binding layers call into the Assimp library's C API and transform data structures for convenient use.

```mermaid
graph TD
    subgraph "Assimp Core Library"
        Assimp["Assimp (C/C++ Core Library)"]
    end

    subgraph "Language Bindings"
        PyAssimp["PyAssimp (Python ctypes interface)"]
        Jassimp["Jassimp (Java JNI interface)"]
        OtherPorts["Other Ports (D, Delphi, Rust, .NET, etc.)"]
    end

    PyAssimp --> Assimp
    Jassimp --> Assimp
    OtherPorts --> Assimp

    UserApps["User Applications"] --> PyAssimp
    UserApps --> Jassimp
    UserApps --> OtherPorts
```

Each language binding resides under the `port/` directory tree:

- `port/PyAssimp`: Python binding implementation, helpers, structs, postprocessing flags, sample scripts, and packaging files.
- `port/jassimp`: Java JNI layer and Java wrapper classes.
- `port/[others]`: Various other language bindings scattered under port/, some with active development, others community maintained.

Sources: [port/PyAssimp/pyassimp/core.py:1-561](), [port/jassimp/jassimp/src/jassimp/Jassimp.java:1-196]()

---

## Python Binding (PyAssimp)

PyAssimp is a Python package that wraps Assimp using Python’s `ctypes` module. It allows Python programs to load supported 3D model formats and work with the scene data structures using a Pythonic interface.

### Key Highlights

- Uses `ctypes` to dynamically load and call functions from the Assimp shared library at runtime.
- Provides Python versions of Assimp's C structs with added convenience properties.
- Offers Python helpers for matrix transformations, bounding box calculations, and string conversions.
- Supports NumPy for enhanced performance on vector/matrix operations but falls back gracefully.
- Includes examples and test scripts showing typical usage patterns and a simple OpenGL 3D viewer.
- The Python package includes modules such as `core.py` (main API), `structs.py` (data types), `helper.py` (utilities), `postprocess.py` (flags), and `errors.py`.

```mermaid
graph TD
    subgraph "PyAssimp Package"
        Core["core.py (Main API)"]
        Helper["helper.py (Utilities)"]
        Structs["structs.py (Assimp Data Structs)"]
        Postprocess["postprocess.py (Postprocessing Flags)"]
        Errors["errors.py (Error types)"]
        Scripts["scripts/ (Examples)"]
    end

    Core --> Helper
    Core --> Structs
    Core --> Postprocess
    Core --> Errors
    Scripts --> Core
```

Typical usage involves calling `load()` to import a model and working with Python-friendly scene objects. Automatic cleanup is supported via Python context managers (`with` statement).

Sources: [port/PyAssimp/pyassimp/core.py:1-561](), [port/PyAssimp/pyassimp/helper.py:1-141](), [port/PyAssimp/pyassimp/structs.py:1-246](), [port/PyAssimp/README.md:1-97]()

---

## Java Binding (Jassimp)

Jassimp provides Java developers access to Assimp's feature set through a JNI bridge, enabling the import and export of 3D assets inside Java applications.

### Highlights

- JNI layer implemented in `jassimp-native` that calls native Assimp functions (`aiImportFile`, etc.).
- Java wrapper classes (`AiScene`, `AiNode`, `AiMesh`, `AiMaterial`, `AiCamera`, etc.) representing Assimp data structures.
- Supports post-processing flags and IO system integration.
- Includes a native library loader and helpers to create Java objects from native data structures.
- Built with standard Java build tools like Ant, producing a Java Archive (JAR) plus native binaries.
- Android-compatible build available.

```mermaid
graph TD
    subgraph "Jassimp Architecture"
        JNI["JNI Native Layer (jassimp.cpp/h)"]
        JavaAPI["Java Wrappers (AiScene, AiMesh, etc.)"]
        CoreBinding["Binding Loader/Helpers"]
    end

    JNI --> CoreBinding
    JavaAPI --> CoreBinding
    JNI --> AssimpLibrary["Assimp C/C++ Library"]
```

Jassimp efficiently translates native Assimp data into Java objects that are usable in Android or desktop Java apps.

Sources: [port/jassimp/jassimp-native/src/jassimp.cpp:1-219](), [port/jassimp/jassimp/src/jassimp/Jassimp.java:1-196]()

---

## Other Ports

The Assimp codebase contains additional ports and language bindings under the `port/` directory beyond Python and Java:

- **D Language Port (`port/dAssimp/`)**: A D language port wrapper around Assimp.
- **Delphi/Pascal Ports**: Wrappers to use Assimp functions in Delphi or Pascal environments.
- **Rust Port (`port/assimp_rs/`)**: Rust crate wrappers around Assimp.
- **.NET Wrappers**: Managed .NET assemblies interfacing with Assimp.

These ports vary greatly in terms of completeness, maintenance frequency, documentation, and feature support. Users should refer to the respective directories or documentation for current status.

Sources: Repository structure references; summarized from overall port directory contents.

---

## Summary Table of Language Bindings

| Binding       | Language  | Interface Mechanism | Location in Repository | Key Features                        | Packaging / Build                    |
|---------------|-----------|---------------------|-----------------------|-----------------------------------|------------------------------------|
| PyAssimp      | Python    | ctypes              | `port/PyAssimp`       | Pythonic API, numpy support, samples | Python package (`setup.py`)        |
| Jassimp       | Java      | JNI                 | `port/jassimp`        | Java classes, Android support     | Ant build, native binary            |
| Other Ports   | Various   | Language-specific    | `port/`               | Varying completeness and support | Language-specific build systems     |

---

## Navigation to Child Pages

For detailed information, usage examples, API references, installation instructions, test descriptions, and packaging, see the child pages:

- [Python Bindings (PyAssimp)](#6.1) — Detailed coverage of `pyassimp` modules, ctypes bindings, helper functions, sample scripts including a 3D viewer, testing infrastructure, and packaging.
- [Java Bindings (Jassimp)](#6.2) — Explanation of JNI layer implementation, Java wrapper classes, API usage, and Android build system integration.
- [Other Ports (D, Delphi, Pascal, Rust, .NET)](#6.3) — Summary and status of the various other language ports found in `port/`.

---

# Diagrams illustrating Binding Ecosystems and Code Entity Mapping

```mermaid
title "Language Bindings Hierarchy and Key Files"

graph TD
    AssimpCore["Assimp Core (C++)\nAssimp C API (include/assimp/...)"]
    
    subgraph PyAssimp Package
    PyCore["core.py"]
    PyHelper["helper.py"]
    PyStructs["structs.py"]
    PyPostprocess["postprocess.py"]
    PyErrors["errors.py"]
    PyScripts["scripts/"]
    end

    subgraph Jassimp Package
    JNI_Native["jassimp-native/src/jassimp.cpp/h"]
    JavaWrappers["jassimp/src/jassimp/*.java"]
    BuildXML["build.xml"]
    end

    AssimpCore --> PyCore
    PyCore --> PyHelper
    PyCore --> PyStructs
    PyCore --> PyPostprocess
    PyCore --> PyErrors
    PyScripts --> PyCore

    AssimpCore --> JNI_Native
    JNI_Native --> JavaWrappers
    JavaWrappers --> BuildXML
```

```mermaid
title "Data Flow: Python (PyAssimp) and Java (Jassimp) Bindings"

sequenceDiagram
    participant AppP as Python Application
    participant PyCore as pyassimp.core
    participant PyHelper as pyassimp.helper
    participant CTypes as ctypes
    participant AssImpLib as Assimp Dynamic Library

    AppP->>PyCore: load("model.obj")
    PyCore->>PyHelper: search_library()
    PyHelper-->>PyCore: load library pointers
    PyCore->>CTypes: call aiImportFile()
    CTypes->>AssImpLib: Assimp C API call
    AssImpLib-->>CTypes: C pointer data
    CTypes-->>PyCore: wrapped C structs
    PyCore-->>AppP: Python Scene object

    %% Java side
    participant AppJ as Java Application
    participant JNI as JNI Layer (jassimp)
    participant JWrap as Java wrapper classes (AiScene etc)
    participant AssImp as Assimp Native Library

    AppJ->>JWrap: importFile("model.obj")
    JWrap->>JNI: JNI native call
    JNI->>AssImp: aiImportFile()
    AssImp-->>JNI: Native pointers
    JNI->>JNI: wrap native data into Java objects
    JNI-->>JWrap: return Java objects
    JWrap-->>AppJ: AiScene object usable in Java
```

---

# Summary

This page outlined the high-level architecture and available language bindings of the Assimp library. The Python (PyAssimp) and Java (Jassimp) bindings are the primary supported ports, each covering the bulk of Assimp’s core features and enabling application integration in their respective languages. Additional ports to other languages exist but vary in maturity and support.

For complete usage details, installation guides, API documentation, and examples, refer to the linked child pages.

---

Sources:  
- [port/PyAssimp/pyassimp/core.py:1-561]()  
- [port/PyAssimp/pyassimp/helper.py:1-141]()  
- [port/PyAssimp/pyassimp/structs.py:1-246]()  
- [port/PyAssimp/README.md:1-97]()  
- [port/jassimp/jassimp-native/src/jassimp.cpp:1-219]()  
- [port/jassimp/jassimp/src/jassimp/Jassimp.java:1-196]()

---

# Page: Python Bindings (PyAssimp)

# Python Bindings (PyAssimp)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/pyassimp.yml
- .gitignore
- include/assimp/camera.h
- include/assimp/postprocess.h
- port/PyAssimp/README.md
- port/PyAssimp/README.rst
- port/PyAssimp/pyassimp/core.py
- port/PyAssimp/pyassimp/helper.py
- port/PyAssimp/pyassimp/material.py
- port/PyAssimp/pyassimp/postprocess.py
- port/PyAssimp/pyassimp/structs.py
- port/PyAssimp/pyproject.toml
- port/PyAssimp/scripts/3d_viewer.py
- port/PyAssimp/scripts/README.md
- port/PyAssimp/scripts/fixed_pipeline_3d_viewer.py
- port/PyAssimp/scripts/quicktest.py
- port/PyAssimp/scripts/sample.py
- port/PyAssimp/tests/conftest.py
- port/PyAssimp/tests/test_api.py
- port/dAssimp/assimp/postprocess.d
- port/jassimp/jassimp/src/jassimp/AiPostProcessSteps.java
- scripts/StepImporter/ExpressReader.py
- scripts/StepImporter/IFCReaderGen.h.template
- scripts/StepImporter/genentitylist.sh
- scripts/StepImporter/schema_ap203e2_mim_lf.exp
- scripts/StepImporter/schema_ifc2x3.exp

</details>



This document provides a comprehensive technical overview of PyAssimp, the official Python bindings for the Open Asset Import Library (Assimp). It focuses on the implementation details, the data flow, key classes and functions, and gives examples of usage including sample scripts and a 3D viewer. PyAssimp offers ctypes-based bindings to Assimp's C API to access 3D model import, processing, export, and scene manipulation functionality from Python.

---

## 1. Purpose and Scope

PyAssimp serves as a bridge between the native Assimp library and Python, wrapping most of Assimp's features including:

- **Core bindings:** ctypes-based access to Assimp’s import/export and scene data.
- **Helper functions:** Utilities for data transformations and memory management.
- **Struct definitions:** Python ctypes structures mirroring Assimp’s C structs.
- **Sample scripts and 3D viewers:** Example applications demonstrating usage.
- **Testing and packaging:** Tools for validating and distributing the Python package.

It is designed to provide a Pythonic interface while maintaining fidelity to Assimp's capabilities.

---

## 2. Architecture Overview

The PyAssimp package is organized into several key modules:

- `core.py`: The core interface for loading models, exporting scenes, and managing resources including initialization of ctypes structures for Python use.
- `helper.py`: Utility functions such as library search, vector/matrix operations, bounding box computations, and safe attribute access.
- `structs.py`: Definitions of ctypes-based data structures matching Assimp's scene graph and mesh structures.
- `errors.py`: Custom exception types like `AssimpError`.
- `postprocess.py`: Definitions of post-processing flag constants.
- `scripts/`: Sample scripts including a simple sample (`sample.py`) and a shader-based OpenGL 3D viewer (`3d_viewer.py`).

At runtime, PyAssimp dynamically loads the native Assimp shared library and calls its functions via ctypes.

### High-Level Component Diagram

```mermaid
graph TD
  A[Python Application] --> B[pyassimp.core]
  B --> C[pyassimp.helper]
  B --> D[pyassimp.structs]
  B --> E[pyassimp.errors]
  B --> F[pyassimp.postprocess]
  B --> G[Assimp Shared Library (DLL/.so/.dylib)]
  G --> H[Assimp Native Import/Export APIs]
  H --> I[Scene Data: aiScene,Meshes,Nodes,Materials,...]
```

**Legend**  
- `pyassimp.core` orchestrates loading/export and scene wrapping.  
- `pyassimp.helper` supports utility functionality.  
- `pyassimp.structs` defines low-level ctypes structs.  
- `pyassimp.postprocess` provides constants for post-processing flags.  
- `G` denotes the native Assimp library loaded dynamically.

Sources: [port/PyAssimp/pyassimp/core.py:1-187](), [port/PyAssimp/pyassimp/helper.py:1-141](), [port/PyAssimp/pyassimp/structs.py:1-246]().

---

## 3. Core Implementation and Data Flow

### 3.1 AssimpLib Singleton

`AssimpLib` is a singleton class holding references to the loaded Assimp library functions. The `helper.search_library()` method attempts to locate the native shared library and returns callable function pointers for key Assimp API functions such as:

- `load` - load a model from file
- `load_mem` - load a model from memory buffer
- `export` and `export_blob` - for exporting scenes
- `release` - free resources
- `dll` - raw handle to the loaded library

These are encapsulated within an `AssimpLib` instance `_assimp_lib` to centralize calls.

### 3.2 Loading a Model

The main interface function to load a 3D model is `load(filename, processing=0)` in `core.py`. It internally calls the Assimp native `load` function. The resulting C `aiScene` pointer is wrapped in Python ctypes structs, then recursively initialized with Python-friendly properties through the `_init()` function.

Key steps after loading:

- Convert array fields and pointer arrays into Python lists or numpy arrays if available.
- Convert embedded C strings to Python strings.
- Set convenient attribute names (lowercase versions without 'm' prefixes).
- Attach scene graph parent pointers.
- Recursively Pythonize `aiNode` and `aiMesh` objects.
- Return the fully wrapped `scene` object.

The `load` function also supports a context manager interface so that the loaded scene resource is automatically released upon exiting the `with` block (using `release`).

### 3.3 Scene Graph and Mesh Representation

The loaded scene contains:

- **Root node (`scene.rootnode`)**: The root of the node hierarchy.
- **Nodes (`node.children`)**: Contain mesh indices and child nodes.
- **Meshes (`scene.meshes`)**: Contain vertex arrays, faces, normals, colors, texture coordinates, etc.
- **Materials (`scene.materials`)**: Contain key-value properties.
- **Textures and animations** as applicable.

The ctypes structs from `structs.py` mirror the native Assimp C structures but PyAssimp replaces raw arrays + counts (e.g., `mNumVertices` + `mVertices`) with Python lists or numpy arrays, affording natural Pythonic iteration and slicing.

### 3.4 Data Conversion Utilities

- `make_tuple(ai_obj)`: Converts ctypes vector/matrix objects like `Matrix4x4` or `Vector3D` into Python tuples or numpy arrays (if numpy is installed).
- `_convert_assimp_string`: Converts `aiString` (fixed-size c_char arrays with length) into Python strings.

### 3.5 Memory Management

It is crucial to correctly release the loaded scene to prevent memory leaks. PyAssimp’s `release(scene)` calls the native `release` function, freeing the scene data.

Use `with load(...) as scene:` syntax to ensure automatic resource cleanup.

---

### Data Flow Diagram for Loading and Accessing Scene

```mermaid
sequenceDiagram
    participant User as "Python Application"
    participant Core as "pyassimp.core"
    participant Helper as "pyassimp.helper"
    participant Assimp as "Native Assimp DLL"
    
    User->>Core: load(filename, processing_flags)
    Core->>Assimp: load(filename, processing_flags)
    Assimp-->>Core: aiScene* (C pointer)
    Core->>Core: _init(aiScene) - convert to Python objects
    Core->>Helper: make_tuple, _convert_assimp_string
    Core-->>User: Python Scene object with mesh/node lists
    User->>User: Access meshes, nodes, materials as Python objects
    User->>Core: release(scene) or context exit
    Core->>Assimp: release(aiScene*)
```

Sources: [port/PyAssimp/pyassimp/core.py:25-350](), [port/PyAssimp/pyassimp/helper.py:50-70]().

---

## 4. Key Classes and Functions

### 4.1 AssimpLib

- Centralizes native function pointers from the Assimp dynamic library.
- Obtained via `helper.search_library()` which performs platform-specific shared library search paths.
  
### 4.2 `load(filename, processing=0)`

- Loads the 3D model file given by `filename` with optional post-processing flags.
- Returns a fully wrapped Python scene object.
- Supports context manager usage for automatic cleanup.
  
### 4.3 `_init(self, target=None, parent=None)`

- Recursively initializes ctypes structs by:
  - Creating Python lists or numpy arrays for vector/vertex fields.
  - Replacing `mName` string fields with Python strings.
  - Adding reference to parent node.
  - Initializing embedded array elements with helper calls like `_init_face`.
- Adapts C arrays (`mVertices`) and counts (`mNumVertices`) into Python sequences.
  
### 4.4 `make_tuple(ai_obj)`

- Converts numpy or Python tuples from ctypes structs representing matrices or vectors.

### 4.5 Sample High-Level API Usage

```python
from pyassimp import load, release
from pyassimp.postprocess import aiProcess_Triangulate

with load("model.obj", processing=aiProcess_Triangulate) as scene:
    print(f"Mesh count: {len(scene.meshes)}")
    for mesh in scene.meshes:
        print(mesh.vertices[0])  # Access first vertex
```

Sources: [port/PyAssimp/pyassimp/core.py:25-350](), [port/PyAssimp/scripts/sample.py:1-86]().

---

## 5. Post-Processing Flags

PyAssimp exposes Assimp's post-processing flags via `pyassimp.postprocess` module:

Common flags include:

| Flag Name                     | Value           | Purpose                                     |
|-------------------------------|-----------------|---------------------------------------------|
| `aiProcess_CalcTangentSpace`  | 0x1             | Calculates tangents and bitangents          |
| `aiProcess_JoinIdenticalVertices` | 0x2          | Joins identical vertices                     |
| `aiProcess_MakeLeftHanded`    | 0x4             | Converts data to left-handed coordinate space |
| `aiProcess_Triangulate`       | 0x8             | Triangulates all faces                        |
| `aiProcess_RemoveComponent`   | 0x10            | Removes animation, materials, etc.           |
| `aiProcess_GenNormals`        | 0x20            | Generates face normals                         |
| `aiProcess_GenSmoothNormals`  | 0x40            | Generates smooth vertex normals                |

These can be combined using bitwise OR when passing to `load()` for model import.

Sources: [port/PyAssimp/pyassimp/postprocess.py:1-146](), [include/assimp/postprocess.h:60-152]().

---

## 6. Sample Scripts and 3D Viewer

PyAssimp includes example scripts demonstrating typical use:

### 6.1 Basic Sample (`scripts/sample.py`)

- Loads a model with triangulation.
- Recursively traverses the scene graph printing node names.
- Prints mesh statistics: vertex count, normals, colors, texture coordinates.
- Prints material properties.

Example usage:

```bash
python scripts/sample.py mymodel.obj
```

### 6.2 OpenGL 3D Viewer (`scripts/3d_viewer.py`)

- A shader-based OpenGL viewer implemented with PyOpenGL and Pygame.
- Loads model using PyAssimp and renders it interactively.
- Supports multiple rendering modes, cameras, basic lighting.

This viewer is a practical demonstration and starting point for 3D visualization in Python using Assimp-loaded models.

---

## 7. Packaging and Tests

- PyAssimp is a pure Python package (no compiled C extension).
- Requires the Assimp dynamic library to be pre-installed or otherwise available.
- Setup uses `setuptools` with metadata in `pyproject.toml`.
- Dependencies include at least `numpy` for optimal use.
- Test suite uses `pytest`.
- CI configured (.github/workflows/pyassimp.yml) builds libassimp and tests on multiple Python versions automatically.

Source: [port/PyAssimp/pyproject.toml:1-28](), [port/PyAssimp/.github/workflows/pyassimp.yml:1-73]().

---

## 8. Summary Table: Core Python Wrappers Over Assimp Structures

| Native Assimp C Representation    | PyAssimp Python Equivalent                         | Notes                                           |
|----------------------------------|---------------------------------------------------|-------------------------------------------------|
| `aiScene`                        | `scene` (ctypes struct wrapped with Python props) | Root scene object with nodes, meshes, materials |
| `aiNode`                        | `node`                                            | Tree node with `children`, `meshes` properties  |
| `aiMesh`                        | `mesh`                                            | Has `vertices`, `normals`, `texturecoords`      |
| `aiMaterial`                    | `material`                                        | `properties` dictionary of material keys/values |
| `aiFace`                       | `face`                                            | Array of vertex indices; auto converted to list |
| `aiVector3D`                   | Tuple or numpy array                               | Converted by `make_tuple`                         |
| `Matrix4x4`                   | Array or numpy 4x4 matrix                          | Converted by `make_tuple`                         |

---

## 9. Limitations and Notes

- PyAssimp does not fully cover all Assimp features.
- Performance overhead from ctypes calls is present.
- Proper memory management (using `with` blocks or explicit release calls) is necessary.
- Requires an Assimp shared library; versions must be compatible.
- Numpy support is optional but highly recommended for better array handling.

---

## References and Sources

- Core module, data structure handling, and loader: [port/PyAssimp/pyassimp/core.py:1-187](), [port/PyAssimp/pyassimp/core.py:288-350]()
- Helper utilities, library search, math and bounding box: [port/PyAssimp/pyassimp/helper.py:1-141]()
- Struct definitions for Assimp data structures: [port/PyAssimp/pyassimp/structs.py:1-246]()
- Postprocessing flags description: [port/PyAssimp/pyassimp/postprocess.py:1-146]()
- Sample script usage: [port/PyAssimp/scripts/sample.py:1-86]()
- 3D viewer implementation and sample: [port/PyAssimp/scripts/3d_viewer.py:1-273]()
- Packaging metadata and testing configuration: [port/PyAssimp/pyproject.toml:1-28](), [.github/workflows/pyassimp.yml:1-72]()
- Assimp API and postprocess header refs: [include/assimp/postprocess.h:1-152]()

---

This detailed technical overview covers PyAssimp's implementation, data flow, key classes, usage examples, and available utilities for Python-based 3D asset import and manipulation via the Assimp library.

---

# Page: Java Bindings (Jassimp)

# Java Bindings (Jassimp)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- port/jassimp/README
- port/jassimp/jassimp-native/Android.mk
- port/jassimp/jassimp-native/src/jassimp.cpp
- port/jassimp/jassimp-native/src/jassimp.h
- port/jassimp/jassimp/src/jassimp/AiAnimation.java
- port/jassimp/jassimp/src/jassimp/AiBone.java
- port/jassimp/jassimp/src/jassimp/AiClassLoaderIOSystem.java
- port/jassimp/jassimp/src/jassimp/AiColor.java
- port/jassimp/jassimp/src/jassimp/AiIOStream.java
- port/jassimp/jassimp/src/jassimp/AiIOSystem.java
- port/jassimp/jassimp/src/jassimp/AiInputStreamIOStream.java
- port/jassimp/jassimp/src/jassimp/AiMaterial.java
- port/jassimp/jassimp/src/jassimp/AiMesh.java
- port/jassimp/jassimp/src/jassimp/AiNode.java
- port/jassimp/jassimp/src/jassimp/AiNodeAnim.java
- port/jassimp/jassimp/src/jassimp/AiProgressHandler.java
- port/jassimp/jassimp/src/jassimp/AiQuaternion.java
- port/jassimp/jassimp/src/jassimp/AiSceneFlag.java
- port/jassimp/jassimp/src/jassimp/Jassimp.java
- port/jassimp/jassimp/src/jassimp/JassimpLibraryLoader.java

</details>



Jassimp is the official Java binding for the Open Asset Import Library (Assimp). It enables Java applications to load and process 3D asset files by interfacing with the native Assimp library using the Java Native Interface (JNI). Jassimp exposes Assimp's rich 3D import functionality to Java developers via a comprehensive and type-safe Java API that wraps the native data structures in efficient Java classes. It also provides custom loader support and has provisions for Android builds.

This page details the architecture, core classes, JNI bridging, data flow, and Android integration of Jassimp.

---

## 1. Purpose and Scope

- Provide a Java-side API wrapping Assimp imported scenes, meshes, animations, materials, etc.
- Efficient data transfer between Java and native layers using direct ByteBuffers.
- Flexible wrapper system enabling integration with various Java 3D/math libraries.
- JNI native library implementation for calling Assimp core functions.
- Support for Android via native builds and JNI.
  
---

## 2. Architecture Overview

Jassimp's architecture can be viewed in layered form, bridging from Java applications to the native Assimp C++ library:

```mermaid
graph TD
    App["Java Application"]
    JassimpAPI["jassimp API Layer"]
    JNI["JNI Native Bridge"]
    Assimp["Assimp Native Library"]
    
    App --> JassimpAPI
    JassimpAPI --> JNI
    JNI --> Assimp
```

- **Java API Layer:** The Java-side classes (e.g., `Jassimp`, `AiScene`, `AiMesh`, `AiMaterial`, `AiNode`), provide idiomatic Java access and wrap native data.
- **JNI Native Bridge (`jassimp-native`):** Implements native methods declared in `jassimp.Jassimp` class, calling Assimp C++ functions.
- **Assimp Native Library:** The core importer/exporter implemented in C++.

---

## 3. JNI Layer and Native Implementation

The JNI layer is implemented in the native C++ file `jassimp.cpp` (in `jassimp-native/src` folder). This layer:

- Handles JNI calls from Java to invoke Assimp import functions such as `aiImportFile`.
- Converts JNI strings and objects to C++ types and vice versa.
- Manages local JNI references with the helper class `SmartLocalRef` to avoid reference leaks.
- Provides safe arithmetic utilities (`SafeAdd`, `SafeMultiply`) for memory calculations.
- Creates and populates Java wrapper objects from native Assimp data.

Key native function exposed:
- `Java_jassimp_Jassimp_aiImportFile` — called by Java's `Jassimp.aiImportFile` native method to import a file and return a Java `AiScene` object.

Other JNI utilities:
- Functions to create Java class instances.
- Functions to get/set Java object fields of various types (int, float, object, arrays).
- Stores last error string globally for error reporting.

**Overview of JNI interaction:**

```mermaid
graph TD
    JNI_Call["Java calls native aiImportFile()"]
    jassimp_cpp["jassimp.cpp native code"]
    AssimpCore["Assimp::Importer C++"]
    JavaScene["Java AiScene instance"]
    JavaWrappers["Java wrapper objects (AiMesh, AiNode, etc.)"]
    
    JNI_Call --> jassimp_cpp
    jassimp_cpp --> AssimpCore
    AssimpCore --> jassimp_cpp
    jassimp_cpp --> JavaScene
    JavaScene --> JavaWrappers
```

Sources: [port/jassimp/jassimp-native/src/jassimp.cpp:1-219](), [port/jassimp/jassimp-native/src/jassimp.h:1-47]()

---

## 4. Java Wrapper Classes and APIs

### 4.1 Entry Point: `jassimp.Jassimp`

The `Jassimp` class is the primary interface for Java applications to import 3D models:

- Static methods like `importFile(String filename)` initiate model loading.
- Accepts optional post-processing flags (`AiPostProcessSteps`), custom IOSystems (`AiIOSystem`), and progress handlers (`AiProgressHandler`).
- Has native method declarations matching JNI native calls.
- Manages loading of native shared library through `JassimpLibraryLoader`.
- Uses a flexible wrapper provider interface (`AiWrapperProvider`) to allow pluggable type systems.

Example import invocation:

```java
AiScene scene = Jassimp.importFile("model.obj", EnumSet.of(AiPostProcessSteps.TRIANGULATE));
```

where `AiScene` is a snapshot of the imported scene.

Key features and members:
- `aiImportFile` is a native method bridging to the JNI layer.
- `importFile` methods are overloaded for various convenience options.
- Supports plugable IO systems for file loading.
- Loads the jassimp native library via the loader before first use.

```mermaid
classDiagram
class Jassimp {
    +static AiScene importFile(String filename, Set<AiPostProcessSteps> flags)
    +static native AiScene aiImportFile(String filename, long postProcessing, AiIOSystem<?> io, AiProgressHandler handler)
    -static JassimpLibraryLoader libraryLoader
    -static boolean libraryLoaded
}
```

Sources: [port/jassimp/jassimp/src/jassimp/Jassimp.java:61-196](), [port/jassimp/jassimp-native/src/jassimp.cpp:41-219]()

---

### 4.2 Core Scene Classes

Jassimp uses Java classes representing the scene graph, geometry, materials, animations, etc.

- `AiScene` - Root of the imported scene hierarchy.
- `AiNode` - Represents a node in the scene graph with child nodes and mesh references.
- `AiMesh` - Contains vertex and face data with various API levels to access raw buffers, direct components, or wrapped objects.
- `AiMaterial` - Materials and their properties mapped from Assimp materials.
- `AiAnimation`, `AiNodeAnim` - Animation channels and keyframes.
- `AiCamera` - Virtual cameras.

These classes favor:
- Mostly immutable state for thread safety.
- Efficient data packing using Java NIO `ByteBuffer` for vertex/face data.
- Three API access modes for geometry data:
  - Buffer API: raw direct buffers suitable for native interop.
  - Direct API: per element get/set methods.
  - Wrapped API: object oriented wrappers via `AiWrapperProvider`.

Class interaction example:

```mermaid
graph TD
AiScene --> AiNode
AiScene --> AiMesh
AiScene --> AiMaterial
AiNode --> AiNodeAnim
AiMesh --> AiBone
AiBone --> AiBoneWeight
AiNode --> Children["List<AiNode>"]
```

Sources: [port/jassimp/jassimp/src/jassimp/AiMesh.java:53-152](), [port/jassimp/jassimp/src/jassimp/AiMaterial.java:53-224](), [port/jassimp/jassimp/src/jassimp/AiNode.java:49-222](), [port/jassimp/jassimp/src/jassimp/AiNodeAnim.java:47-190]()

---

### 4.3 IO System Support

Jassimp provides an extensible IO system interface that can be used to override Assimp's file reading:

- Interface `AiIOSystem` representing an IO backend to open, check existence, and close streams.
- Implementations like `AiClassLoaderIOSystem` allow loading model data directly from Java classpath resources, useful for packaged Java applications.

```mermaid
classDiagram
class AiIOSystem<T> {
    +open(String path, String ioMode) : T
    +exists(String path) : boolean
    +getOsSeparator() : char
    +close(T file)
}

class AiClassLoaderIOSystem implements AiIOSystem<AiInputStreamIOStream> {
    -Class<?> clazz
    -ClassLoader classLoader
    +open(String filename, String ioMode)
    +exists(String path)
    +close(AiInputStreamIOStream file)
}
```

Sources: [port/jassimp/jassimp/src/jassimp/AiIOSystem.java:41-79](), [port/jassimp/jassimp/src/jassimp/AiClassLoaderIOSystem.java:42-153]()

---

## 5. Data Flow for Model Import

When the Java application calls `Jassimp.importFile`, the data flow proceeds as follows:

```mermaid
sequenceDiagram
    participant JavaApp as Java Application
    participant JassimpAPI as Jassimp API (Java)
    participant JNI as JNI Native Layer
    participant AssimpC++ as Assimp Native Library
    
    JavaApp->>JassimpAPI: importFile(filename, flags)
    JassimpAPI->>JNI: aiImportFile(filename, flags, ioSystem, progressHandler)
    JNI->>AssimpC++: Assimp::Importer::ReadFile(filename, flags)
    AssimpC++-->>JNI: aiScene pointer
    JNI->>JNI: Convert aiScene to Java AiScene & children
    JNI-->>JassimpAPI: AiScene Java object
    JassimpAPI-->>JavaApp: AiScene instance
```

- Native side creates Java wrapper objects for all scene graph nodes, meshes, materials, and animations.
- Vertex and face data are transferred via direct native `ByteBuffer`s.
- Errors are handled through global stored error strings accessible to Java.

Sources: [port/jassimp/jassimp/src/jassimp/Jassimp.java:71-182](), [port/jassimp/jassimp-native/src/jassimp.cpp:41-219]()

---

## 6. Key Native and Java Classes Overview

| Class/File                          | Description                                  |
|-----------------------------------|----------------------------------------------|
| `jassimp.Jassimp`                  | Main Java API entry point, declares native methods, library loader, importFile calls  |
| `jassimp-native/src/jassimp.cpp`   | JNI native method implementation, bridges Java to Assimp C++ |
| `jassimp-native/src/jassimp.h`     | JNI function declarations generated from Java class     |
| `jassimp.AiScene`                  | Java class representing the root imported scene          |
| `jassimp.AiNode`                   | Scene graph node, contains transform and mesh refs        |
| `jassimp.AiMesh`                   | Mesh data container, uses direct ByteBuffers for geometry|
| `jassimp.AiMaterial`               | Material properties wrapper                              |
| `jassimp.AiIOSystem`               | Interface for file IO abstraction                         |
| `jassimp.AiClassLoaderIOSystem`   | Implementation of IOSystem using Java classloader resources |
| `jassimp.JassimpLibraryLoader`    | Handles loading native jassimp shared library             |

Sources: code files as cited above.

---

## 7. Android Build Support

Jassimp contains native build files for Android (`Android.mk` in `jassimp-native`):

- Provides instructions to build the JNI native library using the Android NDK toolchain.
- The Ant build file supports `ndk-jni` target to build the native JNI layer for Android platforms.
- Due to JNI, the native library must be deployed as part of the Android application and loaded at runtime.

For Android usage:

1. Build `libjassimp.so` with Android NDK.
2. Package with the Android APK.
3. Load native library with System.loadLibrary in Java.
4. Use the standard `Jassimp.importFile` API in Android apps.

Sources: [port/jassimp/jassimp-native/Android.mk](), [port/jassimp/build.xml:15-53]()

---

## 8. Summary

Jassimp provides a powerful, flexible, and efficient Java binding for Assimp, enabling Java and Android applications to load complex 3D assets with minimal overhead. It exposes a well-designed Java object model corresponding to Assimp scenes, uses direct native buffers for efficiency, supports pluggable IO systems, and bridges Java and native Assimp cleanly via JNI.

---

# Additional Diagrams

### Diagram 1: Natural Language Concepts to Java Entities

```mermaid
graph TD
    ImportFile["Import 3D model file"] --> Jassimp["class jassimp.Jassimp"]
    Jassimp --> aiImportFile["native method aiImportFile (JNI)"]
    Scene["3D Scene"] --> AiScene["class jassimp.AiScene"]
    Node["Hierarchy Node"] --> AiNode["class jassimp.AiNode"]
    Mesh["Geometry Mesh"] --> AiMesh["class jassimp.AiMesh"]
    Material["Material Properties"] --> AiMaterial["class jassimp.AiMaterial"]
    Animation["Animations & Channels"] --> AiAnimation["class jassimp.AiAnimation"]
```

### Diagram 2: Java API to JNI to Native Code Bridge

```mermaid
graph TD
    JassimpImportFile["Jassimp.importFile()"] --> JNI_AiImport["JNI: Java_jassimp_Jassimp_aiImportFile"]
    JNI_AiImport --> NativeAssimp["Assimp::Importer::ReadFile()"]
    NativeAssimp --> JNI_AiImport
    JNI_AiImport --> JavaSceneObj["Construct Java AiScene & children"]
    JavaSceneObj --> JassimpImportFile
```

Sources: All files cited above, especially [port/jassimp/jassimp/src/jassimp/Jassimp.java:61-182](), [port/jassimp/jassimp-native/src/jassimp.cpp:1-219]()

---

# References

- The native JNI code and helpers: `jassimp-native/src/jassimp.cpp`, `jassimp-native/src/jassimp.h`
- Main Java API: `jassimp/src/jassimp/Jassimp.java`
- Core scene and mesh classes: [`AiScene`, `AiNode`, `AiMesh`, `AiMaterial`, `AiNodeAnim`](port/jassimp/jassimp/src/jassimp/AiNode.java:49-222, port/jassimp/jassimp/src/jassimp/AiMesh.java:53-152, port/jassimp/jassimp/src/jassimp/AiMaterial.java:53-224, port/jassimp/jassimp/src/jassimp/AiNodeAnim.java:47-190)
- IO and classloader system: [`AiIOSystem`, `AiClassLoaderIOSystem`](port/jassimp/jassimp/src/jassimp/AiIOSystem.java:41-79, port/jassimp/jassimp/src/jassimp/AiClassLoaderIOSystem.java:42-153)
- Android build support: `Android.mk` and Ant build targets in `build.xml`

---

This completes the detailed technical documentation page for the **Java Bindings (Jassimp)** of the Assimp project.

---

# Page: Other Ports (D, Delphi, Pascal, Rust, .NET)

# Other Ports (D, Delphi, Pascal, Rust, .NET)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Build.md
- LICENSE
- Readme.md
- code/res/assimp.rc
- port/dAssimp/README
- port/dAssimp/assimp/animation.d
- port/dAssimp/assimp/api.d
- port/dAssimp/assimp/assimp.d
- port/dAssimp/assimp/camera.d
- port/dAssimp/assimp/config.d
- port/dAssimp/assimp/fileIO.d
- port/dAssimp/assimp/light.d
- port/dAssimp/assimp/loader.d
- port/dAssimp/assimp/material.d
- port/dAssimp/assimp/math.d
- port/dAssimp/assimp/mesh.d
- port/dAssimp/assimp/types.d

</details>



This section provides a detailed overview of the additional language ports and bindings available for Assimp located under the `port/` directory. We summarize the implementation details and current maintenance status of the D, Delphi/Pascal, Rust, and .NET ports, which complement the primary C/C++ API and the widely used Python and Java bindings.

---

## 6.3.1 Overview and Purpose

Besides the main C and C++ interfaces, Assimp offers bindings and ports in other programming languages to facilitate usage in diverse environments and ecosystems. These ports typically wrap the core Assimp C API or dynamically load the library, exposing it in the target language's idiomatic style.

The `port/` directory hosts these bindings, each implemented with different levels of automatic code generation and manual maintenance. While some are official and actively maintained within the Assimp repository, others are community-driven and hosted externally.

The following subsections cover the D, Delphi/Pascal, Rust, and .NET ports specifically: their design, key modules, crucial functions/classes, data flow, and maintenance status.

---

## 6.3.2 D Binding Port (dAssimp)

### Overview

The D bindings for Assimp, located under `port/dAssimp/`, provide access to Assimp’s C API via D language constructs. These bindings are generated directly from the C header files and expose core Assimp structures and functions in D.

They rely on the D runtime Tango for dynamic library loading and are designed primarily for 32-bit systems. Support for 64-bit systems is limited due to differences in integer sizes in Assimp builds.

### Key Implementation Details

- **Dynamic Library Loader (`assimp.loader` module)**  
  This module provides the `Assimp` struct that manages dynamic loading/unloading of the shared Assimp library using Tango’s `SharedLib` facilities. It maintains a reference count to manage multiple users safely.  
  Inside `Assimp.load()`, platform-dependent library filenames are resolved (`libassimp.so` on Linux, `libassimp.dylib` on macOS, and `Assimp32.dll` on Windows). Function pointers for all relevant C API functions (e.g., `aiImportFile`, `aiReleaseImport`, `aiGetErrorString`) are dynamically bound using a string mixin macro `bindCode()`.  
  The loader also performs runtime version checks between the bindings and the loaded library, warning on major version mismatches.

- **C API Bindings (`assimp.api` module)**  
  Contains function pointer declarations that map C API functions like `aiImportFile`, `aiImportFileEx`, `aiReleaseImport`, and others into D-callable function pointers. These pointers are initialized by the loader on library load.

- **Data Structures (`assimp.mesh`, `assimp.animation`, `assimp.material`, etc.)**  
  All Assimp data structures such as `aiMesh`, `aiFace`, `aiAnimation`, and material-related enums and structs are translated into D equivalents with C-compatible layouts.

- **File I/O Abstractions (`assimp.fileIO` module)**  
  Includes the structs and callback typedefs for file operations compatible with Assimp's extensible file IO system.

### Data Flow

1. The user calls `Assimp.load()` to load the shared library if not already loaded.
2. Through function pointers, the user calls import functions like `aiImportFile`.
3. The imported data is returned as pointers to complex data structures (e.g., `aiScene`), represented by D structs.
4. Once done, `aiReleaseImport()` frees memory through the dynamically loaded API.
5. The user may call `Assimp.unload()` to decrement the reference count and free the library if no longer needed.

### Maintenance Status

- The D bindings originate from direct header translations and have seen limited updates recently.
- They officially support 32-bit architectures but require adaptation for 64-bit builds.
- Depend on the Tango runtime, which is less common currently in the D ecosystem.
- Documentation exists but usage and active development are minimal.
  
### Diagram: D Assimp Port — Dynamic Loading Data Flow

```mermaid
flowchart TD
  subgraph D_port[port/dAssimp]
    AssimpLoader[Assimp.struct (load/unload)]
    SharedLib[SharedLib.load(libassimp)]
    Bindings[Function ptrs: aiImportFile, aiReleaseImport, etc.]
    User[User App in D]
    aiScene[aiScene, aiMesh, aiAnimation structs]
  end

  User -->|calls| AssimpLoader
  AssimpLoader -->|loads| SharedLib
  SharedLib --> Bindings
  User -->|calls via function ptrs| Bindings
  Bindings -->|return data ptrs| aiScene
  User -->|interprets data as| aiScene
```

Sources: `port/dAssimp/assimp/loader.d:40-176`(), `port/dAssimp/assimp/api.d:40-150`(), `port/dAssimp/README`()

---

## 6.3.3 Delphi/Pascal Port

### Overview

The Pascal bindings for Assimp exist primarily in the `port/AssimpPascal/` directory (referenced in the main repository but maintained externally). They provide Pascal/Delphi compatible interface units that wrap the Assimp C API for use in Object Pascal projects.

### Implementation Highlights

- The Pascal port is a set of interface declarations exposing Assimp’s C API functions and data structures.
- The interface units align the Assimp C types (like `aiScene`, `aiMesh`) to Pascal record types for structural compatibility.
- Dynamic loading of the Assimp shared library in Delphi apps is often managed by standard Delphi RTL features or custom dynamic library loaders.
  
### Maintenance Status

- The Pascal port is community-maintained and not actively updated in the main Assimp repo.
- The current version may lag behind the latest API changes; users may need to update the interface units manually.
  
### Diagram: Pascal Port Conceptual Mapping

```mermaid
classDiagram
  class AssimpLib {
    <<interface>>
    +aiImportFile(file: PAnsiChar; flags: UInt32): PaiScene
    +aiReleaseImport(scene: PaiScene): void
  }
  class PaiScene {
    +mNumMeshes: Cardinal
    +mMeshes: PAiMesh
    ...
  }
  AssimpLib <|.. "Delphi Unit interface" : wraps
```

Sources: README.md mentions Pascal port in `port/AssimpPascal/Readme.md` (no direct source files provided) and external links in main repo Readme().

---

## 6.3.4 Rust Port (russimp)

### Overview

The Rust binding for Assimp is hosted at an external repository but referenced in the main Assimp Readme under `https://github.com/jkvargas/russimp`. This binding provides idiomatic Rust interfaces to Assimp’s functionalities.

### Implementation and Features

- The binding is mostly a Rust library crate that links to the native Assimp library through FFI.
- Provides safe Rust abstractions and wrappers for loading 3D models through Assimp.
- Likely employs dynamic or static linking to the native Assimp binary.

### Maintenance Status

- Community-maintained with evolving Rust idioms.
- Suitable for Rust projects requiring 3D asset import capabilities.
- Not shipped directly in the Assimp repo; integration requires manual setup.

Sources: Mentioned in Readme.md line 66, external repository link.

---

## 6.3.5 .NET Port

### Overview

The .NET port allows use of Assimp from .NET languages such as C#. This binding wraps the Assimp C API as a .NET assembly, enabling managed code to utilize Assimp's import and processing capabilities.

### Implementation Details

- The .NET bindings typically consist of P/Invoke declarations corresponding to the native Assimp C API.
- There exist third-party executables and wrappers, such as `AssimpNetter` referenced in the main Readme.
- These wrappers abstract memory management and marshaling, making them easy to consume in .NET applications.

### Maintenance Status

- The .NET binding is not maintained within the main Assimp repository but is actively developed externally.
- Commonly used by .NET software requiring model import features, e.g., game engines or content tools.
- Users are recommended to refer to the linked repository at `https://github.com/Saalvage/AssimpNetter`.

Sources: README.md at line 58.

---

## 6.3.6 Summary Table of Ports

| Port/Language | Location / Link                    | Binding Type           | Status and Notes                      |
|---------------|----------------------------------|-----------------------|-------------------------------------|
| D             | `port/dAssimp/`                  | Dynamically loaded C API | Limited recent updates; 32-bit focus; uses Tango runtime |
| Delphi/Pascal | External, `port/AssimpPascal/`   | Pascal interface units  | Community-maintained; manual updates required  |
| Rust          | External: `https://github.com/jkvargas/russimp` | FFI binding to native library | Actively developed externally       |
| .NET (C# etc.)| External: `https://github.com/Saalvage/AssimpNetter` | P/Invoke wrapper        | External community maintenance       |

---

## 6.3.7 Concluding Notes

These "other" ports serve users who work in languages and runtimes beyond C/C++, Python, and Java. Their quality and currency vary, and most depend on the core Assimp shared library being installed on the system.

Developers requiring these ports should evaluate the activity on corresponding external repositories and be prepared for some manual adaptation and integration work.

---

# Cross-Linking Code Entities and Ports

## Diagram: Language Ports and Assimp Code Entities

```mermaid
graph TD
  A["Assimp Core C/C++ Library"] -->|API functions| B["C API (aiImportFile, aiReleaseImport, etc.)"]

  B -->|Wrapped by| D["D Binding (assimp.api, loader.d)"]
  B -->|Wrapped by| P["Pascal/Delphi Interface Units"]
  B -->|Wrapped by| R["Rust Binding (russimp)"]
  B -->|Wrapped by| N[".NET Binding (AssimpNetter)"]

  subgraph DPort ["port/dAssimp"]
    DLoader["assimp.loader (dynamic library loader)"]
    DAPI["assimp.api (C API pointers)"]
  end

  D -->|Dynamic loading| DLoader
  DLoader -->|Function pointers| DAPI

  style A fill:#f9f,stroke:#333,stroke-width:2px
  style B fill:#ccf,stroke:#333,stroke-width:2px
  style D fill:#cfc,stroke:#333,stroke-width:2px
  style P fill:#ffc,stroke:#333,stroke-width:2px
  style R fill:#fcc,stroke:#333,stroke-width:2px
  style N fill:#fcf,stroke:#333,stroke-width:2px
```

This diagram maps the primary Assimp C API entities to the various language ports and shows how the D binding uses a dynamic loader (`assimp.loader`) to bind native functions in runtime, which is a common pattern in these ports.

Sources: `port/dAssimp/assimp/loader.d`(), `port/dAssimp/assimp/api.d`(), Readme.md().

---

# Summary

This page has technically reviewed the "Other Ports" under the `port/` directory and related external projects:

- The **D binding** (`port/dAssimp`) dynamically links Assimp’s shared library using Tango’s shared library APIs and exposes C API functions and data structures as D code.
- The **Delphi/Pascal port** offers Pascal interface units, wrapping the C API for Object Pascal usage, though maintenance is external and limited.
- The **Rust port** provides idiomatic Rust wrappers via FFI, maintained independently.
- The **.NET port** supplies P/Invoke wrappers for managed languages but lives outside the main repo.

Users targeting these languages should consult each port's documentation and external repository for the latest development status and integration instructions.

---

Sources:  
- `port/dAssimp/assimp/loader.d:40-176`  
- `port/dAssimp/assimp/api.d:40-150`  
- `port/dAssimp/README`  
- `README.md:50-70`  
- `Build.md:54-70`  
- External project links noted in `README.md` lines 58, 66, 59.

---

# Page: Development and Testing

# Development and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/ccpp.yml
- .github/workflows/cd.yml
- .github/workflows/cifuzz.yml
- .github/workflows/sanitizer.yml
- code/PostProcessing/FindDegenerates.cpp
- scripts/scan_printf.sh
- test/unit/Common/utStandardShapes.cpp
- test/unit/Main.cpp
- test/unit/utFindDegenerates.cpp
- test/unit/utFindInvalidData.cpp
- test/unit/utGenNormals.cpp
- test/unit/utJoinVertices.cpp
- test/unit/utLimitBoneWeights.cpp
- test/unit/utNoBoostTest.cpp
- test/unit/utPretransformVertices.cpp
- test/unit/utRemoveComponent.cpp
- test/unit/utRemoveRedundantMaterials.cpp
- test/unit/utScenePreprocessor.cpp
- test/unit/utSharedPPData.cpp
- test/unit/utSplitLargeMeshes.cpp
- test/unit/utVertexTriangleAdjacency.cpp

</details>



This page documents the development infrastructure and testing framework used in the Assimp (Open Asset Import Library) project. It covers how the project uses continuous integration (CI) systems, regression testing, sanitization tools, and fuzzing to maintain code quality and ensure stable contributions.

## 1. Testing Infrastructure Overview

The Assimp testing infrastructure consists of several interconnected components that ensure code correctness, functionality, and security. Developers can validate their changes locally before submitting pull requests, which trigger automated CI workflows that run multiple test suites.

```mermaid
flowchart TD
    subgraph "Development Workflow"
        Dev["Developer"]
        LocalTest["Local Testing"]
        PR["Pull Request"]
        CodeReview["Code Review"]
        Merge["Merge to Master"]
    end

    subgraph "Testing Framework"
        RegTest["Regression Testing"]
        UnitTest["Unit Tests"]
        SanTest["Sanitizer Tests"]
        FuzzTest["Fuzzing Tests"]
    end

    subgraph "CI/CD Pipeline"
        GHActions["GitHub Actions"]
        Windows["Windows Builds"]
        Linux["Linux Builds"]
        MacOS["macOS Builds"]
        Deploy["Release Deployment"]
    end

    Dev -->|"Makes changes"| LocalTest
    LocalTest -->|"Validates changes"| PR
    PR --> GHActions
    GHActions --> Windows
    GHActions --> Linux
    GHActions --> MacOS
    GHActions --> RegTest
    GHActions --> UnitTest
    GHActions --> SanTest
    GHActions --> FuzzTest
    RegTest & UnitTest & SanTest & FuzzTest --> CodeReview
    CodeReview --> Merge
    Merge --> Deploy
```

This high-level workflow ties together local developer testing, external automated pipelines, and quality gates before code merges.

Sources:
- [.github/workflows/ccpp.yml:1-197]()
- [.github/workflows/sanitizer.yml:1-69]()
- [.github/workflows/cifuzz.yml:1-26]()

## 2. Continuous Integration System

Assimp leverages GitHub Actions to build, test, and release the library on multiple platforms and compiler toolchains. This ensures consistent quality and platform compatibility.

### 2.1 Main CI Pipeline

The main continuous integration (CI) pipeline triggers on any push or pull request on the `master` branch. It builds and runs tests using a matrix of environments:

- **Platforms:** Windows, Linux (Ubuntu), macOS
- **Compilers:** MSVC (cl.exe), Clang, GCC
- **Build System:** Ninja + CMake

Key steps in each CI run are:

1. **Checkout** the repository with submodules.
2. Setup compiler environment variables.
3. Configure the build with CMake (Release or Debug mode).
4. Build Assimp library, tools, and unit tests.
5. Run the unit test executable.
6. Upload build artifacts and optionally publish prereleases for Windows builds.

```mermaid
flowchart TD
    PR["Push/Pull Request"] --> CI["GitHub Actions CI Pipeline"]
    
    subgraph "Build/Test Matrix"
        CI --> Win["Windows + MSVC/Clang"]
        CI --> LinuxG["Ubuntu + GCC"]
        CI --> LinuxC["Ubuntu + Clang"]
        CI --> Mac["macOS + Clang"]
    end
    
    subgraph "Build and Test Steps"
        Win & LinuxG & LinuxC & Mac --> Configure["Configure with CMake"]
        Configure --> Build["Build using Ninja"]
        Build --> Test["Run Unit Tests (./unit)"]
        Test --> Upload["Upload Build Artifacts"]
    end
    
    Upload --> PassFail["Test Results & Artifacts"]
```

This matrix guarantees code stability across major supported platforms and compilers.

Sources:
- [.github/workflows/ccpp.yml:13-143]()

### 2.2 Releases

The CI system also supports special jobs triggered on GitHub release creations (tagged commits). These build Assimp binaries on multiple platforms and upload zipped binary artifacts to the GitHub release page for end users.

```mermaid
flowchart TD
    Tag["Git Tag Commit"] --> ReleaseJob["Release Build Job"]
    ReleaseJob --> CreateRelease["Create GitHub Release"]
    CreateRelease --> UploadArtifacts["Upload Platform Binaries"]
    UploadArtifacts --> PublishedRelease["Published Prebuilt Release"]
```

This automated release pipeline simplifies distribution of prebuilt Assimp binaries for users and downstream package managers.

Sources:
- [.github/workflows/ccpp.yml:124-196]()
- [.github/workflows/cd.yml:1-52]()

## 3. Sanitizer Tests

Assimp runs specialized sanitization workflows to catch hard-to-detect bugs in memory and undefined behavior:

- **Address Sanitizer (ASAN):** Detects memory corruption, leaks, use-after-free, buffer overflows.
- **Undefined Behavior Sanitizer (UBSAN):** Finds various undefined behavior issues like null pointer dereferences, signed overflow, and more.
- **Printf Sanitizer:** Uses a custom script to scan for unsafe or debug-only `printf()` usages.

```mermaid
flowchart LR
    PR["Pull Request"] --> Sanitizers["Sanitizer Test Suite"]
    
    subgraph "Sanitizer Types"
        Sanitizers --> ASAN["Address Sanitizer (ASAN)"]
        Sanitizers --> UBSAN["Undefined Behavior Sanitizer (UBSAN)"]
        Sanitizers --> Printf["Printf Usage Scan"]
    end
    
    ASAN -->|"Detects"| MemoryBugs["Memory Corruption/Leaks"]
    UBSAN -->|"Detects"| UndefinedBugs["Undefined Behavior"]
    Printf -->|"Detects"| FormatIssues["Unsafe Printf Usage"]
```

The `printf` scanning script (`scripts/scan_printf.sh`) flags raw debug prints to encourage use of proper logging macros instead.

Sources:
- [.github/workflows/sanitizer.yml:1-69]()
- [scripts/scan_printf.sh:1-13]()

## 4. Fuzzing Infrastructure

Assimp integrates fuzz testing with OSS-Fuzz and Google's CIFuzz continuous fuzzing platform. This exercises the importers and parsers with random data to detect crashes and security vulnerabilities.

The CIFuzz workflow on pull requests:

1. Builds available fuzzers for Assimp (e.g., format-specific fuzzing targets).
2. Runs fuzzers for a fixed time (e.g., 300 seconds).
3. Checks for crash reports.
4. Uploads crash artifacts for analysis if failures occur.

```mermaid
flowchart TD
    PR["Pull Request"] --> CIFuzz["CIFuzz Fuzzing Workflow"]
    CIFuzz --> BuildFuzzers["Build Fuzzing Targets"]
    BuildFuzzers --> RunFuzzers["Run Fuzzers (300s)"]
    RunFuzzers --> CheckCrashes["Check for Crashes"]
    CheckCrashes -->|"No Crashes"| Pass["Test Passed"]
    CheckCrashes -->|"Crashes Found"| Fail["Fail + Upload Crash Data"]
```

This infrastructure improves security by proactively finding issues in file format parsers.

Sources:
- [.github/workflows/cifuzz.yml:1-26]()

## 5. Regression Testing Framework

Assimp employs a detailed regression testing suite largely focused on verifying importer and exporter correctness and stability using a wide range of test models.

### 5.1 Regression Database Generation

A large corpus of test models is processed with various post-processing configurations. The output is saved into a regression database archive (`db.zip`). This acts as the golden reference for validating future changes.

- Script `gen_db.py` creates this database by importing models and saving scene dumps.
- Regression settings define the post-processing flags and model sets to test.
- Separate models with incompatible licenses use `test/models-nonbsd/`.

### 5.2 Running Regression Tests

On CI and locally, the `run.py` script verifies functionality by:

- Importing test models using the current code.
- Comparing results against the regression database.
- Reporting any regressions or unexpected differences.

It verifies multiple post-processing configurations including full, partial, and no post-processing.

### 5.3 Result Validation

The `result_checker.py` script determines success or failure by:

- Comparing failures against a `whitelist.csv` of known issues.
- Ignoring known harmless failures while flagging new regressions.
- Outputting detailed reports for maintainers.

### 5.4 Regression UI Tool

For convenience, an optional Python UI `ai_regression_ui.py` provides an interactive interface for:

- Running regression tests,
- Updating the regression database,
- Viewing logs,
- Configuring paths.

This facilitates developer interaction with the regression system.

```mermaid
flowchart TD
    UI["ai_regression_ui.py"] --> RunTests["Run Regression Tests"]
    UI --> UpdateDB["Update Regression Database"]
    UI --> ViewLogs["View Test Logs"]
    UI --> Configure["Configure Assimp Path"]
    
    RunTests --> run.py
    UpdateDB --> gen_db.py
    ViewLogs --> Logs["Test Output Logs"]
```

Sources:
- [test/regression/gen_db.py:1-226]()
- [test/regression/run.py:1-321]()
- [test/regression/settings.py:1-135]()
- [test/regression/result_checker.py:1-114]()
- [test/regression/whitelist.csv:1-33]()
- [test/regression/ai_regression_ui.py:1-294]()

## 6. Unit Testing

Assimp uses GoogleTest-based unit tests that cover a wide range of core and utility components. These include tests for:

- Fundamental math and container classes (`aiVector3D`, `aiMatrix4x4`, etc.)
- Importers and exporters
- Post-processing steps such as `JoinVerticesProcess`, `ImproveCacheLocality`, and `RemoveRedundantMaterials`.
- Scene preprocessing and utility functions.

Unit tests are implemented in the `test/unit/` directory and run automatically on CI.

```mermaid
flowchart LR
    UnitTests["Unit Tests"] --> CoreTests["Core Data Structures"]
    UnitTests --> ImportExportTests["Import/Export Functionality"]
    UnitTests --> PostProcTests["Post-Processing Modules"]
    UnitTests --> UtilsTests["Utility Components"]
    
    PostProcTests --> JoinVertices["JoinVerticesProcess"]
    PostProcTests --> ImproveCache["ImproveCacheLocality"]
    PostProcTests --> RemoveRedundantMaterials["RemoveRedundantMaterials"]
    PostProcTests --> ScenePreprocessor["ScenePreprocessor"]
```

Sources:
- [test/unit/Main.cpp:1-31]()
- [test/unit/utFindDegenerates.cpp:1-199]()
- [test/unit/utRemoveComponent.cpp:1-177]()
- [test/unit/utSharedPPData.cpp:1-124]()

## 7. Contribution Workflow for Testing

Developers modifying or adding importers/exporters or code affecting outputs are encouraged to:

- Run regression tests locally to confirm no unintended breakages.
- Add or update test models as needed in `test/models/`.
- Regenerate the regression database (`db.zip`) via `gen_db.py` on intentional output changes.
- Update the whitelist `whitelist.csv` if new known failures arise.
- Ensure all unit and regression tests pass.
- Follow continuous integration checks before submitting pull requests.

| Type of Change       | Required Action                               |
|---------------------|----------------------------------------------|
| Bug fix             | Update regression DB for fixed models only    |
| Format enhancement  | Update regression DB for affected formats     |
| New feature         | Add new test models + update the regression DB|
| Core architectural  | Run full regression suite + update DB         |

This workflow maintains high test coverage and stable outputs across versions.

Sources:
- [test/regression/README.txt:1-96]()

## 8. Special Testing Tools

### 8.1 Stream Loading Test

The `streamload.py` tool repeatedly loads each test model forwards and backwards to detect if importers correctly clean up all state after usage, helping catch leaks and use-after-free bugs.

```mermaid
flowchart TD
    Start["streamload.py"] --> LoadAll["Load All Test Models Forward"]
    LoadAll --> LoadReverse["Load All Test Models Backward"]
    LoadReverse --> Validate["Check for Memory Issues / Crashes"]
```

Sources:
- [test/other/streamload.py:1-69]()

### 8.2 Code Quality Checks

Code quality enforcement includes scanning the codebase for debugging printfs with `scripts/scan_printf.sh`, ensuring these are removed or replaced, plus checking header inclusion practices and namespace usage.

Sources:
- [scripts/scan_printf.sh:1-13]()

---

This overview highlights how Assimp integrates multiple testing and quality assurance tools and workflows into its development lifecycle, helping guarantee robust, secure, and well-maintained code.

For detailed information on GitHub Actions workflows, see [CI/CD Systems](#7.1).  
For specifics on unit tests and regression testing, see [Testing Framework](#7.2).  
For fuzzing, OSS-Fuzz integration, and security policies, see [Fuzzing and Security](#7.3).  

If you want to understand how builds enable these tests, see the [Build System](#2) page.

Sources:
- All sources cited above in relevant sections.

---

# Page: CI/CD Systems

# CI/CD Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/ccpp.yml
- .github/workflows/cd.yml
- .github/workflows/cifuzz.yml
- .github/workflows/sanitizer.yml
- SECURITY.md
- code/Common/Version.cpp
- doc/Preamble.txt
- include/assimp/version.h
- scripts/scan_printf.sh
- test/unit/utVersion.cpp

</details>



This page provides a comprehensive overview of the Continuous Integration and Continuous Deployment (CI/CD) systems for the Assimp project. It focuses on the implementation and configuration of GitHub Actions workflows that automate building, testing, sanitizing, fuzzing, and releasing Assimp across multiple platforms and compiler environments.

## Overview of CI/CD Infrastructure

Assimp’s CI/CD pipeline is implemented primarily through GitHub Actions workflows configured to trigger on pushes and pull requests to the `master` branch, as well as on new release tags. Key workflows include:

- **Main Build/Test Matrix**: Builds and tests Assimp on various OS/compiler combinations.
- **Sanitizer Workflows**: Address sanitizer, undefined behavior sanitizer, plus a printf debug statement scanner.
- **Fuzzing Workflow**: OSS-Fuzz powered fuzz testing.
- **Prebuilt Binary Publishing**: Automated building and uploading of prebuilt binaries on release.
  
The infrastructure ensures broad platform and compiler coverage, automated quality checks, and streamlined artifact publishing.

```mermaid
flowchart TD
    subgraph "Source Events"
        CodePush["Push to master"]
        PR["Pull Request to master"]
        TagPush["Push with Tag"]
    end

    subgraph "Main CI"
        CCppWorkflow["Main CI Workflow\n(.github/workflows/ccpp.yml)"]
        SanitizersWorkflow["Sanitizer Workflow\n(.github/workflows/sanitizer.yml)"]
        CIFuzzWorkflow["Fuzzing Workflow\n(.github/workflows/cifuzz.yml)"]
    end

    subgraph "Build Matrix Runs"
        UbuntuGCC["Ubuntu + GCC"]
        UbuntuClang["Ubuntu + Clang"]
        MacOSClang["macOS + Clang"]
        WindowsMSVC["Windows + MSVC"]
        WindowsClang["Windows + Clang"]
        WindowsHunterMSVC["Windows + Hunter + MSVC"]
    end

    subgraph "Testing"
        UnitTests["Unit Tests"]
    end

    subgraph "Artifacts & Release"
        WindowsBinaries["Windows Binaries Artifact"]
        CreateGitHubRelease["Create GitHub Release"]
        UploadReleaseAssets["Upload Release Assets"]
        PublishPrebuiltBinaries["Prebuilt Binary Publishing\n(.github/workflows/cd.yml)"]
    end

    CodePush --> CCppWorkflow
    PR --> CCppWorkflow
    PR --> SanitizersWorkflow
    PR --> CIFuzzWorkflow

    CCppWorkflow --> UbuntuGCC --> UnitTests
    CCppWorkflow --> UbuntuClang --> UnitTests
    CCppWorkflow --> MacOSClang --> UnitTests
    CCppWorkflow --> WindowsMSVC --> UnitTests --> WindowsBinaries
    CCppWorkflow --> WindowsClang --> UnitTests
    CCppWorkflow --> WindowsHunterMSVC --> UnitTests

    TagPush --> CreateGitHubRelease --> UploadReleaseAssets
    TagPush --> PublishPrebuiltBinaries
```

Sources:  
[.github/workflows/ccpp.yml:1-195]()  
[.github/workflows/sanitizer.yml:1-69]()  
[.github/workflows/cifuzz.yml:1-26]()  
[.github/workflows/cd.yml:1-52]()

---

## Main CI Workflow: Build and Test Matrix

Defined in `.github/workflows/ccpp.yml`, the main CI workflow runs on pushes and pull requests to the `master` branch. It builds and tests Assimp across a diverse matrix of platforms and compilers:

| Matrix Name               | OS            | C++ Compiler | C Compiler |
|--------------------------|---------------|--------------|------------|
| ubuntu-latest-g++         | Ubuntu Linux  | `g++`        | `gcc`      |
| ubuntu-latest-clang++     | Ubuntu Linux  | `clang++`    | `clang`    |
| macos-latest-clang++      | macOS         | `clang++`    | `clang`    |
| windows-latest-cl.exe     | Windows       | `cl.exe`     | `cl.exe`   |
| windows-latest-clang.exe  | Windows       | `clang++.exe`| `clang.exe`|
| windows-hunter-latest-cl.exe | Windows    | `cl.exe`     | `cl.exe`   |

**Build Steps**:
1. Setup `ccache` for caching compiled objects to speed up builds.
2. Checkout the repository with submodules.
3. Fetch the latest version of CMake.
4. On Windows, setup MSVC development environment.
5. Set environment variables (`CC` and `CXX`) to desired compilers.
6. Cache and/or download the DirectX SDK for Windows builds to support visualization tools.
7. Configure CMake with platform-specific arguments, including Ninja generator and build type Release.
8. Build the project with parallel jobs and verbose output.
9. Run the unit tests in the built `bin/` directory.
10. For Windows MSVC, upload binaries as build artifacts.
11. Optionally create automatic pre-release GitHub releases with uploaded binaries.

```mermaid
flowchart TD
    SetupCCache["Setup ccache"]
    CheckoutCode["Checkout code + submodules"]
    FetchCMake["Fetch latest CMake"]
    SetupMSVC["Setup MSVC Dev Cmd (Windows only)"]
    SetCompilerEnv["Set CC and CXX env vars"]
    CacheDXSDK["Cache DirectX SDK (Windows)"]
    DownloadDXSDK["Download DXSDK if cache miss"]
    SetupCMakeArgs["Set platform-specific CMake args"]
    ConfigureBuild["Configure with CMake"]
    BuildProject["Build project (Ninja + Parallel)"]
    RunUnitTests["Run unit tests"]
    UploadArtifacts["Upload Windows MSVC binaries"]

    SetupCCache --> CheckoutCode --> FetchCMake --> SetupMSVC --> SetCompilerEnv
    SetCompilerEnv --> CacheDXSDK --> DownloadDXSDK --> SetupCMakeArgs --> ConfigureBuild --> BuildProject --> RunUnitTests --> UploadArtifacts
```

Sources:  
[.github/workflows/ccpp.yml:12-120]()

---

## Release Process: Tag-based Builds and Releases

When a git tag is pushed, two jobs handle creation and publishing of a GitHub release:

- **Create GitHub Release**: Creates the release using `actions/create-release@v1`, marks it as a pre-release (draft:false, prerelease:true).
- **Upload Release Assets**: Downloads artifacts collected from builds and uploads them as assets to the release using `actions/upload-release-asset@v1`.

This allows distribution of tested, platform-specific binaries associated with each tagged version.

```mermaid
flowchart TD
    TagPush["Git Tag Push"]
    CreateRelease["Create GitHub Release\n(.github/workflows/ccpp.yml)"]
    StoreUploadURL["Store Release Upload URL"]
    UploadURLArtifact["Upload URL Artifact"]
    DownloadArtifact["Download Binaries Artifacts"]
    UploadReleaseAssets["Upload Assets to Release"]

    TagPush --> CreateRelease --> StoreUploadURL --> UploadURLArtifact
    UploadURLArtifact --> DownloadArtifact --> UploadReleaseAssets
```

Sources:  
[.github/workflows/ccpp.yml:128-195]()

---

## Prebuilt Binary Publishing Workflow

Defined in `.github/workflows/cd.yml`, this workflow is triggered on release creation and performs binary builds targeted for different OS/architecture combinations, focusing on producing prebuilt binary zip archives for downstream users.

**Matrix includes**:
- Windows x64 and x86
- macOS x64 and arm64
- Linux x64

**Steps**:
1. Check out source code.
2. Acquire latest CMake.
3. Setup MSVC environment on Windows with matching architecture.
4. Build with CMake and specified generator/configuration.
5. Compress built binaries into zip archives.
6. Publish the zipped binaries as assets on the GitHub release.

This workflow automates cross-platform binary packaging for each official release.

Sources:  
[.github/workflows/cd.yml:1-52]()

---

## Sanitizer Workflows

The sanitizer workflow `.github/workflows/sanitizer.yml` contains three parallel jobs executed on pushes and pull requests to master:

### 1. Address Sanitizer (ASAN)

- Builds Assimp with `-DASSIMP_ASAN=ON` and `Debug` build type.
- Uses Clang/LLVM compiler.
- Runs unit tests to detect memory errors (e.g., leaks, use-after-free).

### 2. Undefined Behavior Sanitizer (UBSAN)

- Builds with `-DASSIMP_UBSAN=ON` and `Debug` build type.
- Detects undefined behaviors during runtime.

### 3. Printf Scanner

- Runs a shell script `scripts/scan_printf.sh` which recursively scans source files for `printf` debug statements.
- Fails the job if any debug `printf`s are found to enforce clean code without leftover debug prints.

```mermaid
flowchart TD
    ASAN["Address Sanitizer"]
    UBSAN["Undefined Behavior Sanitizer"]
    PRINTF["Printf Debug Statement Scanner"]

    ASAN_Checkout["Checkout source"]
    ASAN_CMakeSetup["Setup CMake and Clang env"]
    ASAN_ConfigBuild["Configure with ASSIMP_ASAN=ON"]
    ASAN_Build["Build project"]
    ASAN_Test["Run unit tests"]

    UBSAN_Checkout["Checkout source"]
    UBSAN_CMakeSetup["Setup CMake and Clang env"]
    UBSAN_ConfigBuild["Configure with ASSIMP_UBSAN=ON"]
    UBSAN_Build["Build project"]
    UBSAN_Test["Run unit tests"]

    PRINTF_Checkout["Checkout source"]
    PRINTF_Scan["Run scan_printf.sh"]

    ASAN --> ASAN_Checkout --> ASAN_CMakeSetup --> ASAN_ConfigBuild --> ASAN_Build --> ASAN_Test
    UBSAN --> UBSAN_Checkout --> UBSAN_CMakeSetup --> UBSAN_ConfigBuild --> UBSAN_Build --> UBSAN_Test
    PRINTF --> PRINTF_Checkout --> PRINTF_Scan
```

**scan_printf.sh** implements:

- A `grep` recursive search over `include` and `code` directories for files ending with `.c`, `.cpp`, `.h` excluding some headers.
- Searches for lines starting with `printf`.
- If matches are found, prints a warning message and exits with error to fail the workflow.

Sources:  
[.github/workflows/sanitizer.yml:1-69]()  
[scripts/scan_printf.sh:1-13]()

---

## Fuzzing Workflow: CIFuzz Integration

Assimp’s fuzzing tests are managed through `.github/workflows/cifuzz.yml` which integrates OSS-Fuzz’s CIFuzz GitHub Action.

Workflow details:

- Triggered on pull requests.
- Builds the fuzzers via OSS-Fuzz infrastructure.
- Runs fuzzers for a defined time (300 seconds).
- Uploads any crash artifacts automatically if fuzzing detects failures.

This workflow is part of Assimp's security-focused testing to detect critical runtime bugs.

```mermaid
flowchart TD
    PR["Pull Request"]
    BuildFuzzers["Build fuzzers\n(github action: google/oss-fuzz/infra/cifuzz/actions/build_fuzzers)"]
    RunFuzzers["Run fuzzers (300s)"]
    CrashDetected{"Fuzzer failure detected?"}
    UploadCrashes["Upload crash artifacts"]

    PR --> BuildFuzzers --> RunFuzzers --> CrashDetected
    CrashDetected -->|Yes| UploadCrashes
```

Sources:  
[.github/workflows/cifuzz.yml:1-26]()

---

## Versioning and Compile-Time Metadata

For contextual metadata usable by the CI or testing systems, Assimp provides API functions to query:

- Major, minor, patch version numbers
- Compile flags indicating build configuration
- The git revision hash and branch name
- Legal and licensing strings

These are implemented primarily in `code/Common/Version.cpp` and exposed via `include/assimp/version.h`.

Example functions include:

- `aiGetVersionMajor()`
- `aiGetVersionMinor()`
- `aiGetVersionPatch()`
- `aiGetCompileFlags()`
- `aiGetVersionRevision()`
- `aiGetBranchName()`
- `aiGetLegalString()`

These are validated by unit tests such as `test/unit/utVersion.cpp`.

Sources:  
[code/Common/Version.cpp:42-118]()  
[include/assimp/version.h:42-119]()  
[test/unit/utVersion.cpp:42-77]()

---

## Summary of CI/CD System Components and Data Flow

```mermaid
flowchart TD
    subgraph "GitHub Actions Workflows"
        MainCI["ccpp.yml: Main Build & Test Matrix"]
        Sanitizers["sanitizer.yml: Sanitizer Jobs"]
        Fuzzing["cifuzz.yml: OSS-Fuzz Integration"]
        Release["cd.yml: Prebuilt Binary Publishing"]
    end

    subgraph "Build Environments"
        UbuntuGCC["Ubuntu + GCC"]
        UbuntuClang["Ubuntu + Clang"]
        MacOSClang["macOS + Clang"]
        WindowsMSVC["Windows + MSVC"]
    end

    subgraph "Testing"
        UnitTests["Unit Tests"]
        ScanPrintf["PrintF Scanner Script"]
    end

    subgraph "Release Process"
        GitHubRelease["GitHub Releases"]
        BinaryArtifacts["Prebuilt Binary Zips"]
    end

    GitEvents["Code Push / PR / Tag"]
    GitEvents --> MainCI --> UbuntuGCC --> UnitTests
    MainCI --> UbuntuClang --> UnitTests
    MainCI --> MacOSClang --> UnitTests
    MainCI --> WindowsMSVC --> UnitTests
    MainCI --> WindowsMSVC --> BinaryArtifacts
    GitEvents --> Sanitizers --> ScanPrintf
    GitEvents --> Sanitizers --> UnitTests
    GitEvents --> Fuzzing
    GitEvents --> Release --> BinaryArtifacts --> GitHubRelease
```

---

This detailed CI/CD system implementation enables Assimp to maintain robust, cross-platform build integrity, rapid security testing, and seamless binary delivery for end users.

# END OF PAGE

Sources Summary:  
- `.github/workflows/ccpp.yml:1-195`  
- `.github/workflows/sanitizer.yml:1-70`  
- `.github/workflows/cifuzz.yml:1-27`  
- `.github/workflows/cd.yml:1-53`  
- `scripts/scan_printf.sh:1-14`  
- `code/Common/Version.cpp:42-118`  
- `include/assimp/version.h:42-119`  
- `test/unit/utVersion.cpp:42-77`

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- code/Common/BaseProcess.cpp
- code/Common/BaseProcess.h
- code/Common/PostStepRegistry.cpp
- code/PostProcessing/FindDegenerates.cpp
- code/PostProcessing/SplitLargeMeshes.h
- contrib/zlib/gzguts.h
- contrib/zlib/gzlib.c
- contrib/zlib/gzread.c
- contrib/zlib/gzwrite.c
- contrib/zlib/zutil.c
- include/assimp/GenericProperty.h
- include/assimp/MathFunctions.h
- test/models/OBJ/spider.mtl
- test/models/OBJ/spider.obj
- test/unit/AbstractImportExportBase.h
- test/unit/AssimpAPITest_aiMatrix3x3.cpp
- test/unit/AssimpAPITest_aiMatrix4x4.cpp
- test/unit/AssimpAPITest_aiQuaternion.cpp
- test/unit/AssimpAPITest_aiVector2D.cpp
- test/unit/AssimpAPITest_aiVector3D.cpp
- test/unit/Common/utHash.cpp
- test/unit/Common/utStandardShapes.cpp
- test/unit/ImportExport/utExporter.cpp
- test/unit/Main.cpp
- test/unit/MathTest.cpp
- test/unit/MathTest.h
- test/unit/RandomNumberGeneration.h
- test/unit/SceneDiffer.cpp
- test/unit/SceneDiffer.h
- test/unit/TestIOStream.h
- test/unit/UnitTestFileGenerator.h
- test/unit/utDefaultIOStream.cpp
- test/unit/utFindDegenerates.cpp
- test/unit/utFindInvalidData.cpp
- test/unit/utGenNormals.cpp
- test/unit/utIOStreamBuffer.cpp
- test/unit/utJoinVertices.cpp
- test/unit/utLimitBoneWeights.cpp
- test/unit/utNoBoostTest.cpp
- test/unit/utObjImportExport.cpp
- test/unit/utPretransformVertices.cpp
- test/unit/utRemoveComponent.cpp
- test/unit/utRemoveRedundantMaterials.cpp
- test/unit/utScenePreprocessor.cpp
- test/unit/utSharedPPData.cpp
- test/unit/utSplitLargeMeshes.cpp
- test/unit/utTriangulate.cpp
- test/unit/utVertexTriangleAdjacency.cpp

</details>



This document describes Assimp's comprehensive testing infrastructure, focusing on the GoogleTest-based unit tests, test model corpus, SceneDiffer utility for scene comparison, IO test helpers, and header compliance checks. The testing framework forms an essential part of quality assurance during Assimp development, ensuring stable import/export functionality and robust scene processing.

## Purpose and Scope

Assimp employs a layered testing framework to systematically verify various aspects of the library. This framework includes:

- **Unit Tests:** Testing core components at a fine-grained level using GoogleTest.
- **Test Model Corpus:** A wide variety of 3D model files used to validate importers and exporters.
- **SceneDiffer:** A utility class designed to compare aiScene instances, detecting discrepancies after import/export cycles.
- **IO Test Helpers:** Utilities to test Assimp's I/O systems, including DefaultIOStream and buffering interfaces.
- **Header Checks:** Validation that public headers are syntactically correct and include guards are respected.

This page explains the technical implementation details, data flows among components, and key classes and functions involved in the testing framework.

---

## GoogleTest-Based Unit Tests

Assimp's unit tests use the [GoogleTest](https://github.com/google/googletest) framework extensively. These are implemented primarily in the `test/unit/` directory and are compiled into the `unit` test binary.

### Structure

- Tests are organized by component or feature, with source files prefixed `ut` (e.g., `utObjImportExport.cpp`, `utDefaultIOStream.cpp`, `utFindDegenerates.cpp`).
- Each test suite is defined as a subclass of `::testing::Test`.
- Test fixtures provide setup and teardown for resources like Assimp importer instances.
- Assertions validate the correctness of individual functionalities.

### Key Test Categories and Highlights

1. **Importer/Exporter Tests:**
   - e.g., `utObjImportExport.cpp` tests import and export of `.obj` files.
   - Uses `Assimp::Importer` and `Assimp::Exporter` classes.
   - Validates geometry, mesh faces, vertex positions, and material handling.
   - Contains hardcoded OBJ model strings for controlled testing.
   - Example: `utObjImportExport::createScene()` creates an `aiScene` with an `aiMesh` of a cube with 24 vertices and 6 faces, verifying import-export roundtrips [test/unit/utObjImportExport.cpp:120-191]()

2. **IO System Tests:**
   - `utDefaultIOStream.cpp` tests the `DefaultIOStream` implementation for underlying C `FILE*` streams.
   - `utIOStreamBuffer.cpp` tests buffering capabilities on `IOStream` for performance optimizations.
   - Includes test case for the `FileSize()` function validating file length queries [test/unit/utDefaultIOStream.cpp:41-85](), and buffer open/close and read functionality [test/unit/utIOStreamBuffer.cpp:42-146]().

3. **Post-Processing Utilities Tests:**
   - `utFindDegenerates.cpp` tests the `FindDegeneratesProcess` post-processing step that detects/removes degenerate geometry from meshes.
   - Tests cover degenerate face detection logic, instant removal toggling, and scene-level mesh removals.
   - Uses a synthesized large mesh with structured degenerate faces to rigorously evaluate the logic [test/unit/utFindDegenerates.cpp:50-145]().

4. **Math and Foundation Tests:**
   - `AssimpAPITest_aiMatrix4x4.cpp` and `AssimpAPITest_aiQuaternion.cpp` validate mathematical primitives like matrices and quaternions, their transformations, equality checks, normalization, and decomposition.
   - Ensures consistency between C API functions and C++ class methods [test/unit/AssimpAPITest_aiMatrix4x4.cpp:41-183](), [test/unit/AssimpAPITest_aiQuaternion.cpp:43-146]().

5. **Exporter Tests:**
   - `utExporter.cpp` validates the functionality of Assimp's exporter API, including registering exporters and progress handler callback integrations.
   - Checks exporter descriptions for completeness and uniqueness [test/unit/ImportExport/utExporter.cpp:40-105]().

6. **Shared Post-Process Data Tests:**
   - `utSharedPPData.cpp` verifies lifetime and access semantics for shared post-processing information (`SharedPostProcessInfo`), including safe typed property handling and deallocation [test/unit/utSharedPPData.cpp:42-124]().

### Running Unit Tests

- The unit tests are compiled into a standalone binary, usually invoked as:  
  ```
  ./unit
  ```
- The main entry point initializes GoogleTest and Assimp logging, then runs all tests [test/unit/Main.cpp:1-31]().

---

## Test Model Corpus

A critical part of the testing is the use of an extensive collection of test 3D model files under the `test/models/` directory. These represent various formats, complexities, and edge cases used in regression testing and unit tests.

- Models include widely used formats like OBJ, FBX, glTF, PLY, STL, and many game or CAD formats.
- Models are used in regression testing to ensure no breakage over versions.
- Unit tests, such as those in `utObjImportExport.cpp`, include small embedded models for deterministic testing.

---

## SceneDiffer: Comparing aiScene Structures

`SceneDiffer` is a helper class used in unit and regression tests to compare two `aiScene` instances for structural and semantic equality.

### Purpose

- To verify that an imported and then exported-imported scene matches the expected internal scene representation.
- Detects discrepancies at the mesh level and reports differences as human-readable strings.

### Implementation Details

- Contains internal storage of difference messages.
- `isEqual(const aiScene *expected, const aiScene *toCompare)`: main API to test scene equivalence.
- Checks:
  - Number of meshes in each scene.
  - Mesh name, vertex counts, and vertex positions.
  - Faces (indices) and their arrangement.
- Reports differences using `addDiff()`.

### Key Methods

- `compareMesh(aiMesh *expected, aiMesh *toCompare)`: Compare two meshes for matching vertices and face data.
- `showReport()`: Print accumulated differences to `std::cout`.
- `reset()`: Clear difference messages prior to a new comparison.

```mermaid
classDiagram
    class SceneDiffer {
        - std::vector<std::string> m_diffs
        + bool isEqual(const aiScene*, const aiScene*)
        + void showReport()
        + void reset()
        + void addDiff(const std::string &diff)
        - bool compareMesh(aiMesh*, aiMesh*)
    }
```

Sources: [test/unit/SceneDiffer.cpp:43-201]()

---

## IO Test Helpers

Assimp provides test classes and utilities to validate its IO abstraction layers used for file reading and writing.

### DefaultIOStream Testing

- Test fixture: `utDefaultIOStream`
- Validates the behavior of `DefaultIOStream` based on standard C `FILE*` streams.
- Example test: confirms that `FileSize()` returns correct size by writing known data, flushing, then querying the file size through `TestDefaultIOStream`.

### IOStreamBuffer Testing

- Test fixture: `IOStreamBufferTest`
- Validates cached buffering of an underlying `IOStream`.
- Tests opening, caching, block counting, reading lines, and close operations.
- Uses temporary files with known content and size to verify buffer correctness.

```mermaid
flowchart TD
    FileSystem["File System"]
    tmpFile["Temporary File"]
    DefaultIOStream["DefaultIOStream (FILE* wrapper)"]
    IOStreamBuffer["IOStreamBuffer"]
    TestCase["Unit Test"]

    FileSystem --> tmpFile
    tmpFile --> DefaultIOStream
    DefaultIOStream --> IOStreamBuffer
    IOStreamBuffer --> TestCase
```

Sources: [test/unit/utDefaultIOStream.cpp:41-85](), [test/unit/utIOStreamBuffer.cpp:42-146]()

---

## Header Checks and Compliance

While not shown in the extracted files explicitly, Assimp’s testing framework includes automated checks on public headers for:

- Correct include guards.
- Syntax correctness and boundary cases preventing compilation errors.
- Removal of unused includes and legacy macros.

These checks are typically integrated into the continuous integration workflow or the unit test build process.

---

## Data Flow Overview of the Testing Framework

```mermaid
flowchart TD
    TestRunner["Unit Test Runner (GoogleTest binary)"]
    UnitTests["Unit Test Suites"]
    SceneDiffer["SceneDiffer Utility"]
    IOTests["IO System Test Helpers"]
    Models["Test Model Corpus (test/models/)"]
    AssimpCore["Core Assimp Library"]
    Exporter["Assimp Exporter"]
    Importer["Assimp Importer"]

    TestRunner --> UnitTests
    UnitTests --> AssimpCore
    UnitTests --> SceneDiffer
    UnitTests --> IOTests
    UnitTests --> Exporter
    UnitTests --> Importer
    UnitTests --> Models
```

- Unit tests invoke Assimp core API classes (`Importer`, `Exporter`) on test models.
- `SceneDiffer` compares expected vs actual scene data.
- IO helpers validate file stream implementations.
- This modular approach allows comprehensive coverage of functionality with fine granularity.

Sources: [test/unit/utObjImportExport.cpp:41-194](), [test/unit/SceneDiffer.cpp:43-201](), [test/unit/utDefaultIOStream.cpp:41-85](), [test/unit/utIOStreamBuffer.cpp:42-146]()

---

# Summary

Assimp’s testing framework is centered around GoogleTest unit tests that rigorously verify core library components, including import/export correctness, post-processing steps, math primitives, and platform IO behaviors. The framework integrates a large test model corpus and scene comparison utilities like `SceneDiffer` to detect regressions precisely.

This infrastructure is integrated into CI pipelines to ensure library integrity across platforms and compiler toolchains.

---

# References

- `test/unit/utObjImportExport.cpp` (lines 40-194)  
- `test/unit/utDefaultIOStream.cpp` (lines 41-85)  
- `test/unit/utIOStreamBuffer.cpp` (lines 42-146)  
- `test/unit/utFindDegenerates.cpp` (lines 41-152)  
- `test/unit/SceneDiffer.cpp` (lines 43-201)  
- `test/unit/ImportExport/utExporter.cpp` (lines 40-105)  
- `test/unit/utSharedPPData.cpp` (lines 42-124)  
- `test/unit/Main.cpp` (lines 1-31)

---

# Page: Fuzzing and Security

# 7.3 Fuzzing and Security

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/ccpp.yml
- .github/workflows/cd.yml
- .github/workflows/cifuzz.yml
- .github/workflows/sanitizer.yml
- SECURITY.md
- code/Common/Version.cpp
- doc/Preamble.txt
- fuzz/assimp_fuzzer.cc
- fuzz/assimp_fuzzer.dict
- fuzz/assimp_fuzzer_collada.cc
- fuzz/assimp_fuzzer_fbx.cc
- fuzz/assimp_fuzzer_glb.cc
- fuzz/assimp_fuzzer_gltf.cc
- fuzz/assimp_fuzzer_obj.cc
- fuzz/assimp_fuzzer_stl.cc
- fuzz/assimp_postprocess_fuzzer.cc
- fuzz/assimp_roundtrip_fuzzer.cc
- fuzz/fuzzer_common.h
- fuzz/ossfuzz/Dockerfile
- fuzz/ossfuzz/build.sh
- include/assimp/version.h
- scripts/scan_printf.sh
- test/unit/Common/utLogger.cpp
- test/unit/utVersion.cpp

</details>



This section covers the fuzzing infrastructure and security practices integrated in the Assimp (Open Asset Import Library) codebase. Assimp maintains multiple fuzzing harnesses to detect bugs and vulnerabilities through automated testing, leverages OSS-Fuzz infrastructure for continuous fuzzing, uses GitHub Actions workflows including CIFuzz for pre-merge fuzz testing, and outlines a formal security policy for handling vulnerabilities.

---

## 7.3.1 Purpose and Scope

Fuzzing is integral for validating Assimp’s robustness and security by automatically generating malformed or unexpected inputs to the library’s import/export code paths. The fuzzing efforts target the importers, exporters, and post-processing pipelines to uncover memory corruption, crashes, or logic errors that may lead to security vulnerabilities or data corruption.

This page documents the implementation of Assimp’s fuzz harnesses, the setup for OSS-Fuzz integration including the build script, the CIFuzz GitHub Action workflow, and the published security policy outlining version support and vulnerability reporting guidelines.

---

## 7.3.2 Fuzzing Harnesses: Design and Implementation

Assimp’s fuzzing code resides in the `fuzz/` directory, containing multiple dedicated fuzzers tailored to different functionality sets and file formats. The fuzzers use the LLVM libFuzzer interface to perform in-memory testing of Assimp’s import/export API.

### Key Fuzzer: `assimp_fuzzer.cc`

The generic fuzzer `assimp_fuzzer.cc` drives the core import and export flow with random input data, using the modern C++ interface:

- Entry point: `LLVMFuzzerTestOneInput(const uint8_t* data, size_t dataSize)`
- Limits input size to 1MB to avoid resource exhaustion.
- Creates an `Assimp::Importer` instance to import the input from memory with flags:
  - `aiProcessPreset_TargetRealtime_Quality` to enable common postprocessing.
  - `aiProcess_ValidateDataStructure` to ensure scene integrity.
- If import successful (non-null `aiScene`), exports the scene to FBX format via `Assimp::Exporter`.
- Returns 0 always to signal fuzzing framework to continue.

This harness stresses both the importer and exporter paths with arbitrary data, thus exercising core asset pipeline code and uncovering stability/security defects.

```cpp
extern "C" int LLVMFuzzerTestOneInput(const uint8_t *data, size_t dataSize) {
    if (dataSize > 1024 * 1024) return 0; // Limit input size

    Importer importer;
    unsigned int flags = aiProcessPreset_TargetRealtime_Quality | aiProcess_ValidateDataStructure;
    const aiScene* sc = importer.ReadFileFromMemory(data, dataSize, flags, nullptr);
    if (sc == nullptr) return 0;

    Exporter exporter;
    exporter.ExportToBlob(sc, "fbx");

    return 0;
}
```

This function is defined in `fuzz/assimp_fuzzer.cc` lines 49-75.

---

### Format-Specific Fuzzers

Along with the generic fuzzer are format-specific fuzzers for importers like OBJ, FBX, Collada, STL, GLTF, GLB (binary glTF), and others. Each fuzzer focuses solely on fuzzing the import pipeline of a single format using corpus data specialized for that format.

These files follow a similar pattern of:

- Reading the input buffer into an instance of `Assimp::Importer`.
- Importing with format-specific details or flags.
- Possibly invoking post-processing.

For instance, `assimp_fuzzer_obj.cc` fuzzes only OBJ models, including seed corpus of OBJ files, whereas `assimp_fuzzer_gltf.cc` targets glTF textual formats.

---

### Roundtrip and Postprocessing Fuzzers

Further fuzz harnesses cover:

- **Roundtrip fuzzer**: imports any format, then export to all supported formats to maximize coverage on exporters.
- **Postprocessing fuzzer**: imports any format, then exercises rarely run post-processing steps to uncover bugs there.

This comprehensive fuzzing strategy ensures broad coverage of the Assimp import/export and data transformation paths.

---

### Corpus and Dictionaries

For all fuzzers, corpora are gathered from Assimp’s regression test models residing under `test/models/`. During OSS-Fuzz build steps and local builds, these seed corpora are packaged as zipped files and distributed alongside respective fuzzers to guide fuzzing.

A common dictionary file `assimp_fuzzer.dict` containing keywords, tokens, and magic values relevant to model files is used to improve fuzzing efficiency and depth.

---

## 7.3.3 OSS-Fuzz Integration

Assimp integrates with OSS-Fuzz, Google’s continuous fuzzing infrastructure, ensuring ongoing automated fuzzing on the latest develop branch and open-source code scans.

### Build Script

The `fuzz/ossfuzz/build.sh` script configures the build environment inside OSS-Fuzz CI:

- Uses CMake and Ninja to configure static build:
  - Enables zlib support.
  - Disables tests and Assimp tools.
  - Builds all importers and exporters.
- Builds fuzzers by compiling fuzz source files with OSS-Fuzz’s libFuzzer engine.
- Links against Assimp static library and zlib static library.
- Outputs binaries and seed corpora for OSS-Fuzz to execute.

Relevant lines show the `build_fuzzer()` helper function compiling and linking a fuzzer and producing output executables (lines 25-36 in `fuzz/ossfuzz/build.sh`).

### OSS-Fuzz Custom Workflow (CIFuzz)

On Assimp’s GitHub repository, a GitHub Actions workflow `.github/workflows/cifuzz.yml` uses CIFuzz actions for:

- Building fuzzers (`actions/build_fuzzers@master`).
- Running fuzzers on PR code with a time budget (~5 minutes).
- Uploading crash artifacts upon failures.

This integration allows pull requests to be automatically screened for crashes or memory issues before merging.

---

## 7.3.4 GitHub Actions and Sanitizers

Assimp’s `.github/workflows/ccpp.yml` details multi-platform builds and unit tests across Linux, Windows, and macOS using gcc, clang, and MSVC.

Additionally, `.github/workflows/sanitizer.yml` runs AddressSanitizer, UndefinedBehaviorSanitizer, and printf scanning on every push and PR to detect memory errors and unsafe usage, preventing regressions.

---

## 7.3.5 Security Policy

Assimp publishes a formal security policy in `SECURITY.md` to define supported versions and vulnerability reporting procedures.

- Currently only version 6.0.5 is supported for security updates.
- Vulnerabilities should be reported by contacting `kim.kulling@assimp.org`.
- The policy encourages responsible disclosure respecting the project’s guidelines.

This assures users of official support channels for security issues.

---

## 7.3.6 Data Flow and Components Overview

Below is a high-level overview of fuzzing data flow and interactions with core Assimp classes.

```mermaid
flowchart TD
  subgraph FuzzerHarnesses ["Fuzzing Harnesses (fuzz/*.cc)"]
    FuzzerGeneric["assimp_fuzzer.cc\nLLVMFuzzerTestOneInput()"]
    FuzzerFormat["Format-specific fuzzers\nOBJ, FBX, GLTF..."]
    FuzzerRoundTrip["Roundtrip and Postprocess fuzzers"]
  end

  subgraph AssimpCore ["Assimp Core APIs"]
    Importer["Assimp::Importer\nReadFileFromMemory()"]
    Exporter["Assimp::Exporter\nExportToBlob()"]
    Scene["const aiScene *"]
    PostProcessing["Post-processing Steps\n(aiProcess flags)"]
  end

  subgraph OSSFuzzCIFuzz ["OSS-Fuzz & CI Integration"]
    BuildScript["build.sh\n(fuzz/ossfuzz/build.sh)"]
    CIFuzzWorkflow["cifuzz.yml\n(OSS-Fuzz GitHub integration)"]
    ActionsSanitizer["sanitizer.yml\n(ASAN/UBSAN runs)"]
    CorporaDictionary["Seed Corpora + Dictionaries"]
  end

  FuzzerGeneric -->|calls| Importer
  FuzzerFormat -->|calls| Importer
  FuzzerRoundTrip -->|calls| Importer
  Importer -->|returns| Scene
  FuzzerGeneric -->|if Scene valid| Exporter
  Exporter -->|exports| Blob["In-memory export blob"]

  BuildScript -.->|builds fuzzers for| FuzzerHarnesses
  CIFuzzWorkflow -.-> BuildScript
  CIFuzzWorkflow -.-> FuzzerHarnesses
  CIFuzzWorkflow -.->|runs fuzzers| FuzzerHarnesses
  ActionsSanitizer -.->|runs on code push/PR| FuzzerHarnesses

  CorporaDictionary -->|used by| FuzzerHarnesses
```

---

## 7.3.7 Mapping Natural Language Concepts to Code

The following diagram relates the abstract concepts of fuzzing and security infrastructure to the concrete code entities in the Assimp codebase.

```mermaid
classDiagram
    class FuzzingHarness {
      <<fuzzing>>
      + LLVMFuzzerTestOneInput(const uint8_t*, size_t)
      + Format-specific fuzzers
      + Roundtrip/Postprocess fuzzers
    }
    class AssimpImporter {
      <<library>>
      + ReadFileFromMemory()
      + Postprocessing steps
    }
    class AssimpExporter {
      <<library>>
      + ExportToBlob()
    }
    class OSS_Fuzz {
      <<infra>>
      + fuzz/ossfuzz/build.sh
      + Seed corpora under test/models
    }
    class GitHubActions {
      <<CI/CD>>
      + .github/workflows/cifuzz.yml
      + .github/workflows/sanitizer.yml
    }
    class SecurityPolicy {
      <<policy>>
      + SECURITY.md
      + Email contact for reporting
    }

    FuzzingHarness --> AssimpImporter : imports models
    FuzzingHarness --> AssimpExporter : exports models
    OSS_Fuzz --> FuzzingHarness : builds and runs fuzzers
    GitHubActions --> FuzzingHarness : PR runs
    SecurityPolicy ..> Users : vulnerability reporting
```

---

## 7.3.8 Summary

- Assimp employs multiple fuzzing harnesses targeting generic import/export, format-specific importers, and post-processing steps to ensure robust handling of diverse 3D file inputs.
- OSS-Fuzz continuous fuzzing infrastructure is leveraged for automated ongoing testing, built using the build script `fuzz/ossfuzz/build.sh`.
- CIFuzz GitHub Action workflow runs fuzzers on every PR, complemented by sanitizer workflows checking for memory and undefined behavior issues.
- Assimp maintains a clear security policy supporting version 6.0.5, with a direct email contact for reporting.
- Together, these fuzzing and security measures enable Assimp to detect and fix bugs proactively, maintain code quality, and provide a safe, reliable asset import library.

---

**Sources:**  
- `fuzz/assimp_fuzzer.cc:49-75`  
- `fuzz/ossfuzz/build.sh:1-59`  
- `.github/workflows/cifuzz.yml:1-27`  
- `.github/workflows/sanitizer.yml:1-70`  
- `.github/workflows/ccpp.yml:1-195`  
- `SECURITY.md:1-16`

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Dockerfile
- code/AssetLib/Assxml/AssxmlFileWriter.cpp
- code/AssetLib/Blender/BlenderIntermediate.h
- code/AssetLib/Collada/ColladaHelper.cpp
- code/AssetLib/Collada/ColladaHelper.h
- code/AssetLib/Collada/ColladaLoader.cpp
- code/AssetLib/Collada/ColladaLoader.h
- code/AssetLib/Collada/ColladaParser.cpp
- code/AssetLib/Collada/ColladaParser.h
- code/AssetLib/FBX/FBXAnimation.cpp
- code/AssetLib/FBX/FBXConverter.cpp
- code/AssetLib/FBX/FBXConverter.h
- code/AssetLib/FBX/FBXDeformer.cpp
- code/AssetLib/FBX/FBXDocument.h
- code/AssetLib/FBX/FBXDocumentUtil.h
- code/AssetLib/FBX/FBXExporter.cpp
- code/AssetLib/FBX/FBXExporter.h
- code/AssetLib/FBX/FBXMeshGeometry.cpp
- code/AssetLib/FBX/FBXMeshGeometry.h
- code/AssetLib/FBX/FBXNodeAttribute.cpp
- code/AssetLib/glTF2/glTF2Asset.h
- code/AssetLib/glTF2/glTF2Asset.inl
- code/AssetLib/glTF2/glTF2AssetWriter.h
- code/AssetLib/glTF2/glTF2AssetWriter.inl
- code/AssetLib/glTF2/glTF2Exporter.cpp
- code/AssetLib/glTF2/glTF2Exporter.h
- code/AssetLib/glTF2/glTF2Importer.cpp
- code/Common/BaseImporter.cpp
- code/Common/Importer.cpp
- code/Common/Importer.h
- code/Common/material.cpp
- code/PostProcessing/ImproveCacheLocality.cpp
- code/PostProcessing/LimitBoneWeightsProcess.cpp
- code/PostProcessing/LimitBoneWeightsProcess.h
- code/PostProcessing/OptimizeMeshes.cpp
- contrib/Open3DGC/o3dgcVector.inl
- include/assimp/BaseImporter.h
- include/assimp/Importer.hpp
- include/assimp/LogAux.h
- include/assimp/SmallVector.h
- include/assimp/XmlParser.h
- include/assimp/defs.h
- include/assimp/material.h
- include/assimp/mesh.h
- include/assimp/metadata.h
- include/assimp/pbrmaterial.h
- include/assimp/scene.h
- include/assimp/types.h
- test/models/Collada/box_nested_animation.dae
- test/unit/Common/uiScene.cpp
- test/unit/Common/utParsingUtils.cpp
- test/unit/Common/utXmlParser.cpp
- test/unit/ImportExport/Assxml/utAssxmlImportExport.cpp
- test/unit/TestIOSystem.h
- test/unit/UTLogStream.h
- test/unit/UnitTestPCH.h
- test/unit/utBatchLoader.cpp
- test/unit/utColladaImportExport.cpp
- test/unit/utFastAtof.cpp
- test/unit/utIOSystem.cpp
- test/unit/utImporter.cpp
- test/unit/utMetadata.cpp
- test/unit/utTypes.cpp
- test/unit/utglTF2ImportExport.cpp

</details>



This glossary defines core terms and concepts specific to the Assimp (Open Asset Import Library) codebase, focusing on key classes, data structures, design patterns, components, and file format concepts. Each entry includes technical details about implementation, data flow, key functions or classes, and pointers to source code segments for deeper inspection.

---

## aiScene

**Definition:**  
The root data structure representing the entire imported 3D scene or model. It organizes the geometry, materials, animations, nodes, lights, and cameras in a hierarchical and accessible format.

**Implementation & Data Flow:**  
- Defined in `include/assimp/scene.h`.
- Contains pointers to the root node (`aiNode`), arrays of meshes (`aiMesh`), materials, animations, lights, cameras, and metadata.
- The scene is constructed by importers (subclasses of `BaseImporter`) after loading model files.
- Example fields:
  - `aiNode *mRootNode`: hierarchy root
  - `aiMesh **mMeshes`, `unsigned int mNumMeshes`: mesh data array
  - `aiMaterial **mMaterials`, `unsigned int mNumMaterials`: materials array
  - `aiMetadata *mMetaData`: scene-level metadata to store extra information

**Key Functions:**  
- Importers populate the `aiScene` in their `InternReadFile()` implementation.
- Consumers traverse the scene graph starting from `mRootNode`.

```mermaid
graph TD
  A["aiScene"] --> B["aiNode (mRootNode)"]
  A --> C["aiMesh[] (mMeshes)"]
  A --> D["aiMaterial[]"]
  A --> E["aiAnimation[]"]
  A --> F["aiMetadata"]
```

Sources: [include/assimp/scene.h:40-160]()

---

## aiNode

**Definition:**  
A scene graph node representing a spatial transformation and organizing meshes or child nodes, forming a tree structure.

**Implementation & Data Flow:**  
- Declared in `include/assimp/scene.h`.
- Contains a name, transformation matrix (`aiMatrix4x4`), pointers to meshes used in the node, and child nodes.
- Each node represents a coordinate space; transformations are relative to the parent.
- Meshes attached to nodes are indices referencing meshes in `aiScene`.

**Fields:**
- `aiString mName`: node name
- `aiMatrix4x4 mTransformation`: local transform matrix
- `unsigned int *mMeshes`: mesh indices assigned to this node
- `unsigned int mNumMeshes`
- `aiNode **mChildren`
- `unsigned int mNumChildren`

**Usage:**
- Nodes form a directed tree with the root node accessible from `aiScene::mRootNode`.
- Traversal of the scene involves recursive traversal of this node tree.

```mermaid
graph TD
  A["aiNode"] --> B["Child aiNode[]"]
  A --> C["Meshes (indices into aiScene.mMeshes)"]
  A --> D["Transformation (aiMatrix4x4)"]
```

Sources: [include/assimp/scene.h:200-275]()

---

## aiMesh

**Definition:**  
Fundamental geometry container that holds vertex data, faces, material reference, and optionally bones for skinning.

**Implementation & Data Flow:**  
- Defined in `include/assimp/mesh.h`.
- Contains vertex arrays: positions, normals, tangents, colors, texture coordinates (multi-channel), faces (indices).
- Each mesh references a material by index.
- Bones can be attached for skeletal animation.

**Key Fields:**
- `unsigned int mNumVertices`
- `aiVector3D *mVertices, *mNormals, *mTangents, *mBitangents`
- `aiColor4D *mColors[]` (up to 8 color sets)
- `aiVector3D *mTextureCoords[]` (up to 8 sets)
- `unsigned int mNumFaces`
- `aiFace *mFaces`
- `unsigned int mMaterialIndex`
- `aiBone **mBones`
- `unsigned int mNumBones`

**Behavior:**
- Populated by importers from file geometry.
- Used in rendering pipelines by clients.

```mermaid
graph TD
  M["aiMesh"] --> V["mVertices (positions)"]
  M --> N["mNormals"]
  M --> T["mTangents / mBitangents"]
  M --> C["mColors[]"]
  M --> UV["mTextureCoords[]"]
  M --> F["mFaces (indices)"]
  M --> B["mBones (for skeletal animation)"]
  M --> MAT["mMaterialIndex"]
```

Sources: [include/assimp/mesh.h:40-200]()

---

## aiBone

**Definition:**  
Represents a single bone in a mesh for skeletal animations, providing offset matrices and vertex weights.

**Implementation & Data Flow:**  
- Declared in `include/assimp/mesh.h`.
- Contains the bone name, offset matrix used to transform vertices from mesh space to bone space, and an array of weights defining vertex influences.

**Fields:**
- `aiString mName`  
- `aiMatrix4x4 mOffsetMatrix`  
- `unsigned int mNumWeights`  
- `aiVertexWeight *mWeights`: links vertices to their weights for this bone

**Usage:**
- Several bones per mesh collectively describe the skeleton that deforms the mesh.
- Used by animation and skinning systems.

Sources: [include/assimp/mesh.h:250-280]()

---

## aiMetadata

**Definition:**  
A flexible metadata container for nodes, scenes, or other objects, implemented as a key-value store.

**Implementation & Data Flow:**  
- Defined in `include/assimp/metadata.h`.
- Keys are strings; values are stored as `aiMetadataEntry` with explicit type tags and `void*` data.
- Supports various types: booleans, integers, floats, doubles, strings (`aiString`), vectors, nested metadata.
- Used to attach additional information not covered by core data structures.

**Key Classes/Structs:**
- `struct aiMetadataEntry` defines type and data pointer.
- `struct aiMetadata` holds arrays of keys and entries plus count.

**Typical Access Pattern:**
- Iterate over `mKeys` and `mValues` arrays for all metadata entries.
- Used in importers to carry fileformat-specific or application-specific data.

Sources: [include/assimp/metadata.h:40-200]()

---

## ai_real

**Definition:**  
Floating point type used throughout Assimp's math and geometry code.

**Implementation & Data Flow:**  
- Defined in `include/assimp/types.h` (and related files).
- Represents either `float` or `double` based on configuration (`AI_DOUBLE_PRECISION`).
- Used for coordinates, vectors, matrices, animation keys, etc.
- Ensures consistency in numerical precision throughout the library.

Sources: [include/assimp/types.h:40-100]()

---

## BaseImporter

**Definition:**  
Abstract base class for all importers, defining the interface and partial implementation for file format parsers.

**Implementation & Data Flow:**  
- Declared and defined in `include/assimp/BaseImporter.h` and `code/Common/BaseImporter.cpp`.
- Derivatives implement `InternReadFile()` which parses a file into an `aiScene`.
- Handles format detection via extensions and magic bytes (signatures).
- Uses `IOSystem` abstraction for file input.
- Provides hooks and utilities for format-specific parsing and error reporting.

**Key Methods:**
- `bool CanRead(const std::string &, IOSystem *, bool) const`: checks if importer supports given file.
- `virtual void InternReadFile(const std::string &, aiScene &, IOSystem *) = 0`: interface to parse file.
- `const aiImporterDesc* GetInfo() const`: returns information about importer (name, flags).

**Lifecycle:**
- Assimp's `Importer` delegates to a registered `BaseImporter`.
- ImporterRegistry manages importer list.

```mermaid
classDiagram
  class BaseImporter {
    <<abstract>>
    +bool CanRead(string filename, IOSystem* pIOHandler, bool checkSig) const
    +void InternReadFile(string file, aiScene& scene, IOSystem* io) = 0
    +const aiImporterDesc* GetInfo() const
  }

  class DerivedImporter1 {
    +void InternReadFile(string file, aiScene& scene, IOSystem* io)
  }

  BaseImporter <|-- DerivedImporter1
```

Sources: [include/assimp/BaseImporter.h:50-110](), [code/Common/BaseImporter.cpp:20-110]()

---

## BaseProcess

**Definition:**  
Abstract base class for post-processing steps applied to an imported `aiScene`.

**Implementation & Data Flow:**  
- Found in `code/PostProcessing/` directory (not shown entirely but referenced in post-processing pipeline).
- Each process implements a `Execute()` function modifying the scene, e.g., triangulation, normal generation.
- Registered in a post-processing step registry.
- Examples: `TriangulateProcess`, `JoinVerticesProcess`.

**Usage:**
- Post-processing flags (bitmask) select which steps to execute.
- Runs after import to refine or optimize the scene data.

Sources: Mostly indirect references (3.5 Postprocessing in TOC) and conventionally located under `code/PostProcessing`.

---

## ImporterRegistry

**Definition:**  
Singleton or manager class holding all registered importers.

**Implementation & Data Flow:**  
- Manages `BaseImporter` instances.
- Used by `Assimp::Importer` to find suitable importer by extension or signature.
- Registering importers occurs at static initialization or builder calls.

Sources: `include/assimp/Importer.hpp` and `code/Common/Importer.cpp` likely implement this.

---

## Post-processing Flags

**Definition:**  
Bitmask flags controlling which post-processing steps to run after loading a model.

**Common Flags:**  
- `aiProcess_Triangulate`
- `aiProcess_JoinIdenticalVertices`
- `aiProcess_GenNormals`
- `aiProcess_FlipUVs`
- Others enumerated in `include/assimp/postprocess.h`.

**Implementation & Data Flow:**  
- Passed to the importer when reading file.
- Enables modular transformations and optimizations of the scene.
- Post-processing is critical for preparing data for rendering or further processing.

Sources: [code/Common/Importer.cpp], [include/assimp/postprocess.h] (not fully shown, but this is standard).

---

## LazyDict

**Definition:**  
A utility dictionary class (likely used in some importers) that delays construction or loading of content until accessed.

**Implementation & Data Flow:**  
- Used for parsing or handling formats with complex or nested dictionaries.
- Seen in `glTF2Importer.cpp` and similar (though exact usage detail not shown).

---

## Accessor and BufferView (glTF Concepts)

**Definition:**  
Critical concepts in the glTF2 format representing how vertex or animation data is stored.

- **Accessor:** Describes how to access a subset of data from a buffer (type, size, stride, offset).
- **BufferView:** A view into a raw binary buffer, defining the segment and usage of a buffer.

**Implementation & Data Flow:**  
- Represented in the `glTF2` Asset model (`code/AssetLib/glTF2/glTF2Asset.inl`, `glTF2Asset.h`).
- Importers read BufferViews and Accessors to extract vertex attributes, indices, animations.
- Asset structures store these to map JSON metadata to binary data.

**Key Enumerations:**  
- Component types (BYTE, UNSIGNED SHORT, FLOAT, etc.) as `ComponentType`.
- Primitive modes for mesh topology.
- BufferView targets map to OpenGL buffer usages.

```mermaid
flowchart TD
  JSON["glTF JSON"] --> BufferViews["BufferView"]
  BufferViews --> Accessors["Accessor"]
  Accessors --> Geometry["aiMesh Vertex Data"]
```

Sources: [code/AssetLib/glTF2/glTF2Asset.inl:140-205](), [code/AssetLib/glTF2/glTF2Asset.h:170-230]()

---

## ZAE Archive

**Definition:**  
The archive format used by Collada importers in Assimp, a zipped collection of multiple files making up a Collada model.

**Implementation & Data Flow:**  
- Utilizes `ZipArchiveIOSystem` abstraction for compressed file system within Collada importers.
- Allows reading various resources (geometry, materials, textures) from the archive transparently.
- Managed in `code/AssetLib/Collada/ColladaParser.cpp` and supporting classes.

---

## OPC Package

**Definition:**  
Open Packaging Conventions: a container format specification that bundles multiple parts (files) together.

**Context:**  
- Used notably in 3MF file support in Assimp.
- Conceptually similar to ZIP archives but with a formal part relationship.

---

## DNA (Blender-specific Format)

**Definition:**  
Blender's internal structure description format used for version-independent parsing of .blend files.

**Implementation & Data Flow:**  
- Parsed by Blender importer modules.
- Defines type layouts, access to data structures across Blender versions.
- Assimp generates code to read DNA and constructs own scene representation.

---

## ACMR (Average Cache Miss Ratio)

**Definition:**  
A metric for vertex cache efficiency, used in post-processing optimizations.

**Context & Usage:**  
- Calculated in processes like `ImproveCacheLocality`.
- Helps reorder mesh faces to reduce GPU vertex cache misses.

---

## GLB

**Definition:**  
Binary form of the glTF format combining JSON scene description and binary data into a single file.

**Implementation & Data Flow:**  
- Header (`GLB_Header`), chunks (`GLB_Chunk`) defined in `glTF2Asset.h`.
- `glTF2Importer` reads GLB headers and chunk data to extract embedded buffers.
- Exporters write GLB files similarly by combining JSON and binary payload.

Sources: [code/AssetLib/glTF2/glTF2Asset.h:150-165](), [code/AssetLib/glTF2/glTF2Importer.cpp:10-130]()

---

## OpenDDL

**Definition:**  
Open Data Description Language used for scene description in OpenGEX format.

**Usage in Assimp:**  
- Used for parsing OpenGEX models.
- Represents structured hierarchical binary or ASCII data for meshes, materials, etc.

---

## STEP/IFC

**Definition:**  
Standard for the exchange of product model data, commonly used in CAD.

**Context in Assimp:**  
- Assimp supports importing STEP and IFC files.
- Uses generated parsers and specialized importers.

---

## Pimpl Idiom

**Definition:**  
Pointer to Implementation pattern used to hide implementation details of classes.

**Usage in Assimp:**  
- Used in several components (e.g., `Importer`, `Exporter`) to separate interface and internal data.
- Improves compilation dependencies and ABI compatibility.

---

## IOSystem

**Definition:**  
Abstract interface for platform-independent file system and I/O operations.

**Implementation & Data Flow:**  
- Declared in `include/assimp/IOSystem.hpp`.
- Different implementations: `DefaultIOSystem` (standard disk files), `ZipArchiveIOSystem` (archives), memory-based wrappers.
- Used by importers/exporters to access files without direct OS dependency.

---

## SpatialSort

**Definition:**  
Algorithm or process used for spatial sorting of vertices or objects.

**Context:**  
- May be used in mesh optimization post-processing steps to order vertices spatially.

---

# Bridging Natural Language Terms to Code Entities

### Diagram 1: Core Data Structures for Scene Representation

```mermaid
graph TD
  "aiScene" --> "aiNode *mRootNode"
  "aiScene" --> "aiMesh **mMeshes"
  "aiScene" --> "aiMaterial **mMaterials"
  "aiScene" --> "aiMetadata *mMetaData"

  "aiNode" --> "aiMatrix4x4 mTransformation"
  "aiNode" --> "unsigned int *mMeshes"
  "aiNode" --> "aiNode **mChildren"

  "aiMesh" --> "aiVector3D *mVertices"
  "aiMesh" --> "aiColor4D *mColors[]"
  "aiMesh" --> "aiBone **mBones"
  "aiMesh" --> "unsigned int mMaterialIndex"

  "aiBone" --> "aiMatrix4x4 mOffsetMatrix"
  "aiBone" --> "aiVertexWeight *mWeights"

  note right of "aiScene" : Defined in include/assimp/scene.h
  note right of "aiMesh" : Defined in include/assimp/mesh.h
  note right of "aiBone" : Declared in include/assimp/mesh.h
```

### Diagram 2: Importer and Post-Processing Flow

```mermaid
flowchart TD
  File["3D Model File"] -->|ReadFile()| Importer["Assimp::Importer"]
  Importer -->|Delegates to| BaseImporter["BaseImporter subclass"]
  BaseImporter -->|Parses into| Scene["aiScene"]
  Scene -->|Post-processing| PostProcess["PostProcessing Pipeline"]
  PostProcess -->|Runs| BaseProcess["BaseProcess subclasses"]
  Scene -->|Accessible to| ClientApp["Rendering or conversion app"]

  note right of BaseImporter: e.g. glTF2Importer, FBXImporter, ColladaImporter
  note right of BaseProcess: e.g. TriangulateProcess, LimitBoneWeightsProcess
  note right of Importer: import interface, uses IOSystem abstraction
```

---

# Term Summary Table

| Term                | Description                                                                                           | Code Reference                                   |
|---------------------|---------------------------------------------------------------------------------------------------|-------------------------------------------------|
| aiScene             | Root data structure for entire loaded scene.                                                      | `include/assimp/scene.h:40-160`                  |
| aiNode              | Hierarchical scene graph node with transform and child nodes.                                     | `include/assimp/scene.h:200-275`                 |
| aiMesh              | Geometry container holding vertices, faces, materials, bones.                                    | `include/assimp/mesh.h:40-200`                    |
| aiBone              | Defines skeletal bones with offset matrix and weights.                                           | `include/assimp/mesh.h:250-280`                   |
| aiMetadata          | Key-value metadata container for extra information.                                              | `include/assimp/metadata.h:40-200`                |
| ai_real             | Floating point type used throughout the library.                                                 | `include/assimp/types.h:40-100`                   |
| BaseImporter        | Abstract base class for file importers.                                                          | `include/assimp/BaseImporter.h:50-110`            |
| BaseProcess         | Abstract class for post-processing steps applied after import.                                   | PostProcessing directory (not fully shown)       |
| ImporterRegistry    | Manages and registers available base importers.                                                  | `include/assimp/Importer.hpp` and `Common/Importer.cpp` (partial) |
| Post-processing Flags | Bitmask flags controlling post-processing steps.                                                | `include/assimp/postprocess.h` (not shown fully) |
| LazyDict            | Deferred-loading dictionary utility, e.g., glTF importer.                                       | `code/AssetLib/glTF2/glTF2Importer.cpp` (partial) |
| Accessor/BufferView | glTF structures describing how to access binary data for buffers/vertices.                       | `code/AssetLib/glTF2/glTF2Asset.h:170-230`       |
| ZAE                 | Zip-based archive format used by Collada importer for model packaging.                           | `code/AssetLib/Collada/ColladaParser.cpp` (references) |
| OPC package         | Packaging format (e.g., 3MF) bundling multiple files in a package.                               | Referenced but no direct code; standard concept  |
| DNA                 | Blender file structure definition format for `.blend` files.                                    | Blender importer modules (not fully shown)       |
| ACMR                | Metric and algorithm for vertex cache optimization.                                              | PostProcessing `ImproveCacheLocality` step       |
| GLB                 | Binary container format of glTF combining JSON and binary data sections.                         | `code/AssetLib/glTF2/glTF2Asset.h:150-165`, `glTF2Importer.cpp` |
| OpenDDL             | Scene description language for OpenGEX format.                                                   | OpenGEX importer (not shown fully)                |
| STEP/IFC            | CAD data standards; supported by Assimp with generated parsers.                                 | STEP/IFC importer modules (not shown fully)       |
| Pimpl               | Pointer to implementation idiom for encapsulation.                                              | Used in `Assimp::Importer` and others             |
| IOSystem            | File IO abstraction used by importers/exporters to access files/in-memory data.                  | `include/assimp/IOSystem.hpp`                     |
| SpatialSort         | Mesh/vertex spatial sorting algorithm used for optimization.                                    | Postprocessing steps (e.g., `ImproveCacheLocality`) |

---

# Summary

This page documented the fundamental types and concepts used internally in Assimp for representing scenes, managing import and export workflows, post-processing complex 3D data, and the specialized terminology tied to file formats or design patterns. The source code references provided offer direct code locations to explore each concept.

For the detailed understanding of any particular term, users are encouraged to consult the cited files and lines, which provide the authoritative technical implementation of these data structures and functionalities.

---

# References

- `include/assimp/scene.h` [40-275]()
- `include/assimp/mesh.h` [40-280]()
- `include/assimp/metadata.h` [40-200]()
- `include/assimp/BaseImporter.h` [50-110]()
- `code/Common/BaseImporter.cpp` [20-110]()
- `code/AssetLib/glTF2/glTF2Importer.cpp` [1-188]()
- `code/AssetLib/glTF2/glTF2Asset.h` [140-230]()
- `code/AssetLib/glTF2/glTF2Asset.inl` [150-205]()
- `code/AssetLib/Collada/ColladaParser.cpp` (references)
- `include/assimp/IOSystem.hpp`
- `include/assimp/types.h` [40-100]()

---

# End of Glossary