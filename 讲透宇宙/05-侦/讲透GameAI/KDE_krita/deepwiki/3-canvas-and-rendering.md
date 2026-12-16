<!-- source: DeepWiki mcp.deepwiki.com · repo KDE/krita · page 3 Canvas and Rendering · fetched 2026-11-12 -->

# Canvas and Rendering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CMakeLists.txt
- KoConfig.h.cmake

</details>



The Canvas and Rendering system in Krita is responsible for displaying artwork and handling user interactions with the document. This system abstracts the complexities of different hardware backends (OpenGL vs. software) and provides a unified interface for tools to interact with the underlying image data.

## Canvas Architecture Overview

Krita implements a sophisticated canvas system that supports multiple rendering backends while providing a consistent interface for tools and user interaction.

Canvas Architecture Diagram:
```mermaid
graph TD
    subgraph "View System"
        VM["KisViewManager"]
        VM --> C2["KisCanvas2"]
    end
    
    subgraph "Canvas Implementations"
        C2 --> OGL["KisOpenGLCanvas2"]
        C2 --> QP["KisQPainterCanvas"]
        OGL --> OGLR["KisOpenGLCanvasRenderer"]
    end
    
    subgraph "Canvas Control"
        CC["KoCanvasController"] --> CCW["KoCanvasControllerWidget"]
        CCW --> C2
    end
    
    subgraph "Tool Interaction"
        C2 --> TP["KoToolProxy"]
        TP --> TM["KoToolManager"]
    end
    
    subgraph "Canvas Support"
        C2 --> COORD["KisCoordinatesConverter"]
        C2 --> DCC["KisDisplayColorConverter"]
        OGLR --> IT["KisOpenGLImageTextures"]
    end
```

Sources: [libs/ui/canvas/kis_canvas2.cpp:1-100](), [libs/ui/opengl/kis_opengl_canvas2.cpp:1-100](), [libs/ui/KisViewManager.cpp:1-100]()

### Key Components

At its core, the canvas system consists of these main components:

| Component | Purpose |
|-----------|---------|
| `KisCanvas2` | Main canvas class that bridges all other components [libs/ui/canvas/kis_canvas2.h:104-105]() |
| `KisOpenGLCanvas2` | OpenGL-based rendering implementation [libs/ui/opengl/kis_opengl_canvas2.h:47-48]() |
| `KisQPainterCanvas` | QPainter-based rendering implementation (fallback) [libs/ui/canvas/kis_qpainter_canvas.h:42-43]() |
| `KoCanvasController` | Manages canvas interactions like scrolling and zooming [libs/flake/KoCanvasController.h:37-38]() |
| `KisCoordinatesConverter` | Transforms between document and screen coordinates [libs/ui/canvas/kis_coordinates_converter.h:47-48]() |
| `KoToolProxy` | Routes events to the appropriate tool [libs/flake/KoToolProxy.h:49-50]() |
| `KisViewManager` | Manages the overall view including canvas and tools [libs/ui/KisViewManager.h:104-105]() |

The `KisCanvas2` class serves as the primary interface between Krita's tools, view system, and rendering backends. For more details on the adapter pattern and coordinate conversions, see [Canvas Architecture](#3.1).

## Rendering Pipeline

Krita supports two primary rendering paths determined by hardware capability and user configuration.

### OpenGL Rendering
The `KisOpenGLCanvas2` leverages GPU acceleration via `QOpenGLWidget` [libs/ui/opengl/kis_opengl_canvas2.h:54-55](). It uses `KisOpenGLCanvasRenderer` to manage the rendering state machine and `KisOpenGLImageTextures` for tile management.

OpenGL Rendering Flow:
```mermaid
graph TD
    PE["paintGL()"] --> OGLR["KisOpenGLCanvasRenderer"]
    OGLR --> PCO["paintCanvasOnly()"]
    
    subgraph "Texture Management"
        PCO --> IGT["KisOpenGLImageTextures"]
        IGT --> TM["Texture Tiles"]
        IGT --> UC["updateCache()"]
    end
    
    subgraph "Shader Processing"
        PCO --> SP["Shader Programs"]
        SP --> DF["Display Filter"]
        SP --> CM["Color Management"]
    end
    
    subgraph "Drawing"
        PCO --> DR["Draw Rectangles"]
        PCO --> DC["Draw Decorations"]
    end
```

For details on PBO streaming and shader programs, see [OpenGL Rendering](#3.2).

### Software Rendering (QPainter)
The `KisQPainterCanvas` serves as a fallback [libs/ui/canvas/kis_canvas2.cpp:546-557](). It uses `KisPrescaledProjection` to cache and optimize image tiles for software-based drawing.

## Color Management and Display
Krita handles complex color spaces (sRGB, scRGB, BT2020-PQ) and bit depths. The system uses `KisOpenGLModeProber` to detect hardware capabilities before initializing the surface format [libs/ui/opengl/KisOpenGLModeProber.h:32-33]().

For details on HDR support and bit depth configuration, see [Color Management and Display](#3.3).

## Input System and Event Flow

The canvas system integrates with Krita's tool system through a sophisticated event handling mechanism that supports high-fidelity tablet input and platform-specific keyboard modifiers.

Event Flow Sequence:
```mermaid
sequenceDiagram
    participant User
    participant Canvas as "KisOpenGLCanvas2/KisQPainterCanvas"
    participant Controller as "KoCanvasControllerWidget"
    participant ToolProxy as "KoToolProxy"
    participant ToolManager as "KoToolManager"
    participant ActiveTool as "KoToolBase"
    
    User->>Canvas: Mouse/Tablet Event
    Canvas->>ToolProxy: Process Event
    ToolProxy->>ToolManager: Check Active Tool
    ToolManager->>ActiveTool: Forward Event
    ActiveTool->>Canvas: Request Update
    Canvas->>User: Visual Feedback
```

Sources: [libs/flake/KoToolProxy.cpp:227-322](), [libs/flake/KoToolManager.cpp:376-540]()

Krita uses `KisExtendedModifiersMapper` plugins to detect keyboard modifiers that standard Qt might miss on platforms like X11, Wayland, macOS, or Windows [libs/ui/input/kis_extended_modifiers_mapper.h:32-33]().

For details on tablet input processing and platform-specific input plugins, see [Input System](#3.4).

## Performance and Optimization
To maintain responsiveness, Krita employs several techniques:
- **LOD (Level of Detail)**: Renders lower resolution versions of the image when zoomed out [libs/ui/canvas/kis_canvas2.cpp:196-206]().
- **Update Compression**: `KisCanvasUpdatesCompressor` prevents the UI from being overwhelmed by frequent image updates [libs/ui/canvas/kis_canvas_updates_compressor.h:36-37]().
- **Tiled Textures**: The GPU memory is managed in tiles to avoid re-uploading the entire image for small brush strokes [libs/ui/opengl/kis_texture_tile.h:38-39]().

Sources: [libs/ui/canvas/kis_canvas2.cpp](), [libs/ui/opengl/kis_opengl_canvas2.cpp](), [libs/ui/KisViewManager.cpp](), [libs/flake/KoToolProxy.cpp](), [libs/ui/canvas/kis_coordinates_converter.h]()

---

