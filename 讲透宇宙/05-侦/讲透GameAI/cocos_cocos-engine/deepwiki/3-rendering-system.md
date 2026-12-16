<!-- source: DeepWiki mcp.deepwiki.com · repo cocos/cocos-engine · page 3 Rendering System · fetched 2026-11-12 -->

# Rendering System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- cocos/gfx/base/define.ts
- cocos/gfx/device-manager.ts
- cocos/gfx/webgl2/webgl2-primary-command-buffer.ts
- cocos/gfx/webgpu/webgpu-command-buffer.ts
- cocos/gfx/webgpu/webgpu-commands.ts
- cocos/gfx/webgpu/webgpu-descriptor-set.ts
- cocos/gfx/webgpu/webgpu-device.ts
- cocos/gfx/webgpu/webgpu-gpu-objects.ts
- cocos/gfx/webgpu/webgpu-input-assembler.ts
- cocos/gfx/webgpu/webgpu-pipeline-state.ts
- cocos/gfx/webgpu/webgpu-render-pass.ts
- cocos/gfx/webgpu/webgpu-texture.ts
- cocos/render-scene/scene/spot-light.ts
- cocos/rendering/pipeline-ubo.ts
- cocos/rendering/render-additive-light-queue.ts
- editor/assets/chunks/builtin/uniforms/cc-forward-light.chunk
- editor/assets/chunks/builtin/uniforms/cc-global.chunk
- editor/assets/chunks/common/lighting/attenuation.chunk
- editor/assets/chunks/common/lighting/attenuation.chunk.meta
- editor/assets/chunks/legacy/lighting.chunk
- editor/assets/chunks/legacy/shading-cluster-additive.chunk
- editor/assets/chunks/legacy/shading-standard-additive.chunk
- editor/assets/chunks/legacy/shading-toon.chunk
- editor/assets/chunks/lighting-models/model-functions/toon.chunk
- editor/assets/effects/pipeline/cluster-culling.effect
- native/cocos/renderer/pipeline/custom/NativeBuiltinUtils.cpp
- native/cocos/renderer/pipeline/custom/NativeBuiltinUtils.h
- native/cocos/renderer/pipeline/custom/NativeSetter.cpp
- native/cocos/scene/SphereLight.h
- native/cocos/scene/SpotLight.h
- native/tools/gfx-define-generator/generate.js

</details>



The Cocos Creator Rendering System transforms scene data into rendered images. It supports forward rendering, deferred rendering, and a programmable custom render pipeline built on a data-driven `RenderGraph`. All rendering backends are unified through the Graphics Abstraction Layer (GFX), which targets Vulkan, OpenGL ES 2/3, WebGL/WebGL2, WebGPU, and Metal. The system also includes dedicated subsystems for terrain, particles, and skeletal animation.

This page gives an architectural overview of the complete rendering system. Detailed documentation is split across child pages:

| Page | Subsystem | Key Classes |
|------|-----------|-------------|
| [3.1] | Graphics Abstraction Layer (GFX) | `Device`, `Buffer`, `Texture`, `CommandBuffer`, `Shader`, `RenderPass` |
| [3.2] | Forward and Deferred Pipelines | `ForwardPipeline`, `DeferredPipeline`, `RenderFlow`, `RenderStage`, `PipelineUBO` |
| [3.3] | Custom Render Pipelines | `WebPipeline`, `NativePipeline`, `RenderGraph`, `LayoutGraph`, `Executor`, `Compiler` |
| [3.4] | Scene and Model Rendering | `Model`, `SubModel`, `Pass`, `ProgramLib`, instanced/batched queues |
| [3.5] | Terrain Rendering | `Terrain`, `TerrainBlock`, `TerrainLod`, weight map blending |
| [3.6] | Particle System | `ParticleSystem`, CPU/GPU renderer paths, overtime animators, trail rendering |

## System Overview

The rendering system provides two generations of pipeline:

- **Classical pipeline** (`ForwardPipeline` / `DeferredPipeline`): A fixed hierarchy of `RenderPipeline` → `RenderFlow` → `RenderStage` objects. See page [3.2].
- **Custom pipeline** (`WebPipeline` / `NativePipeline`): A data-driven `RenderGraph` DAG built per-frame by user code, then compiled and executed. See page [3.3].

Both generations issue GPU commands through the GFX `Device` abstraction (page [3.1]).

### Diagram: Rendering System Dependency Overview

