<!-- source: DeepWiki mcp.deepwiki.com · repo pixijs/pixijs · page 3 Architecture Overview · fetched 2026-11-12 -->

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- skills/pixijs-custom-rendering/SKILL.md
- skills/pixijs-custom-rendering/references/advanced-gpu.md
- skills/pixijs-performance/SKILL.md
- src/rendering/__docs__/rendering.md
- src/rendering/__docs__/textures.md
- src/rendering/index.ts
- src/rendering/renderers/gl/GlBackBufferSystem.ts
- src/rendering/renderers/gl/WebGLRenderer.ts
- src/rendering/renderers/gl/context/GlContextSystem.ts
- src/rendering/renderers/gl/texture/__tests__/GlIntegerTexture.test.ts
- src/rendering/renderers/gl/texture/uploaders/glUploadBufferImageResource.ts
- src/rendering/renderers/gl/texture/utils/mapFormatToGlFormat.ts
- src/rendering/renderers/gpu/WebGPURenderer.ts
- src/rendering/renderers/gpu/shader/utils/__tests__/generateGpuLayoutGroups.test.ts
- src/rendering/renderers/gpu/texture/__tests__/GpuIntegerTexture.test.ts
- src/rendering/renderers/gpu/texture/uploaders/gpuUploadBufferImageResource.ts
- src/rendering/renderers/shared/system/AbstractRenderer.ts
- src/rendering/renderers/shared/system/SharedSystems.ts
- src/rendering/renderers/shared/texture/__tests__/BufferImageSource.test.ts
- src/rendering/renderers/shared/texture/sources/BufferImageSource.ts
- src/rendering/renderers/shared/texture/utils/__tests__/getTexelRangeRects.test.ts
- src/rendering/renderers/shared/texture/utils/getTexelRangeRects.ts
- tests/visual/scenes/compressed-textures/restore-context.scene.ts

</details>



This document provides a high-level overview of PixiJS's architecture, focusing on the renderer systems and core abstractions that form the foundation of the library. It covers the system-based architecture pattern, multi-platform rendering support, and key architectural decisions that enable PixiJS's performance and flexibility.

