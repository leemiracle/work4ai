<!-- source: DeepWiki mcp.deepwiki.com · repo google/filament · page 3 Rendering Pipeline · fetched 2026-11-12 -->

# Rendering Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- android/filament-android/src/main/cpp/View.cpp
- android/filament-android/src/main/java/com/google/android/filament/View.java
- build/common/test_list.txt
- filament/CMakeLists.txt
- filament/include/filament/View.h
- filament/src/Exposure.cpp
- filament/src/PostProcessManager.cpp
- filament/src/PostProcessManager.h
- filament/src/RenderPass.cpp
- filament/src/RenderPass.h
- filament/src/Renderer.cpp
- filament/src/RendererUtils.cpp
- filament/src/RendererUtils.h
- filament/src/ShadowMap.cpp
- filament/src/ShadowMap.h
- filament/src/ShadowMapManager.cpp
- filament/src/ShadowMapManager.h
- filament/src/View.cpp
- filament/src/details/Renderer.cpp
- filament/src/details/Renderer.h
- filament/src/details/View.cpp
- filament/src/details/View.h
- filament/src/fg/FrameGraph.cpp
- filament/src/fg/FrameGraph.h
- filament/test/filament_framegraph_test.cpp
- filament/test/filament_test_exposure.cpp

</details>



The Filament rendering pipeline defines how a 3D scene is transformed into a 2D image on the screen. This document explains the architecture and flow of the pipeline, detailing how scenes are processed from initial setup through to final presentation. 

## Pipeline Overview

Filament's rendering pipeline is designed around a deferred command buffer pattern with a streamlined, data-driven approach to rendering. The pipeline is orchestrated by the `Renderer` class which coordinates with `View` instances to process scenes. The rendering is structured as a series of passes managed by a frame graph system that automatically handles resource allocation and dependencies.

```mermaid
flowchart TD
    subgraph "Main Rendering Flow [Renderer.cpp]"
        begin["beginFrame()"] --> prepare["prepareScene()"]
        prepare --> render["renderFrame()"]
        render --> finish["endFrame()"]
    end

    subgraph "Scene Processing [View.cpp]"
        prepare --> cull["Frustum Culling"]
        cull --> shadow["Shadow Maps"]
        shadow --> color["Color Pass"]
        color --> post["Post Processing"]
    end

    subgraph "Pipeline Components"
        renderer["FRenderer"] --> view["FView"]
        view --> scene["FScene"]
        view --> frameGraph["FrameGraph"]
        view --> camera["FCamera"]
        frameGraph --> renderPass["RenderPass"]
        renderPass --> commandBuffer["Command"]
        scene --> renderables["RenderableSoa"]
        scene --> lights["LightSoa"]
    end
```

Sources: [filament/src/Renderer.cpp:41-80](), [filament/src/details/Renderer.h:70-92](), [filament/src/details/View.h:98-200](), [filament/src/RenderPass.cpp:108-175]()

## Key Components

### Renderer

The `Renderer` class is the entry point for rendering operations. It manages frame lifecycles and coordinates the rendering of multiple views. The internal implementation `FRenderer` tracks hardware features like `mIsFrameBufferFetchSupported` and manages the `TextureCache` for resource allocation.

```mermaid
classDiagram
    class Renderer {
        <<Interface>>
        +render(View) : void
        +beginFrame(SwapChain) : bool
        +endFrame() : void
    }

    class FRenderer {
        -mEngine : FEngine
        -mFrameSkipper : FrameSkipper
        -mRenderTargetHandle : Handle
        -mResourceAllocator : unique_ptr~TextureCache~
        +render(FView) : void
        +beginFrame(FSwapChain) : bool
        +endFrame() : void
    }

    Renderer <|-- FRenderer
```

Sources: [filament/src/Renderer.cpp:41-80](), [filament/src/details/Renderer.cpp:94-171](), [filament/src/details/Renderer.h:70-92]()

### View

The `View` class encapsulates all the state needed for rendering a scene from a specific camera perspective. `FView::prepare()` is the core method where culling, lighting setup, and shadow preparation occur before actual drawing commands are generated.

