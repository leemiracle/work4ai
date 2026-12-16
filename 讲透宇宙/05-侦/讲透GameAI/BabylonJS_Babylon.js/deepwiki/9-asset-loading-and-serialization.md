<!-- source: DeepWiki mcp.deepwiki.com · repo BabylonJS/Babylon.js · page 9 Asset Loading and Serialization · fetched 2026-11-12 -->

# Asset Loading and Serialization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- lint-staged.config.mjs
- packages/dev/core/src/Loading/sceneLoader.ts
- packages/dev/core/src/Meshes/abstractMesh.hotSpot.ts
- packages/dev/core/src/Misc/deepMerger.ts
- packages/dev/core/test/unit/FlowGraph/flowGraphPhysicsBlocks.test.ts
- packages/dev/core/test/unit/Loading/sceneLoader.test.ts
- packages/dev/loaders/src/BVH/bvhFileLoader.metadata.ts
- packages/dev/loaders/src/BVH/bvhFileLoader.ts
- packages/dev/loaders/src/BVH/bvhLoader.ts
- packages/dev/loaders/src/BVH/bvhLoadingOptions.ts
- packages/dev/loaders/src/BVH/index.ts
- packages/dev/loaders/src/OBJ/objFileLoader.ts
- packages/dev/loaders/src/STL/stlFileLoader.ts
- packages/dev/loaders/src/dynamic.ts
- packages/dev/loaders/src/glTF/2.0/Extensions/KHR_materials_variants.ts
- packages/dev/loaders/src/glTF/2.0/Extensions/KHR_xmp_json_ld.ts
- packages/dev/loaders/src/glTF/2.0/Extensions/MSFT_lod.ts
- packages/dev/loaders/src/glTF/2.0/glTFLoader.ts
- packages/dev/loaders/src/glTF/glTFFileLoader.ts
- packages/dev/loaders/src/index.ts
- packages/dev/loaders/test/integration/babylon.sceneLoader.test.ts
- packages/dev/loaders/test/integration/testData.ts
- packages/dev/loaders/test/unit/dynamic.test.ts
- packages/public/umd/babylonjs-loaders/src/bvhFileLoader.ts

</details>



This document provides a high-level overview of how Babylon.js handles external asset loading and scene serialization. Leveraging a plugin-based architecture, Babylon.js supports a broad range of file formats for importing 3D assets and provides robust scene export capabilities. This page introduces the core concepts, outlines the architecture, and guides readers to detailed child pages covering loaders and serializers.

## Purpose and Scope

Babylon.js asset loading and serialization subsystem enables:

- **Pluggable loaders**: File format handlers conforming to `ISceneLoaderPluginAsync` or `ISceneLoaderPlugin` interfaces that register with the global `SceneLoader` registry. They manage the full pipeline from raw data loading to scene integration [packages/dev/core/src/Loading/sceneLoader.ts:144-196]().
- **Scene import**: Support for formats including glTF (2.0), SPLAT, OBJ, STL, BVH, USD, and FBX, enabling rich geometry, materials, animations, and more to be loaded [packages/dev/loaders/src/glTF/glTFFileLoader.ts:1-9](), [packages/dev/loaders/src/STL/stlFileLoader.ts:1-11](), [packages/dev/loaders/src/OBJ/objFileLoader.ts:1-9](), [packages/dev/loaders/src/BVH/bvhLoader.ts:1-11]().
- **Asset isolation via `AssetContainer`**: Imported assets can be isolated for separate management before adding to the live scene [packages/dev/core/src/Loading/sceneLoader.ts:9-9]().
- **Scene export**: Through serialization packages, scenes or individual assets can be exported to formats like glTF, USDZ for AR, STL, and OBJ.
- **Extensible glTF system**: Support for vendor-specific extensions such as `MSFT_lod` and `KHR_materials_variants` that extend asset capabilities without breaking compatibility [packages/dev/loaders/src/glTF/2.0/glTFLoader.ts:1-13](), [packages/dev/loaders/src/glTF/2.0/Extensions/MSFT_lod.ts:1-9]().

Sources: [packages/dev/core/src/Loading/sceneLoader.ts:9-196](), [packages/dev/loaders/src/glTF/glTFFileLoader.ts:1-9](), [packages/dev/loaders/src/STL/stlFileLoader.ts:1-11]()

---

## SceneLoader Registry Architecture