For information about the rendering pipeline flow and batching details, see [Rendering Pipeline](#3.1). For scene graph concepts and display object hierarchy, see [Scene Graph System](#4).

## Core Architecture Principles

PixiJS is built around several key architectural principles:

**System-Based Architecture**: The renderer is composed of modular systems that each handle specific responsibilities like context management, texture uploading, shader compilation, and state management [src/rendering/renderers/shared/system/AbstractRenderer.ts:134-158]().

**Multi-Platform Rendering**: A single API supports both WebGL and WebGPU backends through shared abstractions and platform-specific implementations [src/rendering/renderers/gl/WebGLRenderer.ts:30-48](), [src/rendering/renderers/gpu/WebGPURenderer.ts:29-46]().

**Extensible Design**: The system architecture allows for easy extension and customization through the extension system [src/rendering/renderers/shared/system/AbstractRenderer.ts:34-42]().

**Performance Focus**: Systems are designed to minimize state changes, batch operations efficiently, and leverage GPU capabilities.

### High-Level Architecture Layers

The following diagram bridges the natural language concepts of the engine to the specific code entities that implement them.

Title: Architecture Layers and Code Entities
```mermaid
graph TD
    subgraph "Application Layer"
        APP["Application"]
        ASSETS["Assets"]
    end
    
    subgraph "Scene Graph Layer"
        CONTAINER["Container<br/>(scene/container/Container)"]
        DISPLAYOBJECTS["Display Objects<br/>(Sprite, Text, Graphics)"]
    end
    
    subgraph "Rendering Abstraction"
        ABSTRACTRENDERER["AbstractRenderer<br/>(shared/system/AbstractRenderer)"]
        SYSTEMS["System<br/>(shared/system/System)"]
        PIPES["RenderPipe<br/>(shared/instructions/RenderPipe)"]
    end
    
    subgraph "Platform Implementation"
        WEBGLRENDERER["WebGLRenderer<br/>(gl/WebGLRenderer)"]
        WEBGPURENDERER["WebGPURenderer<br/>(gpu/WebGPURenderer)"]
        GLSYSTEMS["GlContextSystem<br/>(gl/context/GlContextSystem)"]
        GPUSYSTEMS["GpuDeviceSystem<br/>(gpu/GpuDeviceSystem)"]
    end
    
    subgraph "Resource Management"
        TEXTURES["TextureSystem<br/>(shared/texture/Texture)"]
        BUFFERS["BufferSystem<br/>(shared/buffer/Buffer)"]
        RENDERTARGETS["RenderTargetSystem<br/>(shared/renderTarget/RenderTargetSystem)"]
    end

    APP --> CONTAINER
    ASSETS --> TEXTURES
    CONTAINER --> DISPLAYOBJECTS
    DISPLAYOBJECTS --> ABSTRACTRENDERER
    
    ABSTRACTRENDERER --> SYSTEMS
    ABSTRACTRENDERER --> PIPES
    ABSTRACTRENDERER --> WEBGLRENDERER
    ABSTRACTRENDERER --> WEBGPURENDERER
    
    WEBGLRENDERER --> GLSYSTEMS
    WEBGPURENDERER --> GPUSYSTEMS
    
    SYSTEMS --> TEXTURES
    SYSTEMS --> BUFFERS
    SYSTEMS --> RENDERTARGETS
```

Sources: [src/rendering/renderers/shared/system/AbstractRenderer.ts:1-130](), [src/rendering/renderers/gl/WebGLRenderer.ts:89-91](), [src/rendering/renderers/gpu/WebGPURenderer.ts:90-92](), [src/rendering/index.ts:46-49]()

## Renderer System Architecture

The `AbstractRenderer` serves as the foundation for all PixiJS renderers, implementing a system-based architecture where functionality is distributed across specialized systems [src/rendering/renderers/shared/system/AbstractRenderer.ts:127-130]().

### System Configuration and Initialization

Title: Renderer Initialization and System Runners
```mermaid
graph TD
    RENDERERCONFIG["RendererConfig<br/>(AbstractRenderer.ts)"]
    ABSTRACTRENDERER["AbstractRenderer"]
    SYSTEMRUNNER["SystemRunner<br/>(shared/system/SystemRunner)"]
    SYSTEMS["systems[]"]
    RENDERPIPES["renderPipes[]"]
    
    RENDERERCONFIG --> ABSTRACTRENDERER
    ABSTRACTRENDERER --> SYSTEMS
    ABSTRACTRENDERER --> RENDERPIPES
    ABSTRACTRENDERER --> SYSTEMRUNNER
    
    subgraph "DefaultRunners"
        INIT["init"]
        RENDER["render"] 
        DESTROY["destroy"]
        CONTEXTCHANGE["contextChange"]
        PRERENDER["prerender"]
        POSTRENDER["postrender"]
    end
    
    SYSTEMRUNNER --> INIT
    SYSTEMRUNNER --> RENDER
    SYSTEMRUNNER --> DESTROY
    SYSTEMRUNNER --> CONTEXTCHANGE
    SYSTEMRUNNER --> PRERENDER
    SYSTEMRUNNER --> POSTRENDER
```

The renderer configuration defines which systems and render pipes are included [src/rendering/renderers/shared/system/AbstractRenderer.ts:34-42](). The `SystemRunner` coordinates lifecycle events across these modules [src/rendering/renderers/shared/system/AbstractRenderer.ts:106-118]().

| Component | Purpose | Configuration Location |
|-----------|---------|------------------------|
| `systems` | Core functionality modules | [src/rendering/renderers/gl/WebGLRenderer.ts:30-46]() |
| `renderPipes` | Rendering process handlers | [src/rendering/renderers/gl/WebGLRenderer.ts:47]() |
| `renderPipeAdaptors` | Platform-specific adaptors | [src/rendering/renderers/gl/WebGLRenderer.ts:48]() |
| `runners` | Event system for coordinating systems | [src/rendering/renderers/shared/system/AbstractRenderer.ts:106-118]() |

Sources: [src/rendering/renderers/shared/system/AbstractRenderer.ts:34-42](), [src/rendering/renderers/shared/system/AbstractRenderer.ts:106-118]()

### Core System Types

PixiJS systems fall into several categories:

**Shared Systems** (used by all renderers) [src/rendering/renderers/shared/system/SharedSystems.ts:29-42]():
- `ViewSystem` - Canvas and screen management [src/rendering/renderers/shared/system/SharedSystems.ts:33]()
- `BackgroundSystem` - Background color and clearing [src/rendering/renderers/shared/system/SharedSystems.ts:30]()
- `TextureGCSystem` - Texture garbage collection [src/rendering/renderers/shared/system/SharedSystems.ts:36]()
- `GenerateTextureSystem` - Render-to-texture capability [src/rendering/renderers/shared/system/SharedSystems.ts:37]()

**WebGL-Specific Systems** [src/rendering/renderers/gl/WebGLRenderer.ts:30-46]():
- `GlContextSystem` - WebGL context management [src/rendering/renderers/gl/WebGLRenderer.ts:9]()
- `GlBufferSystem` - Buffer object management [src/rendering/renderers/gl/WebGLRenderer.ts:8]()
- `GlShaderSystem` - Shader compilation and binding [src/rendering/renderers/gl/WebGLRenderer.ts:18]()
- `GlRenderTargetSystem` - WebGL-specific render target management [src/rendering/renderers/gl/WebGLRenderer.ts:17]()

**WebGPU-Specific Systems** [src/rendering/renderers/gpu/WebGPURenderer.ts:29-44]():
- `GpuDeviceSystem` - WebGPU device and adapter management [src/rendering/renderers/gpu/WebGPURenderer.ts:11]()
- `GpuBufferSystem` - WebGPU buffer management [src/rendering/renderers/gpu/WebGPURenderer.ts:9]()
- `PipelineSystem` - WebGPU pipeline and state management [src/rendering/renderers/gpu/WebGPURenderer.ts:17]()
- `GpuTextureSystem` - WebGPU texture operations [src/rendering/renderers/gpu/WebGPURenderer.ts:21]()

Sources: [src/rendering/renderers/gl/WebGLRenderer.ts:30-46](), [src/rendering/renderers/gpu/WebGPURenderer.ts:29-44](), [src/rendering/renderers/shared/system/SharedSystems.ts:29-42]()

## Multi-Platform Architecture

### Platform Implementation and Adaptors

PixiJS uses an adaptor pattern to bridge shared systems with platform-specific code. For example, the `RenderTargetSystem` uses either `GlRenderTargetAdaptor` or `GpuRenderTargetAdaptor` depending on the renderer type.

Title: Render Target Adaptor Pattern
```mermaid
graph TB
    subgraph "Shared Abstraction"
        RTSYSTEM["RenderTargetSystem<br/>(shared/renderTarget/RenderTargetSystem)"]
        RTADAPTOR["RenderTargetAdaptor<br/>(Interface)"]
    end
    
    subgraph "WebGL Implementation"
        GLADAPTOR["GlRenderTargetAdaptor<br/>(gl/renderTarget/GlRenderTargetAdaptor)"]
        GLRT["GlRenderTarget"]
    end
    
    subgraph "WebGPU Implementation"  
        GPUADAPTOR["GpuRenderTargetAdaptor<br/>(gpu/renderTarget/GpuRenderTargetAdaptor)"]
        GPURT["GpuRenderTarget"]
    end
    
    RTSYSTEM --> RTADAPTOR
    RTADAPTOR <|-- GLADAPTOR
    RTADAPTOR <|-- GPUADAPTOR
    GLADAPTOR --> GLRT
    GPUADAPTOR --> GPURT
```

Sources: [src/rendering/index.ts:50-51](), [src/rendering/index.ts:72-73]()

### Context and Device Management

The context systems handle platform-specific graphics API initialization:

**WebGL Context System (`GlContextSystem`)**:
- Manages `WebGL2RenderingContext` and extensions [src/rendering/renderers/gl/context/GlContextSystem.ts:122-157]().
- Handles context loss and restoration [src/rendering/renderers/gl/context/GlContextSystem.ts:187-188]().
- Supports multi-view rendering to multiple canvases [src/rendering/renderers/gl/context/GlContextSystem.ts:65-70]().

**WebGPU Device System (`GpuDeviceSystem`)**:
- Manages the `GPUDevice`, `GPUAdapter`, and `GPUQueue` [src/rendering/renderers/gpu/WebGPURenderer.ts:11]().
- Handles limit detection and feature requirements [src/rendering/renderers/gpu/WebGPURenderer.ts:13]().

Sources: [src/rendering/renderers/gl/context/GlContextSystem.ts:77-160](), [src/rendering/renderers/gpu/WebGPURenderer.ts:123-137]()

## Resource Management Architecture

### View and Canvas Management

The `ViewSystem` manages the main canvas attached to the DOM.

Key responsibilities include:
- **Canvas Initialization**: Creates or wraps an `ICanvas` (HTML or Offscreen) [src/rendering/renderers/shared/system/AbstractRenderer.ts:13]().
- **Sizing**: Manages the `screen` rectangle and `autoDensity` for high-DPI displays.
- **Root Render Target**: Creates the primary `RenderTarget` that wraps the canvas texture.

Sources: [src/rendering/renderers/shared/system/SharedSystems.ts:33]()

### Back Buffer System

The `GlBackBufferSystem` (WebGL only) allows rendering the scene to a texture before presenting it to the screen. This is required for complex blend modes that need to sample existing screen pixels [src/rendering/renderers/gl/GlBackBufferSystem.ts:43-57]().

Sources: [src/rendering/renderers/gl/GlBackBufferSystem.ts:58-86](), [src/rendering/renderers/gl/WebGLRenderer.ts:129]()

## Extension and Customization Points

The PixiJS architecture provides several extension points. For details, see [Extensions and Environments](#3.2).

**System Extensions**: New systems can be registered via `ExtensionType.WebGLSystem` or `ExtensionType.WebGPUSystem` [src/rendering/renderers/gl/WebGLRenderer.ts:55](), [src/rendering/renderers/gpu/WebGPURenderer.ts:53]().

**Render Pipe Extensions**: Custom rendering logic for specific display objects is added via `ExtensionType.WebGLPipes` or `ExtensionType.WebGPUPipes` [src/rendering/renderers/gl/WebGLRenderer.ts:56](), [src/rendering/renderers/gpu/WebGPURenderer.ts:54]().

**Platform Adaptors**: Specific features like Graphics or Mesh rendering use adaptors to bridge pipes to the underlying API [src/rendering/renderers/gl/WebGLRenderer.ts:48](), [src/rendering/renderers/gpu/WebGPURenderer.ts:46]().

Sources: [src/rendering/renderers/gl/WebGLRenderer.ts:1-60](), [src/rendering/renderers/gpu/WebGPURenderer.ts:1-58]()

---

