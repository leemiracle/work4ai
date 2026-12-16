<!-- source: DeepWiki mcp.deepwiki.com · repo SuperTux/supertux · page 4 Rendering System · fetched 2026-11-12 -->

# Rendering System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/audio/sound_file.cpp
- src/object/draggable_region.cpp
- src/object/draggable_region.hpp
- src/physfs/physfs_sdl.cpp
- src/video/canvas.cpp
- src/video/canvas.hpp
- src/video/compositor.cpp
- src/video/compositor.hpp
- src/video/drawing_context.cpp
- src/video/drawing_context.hpp
- src/video/drawing_request.hpp
- src/video/drawing_transform.hpp
- src/video/gl/gl_painter.cpp
- src/video/gl/gl_painter.hpp
- src/video/gl/gl_renderer.hpp
- src/video/gl/gl_video_system.cpp
- src/video/gl/gl_video_system.hpp
- src/video/null/null_painter.cpp
- src/video/null/null_painter.hpp
- src/video/painter.hpp
- src/video/renderer.hpp
- src/video/sdl/sdl_painter.cpp
- src/video/sdl/sdl_painter.hpp
- src/video/sdl/sdl_video_system.cpp
- src/video/sdl/sdl_video_system.hpp
- src/video/sdl_surface.cpp
- src/video/sdl_surface.hpp
- src/video/video_system.cpp
- src/video/video_system.hpp

</details>



The SuperTux rendering system is responsible for drawing all visual elements to the screen. It abstracts over different graphics backends (OpenGL and SDL), manages transformation stacks and draw layers, and supports advanced visual effects such as lighting, parallax scrolling, and weather phenomena.

