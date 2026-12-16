<!-- source: DeepWiki mcp.deepwiki.com · repo assimp/assimp · page 3 Core Architecture · fetched 2026-11-12 -->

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

