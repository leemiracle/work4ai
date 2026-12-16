<!-- source: DeepWiki mcp.deepwiki.com · repo o3de/o3de · extra page RPI Pass System and Scene · fetched 2026-11-12 -->

# RPI Pass System and Scene

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Code/Editor/TrackView/AtomOutputFrameCapture.cpp
- Code/Editor/TrackView/AtomOutputFrameCapture.h
- Code/Framework/AzFramework/AzFramework/Visibility/OcclusionBus.cpp
- Code/Framework/AzFramework/AzFramework/Visibility/OcclusionBus.h
- Gems/Atom/Feature/Common/Assets/ShaderLib/Atom/Features/PBR/DefaultObjectSrg.azsli
- Gems/Atom/Feature/Common/Assets/ShaderLib/Atom/Features/Skin/SkinObjectSrg.azsli
- Gems/Atom/Feature/Common/Assets/Shaders/Reflections/ReflectionProbeBlendWeight.azsl
- Gems/Atom/Feature/Common/Assets/Shaders/Reflections/ReflectionProbeRenderInner.azsl
- Gems/Atom/Feature/Common/Assets/Shaders/Reflections/ReflectionProbeRenderObjectSrg.azsli
- Gems/Atom/Feature/Common/Assets/Shaders/Reflections/ReflectionProbeRenderOuter.azsl
- Gems/Atom/Feature/Common/Assets/Shaders/Silhouette/SilhouetteGather.shader
- Gems/Atom/Feature/Common/Code/CMakeLists.txt
- Gems/Atom/Feature/Common/Code/Include/Atom/Feature/ReflectionProbe/ReflectionProbeFeatureProcessorInterface.h
- Gems/Atom/Feature/Common/Code/Include/Atom/Feature/RenderCommon.h
- Gems/Atom/Feature/Common/Code/Include/Atom/Feature/Utils/FrameCaptureBus.h
- Gems/Atom/Feature/Common/Code/Include/Atom/Feature/Utils/GpuBufferHandler.h
- Gems/Atom/Feature/Common/Code/Source/FrameCaptureSystemComponent.cpp
- Gems/Atom/Feature/Common/Code/Source/FrameCaptureSystemComponent.h
- Gems/Atom/Feature/Common/Code/Source/OcclusionCullingPlane/OcclusionCullingPlane.cpp
- Gems/Atom/Feature/Common/Code/Source/PostProcessing/BlendColorGradingLutsPass.cpp
- Gems/Atom/Feature/Common/Code/Source/ReflectionProbe/ReflectionProbe.cpp
- Gems/Atom/Feature/Common/Code/Source/ReflectionProbe/ReflectionProbe.h
- Gems/Atom/Feature/Common/Code/Source/ReflectionProbe/ReflectionProbeFeatureProcessor.cpp
- Gems/Atom/Feature/Common/Code/Source/ReflectionProbe/ReflectionProbeFeatureProcessor.h
- Gems/Atom/Feature/Common/Code/Source/Utils/GpuBufferHandler.cpp
- Gems/Atom/RHI/Code/Include/Atom/RHI.Reflect/UnifiedAttachmentDescriptor.h
- Gems/Atom/RHI/Code/Include/Atom/RHI/ScopeProducerFunction.h
- Gems/Atom/RHI/Code/Source/RHI.Reflect/Base.cpp
- Gems/Atom/RHI/Code/Source/RHI.Reflect/UnifiedAttachmentDescriptor.cpp
- Gems/Atom/RHI/DX12/Code/Source/RHI/BufferPool.cpp
- Gems/Atom/RHI/Vulkan/Code/Source/RHI/BufferPoolResolver.cpp
- Gems/Atom/RPI/Code/Include/Atom/RPI.Public/Buffer/Buffer.h
- Gems/Atom/RPI/Code/Include/Atom/RPI.Public/Buffer/BufferSystemInterface.h
- Gems/Atom/RPI/Code/Include/Atom/RPI.Public/Buffer/RingBuffer.h
- Gems/Atom/RPI/Code/Include/Atom/RPI.Public/Culling.h
- Gems/Atom/RPI/Code/Include/Atom/RPI.Public/Pass/AttachmentReadback.h
- Gems/Atom/RPI/Code/Include/Atom/RPI.Public/Pass/CopyPass.h
- Gems/Atom/RPI/Code/Include/Atom/RPI.Public/Pass/FullscreenTrianglePass.h
- Gems/Atom/RPI/Code/Include/Atom/RPI.Public/Pass/ParentPass.h
- Gems/Atom/RPI/Code/Include/Atom/RPI.Public/Pass/Pass.h
- Gems/Atom/RPI/Code/Include/Atom/RPI.Public/Pass/PassAttachment.h
- Gems/Atom/RPI/Code/Include/Atom/RPI.Public/Pass/PassSystem.h
- Gems/Atom/RPI/Code/Include/Atom/RPI.Public/Pass/PassSystemInterface.h
- Gems/Atom/RPI/Code/Include/Atom/RPI.Public/Pass/RenderPass.h
- Gems/Atom/RPI/Code/Include/Atom/RPI.Public/RenderPipeline.h
- Gems/Atom/RPI/Code/Include/Atom/RPI.Public/Scene.h
- Gems/Atom/RPI/Code/Include/Atom/RPI.Public/SceneBus.h
- Gems/Atom/RPI/Code/Include/Atom/RPI.Public/Shader/ShaderReloadNotificationBus.h
- Gems/Atom/RPI/Code/Include/Atom/RPI.Public/Shader/ShaderVariant.h
- Gems/Atom/RPI/Code/Include/Atom/RPI.Public/View.h
- Gems/Atom/RPI/Code/Include/Atom/RPI.Reflect/Pass/ComputePassData.h
- Gems/Atom/RPI/Code/Include/Atom/RPI.Reflect/Pass/CopyPassData.h
- Gems/Atom/RPI/Code/Include/Atom/RPI.Reflect/Pass/DownsampleMipChainPassData.h
- Gems/Atom/RPI/Code/Include/Atom/RPI.Reflect/Pass/EnvironmentCubeMapPassData.h
- Gems/Atom/RPI/Code/Include/Atom/RPI.Reflect/Pass/FullscreenTrianglePassData.h
- Gems/Atom/RPI/Code/Include/Atom/RPI.Reflect/Pass/PassAttachmentReflect.h
- Gems/Atom/RPI/Code/Include/Atom/RPI.Reflect/Pass/PassData.h
- Gems/Atom/RPI/Code/Include/Atom/RPI.Reflect/Pass/PassTemplate.h
- Gems/Atom/RPI/Code/Include/Atom/RPI.Reflect/Pass/RasterPassData.h
- Gems/Atom/RPI/Code/Include/Atom/RPI.Reflect/Pass/RenderPassData.h
- Gems/Atom/RPI/Code/Include/Atom/RPI.Reflect/Pass/RenderToTexturePassData.h
- Gems/Atom/RPI/Code/Include/Atom/RPI.Reflect/Pass/SlowClearPassData.h
- Gems/Atom/RPI/Code/Include/Atom/RPI.Reflect/System/PipelineRenderSettings.h
- Gems/Atom/RPI/Code/Source/RPI.Public/Buffer/Buffer.cpp
- Gems/Atom/RPI/Code/Source/RPI.Public/Buffer/BufferPool.cpp
- Gems/Atom/RPI/Code/Source/RPI.Public/Buffer/BufferSystem.cpp
- Gems/Atom/RPI/Code/Source/RPI.Public/Buffer/RingBuffer.cpp
- Gems/Atom/RPI/Code/Source/RPI.Public/Culling.cpp
- Gems/Atom/RPI/Code/Source/RPI.Public/DllMain.cpp
- Gems/Atom/RPI/Code/Source/RPI.Public/Pass/AttachmentReadback.cpp
- Gems/Atom/RPI/Code/Source/RPI.Public/Pass/CopyPass.cpp
- Gems/Atom/RPI/Code/Source/RPI.Public/Pass/FullscreenTrianglePass.cpp
- Gems/Atom/RPI/Code/Source/RPI.Public/Pass/ParentPass.cpp
- Gems/Atom/RPI/Code/Source/RPI.Public/Pass/Pass.cpp
- Gems/Atom/RPI/Code/Source/RPI.Public/Pass/PassAttachment.cpp
- Gems/Atom/RPI/Code/Source/RPI.Public/Pass/PassSystem.cpp
- Gems/Atom/RPI/Code/Source/RPI.Public/Pass/RenderPass.cpp
- Gems/Atom/RPI/Code/Source/RPI.Public/RenderPipeline.cpp
- Gems/Atom/RPI/Code/Source/RPI.Public/Scene.cpp
- Gems/Atom/RPI/Code/Source/RPI.Public/Shader/ShaderVariant.cpp
- Gems/Atom/RPI/Code/Source/RPI.Public/View.cpp
- Gems/Atom/RPI/Code/Source/RPI.Reflect/Base.cpp
- Gems/Atom/RPI/Code/Source/RPI.Reflect/Pass/PassAttachmentReflect.cpp
- Gems/Atom/RPI/Code/Source/RPI.Reflect/Pass/PassData.cpp
- Gems/Atom/RPI/Code/Tests/System/CullingTests.cpp
- Gems/Atom/Tools/AtomToolsFramework/Code/Include/AtomToolsFramework/PreviewRenderer/PreviewContent.h
- Gems/Atom/Tools/AtomToolsFramework/Code/Include/AtomToolsFramework/PreviewRenderer/PreviewRendererCaptureRequest.h
- Gems/Atom/Tools/AtomToolsFramework/Code/Include/AtomToolsFramework/PreviewRenderer/PreviewRendererInterface.h
- Gems/Atom/Tools/AtomToolsFramework/Code/Include/AtomToolsFramework/PreviewRenderer/PreviewRendererSystemRequestBus.h
- Gems/Atom/Tools/AtomToolsFramework/Code/Source/PreviewRenderer/PreviewRenderer.cpp
- Gems/Atom/Tools/AtomToolsFramework/Code/Source/PreviewRenderer/PreviewRenderer.h
- Gems/Atom/Tools/AtomToolsFramework/Code/Source/PreviewRenderer/PreviewRendererCaptureState.cpp
- Gems/Atom/Tools/AtomToolsFramework/Code/Source/PreviewRenderer/PreviewRendererCaptureState.h
- Gems/Atom/Tools/AtomToolsFramework/Code/Source/PreviewRenderer/PreviewRendererIdleState.cpp
- Gems/Atom/Tools/AtomToolsFramework/Code/Source/PreviewRenderer/PreviewRendererIdleState.h
- Gems/Atom/Tools/AtomToolsFramework/Code/Source/PreviewRenderer/PreviewRendererLoadState.cpp
- Gems/Atom/Tools/AtomToolsFramework/Code/Source/PreviewRenderer/PreviewRendererLoadState.h
- Gems/Atom/Tools/AtomToolsFramework/Code/Source/PreviewRenderer/PreviewRendererState.h
- Gems/AtomLyIntegration/CommonFeatures/Code/Source/ReflectionProbe/EditorReflectionProbeComponent.cpp
- Gems/AtomLyIntegration/CommonFeatures/Code/Source/ReflectionProbe/EditorReflectionProbeComponent.h
- Gems/AtomLyIntegration/CommonFeatures/Code/Source/ReflectionProbe/ReflectionProbeComponentController.cpp
- Gems/AtomLyIntegration/CommonFeatures/Code/Source/ReflectionProbe/ReflectionProbeComponentController.h
- Gems/WhiteBox/Code/Source/Platform/Linux/PAL_linux.cmake
- Gems/WhiteBox/Code/Source/Rendering/Atom/WhiteBoxBuffer.h
- Registry/Platform/Android/bootstrap_overrides.setreg
- Registry/Platform/Linux/bootstrap_overrides.setreg
- Registry/Platform/Mac/bootstrap_overrides.setreg
- Registry/Platform/Windows/bootstrap_overrides.setreg
- Registry/Platform/iOS/bootstrap_overrides.setreg
- Registry/bootstrap.setreg

