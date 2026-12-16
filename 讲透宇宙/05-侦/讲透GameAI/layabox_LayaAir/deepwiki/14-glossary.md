<!-- source: DeepWiki mcp.deepwiki.com · repo layabox/LayaAir · page 14 Glossary · fetched 2026-11-12 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/layaAir/Config.ts
- src/layaAir/Config3D.ts
- src/layaAir/ILaya.ts
- src/layaAir/Laya.ts
- src/layaAir/Laya3D.ts
- src/layaAir/UIConfig.ts
- src/layaAir/laya/ModuleDef.ts
- src/layaAir/laya/RenderDriver/RenderModuleData/Design/2D/IRender2DDataHandle.ts
- src/layaAir/laya/RenderDriver/RenderModuleData/Design/2D/IRenderStruct2D.ts
- src/layaAir/laya/RenderDriver/RenderModuleData/RuntimeModuleData/2D/RTRenderStruct2D.ts
- src/layaAir/laya/RenderDriver/RenderModuleData/WebModuleData/2D/Web2DGraphic2DBuffer.ts
- src/layaAir/laya/RenderDriver/RenderModuleData/WebModuleData/2D/Web2DGraphic2DBufferDataView.ts
- src/layaAir/laya/RenderDriver/RenderModuleData/WebModuleData/2D/WebGraphicsBatch.ts
- src/layaAir/laya/RenderDriver/RenderModuleData/WebModuleData/2D/WebRender2DPass.ts
- src/layaAir/laya/RenderDriver/RenderModuleData/WebModuleData/2D/WebRenderDataHandle.ts
- src/layaAir/laya/RenderDriver/RenderModuleData/WebModuleData/2D/WebRenderStruct2D.ts
- src/layaAir/laya/RenderDriver/WebGLDriver/RenderDevice/WebGLUniformBufferDescriptor.ts
- src/layaAir/laya/d3/ModuleDef.ts
- src/layaAir/laya/d3/core/BaseCamera.ts
- src/layaAir/laya/d3/core/Camera.ts
- src/layaAir/laya/d3/core/MeshRenderer.ts
- src/layaAir/laya/d3/core/MeshSprite3D.ts
- src/layaAir/laya/d3/core/RenderableSprite3D.ts
- src/layaAir/laya/d3/core/SimpleSkinnedMeshRenderer.ts
- src/layaAir/laya/d3/core/SimpleSkinnedMeshSprite3D.ts
- src/layaAir/laya/d3/core/SkinnedMeshRenderer.ts
- src/layaAir/laya/d3/core/SkinnedMeshSprite3D.ts
- src/layaAir/laya/d3/core/Sprite3D.ts
- src/layaAir/laya/d3/core/material/PBRStandardMaterial.ts
- src/layaAir/laya/d3/core/render/BaseRender.ts
- src/layaAir/laya/d3/core/scene/Scene3D.ts
- src/layaAir/laya/d3/graphics/renderPath/Cluster.ts
- src/layaAir/laya/d3/loaders/CubemapLoader.ts
- src/layaAir/laya/d3/shader/ShaderInit3D.ts
- src/layaAir/laya/display/Graphics.ts
- src/layaAir/laya/display/Scene2DSpecial/GraphicsRunner.ts
- src/layaAir/laya/display/Sprite.ts
- src/layaAir/laya/display/Stage.ts
- src/layaAir/laya/loaders/ScriptableObjectLoader.ts
- src/layaAir/laya/loaders/TextureLoader.ts
- src/layaAir/laya/net/Loader.ts
- src/layaAir/laya/net/URL.ts
- src/layaAir/laya/renders/Render.ts
- src/layaAir/laya/resource/AssetDb.ts
- src/layaAir/laya/resource/BaseTexture.ts
- src/layaAir/laya/resource/Resource.ts
- src/layaAir/laya/resource/ScriptableObject.ts
- src/layaAir/laya/resource/Texture.ts
- src/layaAir/laya/resource/Texture2D.ts
- src/layaAir/laya/ui/ModuleDef.ts
- src/layaAir/laya/ui2/UIPackage.ts
- src/layaAir/laya/utils/WasmAdapter.ts
- src/layaAir/laya/webgl/submit/SubmitBase.ts
- src/layaAir/platforms/alipay/index.ts

</details>



This page defines codebase-specific terms, jargon, and domain concepts used within the LayaAir engine. It serves as a technical reference for onboarding engineers to understand the relationship between abstract engine concepts and their concrete implementation in the code.

## 1. Core Engine Concepts

### Stage & Sprite
The **Stage** is the root of the 2D display list. A **Sprite** is the fundamental display node, capable of rendering graphics, handling children, and processing transformations.
*   **Stage**: The singleton entry point for the display hierarchy [src/layaAir/laya/display/Stage.ts:36-55]().
*   **Sprite**: Base class for all 2D objects, managing transformations and graphics command streams [src/layaAir/laya/display/Sprite.ts:53-58]().

