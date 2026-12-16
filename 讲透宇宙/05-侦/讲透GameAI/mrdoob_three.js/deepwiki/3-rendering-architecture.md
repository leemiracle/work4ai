<!-- source: DeepWiki mcp.deepwiki.com · repo mrdoob/three.js · page 3 Rendering Architecture · fetched 2026-11-12 -->

# Rendering Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- examples/jsm/exporters/GLTFExporter.js
- examples/jsm/loaders/GLTFLoader.js
- examples/misc_exporter_gltf.html
- examples/models/gltf/ShaderBall.glb
- examples/screenshots/misc_exporter_gltf.jpg
- examples/screenshots/webgpu_clipping_stencil.jpg
- src/core/RenderTarget.js
- src/core/UniformsGroup.js
- src/loaders/MaterialLoader.js
- src/materials/Material.js
- src/materials/ShaderMaterial.js
- src/nodes/accessors/ClippingNode.js
- src/nodes/accessors/CubeTextureNode.js
- src/nodes/accessors/TextureNode.js
- src/renderers/WebGLRenderer.js
- src/renderers/common/Attributes.js
- src/renderers/common/Backend.js
- src/renderers/common/Bindings.js
- src/renderers/common/ClippingContext.js
- src/renderers/common/Geometries.js
- src/renderers/common/RenderObject.js
- src/renderers/common/RenderObjects.js
- src/renderers/common/Renderer.js
- src/renderers/common/Textures.js
- src/renderers/common/nodes/NodeManager.js
- src/renderers/shaders/ShaderLib.js
- src/renderers/webgl-fallback/WebGLBackend.js
- src/renderers/webgl-fallback/nodes/GLSLNodeBuilder.js
- src/renderers/webgl-fallback/utils/WebGLAttributeUtils.js
- src/renderers/webgl-fallback/utils/WebGLState.js
- src/renderers/webgl-fallback/utils/WebGLTextureUtils.js
- src/renderers/webgl-fallback/utils/WebGLVertexArrayUtils.js
- src/renderers/webgl/WebGLCapabilities.js
- src/renderers/webgl/WebGLGeometries.js
- src/renderers/webgl/WebGLMaterials.js
- src/renderers/webgl/WebGLProgram.js
- src/renderers/webgl/WebGLPrograms.js
- src/renderers/webgl/WebGLState.js
- src/renderers/webgl/WebGLTextures.js
- src/renderers/webgl/WebGLUniformsGroups.js
- src/renderers/webgpu/WebGPUBackend.js
- src/renderers/webgpu/nodes/WGSLNodeBuilder.js
- src/renderers/webgpu/utils/WebGPUAttributeUtils.js
- src/renderers/webgpu/utils/WebGPUBindingUtils.js
- src/renderers/webgpu/utils/WebGPUPipelineUtils.js
- src/renderers/webgpu/utils/WebGPUTextureUtils.js
- src/renderers/webgpu/utils/WebGPUUtils.js
- src/renderers/webxr/WebXRManager.js
- src/textures/Texture.js
- src/utils.js

</details>



This page provides a high-level overview of the rendering architecture in Three.js, explaining the two distinct rendering pipelines (`WebGLRenderer` and the common `Renderer`), their major subsystems, and how they transform scene data into rendered output. Detailed technical coverage of each rendering subsystem is provided in the child pages.

The following child pages cover specific rendering subsystems in depth:

- For WebGLRenderer initialization, render loop flow, and render lists, see [WebGL Rendering Pipeline](#3.1)
- For shader program compilation, caching, and GLSL chunk handling, see [Shader Compilation & Programs](#3.2)
- For WebGL state caching, buffer management, and resource lifecycles, see [WebGL State & Resource Management](#3.3)
- For lighting state, light sorting, and shadow mapping (`WebGLShadowMap`), see [Lighting & Shadow System](#3.4)
- For the modern common renderer, `WebGPUBackend`, and node materials, see [WebGPU & Node-Based Materials](#3.5)
  - For TSL node compilation and builders, see [TSL — Three.js Shading Language](#3.5.1)
  - For compute pipelines and GPGPU storage buffers, see [GPGPU & Compute Pipelines](#3.5.2)
- For effect composer passes and TSL-based post-processing, see [Post-Processing Pipeline](#3.6)
- For WebXR device integration and controllers, see [XR & Immersive Rendering](#3.7)

---

## Two Rendering Paths in Three.js

Three.js supports two distinct rendering pipelines. The legacy path relies on the `WebGLRenderer` class [src/renderers/WebGLRenderer.js:63-94](), which is built on WebGL 2 and integrates numerous bespoke subsystems for state and resource management. The modern and more flexible path uses the `Renderer` base class [src/renderers/common/Renderer.js:55-82]() combined with pluggable backends — notably `WebGPUBackend` [src/renderers/webgpu/WebGPUBackend.js:51-88]() for WebGPU and `WebGLBackend` [src/renderers/webgl-fallback/WebGLBackend.js:27-59]() as a WebGL 2 fallback.

| Aspect | Legacy Path: WebGLRenderer | Modern Path: Renderer + Backend |
|---|---|---|
| Entry point | `WebGLRenderer` | `Renderer` paired with `Backend` |
| Location | `src/renderers/WebGLRenderer.js` | `src/renderers/common/Renderer.js` |
| Backend support | Hardcoded WebGL 2 | Pluggable backends: WebGPU or WebGL 2 |
| Shader system | GLSL shader chunks, ShaderLib | Node-based materials, TSL (Three.js Shading Language) |
| Initialization | Synchronous | Typically asynchronous (`await renderer.init()`) |

### Rendering Architecture Bridge Diagram

Diagram: Rendering Pipeline Bridge

```mermaid
flowchart TD
    App["Application"]
    WGLRenderer["WebGLRenderer\nsrc/renderers/WebGLRenderer.js"]
    Renderer["Renderer\nsrc/renderers/common/Renderer.js"]
    WGPUBackend["WebGPUBackend\nsrc/renderers/webgpu/WebGPUBackend.js"]
    WGLBackend["WebGLBackend\nsrc/renderers/webgl-fallback/WebGLBackend.js"]
    WebGPUAPI["WebGPU API"]
    WebGL2API["WebGL 2 API"]

    App -->|"Legacy path"| WGLRenderer
    App -->|"Modern path"| Renderer
    WGLRenderer --> WebGL2API
    Renderer --> WGPUBackend
    Renderer --> WGLBackend
    WGPUBackend --> WebGPUAPI
    WGLBackend --> WebGL2API
```

Sources: [src/renderers/WebGLRenderer.js:63-94](), [src/renderers/common/Renderer.js:55-82](), [src/renderers/webgpu/WebGPUBackend.js:51-88](), [src/renderers/webgl-fallback/WebGLBackend.js:27-59]()

---

## Legacy Rendering Pipeline: WebGLRenderer

The `WebGLRenderer` class [src/renderers/WebGLRenderer.js:63-94]() implements the traditional WebGL 2 rendering pipeline. It coordinates numerous specialized internal subsystems situated in the `src/renderers/webgl/` directory that handle GPU resource management, state caching, shaders, and rendering details.

### Major Subsystems Orchestrated by WebGLRenderer

- **Capabilities & Extensions:** `WebGLCapabilities` reports hardware and WebGL limits; `WebGLExtensions` manages WebGL extensions.
- **State Management:** `WebGLState` caches GL state to minimize redundant WebGL calls and manages depth, stencil, blending, color masks, and more [src/renderers/webgl/WebGLState.js:6-64]().
- **Shader Program Management:** `WebGLPrograms` caches and compiles shader programs from GLSL source code, handling standard materials and custom shaders, interacting with `WebGLProgram` instances [src/renderers/webgl/WebGLPrograms.js:16-82]() and `WebGLProgram` [src/renderers/webgl/WebGLProgram.js:1-235]().
- **Geometry & Attributes:** `WebGLGeometries`, `WebGLAttributes`, and `WebGLObjects` manage uploading vertex buffers, element arrays, and VAOs.
- **Textures:** `WebGLTextures` wraps texture creation, updating, mipmap generation, and resizing images for GPU upload [src/renderers/webgl/WebGLTextures.js:7-115]().
- **Render Lists and States:** `WebGLRenderLists` and `WebGLRenderStates` maintain sorted lists for opaque and transparent objects and manage render target and blending states.
- **Shadow Mapping:** `WebGLShadowMap` implements various shadow filtering algorithms (PCF, VSM) and manages shadow map render passes.
- **Background and Environment:** `WebGLBackground` handles clearing, environment mapping, and skyboxes.
- **Animation:** `WebGLAnimation` handles updating animation states.
- **XR Support:** `WebXRManager` integrates with WebXR APIs for VR/AR rendering [src/renderers/webxr/WebXRManager.js:25-34]().

The renderer's `render()` method orchestrates these subsystems sequentially — culling and updating scene objects, building render lists, binding states, setting uniforms, rendering shadow maps, and drawing commands to the GPU.

For full architecture and method flow details, see [WebGL Rendering Pipeline](#3.1), [Shader Compilation & Programs](#3.2), [WebGL State & Resource Management](#3.3), and [Lighting & Shadow System](#3.4).

Sources: [src/renderers/WebGLRenderer.js:26-53](), [src/renderers/webgl/WebGLState.js:6-64](), [src/renderers/webgl/WebGLPrograms.js:16-82](), [src/renderers/webgl/WebGLTextures.js:7-115](), [src/renderers/webxr/WebXRManager.js:25-34]()

---

## Modern Rendering Pipeline: Common Renderer & Node Material System

Three.js modernizes rendering with the `Renderer` base class [src/renderers/common/Renderer.js:55-82](), designed to work with different GPU APIs through `Backend` implementations (`WebGPUBackend` [src/renderers/webgpu/WebGPUBackend.js:51-88]() and `WebGLBackend` [src/renderers/webgl-fallback/WebGLBackend.js:27-59]()). This architecture cleanly separates GPU API specifics from renderer logic.

### Core Components

- **Renderer:** Manages the rendering loop, render lists (`RenderLists`), clipping (`ClippingContext`), bundles, bindings, textures, geometries, and animation [src/renderers/common/Renderer.js:1-22]().
- **Backend:** Abstracts GPU device specifics. `WebGPUBackend` targets WebGPU, set up with command encoders, pipelines, and pass descriptors [src/renderers/webgpu/WebGPUBackend.js:55-83](). `WebGLBackend` provides a fallback to WebGL 2 with its own utility classes [src/renderers/webgl-fallback/WebGLBackend.js:27-50]().
- **Node Materials & TSL:** Instead of hardcoded GLSL, materials are graph-based (`NodeMaterial`), with nodes building the shader logic programmatically. The TSL (Three.js Shading Language) system provides float, vector, and function nodes composing shaders that are then compiled to GLSL or WGSL [src/renderers/webgpu/nodes/WGSLNodeBuilder.js:9-23]().

### Node-Based Architecture Workflow

Diagram: Node Architecture Workflow

```mermaid
flowchart TD
    Renderer["Renderer\nsrc/renderers/common/Renderer.js"]
    Backend["Backend Interface\n(WebGPUBackend or WebGLBackend)"]
    NodeMgr["NodeManager\nNode Graph Processing"]
    TSLBuilder["TSL Node Builders\n(WGSLNodeBuilder / GLSLNodeBuilder)"]
    GPUShaders["Compiled Shaders\nGLSL or WGSL code"]

    Renderer --> Backend
    Backend --> NodeMgr
    NodeMgr --> TSLBuilder
    TSLBuilder --> GPUShaders
    GPUShaders --> Backend
```

### Additional Features

- **Render Contexts & Bundles:** To manage per-frame state and batch rendering commands efficiently.
- **XR Support:** `XRManager` extends rendering capabilities to WebXR devices.
- **Lighting & Shadows:** Managed via a node-based lighting system in the modern path.
- **Post-Processing:** Supports chainable passes implemented with TSL nodes.

For deep technical coverage of WebGPU backend, node materials, TSL compilation, and post-processing, see [WebGPU & Node-Based Materials](#3.5), [TSL — Three.js Shading Language](#3.5.1), [GPGPU & Compute Pipelines](#3.5.2), and [Post-Processing Pipeline](#3.6).

Sources: [src/renderers/common/Renderer.js:1-82](), [src/renderers/webgpu/WebGPUBackend.js:51-88](), [src/renderers/webgl-fallback/WebGLBackend.js:27-59](), [src/renderers/webgpu/nodes/WGSLNodeBuilder.js:9-23]()

---

## Summary: Rendering Pipeline Overview

| Step / Concern | Legacy Path (`WebGLRenderer`) | Modern Path (`Renderer` + `Backend`) |
|----------------|-------------------------------|-------------------------------------|
| **Initialization** | Synchronously configures WebGL 2 context, extensions, and state | Asynchronous backend setup, supports WebGPU or WebGL 2 through pluggable backends |
| **Scene Traversal & Culling** | Culls scene, builds render lists, manages clip planes using `Frustum` and `FrustumArray` | Similar, managed inside `Renderer` with node-based clipping context |
| **Resource Allocation** | Uses internal classes for geometry, attributes, textures (`WebGLGeometries`, `WebGLAttributes`, `WebGLTextures`) | Uses modular classes in common renderer and backend to manage buffers and textures |
| **Shader Management** | Uses `WebGLPrograms` caching GLSL programs from `ShaderLib` and custom sources | Node graph generates shaders via TSL, compiled by backend-specific builders |
| **State & Render Execution** | `WebGLState` manages GL state machine efficiently; draws objects via buffer renderers | Backend handles state and command submission; manages render passes, pipelines similarly to native APIs |
| **Lighting & Shadows** | Procedural shader code with GPU shadow maps (PCF, VSM) via `WebGLShadowMap` | Node-based lighting with physical model integration; shadow system implemented in nodes |
| **Postprocessing** | EffectComposer with webgl passes | TSL-based postprocessing nodes chainable in effects graph |
| **XR Integration** | `WebXRManager` integrates WebXR device API | `XRManager` extends to WebGPU backend; supports controllers and inputs |

By splitting the renderer into a common interface and pluggable backends, Three.js unlocks the power of newer GPU APIs like WebGPU, while maintaining compatibility with the established WebGL 2 ecosystem.

---

For in-depth implementation and subsystem details, follow the child pages:

- [WebGL Rendering Pipeline](#3.1)
- [Shader Compilation & Programs](#3.2)
- [WebGL State & Resource Management](#3.3)
- [Lighting & Shadow System](#3.4)
- [WebGPU & Node-Based Materials](#3.5)
- [Post-Processing Pipeline](#3.6)
- [XR & Immersive Rendering](#3.7)

---

Sources:  
[src/renderers/WebGLRenderer.js:63-94](),  
[src/renderers/common/Renderer.js:55-82](),  
[src/renderers/webgl/WebGLState.js:6-64](),  
[src/renderers/webgl/WebGLPrograms.js:16-82](),  
[src/renderers/webgl/WebGLTextures.js:7-115](),  
[src/renderers/webgpu/WebGPUBackend.js:51-88](),  
[src/renderers/webgl-fallback/WebGLBackend.js:27-59]()

---