For details, see [Frame Orchestration and RenderPass System](#3.1).

Sources: [filament/src/View.cpp:24-119](), [filament/src/details/View.h:98-205](), [filament/src/details/View.cpp:116-180]()

### FrameGraph

The `FrameGraph` system provides a declarative API for defining rendering passes. It tracks resource dependencies (reads/writes) to build a `DependencyGraph`, which is then compiled to cull unused passes and optimize resource lifetimes.

For details, see [FrameGraph System](#3.2).

Sources: [filament/src/fg/FrameGraph.cpp:81-132](), [filament/src/fg/FrameGraph.cpp:133-187]()

### Post-Processing

Managed by `PostProcessManager`, this system handles effects like Bloom, TAA, SSAO, and Color Grading. It uses the `FrameGraph` to chain these effects efficiently, often utilizing subpasses on TBDR (Tile-Based Deferred Rendering) architectures to minimize memory bandwidth.

For details, see [Post-Processing Effects](#3.3).

Sources: [filament/src/PostProcessManager.cpp:226-250](), [filament/src/PostProcessManager.h:74-210]()

### Shadow Mapping

The `ShadowMapManager` coordinates the generation of shadow maps for directional, spot, and point lights. It manages a shadow atlas or texture array and computes light-space matrices for Cascaded Shadow Maps (CSM) and other techniques.

For details, see [Shadow Mapping System](#3.4).

Sources: [filament/src/ShadowMap.cpp:61-99](), [filament/src/ShadowMapManager.cpp:134-189]()

## Rendering Pipeline Flow

Filament's rendering pipeline follows a specific sequence from setup to presentation:

```mermaid
sequenceDiagram
    participant App as Application
    participant Renderer as FRenderer
    participant View as FView
    participant FG as FrameGraph
    participant RP as RenderPass
    participant Driver as DriverAPI

    App->>Renderer: beginFrame(swapChain)
    Renderer->>View: prepare()
    View->>View: frustum culling & light setup
    View->>FG: define passes (Shadow, Color, Post)
    FG->>FG: compile() (cull & optimize)
    Renderer->>FG: execute()
    FG->>RP: appendCommands()
    RP->>Driver: dispatch commands
    Renderer->>Driver: commit/present
    App->>Renderer: endFrame()
```

Sources: [filament/src/details/Renderer.cpp:278-330](), [filament/src/RenderPass.cpp:142-175](), [filament/src/fg/FrameGraph.cpp:133-160]()

### Command Generation and Sorting

A `RenderPass` collects `Command` structures, which are 64-bit keys containing sorting information (material ID, depth, etc.). `RenderPass::sortCommands()` ensures opaque objects are rendered front-to-back for Z-culling, while transparent objects are rendered back-to-front.

```mermaid
flowchart TD
    subgraph "Command Encoding [RenderPass.h]"
        key["64-bit Command Key"]
        key --> pass["Pass Type (Depth/Color)"]
        key --> material["Material ID"]
        key --> depth["Z-depth"]
    end

    subgraph "Optimization"
        sort["sortCommands()"] --> instancing["instanceify()"]
        instancing --> batch["Draw Call Batching"]
    end
```

Sources: [filament/src/RenderPass.cpp:487-570](), [filament/src/RenderPass.h:66-172]()

### Summary of Sub-systems

| System | Primary Class | Responsibility |
| :--- | :--- | :--- |
| **Orchestration** | `FRenderer` / `FView` | Frame lifecycle, visibility, and high-level pass sequencing. |
| **FrameGraph** | `FrameGraph` | Resource dependency tracking and pass optimization. |
| **Post-Processing** | `PostProcessManager` | Bloom, TAA, Color Grading, and effect chaining. |
| **Shadows** | `ShadowMapManager` | Light-space projections and shadow map atlas management. |

Sources: [filament/src/details/Renderer.h](), [filament/src/details/View.h](), [filament/src/fg/FrameGraph.h](), [filament/src/PostProcessManager.h](), [filament/src/ShadowMapManager.h]()

---