### Laya & Laya3D
Global entry points for engine initialization and access to core managers like `timer`, `loader`, and `stage`.
*   **Laya**: Static class providing access to `stage`, `timer`, and `loader` [src/layaAir/Laya.ts:39-47]().
*   **Laya3D**: Specialized initializer for 3D systems, including physics and shader initialization [src/layaAir/Laya3D.ts:44-48]().

Sources: [src/layaAir/laya/display/Stage.ts:36-55](), [src/layaAir/laya/display/Sprite.ts:53-58](), [src/layaAir/Laya.ts:39-47](), [src/layaAir/Laya3D.ts:44-48]().

---

## 2. Rendering & Graphics

### Graphics & Commands
2D rendering in LayaAir is command-based. Instead of immediate draw calls, a `Graphics` object stores a stream of drawing commands.
*   **Graphics**: Stores a collection of drawing instructions and vector graphics commands [src/layaAir/laya/display/Graphics.ts:53-59]().
*   **Cmds**: Individual instructions like `DrawImageCmd`, `DrawLineCmd`, or `FillTextCmd` executed during rendering [src/layaAir/laya/display/Graphics.ts:4-26]().

### RenderPass & RenderStruct
The abstraction layer between the scene graph and the low-level render driver.
*   **WebRenderStruct2D**: The driver-level data structure representing a 2D node's render state, including alpha, blend modes, and clipping.
*   **WebRender2DPass**: Orchestrates the culling and sorting of `WebRenderStruct2D` objects into a specific render target [src/layaAir/laya/RenderDriver/RenderModuleData/WebModuleData/2D/WebRender2DPass.ts:108-118]().

### ShaderData & Defines
A container for uniform values and macro definitions passed to shaders.
*   **ShaderData**: Manages uniform data for the render device [src/layaAir/laya/display/Sprite.ts:27-29]().
*   **ShaderDefine**: Represents a boolean macro used for shader permutation. In 3D, these are managed via `Shader3D.getDefineByName` [src/layaAir/laya/d3/core/scene/Scene3D.ts:168-175]().

### Diagram: 2D Rendering Data Flow
The following diagram bridges the high-level `Sprite` to the low-level `WebRender2DPass`.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        Node[""2D Display Node""]
        DrawCmd[""Drawing Command""]
        Layer[""Render Layer""]
    end

    subgraph "CodeEntitySpace"
        Sprite[""Sprite (src/layaAir/laya/display/Sprite.ts)""]
        Graphics[""Graphics (src/layaAir/laya/display/Graphics.ts)""]
        Cmd[""IGraphicsCmd (src/layaAir/laya/display/IGraphics.ts)""]
        Struct[""WebRenderStruct2D (src/layaAir/laya/RenderDriver/RenderModuleData/WebModuleData/2D/WebRenderStruct2D.ts)""]
        Pass[""WebRender2DPass (src/layaAir/laya/RenderDriver/RenderModuleData/WebModuleData/2D/WebRender2DPass.ts)""]
    end

    Sprite -->|"_graphics"| Graphics
    Graphics -->|"_cmds"| Cmd
    Sprite -->|"_struct"| Struct
    Pass -->|"cullAndSort()"| Struct
    Struct -->|"renderUpdate()"| Pass
```
Sources: [src/layaAir/laya/display/Sprite.ts:187-194](), [src/layaAir/laya/display/Graphics.ts:53-59](), [src/layaAir/laya/RenderDriver/RenderModuleData/WebModuleData/2D/WebRender2DPass.ts:108-210]().

---

## 3. 3D Rendering Subsystem

### Scene3D & Camera
*   **Scene3D**: The container for 3D entities. It manages global lighting, fog, and the 3D physics world [src/layaAir/laya/d3/core/scene/Scene3D.ts:64-68]().
*   **Camera**: Defines the view frustum, projection matrix, and render target [src/layaAir/laya/d3/core/Camera.ts:135-135]().

### BaseRender & MeshRenderer
The bridge between 3D components and the rendering pipeline.
*   **BaseRender**: Abstract base class for all 3D renderers [src/layaAir/laya/d3/core/render/BaseRender.ts:68-72]().
*   **MeshRenderer**: Specific implementation for rendering static meshes [src/layaAir/laya/d3/core/MeshRenderer.ts:26-30](). It also handles morph target animation by updating `morphTargetValues` [src/layaAir/laya/d3/core/MeshRenderer.ts:135-141]().

### ShadowCasterPass
Handles the generation of shadow maps for directional and spot lights.
*   **ShadowCasterPass**: Implements shadow rendering pipelines, managing shadow bias and light matrices [src/layaAir/laya/d3/shadowMap/ShadowCasterPass.ts:24-24]().

### Diagram: 3D Scene Initialization to Rendering
This diagram shows the relationship between initialization and scene execution.

```mermaid
graph LR
    subgraph "Initialization"
        L3D[""Laya3D.__init__() (src/layaAir/Laya3D.ts)""]
        SInit[""ShaderInit3D.__init__() (src/layaAir/laya/d3/shader/ShaderInit3D.ts)""]
    end

    subgraph "SceneHierarchy"
        S3D[""Scene3D (src/layaAir/laya/d3/core/scene/Scene3D.ts)""]
        Cam[""Camera (src/layaAir/laya/d3/core/Camera.ts)""]
        Render[""BaseRender (src/layaAir/laya/d3/core/render/BaseRender.ts)""]
        MeshRender[""MeshRenderer (src/layaAir/laya/d3/core/MeshRenderer.ts)""]
    end

    subgraph "RenderingProcess"
        Pass[""ShadowCasterPass (src/layaAir/laya/d3/shadowMap/ShadowCasterPass.ts)""]
        Ctx[""RenderContext3D (src/layaAir/laya/d3/core/render/RenderContext3D.ts)""]
    end

    L3D --> SInit
    S3D -->|"_shadowCasterPass"| Pass
    Cam -->|"drawRenderTextureByScene()"| S3D
    S3D -->|"_prepareSceneToRender()"| Ctx
    MeshRender -->|"_applyMorphdata()"| MeshRender