At the core of the loading subsystem is the `SceneLoader` class, which maintains a registry of pluggable loaders responsible for handling specific file formats. Each loader plugin implements one of the interfaces `ISceneLoaderPluginAsync` (asynchronous) or `ISceneLoaderPlugin` (synchronous). Plugins are dynamically registered, allowing Babylon.js to support an extensible range of file types [packages/dev/core/src/Loading/sceneLoader.ts:144-196]().

- Plugins are matched based on file extensions.
- Loader plugins provide methods like `importMeshAsync()`, `loadAsync()`, and `loadAssetContainerAsync()` to load assets selectively or as a whole [packages/dev/core/src/Loading/sceneLoader.ts:144-196]().
- Plugins handle raw data fetching, parsing, asset creation, and integration into the scene graph.

### Plugin Registration and Usage Diagram

Diagram Title: "SceneLoader Plugin Registration and Invocation Architecture"

```mermaid
graph TB
    subgraph "Plugin Registration Space"
        GLTFFileLoader["GLTFFileLoader"]
        ISceneLoaderPluginMetadata["ISceneLoaderPluginMetadata"]
        RegisterGLTFFileLoader["RegisterGLTFFileLoader()"]
        
        GLTFFileLoader --> RegisterGLTFFileLoader
        ISceneLoaderPluginMetadata --> RegisterGLTFFileLoader
    end
    
    subgraph "SceneLoader Registry Space"
        SceneLoaderRegistry["SceneLoader._registeredPlugins"]
        ISceneLoaderPluginAsync["ISceneLoaderPluginAsync"]
        
        RegisterGLTFFileLoader --> SceneLoaderRegistry
        SceneLoaderRegistry --> ISceneLoaderPluginAsync
    end
    
    subgraph "Execution Space"
        ImportMeshAsync["SceneLoader.ImportMeshAsync()"]
        _getPluginForExtension["_getPluginForExtension()"]
        createPlugin["createPlugin()"]
        
        ImportMeshAsync --> _getPluginForExtension
        _getPluginForExtension --> createPlugin
        createPlugin --> ISceneLoaderPluginAsync
    end
```

Sources: [packages/dev/core/src/Loading/sceneLoader.ts:144-196](), [packages/dev/loaders/src/glTF/glTFFileLoader.ts:1-9]()

### Plugin Lifecycle Methods Overview

| Method                   | Purpose                                              | Return Type                   |
|--------------------------|------------------------------------------------------|-------------------------------|
| `importMeshAsync()`       | Loads selected meshes and related assets into scene | `Promise<ISceneLoaderAsyncResult>` |
| `loadAsync()`             | Loads entire scene or asset from file                | `Promise<void>`                |
| `loadAssetContainerAsync()` | Loads assets into an isolated container for management | `Promise<AssetContainer>`      |

The result type `ISceneLoaderAsyncResult` includes arrays of imported meshes, particle systems, skeletons, animation groups, transform nodes, geometries, lights, and sprite managers, facilitating fine-grained programmatic control [packages/dev/core/src/Loading/sceneLoader.ts:44-84]().

Sources: [packages/dev/core/src/Loading/sceneLoader.ts:44-84](), [packages/dev/core/src/Loading/sceneLoader.ts:144-196]()

---

## glTF Loader and Extension System

The glTF 2.0 loader (`GLTFFileLoader`) is the primary and most sophisticated loader in Babylon.js, supporting both `.gltf` JSON and `.glb` binary formats. It includes a comprehensive extension system enabling modular support for vendor or domain-specific enhancements without altering core loading logic [packages/dev/loaders/src/glTF/glTFFileLoader.ts:1-9](), [packages/dev/loaders/src/glTF/2.0/glTFLoader.ts:1-13]().

- Automatically registered to the `SceneLoader` registry [packages/dev/loaders/src/glTF/glTFFileLoader.ts:8-9]().
- Supports features like PBR materials, animations, and embedded resources.
- Extensions provide additional capabilities such as Level of Detail (LOD), material variants, and XMP metadata [packages/dev/loaders/src/glTF/2.0/Extensions/MSFT_lod.ts:1-9](), [packages/dev/loaders/src/glTF/2.0/Extensions/KHR_materials_variants.ts:1-9]().

### glTF Loader and Extension Architecture Diagram

Diagram Title: "glTF Loader and Extension Code Hierarchy"

