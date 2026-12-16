<!-- source: DeepWiki mcp.deepwiki.com · repo playcanvas/engine · page 3 Graphics System · fetched 2026-11-12 -->

# Graphics System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/framework/components/camera/post-effect-queue.js
- src/framework/lightmapper/lightmapper.js
- src/platform/graphics/constants.js
- src/platform/graphics/graphics-device.js
- src/platform/graphics/null/null-graphics-device.js
- src/platform/graphics/render-target.js
- src/platform/graphics/texture-utils.js
- src/platform/graphics/texture.js
- src/platform/graphics/webgl/webgl-gpu-profiler.js
- src/platform/graphics/webgl/webgl-graphics-device.js
- src/platform/graphics/webgl/webgl-texture.js
- src/platform/graphics/webgpu/constants.js
- src/platform/graphics/webgpu/webgpu-gpu-profiler.js
- src/platform/graphics/webgpu/webgpu-graphics-device.js
- src/platform/graphics/webgpu/webgpu-mipmap-renderer.js
- src/platform/graphics/webgpu/webgpu-query-set.js
- src/platform/graphics/webgpu/webgpu-render-pipeline.js
- src/platform/graphics/webgpu/webgpu-render-target.js
- src/platform/graphics/webgpu/webgpu-texture.js
- src/scene/composition/layer-composition.js
- src/scene/composition/render-action.js
- src/scene/layer.js
- src/scene/renderer/forward-renderer.js
- src/scene/renderer/renderer.js
- src/scene/renderer/shadow-renderer.js

</details>



The Graphics System is the core rendering subsystem of the PlayCanvas Engine, responsible for managing the graphics device, executing the rendering pipeline, and submitting draw calls to the GPU. It provides a platform-independent abstraction layer over WebGL2 and WebGPU, orchestrates the forward rendering pipeline, and manages graphics resources such as textures, render targets, meshes, and shaders.