</details>



The Render Pipeline Interface (RPI) provides a high-level hardware-agnostic abstraction for managing how a scene is rendered. It orchestrates the flow of data through a tree of passes, manages scene-level resources via Feature Processors, handles culling and view management, configures render pipelines, and supports frame captures and attachment readbacks.

## Render Pipeline and Pass System

The RPI Pass System is a hierarchical framework where every rendering operation is encapsulated in a `Pass`. These passes are organized into a tree structure, with the `PassSystem` managing the root of the entire hierarchy [Gems/Atom/RPI/Code/Source/RPI.Public/Pass/PassSystem.cpp:100-115]().

### Pass Hierarchy and Lifecycle
A `Pass` can be a leaf node (e.g., `RenderPass`, `ComputePass`, `FullscreenTrianglePass`) or a container node (`ParentPass`). The hierarchy allows for modular rendering logic where child passes inherit state and connections from their parents.

| Class | Responsibility |
| :--- | :--- |
| `AZ::RPI::Pass` | Base class for all passes; manages name, path, and enabled state [Gems/Atom/RPI/Code/Include/Atom/RPI.Public/Pass/Pass.h:100-101](). |
| `AZ::RPI::ParentPass` | A pass that contains and manages a list of child passes [Gems/Atom/RPI/Code/Include/Atom/RPI.Public/Pass/ParentPass.h:28-30](). |
| `AZ::RPI::RenderPass` | A leaf pass specifically for rasterization, managing render targets and depth-stencil attachments [Gems/Atom/RPI/Code/Source/RPI.Public/Pass/RenderPass.cpp:33-34](). |
| `AZ::RPI::SwapChainPass` | A specialized pass that outputs to a window's swap chain [Gems/Atom/RPI/Code/Source/RPI.Public/RenderPipeline.cpp:102-105](). |
| `AZ::RPI::FullscreenTrianglePass` | A specialized `RenderPass` that renders a single triangle covering the viewport, often used for post-processing [Gems/Atom/RPI/Code/Source/RPI.Public/Pass/FullscreenTrianglePass.cpp:31-44](). |