```
Sources: [src/layaAir/Laya3D.ts:93-153](), [src/layaAir/laya/d3/core/scene/Scene3D.ts:64-72](), [src/layaAir/laya/d3/core/Camera.ts:178-208](), [src/layaAir/laya/d3/shader/ShaderInit3D.ts:22-22](), [src/layaAir/laya/d3/core/MeshRenderer.ts:135-185]().

---

## 4. Resource Management

### Loader & AssetDb
*   **Loader**: The primary interface for loading assets (Images, JSON, 3D Prefabs). It supports prioritization and caching [src/layaAir/laya/net/Loader.ts:143-143]().
*   **AssetDb**: Manages mapping between UUIDs and URLs, facilitating resource discovery [src/layaAir/laya/net/Loader.ts:18-18]().
*   **IResourceLoader**: Interface for implementing custom loaders for specific file types [src/layaAir/laya/net/Loader.ts:37-40]().

### Textures
*   **Texture2D**: Standard 2D texture resource used in materials and sprites [src/layaAir/laya/loaders/TextureLoader.ts:24-34]().
*   **RenderTexture**: A texture that can be used as a render target for off-screen rendering [src/layaAir/laya/loaders/TextureLoader.ts:14-14]().

Sources: [src/layaAir/laya/net/Loader.ts:18-143](), [src/layaAir/laya/loaders/TextureLoader.ts:14-24]().

---

## Technical Glossary Table

| Term | Code Pointer | Description |
| :--- | :--- | :--- |
| **Batching** | `BatchManager` [src/layaAir/laya/RenderDriver/RenderModuleData/WebModuleData/2D/BatchManager.ts]() | Merging multiple draw calls into one to improve performance by reducing GPU state changes. |
| **Fog Mode** | `FogMode` [src/layaAir/laya/d3/core/scene/Scene3D.ts:58-62]() | Defines the mathematical model for fog (Linear, EXP, EXP2). |
| **Hierarchy** | `Node` [src/layaAir/laya/display/Node.ts]() | The tree structure of parent-child relationships in the scene graph. |
| **Uniform Map** | `CommandUniformMap` [src/layaAir/laya/RenderDriver/DriverDesign/RenderDevice/CommandUniformMap.ts]() | Mapping between engine properties and GPU shader uniforms. |
| **Sky Renderer** | `SkyRenderer` [src/layaAir/laya/d3/resource/models/SkyRenderer.ts]() | Manages the rendering of skyboxes, domes, and environmental lighting contributions. |
| **Z-Order** | `_zOrder` [src/layaAir/laya/display/Sprite.ts:174-174]() | Determines 2D rendering order (higher values are displayed in front). |
| **Clear Flags** | `CameraClearFlags` [src/layaAir/laya/d3/core/Camera.ts:67-93]() | Instructions on how to clear the viewport (Color, Sky, Depth) before rendering. |
| **Morph Target** | `morphTargetValues` [src/layaAir/laya/d3/core/MeshRenderer.ts:135-141]() | A technique for animating meshes by blending between different vertex positions, often used for facial animation or shape keys. |

Sources: 
* [src/layaAir/laya/display/Sprite.ts:53-195]()
* [src/layaAir/laya/d3/core/scene/Scene3D.ts:58-161]()
* [src/layaAir/laya/d3/core/Camera.ts:67-155]()
* [src/layaAir/Laya.ts:39-125]()
* [src/layaAir/laya/net/Loader.ts:18-143]()
* [src/layaAir/laya/display/Graphics.ts:53-113]()
* [src/layaAir/laya/RenderDriver/RenderModuleData/WebModuleData/2D/WebRender2DPass.ts:108-166]()