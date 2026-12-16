<!-- source: DeepWiki mcp.deepwiki.com · repo mrdoob/three.js · page 5 Asset Pipeline · fetched 2026-11-12 -->

# Asset Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- examples/jsm/exporters/GLTFExporter.js
- examples/jsm/loaders/GLTFLoader.js
- examples/jsm/loaders/TGALoader.js
- examples/misc_exporter_gltf.html
- examples/models/gltf/ShaderBall.glb
- examples/screenshots/misc_exporter_gltf.jpg
- examples/screenshots/webgl_loader_texture_tga.jpg
- src/core/RenderTarget.js
- src/core/UniformsGroup.js
- src/loaders/AnimationLoader.js
- src/loaders/AudioLoader.js
- src/loaders/BufferGeometryLoader.js
- src/loaders/Cache.js
- src/loaders/CompressedTextureLoader.js
- src/loaders/CubeTextureLoader.js
- src/loaders/DataTextureLoader.js
- src/loaders/FileLoader.js
- src/loaders/ImageBitmapLoader.js
- src/loaders/ImageLoader.js
- src/loaders/Loader.js
- src/loaders/LoaderUtils.js
- src/loaders/LoadingManager.js
- src/loaders/MaterialLoader.js
- src/loaders/TextureLoader.js
- src/materials/Material.js
- src/materials/ShaderMaterial.js
- src/renderers/WebGLRenderer.js
- src/renderers/shaders/ShaderLib.js
- src/renderers/webgl/WebGLCapabilities.js
- src/renderers/webgl/WebGLMaterials.js
- src/renderers/webgl/WebGLProgram.js
- src/renderers/webgl/WebGLPrograms.js
- src/renderers/webgl/WebGLState.js
- src/renderers/webgl/WebGLTextures.js
- src/renderers/webgl/WebGLUniformsGroups.js
- src/renderers/webxr/WebXRManager.js
- src/textures/Texture.js
- src/utils.js
- test/unit/src/loaders/LoaderUtils.tests.js
- test/unit/src/loaders/LoadingManager.tests.js

</details>



## Purpose and Scope

The Asset Pipeline system in Three.js manages the loading, parsing, and exporting of 3D assets—handling the conversion between external file formats and Three.js scene graph objects (`Object3D`, `BufferGeometry`, `Material`, `Texture`, etc.) and vice versa. This ecosystem encompasses low-level binary and image fetching, through to interpreting complex formats like glTF, and eventually producing fully functional scenes.

Key components include loaders specialized by asset type and format, an extensible plugin system primarily exposed through the glTF loaders and exporters, and support for scene serialization. This modular design enables flexible asset processing tailored to diverse application needs.

