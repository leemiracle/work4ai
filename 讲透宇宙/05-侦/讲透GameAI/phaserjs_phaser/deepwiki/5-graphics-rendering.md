<!-- source: DeepWiki mcp.deepwiki.com · repo phaserjs/phaser · page 5 Graphics & Rendering · fetched 2026-11-12 -->

# Graphics & Rendering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/gameobjects/bitmaptext/dynamic/DynamicBitmapTextCanvasRenderer.js
- src/gameobjects/bitmaptext/static/BitmapTextCanvasRenderer.js
- src/gameobjects/blitter/BlitterCanvasRenderer.js
- src/gameobjects/graphics/GraphicsCanvasRenderer.js
- src/gameobjects/image/ImageCanvasRenderer.js
- src/gameobjects/sprite/SpriteCanvasRenderer.js
- src/gameobjects/tilesprite/TileSpriteCanvasRenderer.js
- src/renderer/BlendModes.js
- src/renderer/ScaleModes.js
- src/renderer/canvas/CanvasRenderer.js
- src/renderer/canvas/utils/GetBlendModes.js
- src/renderer/snapshot/CanvasSnapshot.js
- src/renderer/snapshot/WebGLSnapshot.js
- src/renderer/snapshot/index.js
- src/renderer/snapshot/typedefs/SnapshotCallback.js
- src/renderer/snapshot/typedefs/SnapshotState.js
- src/renderer/snapshot/typedefs/index.js
- src/renderer/webgl/WebGLRenderer.js
- src/scale/const/CENTER_CONST.js
- src/scale/const/ORIENTATION_CONST.js
- src/scale/const/SCALE_MODE_CONST.js
- src/scale/const/ZOOM_CONST.js

</details>



The Graphics & Rendering system in Phaser is responsible for drawing game objects to the screen. It provides a dual-renderer architecture with WebGL as the primary renderer for performance and Canvas as a fallback for compatibility. This page focuses on the architecture, components, and flow of the rendering pipeline. For information about specific rendering techniques or game objects, see their respective wiki pages.

## Rendering Architecture Overview

Phaser's rendering architecture is designed to efficiently draw game objects while abstracting away the complexities of WebGL and Canvas rendering. The system is built around a main renderer (WebGL or Canvas), the v4 `RenderNode` graph, and wrapped WebGL resources.

### Rendering System Flow
```mermaid
flowchart TD
    subgraph "Game_Loop"
        preRender["preRender()"]
        processRender["render()"]
        postRender["postRender()"]
    end

    [Game] --> Renderer["Renderer (WebGLRenderer/CanvasRenderer)"]
    Renderer --> preRender
    preRender --> processRender
    processRender --> postRender

    Renderer --> RenderNodeManager["RenderNodeManager"]
    RenderNodeManager --> RenderNode1["RenderNode (e.g. BatchHandlerQuad)"]
    RenderNodeManager --> RenderNode2["RenderNode (e.g. ListCompositor)"]

    Renderer --> TextureManager["TextureManager"]
    Renderer --> ResourceWrappers["WebGL Resource Wrappers"]

    ResourceWrappers --> TextureWrapper["WebGLTextureWrapper"]
    ResourceWrappers --> BufferWrapper["WebGLBufferWrapper"]
    ResourceWrappers --> ProgramWrapper["WebGLProgramWrapper"]
    ResourceWrappers --> FramebufferWrapper["WebGLFramebufferWrapper"]

    [Scene] --> Cameras["CameraManager"]
    Cameras --> Camera1["Camera"]

    [Scene] --> DisplayList["DisplayList"]
    DisplayList --> GameObject1["GameObject"]

    Camera1 --> processRender
    DisplayList --> processRender
```
Sources: [src/renderer/webgl/WebGLRenderer.js:45-136](), [src/renderer/canvas/CanvasRenderer.js:21-78](), [src/renderer/webgl/WebGLRenderer.js:141-159]().

## Renderer Types

Phaser provides two renderer implementations to support a wide range of devices and browsers:

