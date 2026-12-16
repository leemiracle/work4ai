<!-- source: DeepWiki mcp.deepwiki.com · repo o3de/o3de · extra page Mesh Rendering and Feature Processors · fetched 2026-11-12 -->

# Mesh Rendering and Feature Processors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Code/Editor/Include/ObjectEvent.h
- Code/Framework/AzCore/AzCore/EBus/Event.h
- Code/Framework/AzCore/AzCore/EBus/Event.inl
- Code/Framework/AzCore/AzCore/Math/Frustum.cpp
- Code/Framework/AzCore/AzCore/Math/Frustum.h
- Code/Framework/AzCore/AzCore/Math/Frustum.inl
- Code/Framework/AzCore/AzCore/Math/Internal/SimdMathCommon_neonDouble.inl
- Code/Framework/AzCore/Tests/EventTests.cpp
- Code/Framework/AzFramework/AzFramework/Entity/EntityDebugDisplayBus.h
- Code/Framework/AzFramework/AzFramework/Gem/GemInfo.cpp
- Code/Framework/AzFramework/Tests/OctreePerformanceTests.cpp
- Gems/Atom/Feature/Common/Assets/Materials/Special/ShadowCatcher.azsl
- Gems/Atom/Feature/Common/Assets/Passes/EnvironmentCubeMapPipeline.pass
- Gems/Atom/Feature/Common/Assets/Passes/FullscreenShadow.pass
- Gems/Atom/Feature/Common/Assets/Passes/LowEndPipeline.pass
- Gems/Atom/Feature/Common/Assets/Passes/MainPipeline.pass
- Gems/Atom/Feature/Common/Assets/Passes/ShadowParent.pass
- Gems/Atom/Feature/Common/Assets/Passes/ToolsPipeline.pass
- Gems/Atom/Feature/Common/Assets/ShaderLib/Atom/Features/PBR/Decals.azsli
- Gems/Atom/Feature/Common/Assets/ShaderLib/Atom/Features/PBR/Lights/SimplePointLight.azsli
- Gems/Atom/Feature/Common/Assets/ShaderLib/Atom/Features/PBR/Lights/SimpleSpotLight.azsli
- Gems/Atom/Feature/Common/Assets/ShaderLib/Atom/Features/RayTracing/RayTracingSceneSrg.azsli
- Gems/Atom/Feature/Common/Assets/ShaderLib/Atom/Features/RayTracing/RayTracingSceneUtils.azsli
- Gems/Atom/Feature/Common/Assets/ShaderLib/Atom/Features/Shadow/BicubicPcfFilters.azsli
- Gems/Atom/Feature/Common/Assets/ShaderLib/Atom/Features/Shadow/DirectionalLightShadow.azsli
- Gems/Atom/Feature/Common/Assets/ShaderLib/Atom/Features/Shadow/DirectionalLightShadowCalculator.azsli
- Gems/Atom/Feature/Common/Assets/ShaderLib/Atom/Features/Shadow/ReceiverPlaneDepthBias.azsli
- Gems/Atom/Feature/Common/Assets/ShaderResourceGroups/CoreLights/ViewSrg.azsli
- Gems/Atom/Feature/Common/Assets/ShaderResourceGroups/Decals/ViewSrg.azsli
- Gems/Atom/Feature/Common/Assets/Shaders/LightCulling/LightCulling.azsl
- Gems/Atom/Feature/Common/Assets/Shaders/Shadow/FullscreenShadow.azsl
- Gems/Atom/Feature/Common/Assets/Shaders/Shadow/FullscreenShadow.shader
- Gems/Atom/Feature/Common/Code/Include/Atom/Feature/CoreLights/DirectionalLightFeatureProcessorInterface.h
- Gems/Atom/Feature/Common/Code/Include/Atom/Feature/CoreLights/DiskLightFeatureProcessorInterface.h
- Gems/Atom/Feature/Common/Code/Include/Atom/Feature/CoreLights/PointLightFeatureProcessorInterface.h
- Gems/Atom/Feature/Common/Code/Include/Atom/Feature/CoreLights/PolygonLightFeatureProcessorInterface.h
- Gems/Atom/Feature/Common/Code/Include/Atom/Feature/CoreLights/SimpleSpotLightFeatureProcessorInterface.h
- Gems/Atom/Feature/Common/Code/Include/Atom/Feature/Decals/DecalFeatureProcessorInterface.h
- Gems/Atom/Feature/Common/Code/Include/Atom/Feature/Mesh/MeshCommon.h
- Gems/Atom/Feature/Common/Code/Include/Atom/Feature/Mesh/MeshFeatureProcessorInterface.h
- Gems/Atom/Feature/Common/Code/Include/Atom/Feature/RayTracing/RayTracingFeatureProcessorInterface.h
- Gems/Atom/Feature/Common/Code/Mocks/MockMeshFeatureProcessor.h
- Gems/Atom/Feature/Common/Code/Source/AuxGeom/AuxGeomDrawQueue.cpp
- Gems/Atom/Feature/Common/Code/Source/AuxGeom/AuxGeomDrawQueue.h
- Gems/Atom/Feature/Common/Code/Source/CoreLights/CapsuleLightFeatureProcessor.cpp
- Gems/Atom/Feature/Common/Code/Source/CoreLights/DirectionalLightFeatureProcessor.cpp
- Gems/Atom/Feature/Common/Code/Source/CoreLights/DirectionalLightFeatureProcessor.h
- Gems/Atom/Feature/Common/Code/Source/CoreLights/DiskLightFeatureProcessor.cpp
- Gems/Atom/Feature/Common/Code/Source/CoreLights/DiskLightFeatureProcessor.h
- Gems/Atom/Feature/Common/Code/Source/CoreLights/LightCommon.cpp
- Gems/Atom/Feature/Common/Code/Source/CoreLights/PointLightFeatureProcessor.cpp
- Gems/Atom/Feature/Common/Code/Source/CoreLights/PointLightFeatureProcessor.h
- Gems/Atom/Feature/Common/Code/Source/CoreLights/PolygonLightFeatureProcessor.cpp
- Gems/Atom/Feature/Common/Code/Source/CoreLights/PolygonLightFeatureProcessor.h
- Gems/Atom/Feature/Common/Code/Source/CoreLights/QuadLightFeatureProcessor.cpp
- Gems/Atom/Feature/Common/Code/Source/CoreLights/SimplePointLightFeatureProcessor.cpp
- Gems/Atom/Feature/Common/Code/Source/CoreLights/SimplePointLightFeatureProcessor.h
- Gems/Atom/Feature/Common/Code/Source/CoreLights/SimpleSpotLightFeatureProcessor.cpp
- Gems/Atom/Feature/Common/Code/Source/CoreLights/SimpleSpotLightFeatureProcessor.h
- Gems/Atom/Feature/Common/Code/Source/Decals/DecalTextureArrayFeatureProcessor.cpp
- Gems/Atom/Feature/Common/Code/Source/Decals/DecalTextureArrayFeatureProcessor.h
- Gems/Atom/Feature/Common/Code/Source/Mesh/MeshFeatureProcessor.cpp
- Gems/Atom/Feature/Common/Code/Source/Mesh/MeshFeatureProcessor.h
- Gems/Atom/Feature/Common/Code/Source/Mesh/MeshInstanceGroupList.cpp
- Gems/Atom/Feature/Common/Code/Source/Mesh/MeshInstanceGroupList.h
- Gems/Atom/Feature/Common/Code/Source/Mesh/MeshInstanceManager.h
- Gems/Atom/Feature/Common/Code/Source/RayTracing/RayTracingAccelerationStructurePass.cpp
- Gems/Atom/Feature/Common/Code/Source/RayTracing/RayTracingAccelerationStructurePass.h
- Gems/Atom/Feature/Common/Code/Source/RayTracing/RayTracingFeatureProcessor.cpp
- Gems/Atom/Feature/Common/Code/Source/RayTracing/RayTracingFeatureProcessor.h
- Gems/Atom/Feature/Common/Code/Source/RayTracing/RayTracingPass.cpp
- Gems/Atom/Feature/Common/Code/Source/Shadows/FullscreenShadowPass.cpp
- Gems/Atom/Feature/Common/Code/Source/Shadows/FullscreenShadowPass.h
- Gems/Atom/RHI/Assets/ShaderLib/Atom/RHI/IndexFormat.azsli
- Gems/Atom/RHI/Assets/atom_rhi_asset_files.cmake
- Gems/Atom/RHI/Code/Include/Atom/RHI.Reflect/IndexFormat.h
- Gems/Atom/RHI/Code/Include/Atom/RHI.Reflect/Viewport.h
- Gems/Atom/RHI/Code/Include/Atom/RHI/DeviceIndexBufferView.h
- Gems/Atom/RHI/Code/Include/Atom/RHI/RayTracingCompactionQueryPool.h
- Gems/Atom/RHI/Code/Source/RHI.Reflect/IndexFormat.cpp
- Gems/Atom/RHI/Code/Source/RHI/DeviceIndexBufferView.cpp
- Gems/Atom/RHI/Code/Source/RHI/RayTracingCompactionQueryPool.cpp
- Gems/Atom/RHI/Code/atom_rhi_reflect_files.cmake
- Gems/Atom/RPI/Assets/ShaderLib/Atom/RPI/ShaderResourceGroups/DefaultDrawSrg.azsli
- Gems/Atom/RPI/Assets/ShaderLib/Atom/RPI/VertexBufferOperations.azsli
- Gems/Atom/RPI/Code/Include/Atom/RPI.Public/AuxGeom/AuxGeomDraw.h
- Gems/Atom/RPI/Code/Include/Atom/RPI.Public/MeshDrawPacket.h
- Gems/Atom/RPI/Code/Include/Atom/RPI.Public/Pass/PassUtils.h
- Gems/Atom/RPI/Code/Source/RPI.Public/MeshDrawPacket.cpp
- Gems/Atom/RPI/Code/Source/RPI.Public/Pass/PassUtils.cpp
- Gems/Atom/Utils/Code/Include/Atom/Utils/StableDynamicArray.h
- Gems/Atom/Utils/Code/Include/Atom/Utils/StableDynamicArray.inl
- Gems/Atom/Utils/Code/Tests/StableDynamicArrayTests.cpp
- Gems/AtomLyIntegration/AtomBridge/Code/Source/AtomDebugDisplayViewportInterface.cpp
- Gems/AtomLyIntegration/AtomBridge/Code/Source/AtomDebugDisplayViewportInterface.h
- Gems/AtomLyIntegration/CommonFeatures/Code/Include/AtomLyIntegration/CommonFeatures/CoreLights/AreaLightBus.h
- Gems/AtomLyIntegration/CommonFeatures/Code/Include/AtomLyIntegration/CommonFeatures/CoreLights/AreaLightComponentConfig.h
- Gems/AtomLyIntegration/CommonFeatures/Code/Include/AtomLyIntegration/CommonFeatures/CoreLights/DirectionalLightBus.h
- Gems/AtomLyIntegration/CommonFeatures/Code/Include/AtomLyIntegration/CommonFeatures/CoreLights/DirectionalLightComponentConfig.h
- Gems/AtomLyIntegration/CommonFeatures/Code/Include/AtomLyIntegration/CommonFeatures/Decals/DecalBus.h
- Gems/AtomLyIntegration/CommonFeatures/Code/Include/AtomLyIntegration/CommonFeatures/Decals/DecalComponentConfig.h
- Gems/AtomLyIntegration/CommonFeatures/Code/Include/AtomLyIntegration/CommonFeatures/Mesh/MeshComponentBus.h
- Gems/AtomLyIntegration/CommonFeatures/Code/Source/CoreLights/AreaLightComponentConfig.cpp
- Gems/AtomLyIntegration/CommonFeatures/Code/Source/CoreLights/AreaLightComponentController.cpp
- Gems/AtomLyIntegration/CommonFeatures/Code/Source/CoreLights/AreaLightComponentController.h
- Gems/AtomLyIntegration/CommonFeatures/Code/Source/CoreLights/DirectionalLightComponentConfig.cpp
- Gems/AtomLyIntegration/CommonFeatures/Code/Source/CoreLights/DirectionalLightComponentController.cpp
- Gems/AtomLyIntegration/CommonFeatures/Code/Source/CoreLights/DirectionalLightComponentController.h
- Gems/AtomLyIntegration/CommonFeatures/Code/Source/CoreLights/DiskLightDelegate.cpp
- Gems/AtomLyIntegration/CommonFeatures/Code/Source/CoreLights/DiskLightDelegate.h
- Gems/AtomLyIntegration/CommonFeatures/Code/Source/CoreLights/EditorAreaLightComponent.cpp
- Gems/AtomLyIntegration/CommonFeatures/Code/Source/CoreLights/EditorDirectionalLightComponent.cpp
- Gems/AtomLyIntegration/CommonFeatures/Code/Source/CoreLights/LightDelegateBase.h
- Gems/AtomLyIntegration/CommonFeatures/Code/Source/CoreLights/LightDelegateInterface.h
- Gems/AtomLyIntegration/CommonFeatures/Code/Source/CoreLights/SimpleSpotLightDelegate.cpp
- Gems/AtomLyIntegration/CommonFeatures/Code/Source/CoreLights/SimpleSpotLightDelegate.h
- Gems/AtomLyIntegration/CommonFeatures/Code/Source/CoreLights/SphereLightDelegate.cpp
- Gems/AtomLyIntegration/CommonFeatures/Code/Source/CoreLights/SphereLightDelegate.h
- Gems/AtomLyIntegration/CommonFeatures/Code/Source/CubeMapCapture/EditorCubeMapCaptureComponent.cpp
- Gems/AtomLyIntegration/CommonFeatures/Code/Source/CubeMapCapture/EditorCubeMapRenderer.cpp
- Gems/AtomLyIntegration/CommonFeatures/Code/Source/CubeMapCapture/EditorCubeMapRenderer.h
- Gems/AtomLyIntegration/CommonFeatures/Code/Source/Decals/DecalComponentController.cpp
- Gems/AtomLyIntegration/CommonFeatures/Code/Source/Decals/DecalComponentController.h
- Gems/AtomLyIntegration/CommonFeatures/Code/Source/Decals/EditorDecalComponent.cpp
- Gems/AtomLyIntegration/CommonFeatures/Code/Source/Decals/EditorDecalComponent.h
- Gems/AtomLyIntegration/CommonFeatures/Code/Source/Mesh/EditorMeshComponent.cpp
- Gems/AtomLyIntegration/CommonFeatures/Code/Source/Mesh/EditorMeshComponent.h
- Gems/AtomLyIntegration/CommonFeatures/Code/Source/Mesh/EditorMeshStats.cpp
- Gems/AtomLyIntegration/CommonFeatures/Code/Source/Mesh/EditorMeshStats.h
- Gems/AtomLyIntegration/CommonFeatures/Code/Source/Mesh/EditorMeshStatsSerializer.cpp
- Gems/AtomLyIntegration/CommonFeatures/Code/Source/Mesh/EditorMeshStatsSerializer.h
- Gems/AtomLyIntegration/CommonFeatures/Code/Source/Mesh/MeshComponentController.cpp
- Gems/AtomLyIntegration/CommonFeatures/Code/Source/Mesh/MeshComponentController.h
- Gems/AtomLyIntegration/EMotionFXAtom/Code/Source/AtomActorInstance.cpp
- Gems/AtomLyIntegration/EMotionFXAtom/Code/Source/AtomActorInstance.h
- Gems/DebugDraw/Code/Source/DebugDrawObbComponent.h
- Gems/DebugDraw/Code/Source/DebugDrawSystemComponent.cpp
- Gems/DebugDraw/Code/Source/DebugDrawSystemComponent.h
- Gems/DiffuseProbeGrid/Assets/Shaders/DiffuseGlobalIllumination/diffuseprobegridrender-nomsaa_dx12_0.azshadervariant
- Gems/DiffuseProbeGrid/Assets/Shaders/DiffuseGlobalIllumination/diffuseprobegridrender-nomsaa_null_0.azshadervariant
- Gems/DiffuseProbeGrid/Assets/Shaders/DiffuseGlobalIllumination/diffuseprobegridrender_dx12_0.azshadervariant
- Gems/DiffuseProbeGrid/Assets/Shaders/DiffuseGlobalIllumination/diffuseprobegridrender_null_0.azshadervariant
- Gems/DiffuseProbeGrid/Code/Include/DiffuseProbeGrid/DiffuseProbeGridFeatureProcessorInterface.h
- Gems/DiffuseProbeGrid/Code/Source/Components/DiffuseProbeGridComponentController.cpp
- Gems/DiffuseProbeGrid/Code/Source/Components/DiffuseProbeGridComponentController.h
- Gems/DiffuseProbeGrid/Code/Source/EditorComponents/EditorDiffuseProbeGridComponent.cpp
- Gems/DiffuseProbeGrid/Code/Source/EditorComponents/EditorDiffuseProbeGridComponent.h
- Gems/DiffuseProbeGrid/Code/Source/Render/DiffuseProbeGrid.cpp
- Gems/DiffuseProbeGrid/Code/Source/Render/DiffuseProbeGrid.h
- Gems/DiffuseProbeGrid/Code/Source/Render/DiffuseProbeGridFeatureProcessor.cpp
- Gems/DiffuseProbeGrid/Code/Source/Render/DiffuseProbeGridFeatureProcessor.h
- Gems/DiffuseProbeGrid/Code/Source/Render/DiffuseProbeGridRayTracingPass.cpp
- Gems/DiffuseProbeGrid/Code/Source/Render/DiffuseProbeGridRenderPass.cpp
- Gems/DiffuseProbeGrid/Code/Source/Render/DiffuseProbeGridVisualizationAccelerationStructurePass.cpp
- Gems/DiffuseProbeGrid/Code/Source/Render/DiffuseProbeGridVisualizationPreparePass.cpp
- Gems/DiffuseProbeGrid/Code/Source/Render/DiffuseProbeGridVisualizationRayTracingPass.cpp
- Gems/Terrain/Assets/Shaders/Terrain/Terrain_DepthPass.shader