```mermaid
graph LR
    FP["ForwardPipeline"] --> Dev["Device (gfx/base/device)"]
    DP["DeferredPipeline"] --> Dev
    WP["WebPipeline"] --> Dev
    NP["NativePipeline"] --> Dev
    Dev --> WGL["WebGLDevice"]
    Dev --> WGL2["WebGL2Device"]
    Dev --> WGPU["WebGPUDevice"]
    Dev --> VK["CCVKDevice (Vulkan)"]
    Dev --> GLES3["GLES3Device"]
    Dev --> GLES2["GLES2Device"]
```

Sources:
- [cocos/gfx/webgl/webgl-device.ts:90-258]()
- [cocos/gfx/webgl2/webgl2-device.ts:1-80]()
- [cocos/gfx/webgpu/webgpu-device.ts:98-104]()
- [native/cocos/renderer/gfx-vulkan/VKDevice.cpp:79-98]()
- [native/cocos/renderer/gfx-gles3/GLES3Device.cpp:1-60]()
- [native/cocos/renderer/gfx-gles2/GLES2Device.cpp:1-60]()

### Diagram: Rendering System Code Entities

```mermaid
classDiagram
    class "RenderPipeline" {
        +RenderFlow* _flows
        +void render(const vector<Camera*>&)
        +void activate()
    }
    class "ForwardPipeline" {
        +ShadowFlow* _shadowFlow
        +ReflectionProbeFlow* _reflectionProbeFlow
        +ForwardFlow* _forwardFlow
    }
    class "DeferredPipeline" {
        +ShadowFlow* _shadowFlow
        +MainFlow* _mainFlow
    }
    class "RenderFlow" {
        +vector<RenderStage*> _stages
        +void render(Camera*)
    }
    class "RenderStage" {
        +void render(Camera*)
    }

    RenderPipeline <|-- ForwardPipeline
    RenderPipeline <|-- DeferredPipeline
    RenderPipeline "1" o-- "*" RenderFlow
    RenderFlow "1" o-- "*" RenderStage
    ForwardPipeline o-- ShadowFlow
    ForwardPipeline o-- ReflectionProbeFlow
    ForwardPipeline o-- ForwardFlow
    DeferredPipeline o-- ShadowFlow
    DeferredPipeline o-- MainFlow
    MainFlow o-- GbufferStage
    MainFlow o-- LightingStage
    MainFlow o-- TransparentStage
```

Sources:
- [native/cocos/renderer/pipeline/RenderPipeline.h:62-207]()
- [native/cocos/renderer/pipeline/forward/ForwardPipeline.h:38-64]()
- [native/cocos/renderer/pipeline/deferred/DeferredPipeline.h:42-84]()

## Rendering Pipeline Execution Flow

The rendering pipeline transforms scene data into a final image by executing a series of well-defined steps. The process is driven by the `RenderPipeline::render()` method, which coordinates flows, stages, and command buffer recording.

### Diagram: High-Level Pipeline Execution

```mermaid
sequenceDiagram
    participant "Application"
    participant "RenderPipeline"
    participant "RenderFlow"
    participant "RenderStage"
    participant "CommandBuffer"

    "Application"->>"RenderPipeline": render(cameras)
    "RenderPipeline"->>"RenderPipeline": updateMultiCameraUBO()
    "RenderPipeline"->>"RenderPipeline": updateGlobalUBO()

    loop "For each camera"
        "RenderPipeline"->>"RenderPipeline": sceneCulling(camera)
        "RenderPipeline"->>"RenderPipeline": validPunctualLightsCulling(camera)
        loop "For each RenderFlow"
            "RenderPipeline"->>"RenderFlow": render(camera)
            loop "For each RenderStage"
                "RenderFlow"->>"RenderStage": render(camera)
                "RenderStage"->>"RenderStage": dispenseRenderObject2Queues()
                "RenderStage"->>"CommandBuffer": record render commands
            end
        end
        "RenderPipeline"->>"RenderPipeline": frameGraph.compile()
        "RenderPipeline"->>"RenderPipeline": frameGraph.execute()
        "RenderPipeline"->>"RenderPipeline": frameGraph.reset()
        "RenderPipeline"->>"RenderPipeline": incCameraUBOOffset()
    end
    "RenderPipeline"->>"CommandBuffer": end()
    "RenderPipeline"->>"CommandBuffer": submit()
```

