<!-- source: DeepWiki mcp.deepwiki.com · repo assimp/assimp · extra page Game Engine and Model Formats · fetched 2026-11-12 -->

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

