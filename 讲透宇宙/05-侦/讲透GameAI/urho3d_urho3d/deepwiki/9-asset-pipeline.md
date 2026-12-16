<!-- source: DeepWiki mcp.deepwiki.com · repo urho3d/urho3d · page 9 Asset Pipeline · fetched 2026-11-12 -->

# Asset Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Source/Samples/99_Benchmark/Benchmark03_MoleculeLogic.h
- Source/Samples/99_Benchmark/FpsCounter.h
- Source/Tools/AssetImporter/AssetImporter.cpp
- Source/Tools/OgreImporter/OgreImporter.cpp
- Source/Tools/OgreImporter/OgreImporterUtils.h
- Source/Tools/PackageTool/PackageTool.cpp
- Source/Tools/RampGenerator/RampGenerator.cpp
- Source/Tools/ScriptCompiler/ScriptCompiler.cpp
- Source/Tools/SpritePacker/CMakeLists.txt
- Source/Tools/SpritePacker/SpritePacker.cpp
- Source/Urho3D/AngelScript/Manual_Container.cpp
- Source/Urho3D/AngelScript/ScriptFile.cpp
- Source/Urho3D/AngelScript/ScriptFile.h
- Source/Urho3D/Base/Utils.h
- Source/Urho3D/Core/Main.h
- Source/Urho3D/Core/MiniDump.cpp
- Source/Urho3D/Engine/Application.h
- Source/Urho3D/Engine/WinWrapped.h
- bin/Data/Scripts/Tests.as
- bin/Data/Scripts/Tests/Str/format.as

</details>



This document details Urho3D's asset pipeline, which consists of various command-line tools for importing, processing, and packaging game assets. The pipeline manages the workflow from raw asset files (like FBX models or PNG images) to engine-optimized formats ready for runtime use. For information about runtime resource management, see [Core Engine Architecture](#3).

## Asset Pipeline Overview

The asset pipeline in Urho3D consists of specialized command-line tools that convert various external file formats into engine-specific formats optimized for runtime performance.

```mermaid
flowchart LR
    Raw["Raw Assets"]-->Importers
    Importers-->Processed["Processed Assets"]
    Processed-->PackageTool
    PackageTool-->Package[".pak Files"]
    Processed-->ResourceCache
    Package-->ResourceCache
    ResourceCache-->Engine["Engine Runtime"]
    
    subgraph Importers
        AssetImporter["AssetImporter"]
        OgreImporter["OgreImporter"]
        SpritePacker["SpritePacker"]
        ScriptCompiler["ScriptCompiler"]
        RampGenerator["RampGenerator"]
    end
```

Sources: [Source/Tools/AssetImporter/AssetImporter.cpp](), [Source/Tools/PackageTool/PackageTool.cpp]()

## Asset Importers

Urho3D provides several command-line utilities for converting assets from their original formats into engine-optimized formats.

### AssetImporter

The primary tool for importing 3D models, scenes, and animations from various formats (FBX, Collada, etc.). It uses the Assimp library internally to support a wide range of formats.

**Commands:**
```
AssetImporter <command> <input file> <output file> [options]

Commands:
  model       Output a model
  anim        Output animation(s)
  scene       Output a scene
  node        Output a node and its children (prefab)
  dump        Dump scene node structure. No output file is generated
  lod         Combine several Urho3D models as LOD levels
```

**Key Options:**
- `-b` - Save scene in binary format (default XML)
- `-j` - Save scene in JSON format (default XML)
- `-t` - Generate tangents
- `-na` - Do not output animations
- `-nm` - Do not output materials
- `-nt` - Do not output textures
- `-mb <x>` - Maximum number of bones per submesh (default 64)
- `-s <filter>` - Include non-skinning bones in skeleton

**Example:**
```bash
AssetImporter model character.fbx Data/Models/Character.mdl -t
```

Sources: [Source/Tools/AssetImporter/AssetImporter.cpp:239-298](), [Source/Tools/AssetImporter/AssetImporter.cpp:452-598]()

### OgreImporter

Imports Ogre mesh and skeleton XML files into Urho3D model format.

**Usage:**
```
OgreImporter <input file> <output file> [options]
```