Sources:
- [native/cocos/renderer/pipeline/forward/ForwardPipeline.cpp:97-145]()
- [native/cocos/renderer/pipeline/deferred/DeferredPipeline.cpp:106-156]()
- [native/cocos/renderer/pipeline/RenderPipeline.cpp:104-112]()

## Uniform Buffer Organization

The rendering system uses Uniform Buffer Objects (UBOs) to efficiently transfer frequently-updated data to shaders. UBOs are categorized by their update frequency and purpose.

| UBO Type         | Purpose                  | Update Frequency      | Key Contents                        |
|------------------|-------------------------|----------------------|-------------------------------------|
| Global UBO       | Engine-wide constants   | Once per frame       | Time, screen size, debug flags      |
| Camera UBO       | Per-camera data         | Once per camera      | View/projection matrices, position  |
| Shadow UBO       | Shadow mapping data     | When shadows change  | Light matrices, shadow params       |
| Local UBO        | Per-object data         | For each model       | World matrix, material params       |
| Forward Light UBO| Light properties        | When lights change   | Light position, color, direction    |

### Diagram: UBO Code Entities

```mermaid
classDiagram
    class "UBOGlobal" {
        +TIME_OFFSET
        +SCREEN_SIZE_OFFSET
        +NATIVE_SIZE_OFFSET
        +COUNT
        +SIZE
        +BINDING
    }
    class "UBOCamera" {
        +MAT_VIEW_OFFSET
        +MAT_PROJ_OFFSET
        +CAMERA_POS_OFFSET
        +EXPOSURE_OFFSET
        +MAIN_LIT_DIR_OFFSET
        +MAIN_LIT_COLOR_OFFSET
        +COUNT
        +SIZE
        +BINDING
    }
    class "UBOShadow" {
        +MAT_LIGHT_VIEW_OFFSET
        +MAT_LIGHT_VIEW_PROJ_OFFSET
        +SHADOW_COLOR_OFFSET
        +COUNT
        +SIZE
        +BINDING
    }
    class "UBOForwardLight" {
        +LIGHT_POS_OFFSET
        +LIGHT_COLOR_OFFSET
        +LIGHT_SIZE_RANGE_ANGLE_OFFSET
        +LIGHT_DIR_OFFSET
        +COUNT
        +SIZE
        +BINDING
    }
```

Sources:
- [cocos/rendering/pipeline-ubo.ts:25-30]()
- [editor/assets/chunks/builtin/uniforms/cc-global.chunk:6-36]()
- [cocos/rendering/define.ts:25-30]()

## Forward Rendering Pipeline

The Forward Rendering Pipeline renders scene objects with lighting calculated directly during the object's rendering pass. This approach is simpler and can be more efficient for scenes with fewer lights.

```mermaid
graph TD
    subgraph "Forward Pipeline Stages"
        ForwardRender["ForwardPipeline::render()"] --> ShadowFlow["ShadowFlow"]
        ForwardRender --> ReflectionFlow["ReflectionProbeFlow"]
        ForwardRender --> FwdFlow["ForwardFlow"]
        
        ShadowFlow --> ShadowStage["ShadowStage"]
        ShadowStage --> ShadowMapQueue["ShadowMapBatchedQueue"]
        
        FwdFlow --> ForwardStage["ForwardStage"]
        ForwardStage --> RenderQueues["dispenseRenderObject2Queues()"]
        RenderQueues --> OpaqueQueue["RenderQueue (Opaque)"]
        RenderQueues --> InstancedQueue["RenderInstancedQueue"]
        RenderQueues --> AdditiveLightQueue["RenderAdditiveLightQueue"]
        RenderQueues --> ShadowQueue["PlanarShadowQueue"]
        RenderQueues --> TransparentQueue["RenderQueue (Transparent)"]
        ForwardStage --> UIPhase["UIPhase"]
    end
```

The key components in the forward pipeline include:

1. **ShadowFlow**: Handles shadow generation for all light types
2. **ReflectionProbeFlow**: Updates environment reflection probes
3. **ForwardFlow**: Main rendering flow that processes scene objects
4. **RenderAdditiveLightQueue**: Processes additional lights affecting objects
5. **PlanarShadowQueue**: Handles simple projected shadows on flat surfaces

Sources:
- [native/cocos/renderer/pipeline/forward/ForwardPipeline.cpp:53-96]()
- [native/cocos/renderer/pipeline/forward/ForwardStage.cpp:86-280]()
- [cocos/rendering/render-additive-light-queue.ts:117-150]()

### Forward Lighting Process