```mermaid
graph LR
    subgraph "Core Loader Space"
        GLTFLoader["glTFLoader"]
        RegisterGLTF2Loader["RegisterGLTF2Loader()"]
        RegisterGLTFFileLoader["RegisterGLTFFileLoader()"]
        
        RegisterGLTF2Loader --> GLTFLoader
        RegisterGLTFFileLoader --> GLTFLoader
    end
    
    subgraph "Extension Plugin Space"
        MSFT_lod["MSFT_lod"]
        KHR_materials_variants["KHR_materials_variants"]
        RegisterMSFT_lod["RegisterMSFT_lod()"]
        RegisterKHR_materials_variants["RegisterKHR_materials_variants()"]
        
        RegisterMSFT_lod --> MSFT_lod
        RegisterKHR_materials_variants --> KHR_materials_variants
    end
    
    GLTFLoader -.manages.-> MSFT_lod
    GLTFLoader -.manages.-> KHR_materials_variants
```

Sources: [packages/dev/loaders/src/glTF/2.0/glTFLoader.ts:1-13](), [packages/dev/loaders/src/glTF/glTFFileLoader.ts:1-9](), [packages/dev/loaders/src/glTF/2.0/Extensions/MSFT_lod.ts:1-9](), [packages/dev/loaders/src/glTF/2.0/Extensions/KHR_materials_variants.ts:1-9]()

### Notable Extensions

- `MSFT_lod`: Implements Level of Detail support, enabling progressive loading and switching between mesh LODs [packages/dev/loaders/src/glTF/2.0/Extensions/MSFT_lod.ts:1-9]().
- `KHR_materials_variants`: Supports multiple material variants on a mesh with runtime variant switching [packages/dev/loaders/src/glTF/2.0/Extensions/KHR_materials_variants.ts:1-9]().

For more on glTF and other file formats, see child page [Scene Loaders and File Formats](#9.1).

Sources: [packages/dev/loaders/src/glTF/2.0/Extensions/MSFT_lod.ts:1-9](), [packages/dev/loaders/src/glTF/2.0/Extensions/KHR_materials_variants.ts:1-9]()

---

## Serializers and Scene Export

Babylon.js supports exporting scene data, meshes, and materials to several file formats through export packages.

- The glTF exporter converts Babylon.js scene elements into the glTF 2.0 format, including full support for PBR materials, textures, and animations.
- USDZ exporter enables the creation of packaged 3D assets for iOS AR applications.
- Support exists for STL and OBJ exports, commonly used for 3D printing and legacy workflows [packages/dev/loaders/src/STL/stlFileLoader.ts:1-11](), [packages/dev/loaders/src/OBJ/objFileLoader.ts:1-9]().

For complete details on exporting workflows and API usage, consult the child page [Serializers and Export](#9.2).

Sources: [packages/dev/loaders/src/STL/stlFileLoader.ts:1-11](), [packages/dev/loaders/src/OBJ/objFileLoader.ts:1-9]()

---

## Asset Loading Flow Overview

The following diagram summarizes the high-level steps when loading assets through the `SceneLoader` API:

Diagram Title: "Asset Loading Execution Flow"

```mermaid
graph TD
    subgraph "Entry Point Space"
        ImportMeshAsync["SceneLoader.ImportMeshAsync()"]
    end
    
    subgraph "Resolution Space"
        _getPluginForExtension["_getPluginForExtension()"]
        createPlugin["createPlugin()"]
        
        ImportMeshAsync --> _getPluginForExtension
        _getPluginForExtension --> createPlugin
    end
    
    subgraph "Data Loading Space"
        loadFile["loadFile()"]
        _FetchAsync["_FetchAsync()"]
        
        createPlugin --> loadFile
        loadFile --> _FetchAsync
    end
    
    subgraph "Parsing Space"
        importMeshAsyncPlugin["plugin.importMeshAsync()"]
        _FetchAsync --> importMeshAsyncPlugin
    end
```

Sources: [packages/dev/core/src/Loading/sceneLoader.ts:25-25](), [packages/dev/core/src/Loading/sceneLoader.ts:144-196]()

---

## Child Pages

For in-depth technical details, please visit the following child pages:

- **[Scene Loaders and File Formats](#9.1)**  
  Detailed documentation on the `SceneLoader` registry system and supported format plugins such as glTF, SPLAT, OBJ, STL, BVH, USD, and FBX. Includes explanations of dynamic plugin registration and the glTF extension system.

- **[Serializers and Export](#9.2)**  
  Comprehensive coverage of scene export, describing the export process to glTF, USDZ, STL, and the Babylon native `.babylon` format.

---

Sources:  
[packages/dev/core/src/Loading/sceneLoader.ts:9-196](), [packages/dev/loaders/src/glTF/glTFFileLoader.ts:1-9](), [packages/dev/loaders/src/STL/stlFileLoader.ts:1-11](), [packages/dev/loaders/src/OBJ/objFileLoader.ts:1-9]()

---