**Example:**
```bash
OgreImporter ninja.mesh.xml Data/Models/Ninja.mdl -t
```

Sources: [Source/Tools/OgreImporter/OgreImporter.cpp:60-128]()

### SpritePacker

Creates optimized sprite sheets from individual images.

**Usage:**
```
SpritePacker -options <input files...> <output png file>
```

**Key Options:**
- `-px` and `-py` - Add padding pixels
- `-trim` - Trim excess transparent space
- `-xml 'path'` - Generate SpriteSheet XML file

**Example:**
```bash
SpritePacker -xml Data/Textures/Sheet.xml Sprites/*.png Data/Textures/Sheet.png
```

Sources: [Source/Tools/SpritePacker/SpritePacker.cpp:87-387]()

### RampGenerator

Creates gradient textures and light ramp textures.

**Usage:**
```
RampGenerator <output png file> <width> <power> [dimensions]
```

**Example:**
```bash
RampGenerator Data/Textures/Ramp.png 256 2.2 1
```

Sources: [Source/Tools/RampGenerator/RampGenerator.cpp:55-158]()

### ScriptCompiler

Compiles AngelScript scripts into bytecode for faster loading and execution.

**Usage:**
```
ScriptCompiler <input file> [resource path for includes] [-nostrip]
```

**Example:**
```bash
ScriptCompiler Scripts/Game.as Data/Scripts/Game.asc
```

Sources: [Source/Tools/ScriptCompiler/ScriptCompiler.cpp:147-166]()

## Asset Import Process

```mermaid
flowchart TD
    Input["External Asset Files"]-->Converters

    subgraph "AssetImporter Process"
        Converters["Assimp Library"]-->Processed["Processed Data"]
        Processed-->ModelExport["Model Export"]
        Processed-->SceneExport["Scene Export"]
        Processed-->AnimExport["Animation Export"]
        Processed-->MaterialExport["Material Export"]
        
        ModelExport-->MDL[".mdl Files"]
        SceneExport-->XML[".xml Files"]
        AnimExport-->ANI[".ani Files"]
        MaterialExport-->MAT[".xml Materials"]
    end

    subgraph "ResourceCache (Runtime)"
        MDL-->|"Model::Load()"|Model["Model Object"]
        XML-->|"XMLFile::Load()"|Scene["Scene Object"]
        ANI-->|"Animation::Load()"|Animation["Animation Object"]
        MAT-->|"Material::Load()"|Material["Material Object"]
    end
```

Sources: [Source/Tools/AssetImporter/AssetImporter.cpp:622-644](), [Source/Tools/AssetImporter/AssetImporter.cpp:966-1025]()

## Asset Packaging

### PackageTool

Creates package files (`.pak`) containing multiple assets for efficient distribution and loading.

**Usage:**
```
# Packing
PackageTool -p<options> <input directory> <output package> [base path]

# Unpacking
PackageTool -u<options> <input package> <output directory>

# Info
PackageTool -<mode> <package name>
```

**Packing Options:**
- `q` - Enable quiet mode
- `c` - Enable LZ4 compression

**Info Modes:**
- `i` - Print package information
- `l` - List files in package
- `L` - Show compression ratio (compressed packages only)

**Example:**
```bash
PackageTool -pqc CoreData CoreData.pak
```

Sources: [Source/Tools/PackageTool/PackageTool.cpp:88-138](), [Source/Tools/PackageTool/PackageTool.cpp:272-287]()

### Package File Format

The package file has a simple structure:

```mermaid
classDiagram
    class "PackageFile" {
        +char[4] id
        +unsigned numFiles
        +unsigned checksum
        +FileEntry[] entries
        +byte[] fileData
    }
    
    class "FileEntry" {
        +String name
        +unsigned offset
        +unsigned size
        +unsigned checksum
    }
    
    "PackageFile" --> "FileEntry" : contains
```

1. **Header**: 
   - Identifier (`UPAK` or `ULZ4` for compressed)
   - Number of files
   - Package checksum

2. **File entries**: For each file:
   - Name (path)
   - Data offset in package
   - Size
   - Checksum

3. **File data**: Either raw or LZ4-compressed blocks