### Pass Data Flow
Passes interact via **Attachments** (Images or Buffers) and **Slots**. A `PassTemplate` defines the expected inputs and outputs [Gems/Atom/RPI/Code/Source/RPI.Public/Pass/Pass.cpp:69-73](), while a `PassRequest` or `RenderPipelineDescriptor` configures actual connections at runtime [Gems/Atom/RPI/Code/Source/RPI.Public/Pass/PassSystem.cpp:84-85]().

#### Code Entity Mapping: Pass Construction
The following diagram illustrates the relationship between descriptors and the resulting pass hierarchy.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["RenderingIntentJsonOrAsset"]
        B["RuntimeInstantiation"]
    end

    subgraph "CodeEntitySpace"
        A --> C["AZ::RPI::RenderPipelineDescriptor"]
        C --> D["AZ::RPI::PassTemplate"]
        D --> E["AZ::RPI::PassRequest"]
        
        E --> F["AZ::RPI::PassSystem::CreatePassFromRequest"]
        F --> G["AZ::RPI::Pass::Pass"]
        G -- "ParentChild" --> H["AZ::RPI::ParentPass"]
        H -- "Contains" --> G
    end
```
Sources: [Gems/Atom/RPI/Code/Source/RPI.Public/RenderPipeline.cpp:30-56](), [Gems/Atom/RPI/Code/Source/RPI.Public/Pass/Pass.cpp:46-95](), [Gems/Atom/RPI/Code/Source/RPI.Public/Pass/PassSystem.cpp:146-161]().

Sources: [Gems/Atom/RPI/Code/Source/RPI.Public/Pass/Pass.cpp:46-95](), [Gems/Atom/RPI/Code/Include/Atom/RPI.Public/Pass/Pass.h:100-165](), [Gems/Atom/RPI/Code/Source/RPI.Public/Pass/PassSystem.cpp:100-115]()

## Scene Management

An `AZ::RPI::Scene` represents a collection of objects to be rendered and the systems required to process them. It bridges the gap between the high-level world (Entities/Components) and the low-level render pipeline.

### Key Components of a Scene
1. **Feature Processors**: Specialized modules that manage specific rendering features (e.g., `MeshFeatureProcessor`). They handle the per-frame update logic for their respective components.
2. **Culling Scene**: Manages spatial acceleration structures via `AZ::RPI::CullingScene` and `AzFramework::IVisibilitySystem` [Gems/Atom/RPI/Code/Source/RPI.Public/Scene.cpp:40-41]().
3. **Shader Resource Groups (SRGs)**: The `Scene` maintains a Scene-level SRG for global constants like time or global lighting data [Gems/Atom/RPI/Code/Source/RPI.Public/Scene.cpp:48-53]().

### Scene Lifecycle
The `Scene` must be activated to initialize its sub-systems. During `Activate()`, it processes queued pass changes and activates all attached Feature Processors [Gems/Atom/RPI/Code/Source/RPI.Public/Scene.cpp:140-160]().

Sources: [Gems/Atom/RPI/Code/Source/RPI.Public/Scene.cpp:35-56](), [Gems/Atom/RPI/Code/Source/RPI.Public/Scene.cpp:106-112](), [Gems/Atom/RPI/Code/Source/RPI.Public/Scene.cpp:140-160]()

## Culling and View Management

The RPI uses a `View` to represent a camera or observer. The culling system determines which objects are visible to a `View` and prepares them for rendering.

### View Configuration
A `View` encapsulates:
* **Transform Matrices**: World-to-View, View-to-Clip, and World-to-Clip [Gems/Atom/RPI/Code/Source/RPI.Public/View.cpp:185-199]().
* **Draw List Mask**: Filters which types of objects (`DrawListTags`) this view is interested in [Gems/Atom/RPI/Code/Source/RPI.Public/View.cpp:84-92]().
* **View SRG**: Per-view constants (e.g., `m_worldToClipMatrix`) used by shaders [Gems/Atom/RPI/Code/Source/RPI.Public/View.cpp:107-115]().

### Culling Implementation
Culling is performed by `AZ::RPI::CullingScene`. It identifies `Cullable` entries that intersect the view frustum by interacting with the `AzFramework::IVisibilitySystem` [Gems/Atom/RPI/Code/Source/RPI.Public/Culling.cpp:127-137]().

#### Data Flow: Culling to Submission
The process of transforming a visible object into a GPU command is as follows:

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        A["VisibilityCheck"]
        B["ItemCollection"]
        C["GPUSubmission"]
    end

    subgraph "CodeEntitySpace"
        A --> D["AZ::RPI::CullingScene::RegisterOrUpdateCullable"]
        D -- "Intersection" --> E["AZ::RPI::Cullable"]
        E -- "Provides" --> F["AZ::RHI::DrawPacket"]
        F -- "AddTo" --> G["AZ::RPI::View::AddDrawPacket"]
        G -- "Storage" --> H["AZ::RHI::DrawListContext"]
        H -- "ConsumedBy" --> I["AZ::RHI::FrameGraphExecuter"]
    end
```
Sources: [Gems/Atom/RPI/Code/Source/RPI.Public/View.cpp:117-121](), [Gems/Atom/RPI/Code/Source/RPI.Public/Culling.cpp:127-137]().