### WebGL Renderer
The WebGL renderer is the primary rendering system, offering superior performance and visual capabilities through hardware acceleration. It manages the WebGL context, the `RenderNode` graph, and resources. For details, see [WebGL Renderer](#5.1).

Key responsibilities include:
- Managing the WebGL context and state [src/renderer/webgl/WebGLRenderer.js:45-72]().
- Coordinating the v4 `RenderNode` graph via `RenderNodeManager` [src/renderer/webgl/WebGLRenderer.js:141-148]().
- Managing WebGL resource lifecycle through "wrappers" (e.g., `WebGLBufferWrapper`, `WebGLTextureWrapper`, `WebGLFramebufferWrapper`, `WebGLProgramWrapper`) [src/renderer/webgl/WebGLRenderer.js:22-29]().
- Handling context loss and restoration through state tracking [src/renderer/webgl/WebGLRenderer.js:54-66]().

### Canvas Renderer
The Canvas renderer provides a fallback for devices that don't support WebGL. It uses the 2D Canvas API with simplified rendering capabilities:
- Manages 2D canvas rendering contexts via `gameContext` and `currentContext` [src/renderer/canvas/CanvasRenderer.js:123-139]().
- Tracks internal state such as alpha, blending, and scaling [src/renderer/canvas/CanvasRenderer.js:21-34]().
- Maps Phaser blend modes to canvas compositing operations via `GetBlendModes` [src/renderer/canvas/CanvasRenderer.js:153-159]().
- Provides batching logic for sprites via `batchSprite` [src/gameobjects/image/ImageCanvasRenderer.js:21-26]().

Sources: [src/renderer/webgl/WebGLRenderer.js:45-136](), [src/renderer/canvas/CanvasRenderer.js:21-34](), [src/renderer/canvas/CanvasRenderer.js:153-159]().

## v4 RenderNode Graph

Phaser 4 introduces a new rendering architecture based on a graph of `RenderNode` instances, managed by the `RenderNodeManager`. This system replaces the v3 pipeline system, offering greater flexibility and modularity. Each `RenderNode` performs a specific rendering task, such as batching, compositing, or applying filters. For details, see [Pipeline System](#5.2).

### Core Render Entities
```mermaid
flowchart TD
    WebGLRenderer["WebGLRenderer"] -- "manages" --> RenderNodeManager["RenderNodeManager"]
    RenderNodeManager -- "creates/retrieves" --> RenderNode["RenderNode (Base Class)"]

    subgraph "Core_RenderNodes"
        BatchHandlerQuad["BatchHandlerQuad"]
        BatchHandlerStrip["BatchHandlerStrip"]
        BatchHandlerPointLight["BatchHandlerPointLight"]
        ListCompositor["ListCompositor"]
        CameraRenderNode["CameraRenderNode"]
    end

    RenderNodeManager --> BatchHandlerQuad
    RenderNodeManager --> BatchHandlerStrip
    RenderNodeManager --> BatchHandlerPointLight
    RenderNodeManager --> ListCompositor
    RenderNodeManager --> CameraRenderNode

    CameraRenderNode -- "renders" --> DisplayList["Scene Display List"]
```
Sources: [src/renderer/webgl/WebGLRenderer.js:141-148](), [src/renderer/webgl/WebGLRenderer.js:151-159]().

## Blend Modes

Phaser supports a wide range of blend modes that are mapped differently depending on the active renderer.

| Mode | Renderer Support | Description |
| :--- | :--- | :--- |
| `NORMAL` | WebGL & Canvas | Default: draws new shapes on top [src/renderer/BlendModes.js:30-35](). |
| `ADD` | WebGL & Canvas | Colors are added together [src/renderer/BlendModes.js:38-46](). |
| `MULTIPLY` | WebGL & Canvas | Top layer multiplied by bottom (darker) [src/renderer/BlendModes.js:49-57](). |
| `SCREEN` | WebGL & Canvas | Inverted multiply (lighter) [src/renderer/BlendModes.js:60-68](). |
| `ERASE` | WebGL & Canvas | Alpha erase mode [src/renderer/BlendModes.js:214-220](). |
| `OVERLAY` / `DARKEN` | Canvas Only | Specialized 2D compositing [src/renderer/BlendModes.js:71-89](). |

Sources: [src/renderer/BlendModes.js:14-220](), [src/renderer/canvas/CanvasRenderer.js:153-159]().

## Shader System

Phaser provides a dedicated shader system for custom rendering effects. For details, see [Shader System](#5.3).
- **Shader Game Object**: Allows developers to use custom GLSL shaders within their games.
- **ShaderProgramFactory**: Manages the creation and retrieval of variant shaders in the WebGL renderer [src/renderer/webgl/WebGLRenderer.js:162-168]().

## Filters and Post-Processing

Phaser 4 introduces a unified `FilterList` component for applying visual effects and masks, replacing the v3 FX and BitmapMask systems. Filters are applied via specialized `RenderNode`s. For details, see [Filters and Post-Processing](#5.4).

## Lighting System

Phaser's lighting system allows for dynamic 2D lighting effects, primarily through `PointLight` game objects and the `Lighting` component. This system integrates with the `RenderNode` graph to apply lighting shaders. For details, see [Lighting System](#5.5).

## Snapshots

The renderer can capture the current state of the canvas or a specific region:
- **WebGL Snapshot**: Reads pixels from the WebGL context using `gl.readPixels`. It handles inverted Y-axes and optional un-premultiplication of alpha [src/renderer/snapshot/WebGLSnapshot.js:32-126]().
- **Canvas Snapshot**: Uses `drawImage` or `getImageData` on the 2D context to capture areas or individual pixels [src/renderer/snapshot/CanvasSnapshot.js:30-95]().

Sources: [src/renderer/snapshot/WebGLSnapshot.js:32-126](), [src/renderer/snapshot/CanvasSnapshot.js:30-95]().

## Summary

Phaser's Graphics & Rendering system provides a powerful and flexible architecture for efficient rendering. The dual-renderer approach ensures broad compatibility, while the v4 `RenderNode` graph delivers modular performance. The system abstracts complex WebGL resource management and provides unified components for transforms, filters, and lighting.

---