</details>



The mesh rendering subsystem in O3DE's Atom renderer is responsible for transforming high-level model assets into optimized GPU draw commands. This process is managed primarily by the `MeshFeatureProcessor`, which handles draw packet generation, Level of Detail (LOD) selection, hardware instancing, and integration with lighting and ray tracing systems.

## MeshFeatureProcessor and Model Instances

The `MeshFeatureProcessor` is the central authority for managing visual mesh geometry within a `Render::Scene` [Gems/Atom/Feature/Common/Code/Source/Mesh/MeshFeatureProcessor.cpp:25-25](). It acts as a bridge between the Component Entity system (via `MeshComponentController`) and the Render Pipeline Interface (RPI).

### Key Responsibilities
*   **Model Lifetime**: Managing `ModelDataInstance` objects which represent a specific instance of an `RPI::Model` [Gems/Atom/Feature/Common/Code/Source/Mesh/MeshFeatureProcessor.cpp:60-63]().
*   **Draw Packet Management**: Generating and updating `RPI::MeshDrawPacket` objects that encapsulate all RHI-level draw information [Gems/Atom/RPI/Code/Source/RPI.Public/MeshDrawPacket.cpp:36-49]().
*   **Visibility and Culling**: Providing the `RPI::Cullable` data used by the culling system to determine visibility per view [Gems/Atom/Feature/Common/Code/Source/Mesh/MeshFeatureProcessor.cpp:20-20]().
*   **Notification Integration**: The processor enables scene notifications to respond to changes in the environment [Gems/Atom/Feature/Common/Code/Source/Mesh/MeshFeatureProcessor.cpp:105-105]().