Sources: [Gems/Atom/RPI/Code/Source/RPI.Public/View.cpp:48-71](), [Gems/Atom/RPI/Code/Source/RPI.Public/Culling.cpp:127-137](), [Gems/Atom/RPI/Code/Include/Atom/RPI.Public/View.h:47-94]()

## Render Pipeline Configuration

The `RenderPipeline` ties a `Scene`, a `View`, and a `Pass` hierarchy together. It is responsible for executing the frame graph logic.

### Render Pipeline Initialization
A pipeline can be created from an asset or for a specific window/image:
* **`CreateRenderPipelineForWindow`**: Initializes a `SwapChainPass` as the root [Gems/Atom/RPI/Code/Source/RPI.Public/RenderPipeline.cpp:86-108]().
* **`CreateRenderPipelineForImage`**: Configures a pipeline to render into an offscreen texture by overriding image attachments [Gems/Atom/RPI/Code/Source/RPI.Public/RenderPipeline.cpp:110-166]().

### Frame Execution Flow
1. **Pass Discovery**: The `RenderPipeline` traverses the `PassTree` to collect all active passes.
2. **Frame Graph Building**: Each pass implements `BuildInternal` and `PrepareInternal` to register its attachments and requirements with the `RHI::FrameGraphBuilder`.
3. **Compilation**: The `RHI::FrameScheduler` compiles the graph, resolving resource lifetimes and barriers.
4. **Execution**: The GPU commands recorded in passes are dispatched via the frame graph execution context.

