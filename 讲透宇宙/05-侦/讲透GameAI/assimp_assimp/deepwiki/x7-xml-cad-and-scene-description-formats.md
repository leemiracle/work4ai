<!-- source: DeepWiki mcp.deepwiki.com · repo assimp/assimp · extra page XML, CAD and Scene Description Formats · fetched 2026-11-12 -->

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

