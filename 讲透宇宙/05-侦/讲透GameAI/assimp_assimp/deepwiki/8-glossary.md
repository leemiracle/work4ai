<!-- source: DeepWiki mcp.deepwiki.com · repo assimp/assimp · page 8 Glossary · fetched 2026-11-12 -->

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