### Data Flow: Component to Draw Packet
The following diagram illustrates how a `MeshComponent` results in a rendered frame.

**Mesh Rendering Pipeline**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User places Mesh Component"]
        B["Engine renders frame"]
    end

    subgraph "Code Entity Space"
        C["MeshComponentController"]
        D["MeshFeatureProcessor"]
        E["ModelDataInstance"]
        F["MeshDrawPacket"]
        G["RHI::DrawItem"]

        C -- "SetModelAsset()" --> D
        D -- "AcquireMesh()" --> E
        E -- "Generates" --> F
        F -- "Update()" --> G
    end

    A --> C
    G --> B
```
Sources: [Gems/AtomLyIntegration/CommonFeatures/Code/Source/Mesh/MeshComponentController.cpp:101-103](), [Gems/Atom/Feature/Common/Code/Source/Mesh/MeshFeatureProcessor.cpp:60-63](), [Gems/Atom/RPI/Code/Source/RPI.Public/MeshDrawPacket.cpp:188-191]()

## Draw Packet Generation

An `RPI::MeshDrawPacket` is a collection of `RHI::DrawItem` objects, where each item typically represents a single material pass (e.g., Depth, Forward, Shadow) for a specific mesh [Gems/Atom/RPI/Code/Source/RPI.Public/MeshDrawPacket.cpp:36-57]().

### Packet Composition
*   **Shader Variants**: The packet selects specific shader variants based on global options and per-mesh flags like `o_meshInstancingIsEnabled` [Gems/Atom/Feature/Common/Code/Source/Mesh/MeshFeatureProcessor.cpp:55-56]().
*   **SRG Management**: It binds the `ObjectSrg`, which contains per-instance data such as world transforms and hit-testing IDs [Gems/Atom/RPI/Code/Source/RPI.Public/MeshDrawPacket.cpp:46-46]().
*   **Root Constants**: For performance, the processor can use Root Constants to pass instance offsets directly to the shader. The `MeshFeatureProcessor` caches the `m_rootConstantInstanceDataOffset` from the shader's root constant layout [Gems/Atom/Feature/Common/Code/Source/Mesh/MeshFeatureProcessor.cpp:65-82]().

Sources: [Gems/Atom/RPI/Code/Source/RPI.Public/MeshDrawPacket.cpp:36-57](), [Gems/Atom/Feature/Common/Code/Source/Mesh/MeshFeatureProcessor.cpp:53-56](), [Gems/Atom/Feature/Common/Code/Source/Mesh/MeshFeatureProcessor.cpp:65-82]()

## Hardware Instancing

Atom supports hardware instancing to reduce CPU overhead when rendering many identical meshes. This is toggled via the `r_meshInstancingEnabled` CVar [Gems/Atom/Feature/Common/Code/Source/Mesh/MeshFeatureProcessor.cpp:127-127]().

### Implementation Details
1.  **Bucket Sorting**: Instances are grouped into "buckets" based on shared materials and geometry. The batch size for the first stage of the bucket sort is controlled by `r_meshInstancingBucketSortScatterBatchSize` [Gems/Atom/Feature/Common/Code/Source/Mesh/MeshFeatureProcessor.cpp:58-63]().
2.  **Instance Buffer**: The `MeshFeatureProcessor` manages a dynamic GPU buffer containing the transform and data for all instances in a group.
3.  **Draw Call Consolidation**: Instead of multiple draw calls, a single `DrawIndexedInstanced` call is issued with the instance count.
4.  **Transparency**: Instancing for transparent objects can be enabled separately via `r_meshInstancingEnabledForTransparentObjects` [Gems/Atom/Feature/Common/Code/Source/Mesh/MeshFeatureProcessor.cpp:134-134]().

Sources: [Gems/Atom/Feature/Common/Code/Source/Mesh/MeshFeatureProcessor.cpp:58-63](), [Gems/Atom/Feature/Common/Code/Source/Mesh/MeshFeatureProcessor.cpp:127-141]()

## LOD Management

LOD management is handled through the `RPI::Cullable` structure. The engine supports multiple LOD selection modes defined in `RPI::Cullable::LodType` [Gems/AtomLyIntegration/CommonFeatures/Code/Source/Mesh/MeshComponentController.h:57-57]():

| LOD Type | Description |
| :--- | :--- |
| `Default` | Uses the standard distance/coverage based selection. |
| `SpecificLod` | Forces the mesh to a specific LOD index [Gems/AtomLyIntegration/CommonFeatures/Code/Source/Mesh/MeshComponentController.cpp:105-108](). |
| `ScreenCoverage` | Selects LOD based on the percentage of the screen the mesh occupies [Gems/AtomLyIntegration/CommonFeatures/Code/Source/Mesh/MeshComponentController.cpp:100-103](). |

Sources: [Gems/AtomLyIntegration/CommonFeatures/Code/Source/Mesh/MeshComponentController.h:57-58](), [Gems/AtomLyIntegration/CommonFeatures/Code/Source/Mesh/MeshComponentController.cpp:100-108]()

## Ray Tracing and Acceleration Structures

Ray tracing is managed by the `RayTracingFeatureProcessor`. It coordinates the building of Bottom-Level Acceleration Structures (BLAS) for individual meshes and the Top-Level Acceleration Structure (TLAS) for the scene [Gems/Atom/Feature/Common/Code/Source/RayTracing/RayTracingFeatureProcessor.cpp:44-47]().

### BLAS and TLAS Integration
*   **Mesh Registration**: When a mesh is added to the scene, `AddMesh` is called to create or reference a BLAS [Gems/Atom/Feature/Common/Code/Source/RayTracing/RayTracingFeatureProcessor.h:81-81]().
*   **Skinned Meshes**: For animated characters, the `RayTracingFeatureProcessor` triggers BLAS updates every frame to reflect the current vertex positions. Skinned meshes are tracked in `m_skinnedBlasIds` [Gems/Atom/Feature/Common/Code/Source/RayTracing/RayTracingFeatureProcessor.h:106-106]().
*   **Procedural Geometry**: Support exists for procedural geometry (e.g., spheres, AABBs) which requires an intersection shader registered via `RegisterProceduralGeometryType` [Gems/Atom/Feature/Common/Code/Source/RayTracing/RayTracingFeatureProcessor.cpp:103-108]().
*   **Scene SRG**: The TLAS and scene-wide ray tracing resources are exposed to shaders via the `RayTracingSceneSrg` [Gems/Atom/Feature/Common/Code/Source/RayTracing/RayTracingFeatureProcessor.cpp:79-81]().

**Ray Tracing Code Entities**
```mermaid
graph LR
    subgraph "Core Systems"
        A["RayTracingFeatureProcessor"]
        B["MeshFeatureProcessorInterface"]
    end

    subgraph "RHI Objects"
        C["RHI::RayTracingTlas"]
        D["RHI::RayTracingBlas"]
        F["RHI::RayTracingCompactionQueryPool"]
    end

    subgraph "Shaders"
        E["RayTracingSceneSrg"]
    end

    A -- "Uses" --> B
    A -- "Manages" --> C
    A -- "Builds per Mesh" --> D
    A -- "Queries Compaction" --> F
    C -- "Exposed via" --> E