This page gives a high-level overview of the rendering architecture and components. Detailed technical aspects are covered in the linked child pages:
- Video System & Drawing (#4.1)
- Camera System (#4.2)
- Tile System (#4.3)
- Environmental Effects (#4.4)
- Sprites, Textures & Fonts (#4.5)

## Core Architecture

Rendering in SuperTux uses a layered abstraction with clear separation of concerns:

```mermaid
flowchart TD
    GO["Game Objects\n(e.g. Tux, enemies)\ncall draw(DrawingContext&)"]
    DC["DrawingContext\n(manages transform stack, canvases)"]
    Canvas["Canvas\n(collects drawing requests)"]
    DR["DrawingRequest\n(several types)"]
    VS["VideoSystem\n(abstraction over GL/SDL/null backends)"]
    Renderer["Renderer\n(manages render targets)"]
    Painter["Painter\n(draws primitives)"]
    Compositor["Compositor\n(blends final images and lightmaps)"]

    GO --> DC
    DC --> Canvas
    Canvas --> DR
    Canvas --> VS
    VS --> Renderer
    Renderer --> Painter
    VS --> Compositor
```

Game objects issue draw commands using a `DrawingContext`, which maintains a stack of transforms for position, scale, flip, and alpha. These draw calls are converted into lightweight `DrawingRequest` objects stored in `Canvas`es.

During the frame’s rendering, requests are sorted by layer and dispatched to appropriate `Renderer` and `Painter` objects within the `VideoSystem`. The `Compositor` then blends images (color map and lightmap) to produce the final frame.

Sources: [src/video/drawing_context.hpp](), [src/video/canvas.hpp](), [src/video/drawing_request.hpp](), [src/video/video_system.hpp](), [src/video/renderer.hpp](), [src/video/compositor.cpp]()

## VideoSystem: Rendering Backend Abstraction

`VideoSystem` is the core interface for rendering backends. It manages the display window, rendering contexts, and texture management.

SuperTux implements two main `VideoSystem` subclasses:

```mermaid
classDiagram
    class VideoSystem {
        +get_renderer() Renderer&
        +get_lightmap() Renderer&
        +get_back_renderer() Renderer*
        +new_texture(SDL_Surface&, Sampler) TexturePtr
        +flip()
        +get_viewport() const Viewport&
    }
    
    class GLVideoSystem {
        -m_context : GLContext*
        -m_renderer : GLScreenRenderer*
        -m_lightmap : GLTextureRenderer*
        -m_back_renderer : GLTextureRenderer*
    }
    
    class SDLVideoSystem {
        -m_sdl_renderer : SDL_Renderer*
        -m_renderer : SDLScreenRenderer*
        -m_lightmap : SDLTextureRenderer*
    }
    
    VideoSystem <|-- GLVideoSystem
    VideoSystem <|-- SDLVideoSystem
```

- `GLVideoSystem` leverages OpenGL (core 3.3 or OpenGL 2) for hardware accelerated rendering.
- `SDLVideoSystem` uses SDL_Renderer as a fallback or on platforms where OpenGL may be unavailable.

The `VideoSystem` is responsible for creating the rendering window, managing the viewport, supporting vertical sync, creating textures from images, and presenting the final frame via screen flipping.

Sources: [src/video/video_system.hpp](), [src/video/gl/gl_video_system.cpp](), [src/video/sdl/sdl_video_system.cpp]()

## DrawingContext and Canvas: Managing Drawing Requests

`DrawingContext` acts as the primary container for drawing state. It holds a stack of `DrawingTransform`s that keep track of current translation, scale, flip flags, alpha transparency, and viewport rectangle.

`DrawingContext` owns two `Canvas`es:

- **Colormap Canvas**: For normal colored visuals.
- **Lightmap Canvas**: For lights and shadows.

```mermaid
classDiagram
    class DrawingContext {
        -m_video_system : VideoSystem&
        -m_transform_stack : vector~DrawingTransform~
        -m_colormap_canvas : Canvas
        -m_lightmap_canvas : Canvas
        +color() Canvas&
        +light() Canvas&
        +push_transform()
        +pop_transform()
        +get_cliprect() Rectf
        +set_translation(Vector)
        +set_scale(float)
    }

    class Canvas {
        -m_context : DrawingContext&
        -m_requests : vector~DrawingRequest*~
        +draw_surface(...)
        +draw_filled_rect(...)
        +draw_gradient(...)
        +render(Renderer&, Filter)
        +clear()
    }

    class DrawingTransform {
        +translation : Vector
        +scale : float
        +flip : Flip
        +alpha : float
        +viewport : Rect
    }

    DrawingContext "1" -- "2" Canvas : "contains"
    DrawingContext "1" -- "*" DrawingTransform : "manages"
```

Draw calls from game objects use `DrawingContext` to push/pop transforms and issue drawing operations that are stored in the canvases as `DrawingRequest`s. The transform stack enables nested coordinate space changes (e.g. camera scrolling, object scaling).

Sources: [src/video/drawing_context.cpp](), [src/video/drawing_context.hpp](), [src/video/canvas.cpp]()

## Drawing Requests: Representing Draw Calls

Drawing operations are stored as `DrawingRequest` instances of various types:

```mermaid
classDiagram
    class DrawingRequest {
        +layer : int
        +flip : Flip
        +alpha : float
        +blend : Blend
        +viewport : Rect
        +request : variant~TextureRequest, GradientRequest, FillRectRequest, ...
    }

    class TextureRequest {
        +texture : Texture*
        +displacement_texture : Texture*
        +srcrects : vector~Rectf~
        +dstrects : vector~Rectf~
        +angles : vector~float~
        +color : Color
    }

    class GradientRequest {
        +top : Color
        +bottom : Color
        +direction : GradientDirection
        +region : Rectf
    }

    class FillRectRequest {
        +rect : Rectf
        +color : Color
        +radius : float
        +blur : int
    }

    DrawingRequest <|-- TextureRequest
    DrawingRequest <|-- GradientRequest
    DrawingRequest <|-- FillRectRequest
    DrawingRequest <|-- LineRequest
    DrawingRequest <|-- TriangleRequest
    DrawingRequest <|-- InverseEllipseRequest
    DrawingRequest <|-- GetPixelRequest
```

These requests allow batching and sorting by drawing layer, improving performance and correct rendering order.

Sources: [src/video/drawing_request.hpp](), [src/video/canvas.cpp:58-100]()

## Renderers and Painters: Backend-Specific Drawing

Rendering targets are represented by `Renderer` classes. Each `Renderer` exposes a `Painter` object responsible for the low-level drawing calls.

```mermaid
classDiagram
    class Renderer {
        +start_draw()
        +end_draw()
        +get_painter() Painter&
        +get_rect() Rect
        +get_logical_size() Size
        +get_texture() TexturePtr
    }

    class GLRenderer {
        -m_painter : GLPainter
    }

    class SDLRenderer {
        -m_painter : SDLPainter
    }

    class Painter {
        +draw_texture(TextureRequest&)
        +draw_gradient(GradientRequest&)
        +draw_filled_rect(FillRectRequest&)
        +draw_line(LineRequest&)
        +draw_triangle(TriangleRequest&)
        +clear(Color&)
    }

    class GLPainter {
        -m_vertices : vector~float~
        -m_uvs : vector~float~
    }

    class SDLPainter {
        -m_cliprect : Rect
    }

    Renderer <|-- GLRenderer
    Renderer <|-- SDLRenderer
    Painter <|-- GLPainter
    Painter <|-- SDLPainter
    GLRenderer --> GLPainter
    SDLRenderer --> SDLPainter
```

The `GLPainter` uses OpenGL for rendering textured quads, gradients, shapes, and handles blending. The `SDLPainter` uses SDL’s 2D API to render to surfaces or textures.

Sources: [src/video/renderer.hpp](), [src/video/gl/gl_painter.cpp](), [src/video/sdl/sdl_painter.cpp]()

## Rendering Pipeline Overview

The draw pipeline proceeds as follows:

```mermaid
flowchart TD
    GO["Game Objects\ncall draw()"] --> DC["DrawingContext"]
    DC --> CC["Colormap Canvas"]
    DC --> LC["Lightmap Canvas"]
    CC --> DR["Sort DrawingRequests by layer"]
    LC --> DR
    subgraph Composition
      RenderLight["Render Lightmap"]
      RenderColorBelow["Render Colormap below lightmap"]
      ApplyLight["Multiply Blend Lightmap on Colormap"]
      RenderColorAbove["Render Colormap above lightmap"]
    end
    DR --> RenderColorBelow
    DR --> RenderLight
    RenderLight --> ApplyLight
    RenderColorBelow --> ApplyLight
    ApplyLight --> RenderColorAbove
    RenderColorAbove --> Flip["Present Frame (flip)"]
```

1. **Draw Calls**: Game objects issue draw commands on the `DrawingContext`.
2. **Request Collection**: Requests are collected into colormap and lightmap canvases.
3. **Sorting**: Requests are sorted by their `layer` field.
4. **Rendering and Composition**:
   - Render colormap elements below the lightmap
   - Render the lightmap (lighting and shadows)
   - Apply the lightmap on the colormap with multiplicative blending
   - Render colormap elements above the lightmap (e.g. HUD)
5. **Presentation**: The composed frame is presented on screen with a flip.

Sources: [src/video/compositor.cpp:62-146](), [src/video/canvas.cpp:56-111]()

## Layering System

Layers control draw order in SuperTux. Lower layers appear behind higher layers. Some key layers used:

| Layer Constant           | Numerical Value | Description           |
|-------------------------|-----------------|-----------------------|
| `LAYER_BACKGROUND0`      | -300            | Lowest background     |
| `LAYER_BACKGROUND1`      | -200            | Background            |
| `LAYER_BACKGROUND2`      | -100            | Background            |
| `LAYER_TILES`            | 0               | Tilemaps              |
| `LAYER_OBJECTS`          | 100             | Regular game objects  |
| `LAYER_FOREGROUND_OBJECTS`| 200            | Foreground objects    |
| `LAYER_FOREGROUND`       | 300             | Foreground effects    |
| `LAYER_HUD`              | 1000            | Heads-up display (HUD)|
| `LAYER_GUI`              | 1200            | GUI elements          |

Game objects specify which layer to draw on, allowing correct visual stacking.

Sources: [src/video/layer.hpp]()

## Lighting System

SuperTux uses a dynamic lighting system employing a separate **lightmap** channel. Lighting elements are drawn into the lightmap canvas and later combined multiplicatively with the colormap.

```mermaid
flowchart LR
    Background["Background Layers"] --> ColorCanvas["Colormap Canvas"]
    Tiles["Tiles & Objects"] --> ColorCanvas
    Lights["Light Sources"] --> LightCanvas["Lightmap Canvas"]
    Ambient["Ambient Light"] --> LightCanvas
    ColorCanvas --> Compositor["Compositor"]
    LightCanvas --> Compositor
    Compositor --> Final["Final Frame (combined)"]
```

Features include:
- Ambient lighting (adjusted via `DrawingContext::set_ambient_color`)
- Dynamic point lights or light sources rendered on lightmap
- Visual effects such as lightning flashes implemented with lightmap interactions

Sources: [src/video/compositor.cpp:62-146](), [src/object/thunderstorm.cpp:134-143]()

## Special Visual Effects

### Background and Parallax Scrolling

Parallax scrolling gives depth by moving backgrounds at variable speeds relative to the main camera. Controlled by `m_parallax_speed` property (0.0 fixed, 1.0 same speed as foreground).

Sources: [src/object/background.cpp:493-499]()

### Gradients

The `Gradient` class draws color gradients in backgrounds with configurable direction modes (vertical, horizontal, sector-wide).

Sources: [src/object/gradient.cpp:264-288]()

### Particle Systems

Particle effects like snow, rain, clouds, and ghosts are efficiently rendered via sprite batching.

Sources: [src/object/particlesystem.cpp:78-132](), [src/object/snow_particle_system.cpp](), [src/object/rain_particle_system.cpp](), [src/object/cloud_particle_system.cpp]()

### Weather Effects

Lightning flashes and related visual effects are implemented by drawing full-screen gradients with additive blending on the lightmap.

Sources: [src/object/thunderstorm.cpp:134-143]()

## Performance Considerations

SuperTux employs multiple optimization techniques in rendering:
- **Batching**: Grouping draw calls of the same texture and parameters to reduce API overhead.
- **Sorting**: Requests sorted by layer minimize state changes.
- **Clipping & Culling**: Off-screen elements are skipped.
- **Memory Management**: Draw requests use `obstack` for efficient pooled allocations.

These techniques improve frame rate, especially on complex levels with numerous objects.

Sources: [src/video/canvas.cpp:56-111](), [src/video/gl/gl_painter.cpp:83-86]()

---

For detailed descriptions of the components, refer to the child pages:
- [Video System & Drawing](#4.1)
- [Camera System](#4.2)
- [Tile System](#4.3)
- [Environmental Effects](#4.4)
- [Sprites, Textures & Fonts](#4.5)


Sources:  
[src/video/drawing_context.hpp](), [src/video/canvas.hpp](), [src/video/drawing_request.hpp](), [src/video/video_system.hpp](), [src/video/renderer.hpp](), [src/video/gl/gl_video_system.cpp](), [src/video/sdl/sdl_video_system.cpp](), [src/video/compositor.cpp](), [src/video/gl/gl_painter.cpp](), [src/video/sdl/sdl_painter.cpp](), [src/video/layer.hpp](), [src/object/background.cpp](), [src/object/gradient.cpp](), [src/object/particlesystem.cpp](), [src/object/thunderstorm.cpp]()

---

