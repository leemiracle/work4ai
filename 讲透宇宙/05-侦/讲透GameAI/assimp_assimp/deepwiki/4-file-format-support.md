<!-- source: DeepWiki mcp.deepwiki.com · repo assimp/assimp · page 4 File Format Support · fetched 2026-11-12 -->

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