Sources: [Source/Tools/PackageTool/PackageTool.cpp:288-401]()

## Script Asset Processing

Urho3D supports compiling AngelScript files (`.as`) to bytecode (`.asc`) for improved loading performance:

```mermaid
flowchart LR
    AS["Script Source (.as)"]-->SC["ScriptCompiler"]
    SC-->ASC["Bytecode (.asc)"]
    
    subgraph "Runtime Loading"
        AS-->|"ScriptFile::BeginLoad()"|Parser["Script Parsing"]
        ASC-->|"ScriptFile::BeginLoad()"|Deserializer["ByteCode Deserializer"]
        
        Parser-->|"asIScriptModule::Build()"|Module["Script Module"]
        Deserializer-->|"asIScriptModule::LoadByteCode()"|Module
        
        Module-->Execution["Script Execution"]
    end
```

The `ScriptFile` class handles both source and bytecode loading:

1. During `BeginLoad()`:
   - Detects if the file is bytecode (has "ASBC" header)
   - For source files, processes #include directives and adds script sections
   - For bytecode, reads the data into a buffer

2. During `EndLoad()`:
   - For bytecode, deserializes and loads with `LoadByteCode()`
   - For source, compiles with `Build()`

Sources: [Source/Urho3D/AngelScript/ScriptFile.cpp:95-168](), [Source/Tools/ScriptCompiler/ScriptCompiler.cpp:147-166]()

## Asset Pipeline Integration

To integrate the asset pipeline into your project:

### Command-Line Integration

You can create shell scripts or batch files to process your assets:

```bash
#!/bin/bash
# Example asset processing script

# Convert models
AssetImporter model Models/Character.fbx Data/Models/Character.mdl -t

# Pack textures
SpritePacker -xml Data/Textures/UI.xml UI/*.png Data/Textures/UI.png

# Compile scripts
ScriptCompiler Scripts/Main.as Data/Scripts/Main.asc

# Package data
PackageTool -pc Data GameData.pak
```

### Build System Integration

For larger projects, integrate asset processing into your build system (CMake, Make, etc.):

```cmake
# Example CMake rule for model processing
add_custom_command(
    OUTPUT ${CMAKE_BINARY_DIR}/Data/Models/Character.mdl
    COMMAND AssetImporter model ${CMAKE_SOURCE_DIR}/Assets/Models/Character.fbx 
            ${CMAKE_BINARY_DIR}/Data/Models/Character.mdl -t
    DEPENDS ${CMAKE_SOURCE_DIR}/Assets/Models/Character.fbx
    COMMENT "Processing Character model"
)
```

## Best Practices

1. **Organize Assets Logically**
   - Use a consistent directory structure
   - Group related assets together
   - Keep source assets separate from processed assets

2. **Model Preparation**
   - Triangulate meshes in your modeling software
   - Set up proper material assignments
   - Apply textures with correct UV mapping
   - Ensure proper scale and orientation

3. **Texture Optimization**
   - Use power-of-two dimensions when possible
   - Use sprite sheets for UI elements and particles
   - Consider mipmaps for distant textures
   - Use appropriate compression formats

4. **Package Creation**
   - Group related assets in the same package
   - Consider separating frequently updated content
   - Use compression for distribution builds
   - Create separate packages for different resource types

5. **Script Optimization**
   - Compile scripts to bytecode for release builds
   - Use script resource caching
   - Organize scripts into logical modules

Sources: [Source/Tools/AssetImporter/AssetImporter.cpp](), [Source/Tools/PackageTool/PackageTool.cpp]()

## Troubleshooting Common Issues

| Issue | Possible Solution |
|-------|-------------------|
| Missing textures after model import | Make sure textures are in the correct search path or use `-p <path>` to set resource path |
| Incorrect model orientation | Models might need rotation in the source software. Urho3D uses Y-up, Z-forward convention |
| Script compilation errors | Check if you have all the includes accessible in the resource path |
| PackageTool fails to compress | Check if your files are already compressed (e.g., JPG, PNG) as they won't benefit from additional compression |
| Model appears too large/small | Check the unit scale in your modeling software; adjust using transformation in Urho3D if needed |

---