```
Sources: [Gems/Atom/Feature/Common/Code/Source/RayTracing/RayTracingFeatureProcessor.cpp:57-59](), [Gems/Atom/Feature/Common/Code/Source/RayTracing/RayTracingFeatureProcessor.cpp:69-69](), [Gems/Atom/Feature/Common/Code/Source/RayTracing/RayTracingFeatureProcessor.cpp:79-81](), [Gems/Atom/Feature/Common/Code/Source/RayTracing/RayTracingFeatureProcessor.cpp:91-92]()

## Lighting Feature Processors

Lighting is handled by specialized processors like the `DirectionalLightFeatureProcessor`. This processor manages directional lights and their associated shadow maps [Gems/Atom/Feature/Common/Code/Source/CoreLights/DirectionalLightFeatureProcessor.cpp:152-155]().

*   **Shadow Cascades**: Supports cascaded shadow maps (CSM) for directional lights, typically configured via `CascadeShadowCameraConfiguration`.
*   **Shadow Filtering**: Supports multiple filtering methods (None, PCF, ESM, ESM-PCF) controlled by global constants and shader options [Gems/Atom/Feature/Common/Assets/Shaders/Shadow/FullscreenShadow.azsl:51-61]().
*   **Fullscreen Shadow Pass**: A specialized compute or pixel shader pass (`FullscreenShadow.azsl`) calculates screen-space shadows by sampling shadow maps and depth [Gems/Atom/Feature/Common/Assets/Shaders/Shadow/FullscreenShadow.azsl:155-173]().

Sources: [Gems/Atom/Feature/Common/Code/Source/CoreLights/DirectionalLightFeatureProcessor.cpp:152-155](), [Gems/Atom/Feature/Common/Assets/Shaders/Shadow/FullscreenShadow.azsl:51-61](), [Gems/Atom/Feature/Common/Assets/Shaders/Shadow/FullscreenShadow.azsl:155-173]()

## Decals

The `DecalTextureArrayFeatureProcessor` manages screen-space and mesh-projected decals. It uses a `GpuBufferHandler` to maintain a list of active decals in GPU memory [Gems/Atom/Feature/Common/Code/Source/Decals/DecalTextureArrayFeatureProcessor.cpp:55-65]().

### Decal Implementation
*   **Texture Arrays**: Decals are packed into texture arrays to allow multiple different decal materials to be rendered in a single pass. The system tracks these in `m_materialToTextureArrayLookupTable` [Gems/Atom/Feature/Common/Code/Source/Decals/DecalTextureArrayFeatureProcessor.cpp:134-135]().
*   **Culling**: The processor performs frustum culling on decals to populate buffers used during the lighting pass [Gems/Atom/Feature/Common/Code/Source/Decals/DecalTextureArrayFeatureProcessor.cpp:102-120]().
*   **Buffer Management**: Decal data is stored in a `DecalData` structure containing transforms and texture indices, which is updated on the GPU via `m_decalBufferHandler.UpdateBuffer` [Gems/Atom/Feature/Common/Code/Source/Decals/DecalTextureArrayFeatureProcessor.cpp:150-154]().

Sources: [Gems/Atom/Feature/Common/Code/Source/Decals/DecalTextureArrayFeatureProcessor.cpp:55-65](), [Gems/Atom/Feature/Common/Code/Source/Decals/DecalTextureArrayFeatureProcessor.cpp:134-135](), [Gems/Atom/Feature/Common/Code/Source/Decals/DecalTextureArrayFeatureProcessor.cpp:150-154]()

---