For detailed technical coverage of specific areas, see the child pages:
- [Loader Architecture](#5.1) — Base classes (`Loader`), `LoadingManager` coordination, HTTP/caching (`FileLoader`), image and texture loaders (`ImageLoader`, `TextureLoader`, `ImageBitmapLoader`, `CompressedTextureLoader`), and the layered loading architecture.
- [GLTF Import & Export](#5.2) — Industry standard `GLTFLoader` and `GLTFExporter`, the plugin system for extensions, parsing pipeline, material/texture/animation processing, `DRACOLoader`, `KTX2Loader`, and bidirectional scene conversion.
- [Additional Format Loaders](#5.3) — Support for `FBXLoader`, `OBJLoader`/`MTLLoader`, `EXRLoader`, `STLLoader`, `PLYLoader`, `ColladaLoader`, `3MFLoader`, `SVGLoader`, `LDrawLoader`, `VRMLLoader`, USD loaders, `MaterialXLoader`, `3DMLoader`, Gaussian splat loaders, and format-specific compression support.
- [Scene Serialization & Utilities](#5.4) — `ObjectLoader` for bidirectional scene serialization, exporters (`OBJExporter`, `PLYExporter`, `ColladaExporter`, `DRACOExporter`, `USDZExporter`, `KTX2Exporter`), texture utilities (`ImageUtils`), geometry modifiers, and procedural utilities.

Sources: [src/loaders/Loader.js:8-194]()



---

## Loader Class Hierarchy

All asset loaders extend the abstract base `Loader` class (`src/loaders/Loader.js`), which manages common loading mechanics such as request options, progress callbacks, and integration with the centralized `LoadingManager` [src/loaders/Loader.js:8-194](). This base class sets the stage for format-specific and asset-specific loaders.

### Loader Class Hierarchy Diagram

```mermaid
graph TB
    subgraph "Base Class"
        Loader["Loader<br/>src/loaders/Loader.js"]
    end
    
    subgraph "Scene-Level Loaders"
        GLTFLoader["GLTFLoader<br/>examples/jsm/loaders/GLTFLoader.js"]
    end
    
    subgraph "Primitive-Level Loaders"
        TextureLoader["TextureLoader<br/>src/loaders/TextureLoader.js"]
        ImageLoader["ImageLoader<br/>src/loaders/ImageLoader.js"]
        DataTextureLoader["DataTextureLoader<br/>src/loaders/DataTextureLoader.js"]
        CompressedTextureLoader["CompressedTextureLoader<br/>src/loaders/CompressedTextureLoader.js"]
    end
    
    subgraph "General Utility Loaders"
        FileLoader["FileLoader<br/>src/loaders/FileLoader.js"]
        ImageBitmapLoader["ImageBitmapLoader<br/>src/loaders/ImageBitmapLoader.js"]
    end
    
    Loader --> GLTFLoader
    Loader --> TextureLoader
    Loader --> ImageLoader
    Loader --> DataTextureLoader
    Loader --> CompressedTextureLoader
    Loader --> FileLoader
    Loader --> ImageBitmapLoader
```

Sources: [src/loaders/Loader.js:8-194](), [examples/jsm/loaders/GLTFLoader.js:128-253](), [src/loaders/FileLoader.js:33-272](), [src/loaders/ImageLoader.js:20-165](), [src/loaders/TextureLoader.js:21-71](), [src/loaders/DataTextureLoader.js:17-182](), [src/loaders/ImageBitmapLoader.js:35-223]()


### Base Loader Properties and Responsibilities

The `Loader` base class [src/loaders/Loader.js:15-70]() defines the common interface and shared properties for all loaders:

| Property          | Type         | Description                                                        |
|-------------------|--------------|--------------------------------------------------------------------|
| `manager`         | `LoadingManager` | Manages concurrent loads and progress coordination.              |
| `path`            | `string`     | Base path for loading primary assets.                             |
| `resourcePath`    | `string`     | Base path for associated resources like textures or binaries.    |
| `crossOrigin`     | `string`     | CORS setting for loading assets from external domains.           |
| `requestHeader`   | `Object`     | Custom HTTP headers for requests.                                 |
| `withCredentials` | `boolean`    | Whether requests use credentials such as cookies or auth headers. |

Loaders implement `load()` methods for fetching assets and optionally `parse()` methods for converting the loaded data into Three.js objects. The base class also provides an asynchronous `loadAsync()` method that returns a Promise [src/loaders/Loader.js:91-101]().

For details, see [Loader Architecture](#5.1).

Sources: [src/loaders/Loader.js:15-101]()



---

## Loading Manager and Progress Tracking

The `LoadingManager` class (`src/loaders/LoadingManager.js`) acts as a central hub to orchestrate and monitor multiple simultaneous loading tasks [src/loaders/LoadingManager.js:1-283](). It provides essential support for progress reporting, error handling, URL resolution, request concurrency, cancellable fetch requests via AbortController, and resource caching coordination.

### LoadingManager and Loader Interaction Diagram

```mermaid
graph LR
    LoadingManager["LoadingManager<br/>src/loaders/LoadingManager.js"]
    
    subgraph "Loaders"
        GLTFLoader["GLTFLoader<br/>examples/jsm/loaders/GLTFLoader.js"]
        FileLoader["FileLoader<br/>src/loaders/FileLoader.js"]
        ImageLoader["ImageLoader<br/>src/loaders/ImageLoader.js"]
    end
    
    subgraph "Manager API"
        itemStart["itemStart<br/>src/loaders/LoadingManager.js"]
        itemEnd["itemEnd<br/>src/loaders/LoadingManager.js"]
        itemError["itemError<br/>src/loaders/LoadingManager.js"]
        resolveURL["resolveURL<br/>src/loaders/LoadingManager.js"]
        addHandler["addHandler<br/>src/loaders/LoadingManager.js"]
    end
    
    GLTFLoader -->|"calls"| itemStart
    FileLoader -->|"calls"| itemStart
    ImageLoader -->|"calls"| itemStart
    
    itemStart --> LoadingManager
    itemEnd --> LoadingManager
    itemError --> LoadingManager
    
    GLTFLoader -->|"uses"| resolveURL
    ImageLoader -->|"uses"| resolveURL
    FileLoader -->|"uses"| resolveURL
    
    LoadingManager -->|"dispatches to"| addHandler
```

Sources: [src/loaders/LoadingManager.js:1-283](), [src/loaders/ImageLoader.js:49-49](), [src/loaders/FileLoader.js:84-84](), [src/loaders/FileLoader.js:133-134](), [src/loaders/Loader.js:23-23]()

This manager enables:

- Tracking load start and end events per resource to support progress bars and concurrency metrics via `itemStart` and `itemEnd` [src/loaders/LoadingManager.js:86-132]().
- Error management with `itemError` reporting [src/loaders/LoadingManager.js:140-148]().
- URL processing and rewriting for resource requests (e.g., blob URLs or proxies) through `resolveURL` [src/loaders/LoadingManager.js:157-171]().
- Propagation of abort signals to loaders supporting fetch/AbortController to cancel requests safely [src/loaders/FileLoader.js:133-134]().
- Associating file extensions or URL patterns with specific loaders via `addHandler` mechanisms [src/loaders/LoadingManager.js:230-236]().

For details, see [Loader Architecture](#5.1).

Sources: [src/loaders/LoadingManager.js:1-283](), [src/loaders/FileLoader.js:133-134]()


---

## glTF 2.0 Import System

The `GLTFLoader` (`examples/jsm/loaders/GLTFLoader.js`) is the primary loader for the glTF 2.0 format, widely adopted as the industry standard for efficient delivery of 3D assets [examples/jsm/loaders/GLTFLoader.js:71-125](). It loads either JSON (.gltf) or binary (.glb) containers, supports multiple scenes, and manages external resources such as textures (.png, .jpg) and binary buffers.

### GLTFLoader Workflow Diagram

```mermaid
graph TB
    URL["Asset URL"]
    FileLoader["FileLoader<br/>src/loaders/FileLoader.js"]
    
    subgraph "GLTFLoader Internal"
        Parser["GLTFParser<br/>examples/jsm/loaders/GLTFLoader.js"]
        Extensions["Extensions Plugins"]
        GeometryLoad["loadGeometries<br/>examples/jsm/loaders/GLTFLoader.js"]
        MaterialLoad["loadMaterials<br/>examples/jsm/loaders/GLTFLoader.js"]
        TextureLoad["loadTextures<br/>examples/jsm/loaders/GLTFLoader.js"]
        AnimationLoad["loadAnimations<br/>examples/jsm/loaders/GLTFLoader.js"]
    end
    
    URL --> FileLoader
    FileLoader --> Parser
    Parser --> Extensions
    Extensions --> GeometryLoad
    GeometryLoad --> MaterialLoad
    MaterialLoad --> TextureLoad
    TextureLoad --> AnimationLoad
```

Sources: [examples/jsm/loaders/GLTFLoader.js:128-253](), [src/loaders/FileLoader.js:33-272]()

`GLTFLoader` uses an internal parsing pipeline with extensible plugin support to handle a wide array of official Khronos extensions such as:
- `KHR_draco_mesh_compression` for compressed geometry [examples/jsm/loaders/GLTFLoader.js:85-85](),
- `KHR_texture_basisu` and `KHR_texture_transform` for improved texture handling [examples/jsm/loaders/GLTFLoader.js:100-101](),
- material extensions for clearcoat, transmission, volume, and others [examples/jsm/loaders/GLTFLoader.js:86-97]().

The loader integrates decoders for DRACO (`DRACOLoader`), meshopt, and KTX2 textures for performance and size benefits. Its design supports complete scene reconstruction with lights, cameras, skins, morph targets, and animations from glTF assets.

For details, see [GLTF Import & Export](#5.2).

Sources: [examples/jsm/loaders/GLTFLoader.js:30-253](), [examples/jsm/loaders/GLTFLoader.js:117-123]()


---

## glTF Export System

The complementary `GLTFExporter` (`examples/jsm/exporters/GLTFExporter.js`) converts Three.js scenes or objects back into the glTF 2.0 format, either JSON (.gltf) or binary (.glb) [examples/jsm/exporters/GLTFExporter.js:66-100]().

### GLTFExporter Architecture Diagram

```mermaid
graph TB
    Scene["Scene<br/>src/scenes/Scene.js"]
    GLTFWriter["GLTFWriter<br/>examples/jsm/exporters/GLTFExporter.js"]
    
    subgraph "Plugins"
        LightExt["GLTFLightExtension<br/>examples/jsm/exporters/GLTFExporter.js"]
        MaterialExt["GLTFMaterialsExtension<br/>examples/jsm/exporters/GLTFExporter.js"]
        InstancingExt["GLTFMeshGpuInstancing<br/>examples/jsm/exporters/GLTFExporter.js"]
    end
    
    Scene --> GLTFWriter
    GLTFWriter --> LightExt
    GLTFWriter --> MaterialExt
    GLTFWriter --> InstancingExt
    InstancingExt --> Output["glTF or GLB Output Data"]
```

Sources: [examples/jsm/exporters/GLTFExporter.js:104-205]()

The exporter employs a plugin callback mechanism analogous to the loader [examples/jsm/exporters/GLTFExporter.js:119-225](). It supports many material and lighting extensions as well as GPU instancing [examples/jsm/exporters/GLTFExporter.js:76-92](). Integration with texture utilities (`WebGLTextureUtils` or `WebGPUTextureUtils`) ensures proper exporting of textures, including compressed formats [examples/jsm/exporters/GLTFExporter.js:111-117]().

For usage, the exporter parses scenes or arrays of scenes asynchronously, yielding ready-to-save buffer or JSON output [examples/jsm/exporters/GLTFExporter.js:263-266]().

For details, see [GLTF Import & Export](#5.2) and [Scene Serialization & Utilities](#5.4).

Sources: [examples/jsm/exporters/GLTFExporter.js:104-205]()


---

## Summary of Specialized Loaders and Exporters

Three.js includes a rich set of loaders and exporters targeting different asset types and formats:

| Loader / Exporter          | File Type / Asset                  | Result / Output Type              | Source Reference                           |
|---------------------------|----------------------------------|---------------------------------|--------------------------------------------|
| `FileLoader`              | Any file                         | Raw data (ArrayBuffer, JSON, text) | [src/loaders/FileLoader.js:33-272]()       |
| `ImageLoader`             | Images (.png, .jpg)              | `HTMLImageElement`              | [src/loaders/ImageLoader.js:20-165]()      |
| `TextureLoader`           | Images                          | `Texture`                      | [src/loaders/TextureLoader.js:21-71]()     |
| `DataTextureLoader`       | Binary texture formats (RGBE, EXR, TGA) | `DataTexture`                 | [src/loaders/DataTextureLoader.js:17-182]()|
| `CompressedTextureLoader` | Compressed texture formats (KTX2, DDS, etc.) | `CompressedTexture`        | [src/loaders/CompressedTextureLoader.js:17-28]() |
| `ImageBitmapLoader`       | Images                          | `ImageBitmap`                  | [src/loaders/ImageBitmapLoader.js:35-223]()|
| `MaterialLoader`          | Material JSON                   | `Material`                      | [src/loaders/MaterialLoader.js:39-207]()   |
| `GLTFLoader`              | glTF 2.0 (.gltf, .glb)          | Full scene / Object graph      | [examples/jsm/loaders/GLTFLoader.js:128-253]() |
| `GLTFExporter`            | glTF 2.0 export                 | `.gltf` JSON or `.glb` binary | [examples/jsm/exporters/GLTFExporter.js:104-205]() |

For details on other format-specific loaders and scene serialization utilities, see [Additional Format Loaders](#5.3) and [Scene Serialization & Utilities](#5.4).

Sources: [src/loaders/FileLoader.js:33-272](), [src/loaders/ImageLoader.js:20-165](), [src/loaders/TextureLoader.js:21-71](), [src/loaders/DataTextureLoader.js:17-182](), [src/loaders/CompressedTextureLoader.js:17-28](), [src/loaders/ImageBitmapLoader.js:35-223](), [src/loaders/MaterialLoader.js:39-207](), [examples/jsm/loaders/GLTFLoader.js:128-253](), [examples/jsm/exporters/GLTFExporter.js:104-205]()

---

