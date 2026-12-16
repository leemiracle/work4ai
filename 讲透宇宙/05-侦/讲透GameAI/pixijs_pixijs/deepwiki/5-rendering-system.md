<!-- source: DeepWiki mcp.deepwiki.com · repo pixijs/pixijs · page 5 Rendering System · fetched 2026-11-12 -->

# Rendering System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/rendering/renderers/gl/GlBackBufferSystem.ts
- src/rendering/renderers/gl/WebGLRenderer.ts
- src/rendering/renderers/gl/context/GlContextSystem.ts
- src/rendering/renderers/gpu/WebGPURenderer.ts
- src/rendering/renderers/shared/system/AbstractRenderer.ts
- src/rendering/renderers/shared/system/SharedSystems.ts
- tests/visual/scenes/compressed-textures/restore-context.scene.ts

</details>



The Rendering System forms the core foundation of PixiJS's graphics rendering capabilities. It provides an abstracted, system-based architecture that supports multiple rendering backends (WebGL and WebGPU) while managing GPU resources, render targets, and the rendering pipeline. This system handles the low-level details of interfacing with graphics APIs, context management, and coordinating the various subsystems required for efficient 2D graphics rendering.

For information about the batching and optimization of rendering commands, see [Batching System](#5.2). For details about render pipes that process different display object types, see [Render Pipes](#5.3). For texture management and GPU resource handling, see [Texture System](#6). For low-level resource management like buffers and uniform groups, see [Resource Management](#5.4).

## Architecture Overview

The Rendering System is built around the `AbstractRenderer` base class which provides a plugin-based architecture where functionality is distributed across specialized systems. Each renderer is composed of multiple systems that handle specific aspects of rendering, from context management to resource handling.

### Renderer Class Hierarchy

The following diagram illustrates the relationship between the base renderer and its concrete implementations.

Title: Renderer Class Hierarchy
```mermaid
classDiagram
    class AbstractRenderer {
        <<abstract>>
        +type: number
        +name: string
        +runners: Runners
        +renderPipes: PIPES
        +render(options: RenderOptions)
        +resize(width, height, resolution)
        +clear(options: ClearOptions)
        +init(options)
        +destroy(options)
    }
    
    class WebGLRenderer {
        +gl: GlRenderingContext
        +constructor()
    }
    
    class WebGPURenderer {
        +gpu: GPU
        +constructor()
    }
    
    AbstractRenderer <|-- WebGLRenderer
    AbstractRenderer <|-- WebGPURenderer
    
    class RendererConfig {
        +type: number
        +name: string
        +systems: SystemConstructor[]
        +renderPipes: PipeConstructor[]
        +renderPipeAdaptors: any[]
    }
    
    AbstractRenderer --> RendererConfig
```

Sources: [src/rendering/renderers/shared/system/AbstractRenderer.ts:158-164](), [src/rendering/renderers/gl/WebGLRenderer.ts:93-95](), [src/rendering/renderers/gpu/WebGPURenderer.ts:95-97](), [src/rendering/renderers/shared/system/AbstractRenderer.ts:49-59]()

### System-Based Architecture

The renderer delegates functionality to specialized systems that implement the `System` interface. These systems are automatically registered and managed through the renderer's lifecycle via the `extensions` manager.

Title: System Registration and Organization
```mermaid
graph TB
    subgraph "AbstractRenderer"
        SystemRunner["SystemRunner"]
        SystemsHash["_systemsHash"]
        RenderPipes["renderPipes"]
    end
    
    subgraph "SharedSystems"
        ViewSystem["ViewSystem"]
        BackgroundSystem["BackgroundSystem"]
        HelloSystem["HelloSystem"]
        GenerateTextureSystem["GenerateTextureSystem"]
    end
    
    subgraph "DefaultWebGLSystems"
        GlContextSystem["GlContextSystem"]
        GlBufferSystem["GlBufferSystem"]
        GlTextureSystem["GlTextureSystem"]
        GlRenderTargetSystem["GlRenderTargetSystem"]
        GlShaderSystem["GlShaderSystem"]
        GlStateSystem["GlStateSystem"]
        GlBackBufferSystem["GlBackBufferSystem"]
    end
    
    subgraph "DefaultWebGPUSystems"
        GpuDeviceSystem["GpuDeviceSystem"]
        GpuBufferSystem["GpuBufferSystem"]
        GpuTextureSystem["GpuTextureSystem"]
        GpuRenderTargetSystem["GpuRenderTargetSystem"]
        GpuShaderSystem["GpuShaderSystem"]
        PipelineSystem["PipelineSystem"]
        GpuEncoderSystem["GpuEncoderSystem"]
    end
    
    SystemRunner --> ViewSystem
    SystemRunner --> BackgroundSystem
    SystemRunner --> HelloSystem
    
    SystemRunner --> GlContextSystem
    SystemRunner --> GlBufferSystem
    SystemRunner --> GlRenderTargetSystem
    
    SystemRunner --> GpuDeviceSystem
    SystemRunner --> GpuBufferSystem
    SystemRunner --> PipelineSystem
```

Sources: [src/rendering/renderers/shared/system/AbstractRenderer.ts:472-512](), [src/rendering/renderers/gl/WebGLRenderer.ts:31-47](), [src/rendering/renderers/gpu/WebGPURenderer.ts:30-45](), [src/rendering/renderers/shared/system/SharedSystems.ts:29-42]()

## Renderer Implementations

### AbstractRenderer

The `AbstractRenderer` class provides the foundation for all renderer implementations. It manages the system lifecycle through `SystemRunner` instances, handles rendering operations, and provides a unified interface for both WebGL and WebGPU backends.

Key responsibilities include:
- **System Lifecycle**: Managing `init`, `destroy`, and `contextChange` runners [src/rendering/renderers/shared/system/AbstractRenderer.ts:138-149]().
- **Rendering Pipeline**: The `render` method coordinates with `RenderGroup` and `RenderPipe` systems to draw containers [src/rendering/renderers/shared/system/AbstractRenderer.ts:282-343]().
- **Viewport Management**: Resizing the screen and view via the `ViewSystem` [src/rendering/renderers/shared/system/AbstractRenderer.ts:351-361]().

### WebGL & WebGPU Renderers

PixiJS provides two primary concrete renderers. For deep technical details on their implementation, see [WebGL & WebGPU Renderers](#5.1).

| Renderer | API Backend | Core System Focus |
|--------|---------|---------|
| `WebGLRenderer` | WebGL 2 (Primary) / WebGL 1 | State management, Framebuffer binding, Shader compilation [src/rendering/renderers/gl/WebGLRenderer.ts:129-143](). |
| `WebGPURenderer` | WebGPU | Pipeline caching, Command Encoders, Bind Groups [src/rendering/renderers/gpu/WebGPURenderer.ts:128-141](). |

Sources: [src/rendering/renderers/gl/WebGLRenderer.ts:98-143](), [src/rendering/renderers/gpu/WebGPURenderer.ts:100-141]()

## Core Rendering Systems

### View System

The `ViewSystem` manages the main canvas element attached to the DOM. It handles canvas creation, resizing, and maintains the `screen` rectangle.

- **Canvas Management**: Creates a canvas via `DOMAdapter` if none is provided [src/rendering/renderers/shared/view/ViewSystem.ts:176]().
- **Resolution**: Handles high-DPI scaling through `resolution` and `autoDensity` [src/rendering/renderers/shared/view/ViewSystem.ts:119-153]().
- **Root RenderTarget**: Maintains the primary `RenderTarget` that wraps the canvas texture [src/rendering/renderers/shared/view/ViewSystem.ts:179-183]().

Sources: [src/rendering/renderers/shared/view/ViewSystem.ts:71-187]()

### Render Target System

The `RenderTargetSystem` manages where the GPU draws pixels. It supports rendering to the screen (canvas) or to textures (Render-to-Texture).

- **Abstraction**: Uses `RenderTargetAdaptor` to bridge WebGL (`GlRenderTargetAdaptor`) and WebGPU (`GpuRenderTargetAdaptor`) implementations [src/rendering/renderers/shared/renderTarget/RenderTargetSystem.ts:62-173]().
- **State**: Manages the `viewport`, `clearColor`, and `mipLevel` for the current render pass [src/rendering/renderers/shared/renderTarget/RenderTargetSystem.ts:84-113]().
- **MRT**: Supports Multiple Render Targets where one draw call outputs to several textures [src/rendering/renderers/gl/renderTarget/GlRenderTargetAdaptor.ts:47-51]().

Sources: [src/rendering/renderers/shared/renderTarget/RenderTargetSystem.ts:176-210](), [src/rendering/renderers/gl/renderTarget/GlRenderTargetAdaptor.ts:20-51](), [src/rendering/renderers/gpu/renderTarget/GpuRenderTargetAdaptor.ts:20-101]()

### Pipeline & State Systems

In WebGPU, the `PipelineSystem` manages the creation and caching of `GPURenderPipeline` objects. It uses a multi-tiered hashing strategy to avoid expensive pipeline recreation [src/rendering/renderers/gpu/pipeline/PipelineSystem.ts:71-85]().

In WebGL, the `GlStateSystem` manages the global state of the WebGL context, such as blend modes, depth testing, and face culling.

Sources: [src/rendering/renderers/gpu/pipeline/PipelineSystem.ts:86-174](), [src/rendering/renderers/gl/state/GlStateSystem.ts:20-50]()

### Back Buffer System (WebGL)

The `GlBackBufferSystem` is a specialized WebGL system that renders the scene to an internal texture before presenting it to the screen. This is required for advanced blend modes and certain post-processing effects where reading from the screen is necessary [src/rendering/renderers/gl/GlBackBufferSystem.ts:43-57](). The system uses a "big triangle" geometry to draw the back buffer texture to the target [src/rendering/renderers/gl/GlBackBufferSystem.ts:14-22]().

Sources: [src/rendering/renderers/gl/GlBackBufferSystem.ts:58-184](), [src/rendering/renderers/gl/GlBackBufferSystem.ts:14-22]()

## System Coordination

The renderer uses `SystemRunner` to broadcast events across all registered systems.

Title: Renderer Lifecycle Events
| Runner | Code Entity | Description |
|--------|-------------|-------------|
| `init` | `System.init` | Called when the renderer is initialized. |
| `contextChange` | `System.contextChange` | Called when the GPU context is created or restored. |
| `renderStart` | `System.renderStart` | Called at the beginning of `renderer.render()`. |
| `renderEnd` | `System.renderEnd` | Called at the end of `renderer.render()`. |
| `destroy` | `System.destroy` | Called when the renderer is disposed. |

Sources: [src/rendering/renderers/shared/system/AbstractRenderer.ts:138-149](), [src/rendering/renderers/shared/system/SystemRunner.ts:10-50]()

---