The Forward Lighting process handles multiple lights affecting objects by:

1. First drawing objects with the main directional light
2. Then using `RenderAdditiveLightQueue` to handle additional lights:
   - Gathers lights that affect each object
   - Updates light UBOs with position, color, range, etc.
   - Renders objects again, accumulating light contributions

```mermaid
graph TD
    subgraph "Additive Light Processing"
        Start["gatherLightPasses()"] --> ValidLights["Get validPunctualLights"]
        ValidLights --> UpdateUBO["updateUBOs()"]
        UpdateUBO --> UpdateDescriptors["updateLightDescriptorSet()"]
        UpdateDescriptors --> ProcessObjects["Process renderObjects"]
        
        ProcessObjects --> ObjectLoop["For each object"]
        ObjectLoop --> LightCulling["lightCulling()"]
        LightCulling --> ValidLights?["Any lights affect object?"]
        
        ValidLights? -- Yes --> AddRenderQueue["addRenderQueue()"]
        ValidLights? -- No --> NextObject["Next object"]
        
        AddRenderQueue --> BatchingCheck["Check batchingScheme"]
        BatchingCheck -- Instancing --> AddInstancedBuffer["Add to instancedQueue"]
        BatchingCheck -- None --> AddLightPass["Add to lightPasses"]
    end
```

Sources:
- [cocos/rendering/render-additive-light-queue.ts:152-165]()
- [cocos/rendering/render-additive-light-queue.ts:200-240]()

## Deferred Rendering Pipeline

The Deferred Rendering Pipeline separates geometry and lighting calculations into different passes. This approach can be more efficient for scenes with many lights.

```mermaid
graph TD
    subgraph "Deferred Pipeline Stages"
        DeferredRender["DeferredPipeline::render()"] --> ShadowFlow["ShadowFlow"]
        DeferredRender --> MainFlow["MainFlow"]
        
        ShadowFlow --> ShadowStage["ShadowStage"]
        ShadowStage --> ShadowMapQueue["ShadowMapBatchedQueue"]
        
        MainFlow --> GBufferStage["GbufferStage"]
        MainFlow --> LightingStage["LightingStage"]
        MainFlow --> TransparentStage["TransparentStage"]
        
        GBufferStage --> GBuffers["Render to G-Buffers"]
        GBuffers --> Albedo["AlbedoBuffer"]
        GBuffers --> Normal["NormalBuffer"]
        GBuffers --> Emissive["EmissiveBuffer"]
        GBuffers --> Depth["DepthBuffer"]
        
        Albedo --> LightCalc["Lighting Calculations"]
        Normal --> LightCalc
        Emissive --> LightCalc
        Depth --> LightCalc
        
        LightCalc --> FinalColor["Final Color Buffer"]
    end
```

The key components of deferred rendering include:

1. **GbufferStage**: Renders scene geometry data to multiple render targets
2. **LightingStage**: Applies lighting to the G-buffer data
3. **ClusterLightCulling**: Optional optimization for many lights
4. **TransparentStage**: Handles transparent objects using forward rendering

Sources:
- [native/cocos/renderer/pipeline/deferred/DeferredPipeline.cpp:58-218]()
- [native/cocos/renderer/pipeline/deferred/GbufferStage.cpp:46-235]()
- [native/cocos/renderer/pipeline/deferred/LightingStage.cpp:44-503]()

### Deferred Lighting Process

The Lighting Stage in deferred rendering:

1. Gathers and organizes all scene lights
2. Optionally uses cluster-based culling to optimize light assignment
3. Creates a full-screen lighting pass that applies all lights to the G-buffer data
4. Outputs the final lit scene to be composited with transparent objects

```mermaid
graph TD
    subgraph "Deferred Lighting Process"
        LightingStage["LightingStage::render()"] --> IsCluster["isClusterEnabled?"]
        
        IsCluster -- No --> GatherLights["gatherLights()"]
        IsCluster -- Yes --> ClusterCull["clusterLightCulling()"]
        
        GatherLights --> SetupLightingPass["Setup Lighting Pass"]
        ClusterCull --> SetupLightingPass
        
        SetupLightingPass --> ReadGBuffers["Read G-Buffers"]
        ReadGBuffers --> BindLightBuffer["Bind Light Buffers"]
        BindLightBuffer --> RenderFullscreen["Render Fullscreen Quad"]
        RenderFullscreen --> OutputColor["Output to Color Buffer"]
    end
```