For information about shader generation and material properties, see [Shader System](#3.3) and [Materials](#3.4). For the graphics device abstraction layer specifically, see [Graphics Device Abstraction](#3.1). For the rendering pipeline details, see [Rendering Pipeline](#3.2).

## Architecture Overview

The Graphics System follows a layered architecture that separates platform-specific implementation from high-level rendering logic.

### Core Components

```mermaid
graph TB
    subgraph "Application Layer"
        AppBase["AppBase<br/>(app-base.js)"]
        Scene["Scene<br/>(scene.js)"]
    end
    
    subgraph "Rendering Orchestration"
        ForwardRenderer["ForwardRenderer<br/>(forward-renderer.js)"]
        Renderer["Renderer<br/>(renderer.js)"]
        LayerComp["LayerComposition<br/>(layer-composition.js)"]
        Layer["Layer<br/>(layer.js)"]
    end
    
    subgraph "Renderable Objects"
        MeshInstance["MeshInstance<br/>(mesh-instance.js)"]
        Mesh["Mesh<br/>(mesh.js)"]
        Material["Material<br/>(material.js)"]
    end
    
    subgraph "Graphics Device Abstraction"
        GraphicsDevice["GraphicsDevice<br/>(graphics-device.js)"]
        WebglDevice["WebglGraphicsDevice<br/>(webgl-graphics-device.js)"]
        WebgpuDevice["WebgpuGraphicsDevice<br/>(webgpu-graphics-device.js)"]
    end
    
    subgraph "Graphics Resources"
        Texture["Texture<br/>(texture.js)"]
        RenderTarget["RenderTarget<br/>(render-target.js)"]
        VertexBuffer["VertexBuffer<br/>(vertex-buffer.js)"]
        IndexBuffer["IndexBuffer<br/>(index-buffer.js)"]
    end
    
    AppBase --> ForwardRenderer
    AppBase --> Scene
    Scene --> LayerComp
    LayerComp --> Layer
    Layer --> MeshInstance
    
    ForwardRenderer --> Renderer
    ForwardRenderer --> GraphicsDevice
    ForwardRenderer --> LayerComp
    
    MeshInstance --> Mesh
    MeshInstance --> Material
    
    Renderer --> GraphicsDevice
    
    GraphicsDevice --> WebglDevice
    GraphicsDevice --> WebgpuDevice
    
    GraphicsDevice --> Texture
    GraphicsDevice --> RenderTarget
    GraphicsDevice --> VertexBuffer
    GraphicsDevice --> IndexBuffer
```

**Sources:** [src/framework/app-base.js:245-252](), [src/scene/renderer/forward-renderer.js:70-83](), [src/platform/graphics/graphics-device.js:48](), [src/scene/mesh-instance.js:242]()

### Graphics System Responsibilities

| Responsibility | Primary Classes | Description |
|---------------|----------------|-------------|
| **Device Management** | `GraphicsDevice`, `WebglGraphicsDevice`, `WebgpuGraphicsDevice` | Platform abstraction, context management, capabilities detection |
| **Rendering Pipeline** | `ForwardRenderer`, `Renderer`, `LayerComposition` | Frame rendering, culling, sorting, draw call submission |
| **Resource Management** | `Texture`, `RenderTarget`, `VertexBuffer`, `IndexBuffer` | Graphics resource allocation and lifetime management |
| **State Management** | `BlendState`, `DepthState`, `StencilParameters` | Render state configuration and caching |
| **Scene Organization** | `Layer`, `LayerComposition`, `RenderAction` | Organizing renderable objects and cameras |

**Sources:** [src/platform/graphics/graphics-device.js:1-48](), [src/scene/renderer/forward-renderer.js:1-157]()

## Graphics Device Abstraction

The `GraphicsDevice` class provides a unified interface to the underlying graphics API (WebGL2 or WebGPU). Platform-specific implementations handle API differences while exposing a consistent interface.

### Device Architecture

```mermaid
graph TB
    subgraph "Abstract Interface"
        GraphicsDevice["GraphicsDevice<br/>graphics-device.js:48"]
    end
    
    subgraph "WebGL2 Implementation"
        WebglDevice["WebglGraphicsDevice<br/>webgl-graphics-device.js:60"]
        WebglTexture["WebglTexture<br/>webgl-texture.js"]
        WebglShader["WebglShader<br/>webgl-shader.js"]
        WebglBuffer["WebglVertexBuffer<br/>WebglIndexBuffer"]
    end
    
    subgraph "WebGPU Implementation"
        WebgpuDevice["WebgpuGraphicsDevice<br/>webgpu-graphics-device.js:45"]
        WebgpuTexture["WebgpuTexture<br/>webgpu-texture.js"]
        WebgpuShader["WebgpuShader<br/>webgpu-shader.js"]
        WebgpuPipeline["WebgpuRenderPipeline<br/>webgpu-render-pipeline.js"]
    end
    
    GraphicsDevice --> WebglDevice
    GraphicsDevice --> WebgpuDevice
    
    WebglDevice --> WebglTexture
    WebglDevice --> WebglShader
    WebglDevice --> WebglBuffer
    
    WebgpuDevice --> WebgpuTexture
    WebgpuDevice --> WebgpuShader
    WebgpuDevice --> WebgpuPipeline
```

**Sources:** [src/platform/graphics/graphics-device.js:48](), [src/platform/graphics/webgl/webgl-graphics-device.js:60](), [src/platform/graphics/webgpu/webgpu-graphics-device.js:45]()

### Device Initialization

The graphics device is created via `createGraphicsDevice()` and initialized with device-specific capabilities:

```mermaid
graph LR
    Create["createGraphicsDevice()"] --> Init["device.init()"]
    Init --> Caps["initDeviceCaps()"]
    Init --> Extensions["initializeExtensions()"]
    Init --> State["initializeRenderState()"]
    Caps --> Limits["maxTextureSize<br/>maxSamples<br/>maxColorAttachments"]
    Extensions --> Features["Compression formats<br/>Depth formats<br/>Query support"]
    State --> Default["Default blend/depth state"]
```

**Sources:** [src/platform/graphics/webgl/webgl-graphics-device.js:124-239](), [src/platform/graphics/webgpu/webgpu-graphics-device.js:145-239]()

### Key Device Capabilities

| Capability | WebGL2 | WebGPU | Detection |
|-----------|--------|--------|-----------|
| **Max Texture Size** | GL query | `limits.maxTextureDimension2D` | `device.maxTextureSize` |
| **Max Samples** | GL query, platform-specific | 4 (standard) | `device.maxSamples` |
| **Uniform Buffers** | Always true | Always true | `device.supportsUniformBuffers` |
| **Compute Shaders** | false | true | `device.supportsCompute` |
| **Multi-draw** | Extension-based | Always true | `device.supportsMultiDraw` |
| **Texture Float Filtering** | Extension-based | Feature-based | `device.textureFloatFilterable` |

**Sources:** [src/platform/graphics/webgl/webgl-graphics-device.js:205-229](), [src/platform/graphics/webgpu/webgpu-graphics-device.js:176-209]()

### Platform-Specific Implementation Pattern

Graphics resources use an `impl` property to store platform-specific implementation:

```mermaid
graph LR
    Texture["Texture<br/>(platform-independent)"] --> impl["texture.impl"]
    impl --> WebglTexture["WebglTexture<br/>(WebGL2)"]
    impl --> WebgpuTexture["WebgpuTexture<br/>(WebGPU)"]
    
    Shader["Shader"] --> simpl["shader.impl"]
    simpl --> WebglShader["WebglShader"]
    simpl --> WebgpuShader["WebgpuShader"]
```

**Sources:** [src/platform/graphics/texture.js:687-694](), [src/platform/graphics/webgl/webgl-texture.js:47](), [src/platform/graphics/webgpu/webgpu-texture.js:47]()

## Rendering Pipeline

The rendering pipeline executes frame rendering through a series of coordinated steps managed by `ForwardRenderer`.

### Frame Rendering Flow

```mermaid
graph TB
    Start["AppBase.tick()"] --> FrameStart["device.frameStart()"]
    FrameStart --> BuildGraph["ForwardRenderer.buildFrameGraph()"]
    BuildGraph --> RenderActions["LayerComposition.update()<br/>Generate RenderActions"]
    RenderActions --> ExecuteGraph["FrameGraph.execute()"]
    
    ExecuteGraph --> UpdatePhase["Update Phase"]
    UpdatePhase --> ShadowPass["Shadow Passes"]
    UpdatePhase --> ClusteredPass["Clustered Lighting Pass"]
    
    ShadowPass --> RenderPhase["Render Phase"]
    ClusteredPass --> RenderPhase
    
    RenderPhase --> ForwardPass["Forward Render Passes"]
    ForwardPass --> Cull["Frustum Culling"]
    Cull --> Sort["Sort MeshInstances"]
    Sort --> Draw["Submit Draw Calls"]
    
    Draw --> PostProcess["Post-processing"]
    PostProcess --> FrameEnd["device.frameEnd()"]
    FrameEnd --> Present["Present to Screen"]
```

**Sources:** [src/framework/app-base.js:1056-1096](), [src/scene/renderer/forward-renderer.js:884-935]()

### Layer Composition and Render Actions

The `LayerComposition` organizes layers and cameras into `RenderAction` sequences that define what to render and in what order:

```mermaid
graph TB
    subgraph "Layer Composition Update"
        LayerComp["LayerComposition.update()"] --> GenerateActions["Generate RenderActions"]
        GenerateActions --> Camera1["Camera 1 RenderActions"]
        GenerateActions --> Camera2["Camera 2 RenderActions"]
    end
    
    subgraph "RenderAction Structure"
        RenderAction["RenderAction"] --> ActionLayer["layer: Layer"]
        RenderAction --> ActionCamera["camera: CameraComponent"]
        RenderAction --> ActionRT["renderTarget: RenderTarget"]
        RenderAction --> ActionClear["Clear flags"]
    end
    
    Camera1 --> Layer1["Layer: World (opaque)"]
    Camera1 --> Layer2["Layer: World (transparent)"]
    Camera1 --> Layer3["Layer: UI"]
    
    Layer1 --> Execute1["renderForwardLayer()"]
    Layer2 --> Execute2["renderForwardLayer()"]
    Layer3 --> Execute3["renderForwardLayer()"]
```

**Sources:** [src/scene/composition/layer-composition.js:162-267](), [src/scene/composition/render-action.js:1-82]()

### Forward Rendering Process

The `renderForwardLayer()` function is the core of the forward rendering pipeline:

```mermaid
graph TB
    RenderLayer["renderForwardLayer()"] --> Setup["setupViewport()"]
    Setup --> Culling["Layer.sortVisible()<br/>Frustum culling"]
    Culling --> LightSetup["Setup clustered lights<br/>or traditional lighting"]
    LightSetup --> SetCamera["setCameraUniforms()"]
    SetCamera --> Clear["Clear buffers<br/>(if requested)"]
    
    Clear --> PrepMat["renderForwardPrepareMaterials()"]
    PrepMat --> MatLoop["For each MeshInstance"]
    MatLoop --> UpdateMat["Update material uniforms"]
    MatLoop --> GetShader["getShaderInstance()"]
    GetShader --> CacheLookup["Shader cache lookup"]
    
    PrepMat --> RenderInt["renderForwardInternal()"]
    RenderInt --> DrawLoop["For each prepared call"]
    DrawLoop --> SetShaderState["setShader()<br/>setBlendState()<br/>setDepthState()"]
    SetShaderState --> SetBuffers["setVertexBuffer()<br/>setIndexBuffer()"]
    SetBuffers --> DrawCall["device.draw()"]
```

**Sources:** [src/scene/renderer/forward-renderer.js:745-835](), [src/scene/renderer/forward-renderer.js:489-574](), [src/scene/renderer/forward-renderer.js:576-702]()

### Culling and Sorting

Mesh instances are culled and sorted before rendering:

| Sort Mode | Constant | Usage | Implementation |
|-----------|----------|-------|----------------|
| **None** | `SORTMODE_NONE` | No sorting | Original order maintained |
| **Manual** | `SORTMODE_MANUAL` | User-defined | `drawOrder` property |
| **Material/Mesh** | `SORTMODE_MATERIALMESH` | Minimize state changes | `_sortKeyForward` (material/mesh ID) |
| **Back to Front** | `SORTMODE_BACK2FRONT` | Transparent objects | `_sortKeyDynamic` (depth) |
| **Front to Back** | `SORTMODE_FRONT2BACK` | Opaque objects | `_sortKeyDynamic` (depth) |

**Sources:** [src/scene/layer.js:25-46](), [src/scene/layer.js:402-444]()

## Mesh and Geometry System

The `MeshInstance` is the primary renderable unit, combining geometry (`Mesh`), appearance (`Material`), and transform (`GraphNode`).

### MeshInstance Architecture

```mermaid
graph TB
    subgraph "MeshInstance Components"
        MI["MeshInstance<br/>mesh-instance.js:242"]
        Mesh["mesh: Mesh<br/>Vertex/Index data"]
        Material["material: Material<br/>Appearance"]
        Node["node: GraphNode<br/>Transform"]
    end
    
    subgraph "Rendering Support"
        ShaderCache["_shaderCache: Map<br/>Cached shader variants"]
        AABB["_aabb: BoundingBox<br/>Culling bounds"]
        InstData["instancingData<br/>Hardware instancing"]
        DrawCmds["drawCommands<br/>Multi-draw/indirect"]
    end
    
    MI --> Mesh
    MI --> Material
    MI --> Node
    MI --> ShaderCache
    MI --> AABB
    MI --> InstData
    MI --> DrawCmds
```

**Sources:** [src/scene/mesh-instance.js:242-523](), [src/scene/mesh-instance.js:478-495]()

### Shader Instance Caching

Each `MeshInstance` maintains a cache of compiled shaders for different rendering scenarios:

```mermaid
graph LR
    GetShader["meshInstance.getShaderInstance()"] --> ComputeHash["Compute hash from:<br/>- pass<br/>- lightHash<br/>- camera params<br/>- material settings"]
    ComputeHash --> CacheLookup["_shaderCache.get(hash)"]
    CacheLookup --> Hit{Cache hit?}
    Hit -->|Yes| Return["Return cached<br/>ShaderInstance"]
    Hit -->|No| Generate["material.getShaderVariant()"]
    Generate --> Create["Create ShaderInstance"]
    Create --> Store["_shaderCache.set(hash)"]
    Store --> Return
```

**Sources:** [src/scene/mesh-instance.js:1045-1103](), [src/scene/mesh-instance.js:92-171]()

### Hardware Instancing

`MeshInstance` supports hardware instancing for rendering many copies efficiently:

```mermaid
graph TB
    Setup["meshInstance.setInstancing()"] --> Create["Create InstancingData"]
    Create --> VB["vertexBuffer: VertexBuffer<br/>Per-instance attributes"]
    VB --> Count["count: number<br/>Instance count"]
    
    Render["renderForwardInternal()"] --> Check{instancingData?}
    Check -->|Yes| SetVB["device.setVertexBuffer(instancingData.vertexBuffer)"]
    SetVB --> DrawInst["device.draw(..., instancingData.count)"]
    Check -->|No| DrawSingle["device.draw(..., 1)"]
```

**Sources:** [src/scene/mesh-instance.js:61-85](), [src/scene/mesh-instance.js:642-647](), [src/scene/renderer/forward-renderer.js:644-647]()

### Multi-draw and Indirect Rendering

`MeshInstance` supports advanced rendering techniques:

```mermaid
graph TB
    subgraph "Multi-draw (WebGL2/WebGPU)"
        SetMulti["meshInstance.setMultiDraw()"] --> AllocCmds["Allocate DrawCommands"]
        AllocCmds --> AddDraws["Add sub-draws:<br/>cmd.add(index, count, ...)"]
        AddDraws --> Update["cmd.update()"]
    end
    
    subgraph "Indirect Draw (WebGPU)"
        SetIndirect["meshInstance.setIndirect()"] --> AllocSlot["device.getIndirectDrawSlot()"]
        AllocSlot --> BindSlot["Bind to slot in<br/>indirectDrawBuffer"]
        BindSlot --> GPUWrite["GPU writes draw params"]
    end
    
    Update --> Render["Render with multi-draw"]
    GPUWrite --> IndirectRender["Render with indirect draw"]
```

**Sources:** [src/scene/mesh-instance.js:853-906](), [src/scene/mesh-instance.js:773-851](), [src/platform/graphics/webgpu/webgpu-graphics-device.js:531-562]()

## Texture and Render Target System

Textures store image data for sampling in shaders, while render targets define surfaces for off-screen rendering.

### Texture Management

```mermaid
graph TB
    subgraph "Texture Creation"
        Create["new Texture(device, options)"] --> Init["Initialize properties"]
        Init --> AllocImpl["device.createTextureImpl()"]
        AllocImpl --> WebglImpl["WebglTexture"]
        AllocImpl --> WebgpuImpl["WebgpuTexture"]
    end
    
    subgraph "Texture Upload"
        Upload["texture.upload()"] --> Lock["texture.lock()"]
        Lock --> Fill["Fill pixel data"]
        Fill --> Unlock["texture.unlock()"]
        Unlock --> ImplUpload["impl.upload()"]
    end
    
    subgraph "Sampling Properties"
        Props["Texture properties"] --> MinFilter["minFilter"]
        Props --> MagFilter["magFilter"]
        Props --> AddressU["addressU/V/W"]
        Props --> Anisotropy["anisotropy"]
    end
    
    ImplUpload --> WebglUpload["gl.texImage2D()"]
    ImplUpload --> WebgpuUpload["device.queue.writeTexture()"]
```

**Sources:** [src/platform/graphics/texture.js:272-418](), [src/platform/graphics/texture.js:664-736]()

### Texture Types and Formats

| Property | Values | Description |
|----------|--------|-------------|
| **Dimension** | `TEXTURE_2D`, `TEXTURE_CUBE`, `TEXTURE_3D`, `TEXTURE_2D_ARRAY` | Texture dimensionality |
| **Format** | `PIXELFORMAT_RGBA8`, `PIXELFORMAT_RGBA16F`, etc. | Pixel data format |
| **Type** | `TEXTURETYPE_DEFAULT`, `TEXTURETYPE_RGBM`, `TEXTURETYPE_RGBE` | Encoding type |
| **Projection** | `TEXTUREPROJECTION_NONE`, `TEXTUREPROJECTION_CUBE` | Projection mode for environment maps |
| **Mipmaps** | `true`/`false` or mip count | Mipmap generation |

**Sources:** [src/platform/graphics/texture.js:106-234](), [src/platform/graphics/constants.js:522-879]()

### RenderTarget Structure

```mermaid
graph TB
    subgraph "RenderTarget Components"
        RT["RenderTarget"] --> ColorBuf["colorBuffer: Texture<br/>Color attachment(s)"]
        RT --> DepthBuf["depthBuffer: Texture<br/>Depth/stencil attachment"]
        RT --> Samples["samples: number<br/>MSAA sample count"]
        RT --> AutoResolve["autoResolve: boolean<br/>Auto-resolve MSAA"]
    end
    
    subgraph "Platform Implementation"
        RTImpl["impl: WebglRenderTarget<br/>or WebgpuRenderTarget"]
        RTImpl --> FBO["Framebuffer object"]
        RTImpl --> MSBuffer["Multi-sampled buffers"]
    end
    
    RT --> RTImpl
    
    subgraph "Usage"
        SetRT["device.setRenderTarget(rt)"] --> Activate["Activate framebuffer"]
        Activate --> Draw["Render to texture"]
        Draw --> Resolve["Resolve MSAA (if needed)"]
    end
```

**Sources:** [src/platform/graphics/render-target.js:19-175](), [src/platform/graphics/webgl/webgl-render-target.js:1-460](), [src/platform/graphics/webgpu/webgpu-render-target.js:1-352]()

### Multi-Sampled Texture Cache

To optimize MSAA texture allocation, the engine uses a shared cache:

```mermaid
graph LR
    Request["getMultisampledTextureCache()"] --> Check{Cached?}
    Check -->|Yes| Return["Return cached texture"]
    Check -->|No| Create["Create MSAA texture"]
    Create --> Store["Cache for reuse"]
    Store --> Return
    
    FrameEnd["device.frameEnd()"] --> Release["Release unused textures"]
```

**Sources:** [src/platform/graphics/multi-sampled-texture-cache.js]()

## State Management

The graphics device manages render states through dedicated state objects.

### Render State Objects

```mermaid
graph TB
    subgraph "Blend State"
        BlendState["BlendState"] --> BlendOp["blend: boolean"]
        BlendState --> ColorOp["colorOp: BLENDEQUATION_*"]
        BlendState --> AlphaOp["alphaOp: BLENDEQUATION_*"]
        BlendState --> ColorSrc["colorSrcFactor"]
        BlendState --> ColorDst["colorDstFactor"]
    end
    
    subgraph "Depth State"
        DepthState["DepthState"] --> DepthTest["test: boolean"]
        DepthState --> DepthWrite["write: boolean"]
        DepthState --> DepthFunc["func: FUNC_*"]
    end
    
    subgraph "Stencil State"
        StencilParams["StencilParameters"] --> StencilFunc["func: FUNC_*"]
        StencilParams --> StencilRef["ref: number"]
        StencilParams --> StencilOp["fail/zfail/zpass ops"]
    end
```

**Sources:** [src/platform/graphics/blend-state.js:1-96](), [src/platform/graphics/depth-state.js:1-63](), [src/platform/graphics/stencil-parameters.js:1-93]()

### State Application

```mermaid
graph LR
    Material["material.blendState<br/>material.depthState"] --> Device["device.setBlendState()<br/>device.setDepthState()"]
    Device --> Cache{State changed?}
    Cache -->|Yes| Update["Update GPU state"]
    Cache -->|No| Skip["Skip (already set)"]
    
    MeshInst["meshInstance.stencilFront<br/>meshInstance.stencilBack"] --> SetStencil["device.setStencilState()"]
    SetStencil --> ApplyStencil["Apply stencil configuration"]
```

**Sources:** [src/scene/renderer/forward-renderer.js:620-622](), [src/scene/renderer/forward-renderer.js:629-631]()

## Frame Rendering Flow

### Complete Frame Execution

```mermaid
graph TB
    AppTick["AppBase.tick()"] --> FrameStart["device.frameStart()"]
    
    subgraph "Frame Start"
        FrameStart --> UpdateBackbuffer["Update back buffer"]
        UpdateBackbuffer --> StartFrame["Begin command buffer"]
    end
    
    subgraph "Build Frame Graph"
        StartFrame --> BuildGraph["renderer.buildFrameGraph()"]
        BuildGraph --> ShadowPasses["Build shadow passes"]
        BuildGraph --> ClusteredPasses["Build clustered passes"]
        BuildGraph --> MainPasses["Build main render passes"]
    end
    
    subgraph "Execute Frame Graph"
        MainPasses --> Execute["frameGraph.execute()"]
        Execute --> RenderPass1["RenderPass 1"]
        Execute --> RenderPass2["RenderPass 2"]
        Execute --> RenderPassN["RenderPass N"]
    end
    
    subgraph "Render Pass Execution"
        RenderPass1 --> SetRT["Set render target"]
        SetRT --> SetViewport["Setup viewport"]
        SetViewport --> Clear["Clear buffers"]
        Clear --> Cull["Cull and sort"]
        Cull --> RenderLayer["renderForwardLayer()"]
        RenderLayer --> DrawCalls["Submit draw calls"]
    end
    
    subgraph "Frame End"
        DrawCalls --> Submit["device.submit()"]
        Submit --> FrameEnd["device.frameEnd()"]
        FrameEnd --> Present["Present to screen"]
    end
```

**Sources:** [src/framework/app-base.js:1056-1096](), [src/scene/renderer/forward-renderer.js:884-1010](), [src/platform/graphics/webgpu/webgpu-graphics-device.js:432-485]()

### Draw Call Submission

The actual GPU draw call submission:

```mermaid
graph TB
    Prepare["renderForwardPrepareMaterials()"] --> Loop["For each MeshInstance"]
    Loop --> EnsureMat["ensureMaterial()"]
    EnsureMat --> GetShader["getShaderInstance()"]
    GetShader --> AddCall["Add to draw call list"]
    
    AddCall --> RenderInt["renderForwardInternal()"]
    RenderInt --> DrawLoop["For each draw call"]
    
    DrawLoop --> NewMat{New material?}
    NewMat -->|Yes| SetShader["device.setShader()"]
    SetShader --> SetParams["material.setParameters()"]
    SetParams --> SetStates["setBlendState()<br/>setDepthState()"]
    
    NewMat -->|No| SkipMat["Skip material setup"]
    SetStates --> SetMesh["Set vertex/index buffers"]
    SkipMat --> SetMesh
    
    SetMesh --> SetUniforms["meshInstance.setParameters()"]
    SetUniforms --> Draw["device.draw()"]
    
    Draw --> Stats["Update stats:<br/>_forwardDrawCalls++"]
```

**Sources:** [src/scene/renderer/forward-renderer.js:489-574](), [src/scene/renderer/forward-renderer.js:576-702]()

### WebGL vs WebGPU Draw Path

| Aspect | WebGL2 | WebGPU |
|--------|--------|--------|
| **Shader Setting** | `gl.useProgram()` | `passEncoder.setPipeline()` |
| **Uniforms** | `gl.uniform*()` calls | `setBindGroup()` with uniform buffers |
| **Vertex Buffers** | `gl.bindBuffer()` + `gl.vertexAttribPointer()` | `passEncoder.setVertexBuffer()` |
| **Draw Call** | `gl.drawElements()` or `gl.drawElementsInstanced()` | `passEncoder.draw()` or `passEncoder.drawIndexed()` |
| **State Changes** | Immediate | Encoded into command buffer |

**Sources:** [src/platform/graphics/webgl/webgl-graphics-device.js:1513-1592](), [src/platform/graphics/webgpu/webgpu-graphics-device.js:623-703]()

---