### Important Classes and Functions
| Entity | Location | Description |
| :--- | :--- | :--- |
| `PassSystem::ProcessQueuedChanges` | [Gems/Atom/RPI/Code/Source/RPI.Public/Pass/PassSystem.cpp:116]() | Synchronizes pass tree hierarchy changes before rendering. |
| `RenderPass::BuildRenderAttachmentConfiguration` | [Gems/Atom/RPI/Code/Source/RPI.Public/Pass/RenderPass.cpp:156]() | Maps RPI pass bindings to RHI render target layouts. |
| `View::UpdateViewToWorldMatrix` | [Gems/Atom/RPI/Code/Source/RPI.Public/View.cpp:175]() | Updates camera spatial data and triggers matrix recalculations. |

Sources: [Gems/Atom/RPI/Code/Source/RPI.Public/RenderPipeline.cpp:30-108](), [Gems/Atom/RPI/Code/Source/RPI.Public/Pass/PassSystem.cpp:146-181](), [Gems/Atom/RPI/Code/Source/RPI.Public/Pass/RenderPass.cpp:156-157]()

## Frame Capture and Attachment Readback

The RPI provides infrastructure for capturing rendered frames and reading back data from pass attachments (such as images and buffers) back to CPU-accessible memory.

### AttachmentReadback Class
The `AZ::RPI::AttachmentReadback` class manages asynchronous readback operations from GPU render targets or buffers [Gems/Atom/RPI/Code/Source/RPI.Public/Pass/AttachmentReadback.cpp:102-123](). 
* It binds a target `PassAttachment` using `ReadPassAttachment()` [Gems/Atom/RPI/Code/Source/RPI.Public/Pass/AttachmentReadback.cpp:102]() and sets up fences and synchronization objects (`RHI::Fence`) [Gems/Atom/RPI/Code/Source/RPI.Public/Pass/AttachmentReadback.cpp:43-46]().
* It uses scope producer functions (`RHI::ScopeProducerFunctionNoData`) to inject copy or decompose passes into the frame graph [Gems/Atom/RPI/Code/Source/RPI.Public/Pass/AttachmentReadback.cpp:86-90]().

### Frame Capture System Component
The `FrameCaptureSystemComponent` integrates readback results with various file encoders (e.g., PNG, PPM, DDS) to output screenshots and debugging images to disk [Gems/Atom/Feature/Common/Code/Source/FrameCaptureSystemComponent.cpp:74-152](). It supports multi-threaded channel swizzle tasks (e.g., BGRA to RGBA conversion) using task graphs or job completion objects [Gems/Atom/Feature/Common/Code/Source/FrameCaptureSystemComponent.cpp:92-149]().

Sources: [Gems/Atom/RPI/Code/Source/RPI.Public/Pass/AttachmentReadback.cpp:35-93](), [Gems/Atom/Feature/Common/Code/Source/FrameCaptureSystemComponent.cpp:74-152]()

---