Sources:
- [native/cocos/renderer/pipeline/deferred/LightingStage.cpp:115-352]()
- [native/cocos/renderer/pipeline/deferred/LightingStage.cpp:432-537]()

## Shadow System

The Shadow System supports multiple shadow rendering techniques:

1. **Shadow Maps**: Traditional depth-based shadows
2. **Cascaded Shadow Maps (CSM)**: Multi-resolution shadow maps for directional lights
3. **Planar Shadows**: Simple projected shadows for flat surfaces

```mermaid
graph TD
    subgraph "Shadow System Architecture"
        ShadowFlow["ShadowFlow"] --> ShadowStage["ShadowStage"]
        
        ShadowStage --> ShadowMapQueue["ShadowMapBatchedQueue"]
        ShadowStage --> PlanarShadowQueue["PlanarShadowQueue"]
        
        ShadowFlow --> LightCollecting["lightCollecting()"]
        LightCollecting --> DirectionalLight["Directional Light"]
        LightCollecting --> SpotLight["Spot Light"]
        
        DirectionalLight --> CSMCheck["isShadowFixedArea?"]
        CSMCheck -- Yes --> FixedArea["Fixed Area Shadow"]
        CSMCheck -- No --> CSMLayers["CSM Layers"]
        
        SpotLight --> SpotShadowMap["Spot Shadow Map"]
    end
```

Sources:
- [native/cocos/renderer/pipeline/shadow/ShadowFlow.cpp:44-362]()
- [native/cocos/renderer/pipeline/shadow/ShadowStage.cpp:44-178]()
- [native/cocos/renderer/pipeline/ShadowMapBatchedQueue.cpp:44-168]()
- [native/cocos/renderer/pipeline/PlanarShadowQueue.cpp:42-166]()

### Cascaded Shadow Maps

Cascaded Shadow Maps divide the camera frustum into multiple segments (or cascades), each with its own shadow map. This provides higher resolution shadows near the camera and lower resolution in the distance.

```mermaid
graph TD
    subgraph "CSM System"
        CSMLayers["CSMLayers"] --> Layer1["Layer 0 (Near)"]
        CSMLayers --> Layer2["Layer 1"]
        CSMLayers --> Layer3["Layer 2"]
        CSMLayers --> Layer4["Layer 3 (Far)"]
        
        Layer1 --> SplitNear1["splitNear"]
        Layer1 --> SplitFar1["splitFar"]
        Layer1 --> Atlas1["csmAtlas region"]
        
        Layer2 --> SplitNear2["splitNear"]
        Layer2 --> SplitFar2["splitFar"]
        Layer2 --> Atlas2["csmAtlas region"]
        
        ShadowFlow --> RenderCSM["renderStage()"]
        RenderCSM --> ProcessLevel["Process each CSM level"]
        ProcessLevel --> UpdateShadowUBO["updateShadowUBOLight()"]
        UpdateShadowUBO --> RenderShadowMap["render shadow map"]
    end
```

Sources:
- [native/cocos/renderer/pipeline/shadow/ShadowFlow.cpp:136-144]()
- [cocos/rendering/pipeline-ubo.ts:262-299]()

## Lighting System

The lighting system supports multiple light types with different properties:

| Light Type | Description | Key Properties |
|------------|-------------|---------------|
| Directional | Sun-like parallel light | Direction, illuminance, CSM level |
| Spot | Cone-shaped light | Position, direction, range, spotAngle |
| Point | Omnidirectional light | Position, range, luminance |
| Sphere | Area light with size | Position, size, range, luminance |
| Ranged Directional | Limited area directional | Position, direction, scale |

```mermaid
graph TD
    subgraph "Light Culling Process"
        LightCulling["lightCulling()"] --> For["For each light"]
        For --> LightType["Check light type"]
        
        LightType -- Sphere --> SphereTest["cullSphereLight()"]
        LightType -- Spot --> SpotTest["cullSpotLight()"]
        LightType -- Point --> PointTest["cullPointLight()"]
        LightType -- RangedDir --> RangedTest["cullRangedDirLight()"]
        
        SphereTest --> AABBCheck["model.worldBounds.aabbAabb(light.AABB)"]
        SpotTest --> AABBFrustum["model.worldBounds.aabbFrustum(light.frustum)"]
        PointTest --> PointAABB["model.worldBounds.aabbAabb(light.AABB)"]
        RangedTest --> RangedAABB["model.worldBounds.aabbAabb(rangedBox)"]
        
        AABBCheck -- Passed --> AddLight["Add light to affectedLights"]
        AABBFrustum -- Passed --> AddLight
        PointAABB -- Passed --> AddLight
        RangedAABB -- Passed --> AddLight
    end
```

Sources:
- [cocos/rendering/render-additive-light-queue.ts:69-87]()
- [cocos/rendering/render-additive-light-queue.ts:508-533]()
- [native/cocos/renderer/pipeline/deferred/LightingStage.cpp:115-351]()

## Frame Graph System

The Frame Graph is a core part of the rendering system that manages render passes, resource dependencies, and transitions. It models the rendering process as a directed acyclic graph (DAG), where nodes represent render passes and edges represent resource dependencies.

### Diagram: Frame Graph Example

```mermaid
graph TD
    subgraph "FrameGraph"
        "ShadowPass[ShadowPass]" --> "ShadowMap[ShadowMap Texture]"
        "GBufferPass[GBufferPass]" --> "AlbedoTex[AlbedoTexture]"
        "GBufferPass" --> "NormalTex[NormalTexture]"
        "GBufferPass" --> "EmissiveTex[EmissiveTexture]"
        "GBufferPass" --> "DepthTex[DepthTexture]"
        "ShadowMap" --> "LightingPass[LightingPass]"
        "AlbedoTex" --> "LightingPass"
        "NormalTex" --> "LightingPass"
        "EmissiveTex" --> "LightingPass"
        "DepthTex" --> "LightingPass"
        "LightingPass" --> "ColorTex[ColorTexture]"
        "ColorTex" --> "TransparentPass[TransparentPass]"
        "DepthTex" --> "TransparentPass"
        "TransparentPass" --> "FinalColor[FinalColorTexture]"
        "FinalColor" --> "PostProcessPass[PostProcessPass]"
        "PostProcessPass" --> "OutputTex[SwapchainTexture]"
    end
```

Frame Graph phases:
- **Setup**: Define resources and render targets
- **Compile**: Analyze dependencies and optimize execution order
- **Execute**: Run render passes in dependency order

Sources:
- [native/cocos/renderer/pipeline/forward/ForwardStage.cpp:156-279]()
- [native/cocos/renderer/pipeline/deferred/GbufferStage.cpp:104-235]()
- [native/cocos/renderer/pipeline/deferred/LightingStage.cpp:432-537]()

## Optimizations

The rendering system implements several optimization techniques:

1. **Frustum Culling**: Skip rendering objects outside the camera view
2. **Light Culling**: Determine which lights affect which objects
3. **Instancing**: Batch similar objects to reduce draw calls
4. **Occlusion Culling**: Skip objects that are occluded by others
5. **Clustered Light Culling**: Divide the view frustum into 3D grid cells for efficient light assignment

```mermaid
graph TD
    subgraph "Rendering Optimizations"
        SceneCulling["sceneCulling()"] --> FrustumCull["Frustum Culling"]
        SceneCulling --> LOD["Level of Detail"]
        SceneCulling --> Visibility["Visibility Check"]
        
        LightCulling["lightCulling()"] --> RangeCull["Range-based Culling"]
        LightCulling --> ShadowCull["Shadow Culling"]
        
        Batching["Batching"] --> Instancing["Instancing"]
        Batching --> StaticBatching["Static Batching"]
        
        ClusterCulling["ClusterLightCulling"] --> Grid3D["3D Grid of View Frustum"]
        Grid3D --> AssignLights["Assign Lights to Clusters"]
    end
```

Sources:
- [native/cocos/renderer/pipeline/RenderPipeline.cpp:329-351]()
- [native/cocos/renderer/pipeline/forward/ForwardStage.cpp:93-134]()
- [cocos/rendering/render-additive-light-queue.ts:69-87]()

## Conclusions

The Cocos Creator Rendering System provides a flexible architecture for implementing both forward and deferred rendering approaches. The system is designed around a pipeline of rendering flows and stages, with support for advanced features like shadow mapping, various light types, and optimizations for performance.

Developers can choose between the simpler forward rendering approach or the more complex but potentially more efficient deferred rendering approach based on their specific needs and target platforms.

Sources:
- [native/cocos/renderer/pipeline/RenderPipeline.h:62-207]()
- [native/cocos/renderer/pipeline/forward/ForwardPipeline.h:38-64]()
- [native/cocos/renderer/pipeline/deferred/DeferredPipeline.h:42-84]()

---

