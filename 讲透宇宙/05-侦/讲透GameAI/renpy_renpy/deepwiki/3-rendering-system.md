<!-- source: DeepWiki mcp.deepwiki.com · repo renpy/renpy · page 3 Rendering System · fetched 2026-11-12 -->

# Rendering System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [renpy/common/_shaders.rpym](renpy/common/_shaders.rpym)
- [renpy/gl2/gl2draw.pxd](renpy/gl2/gl2draw.pxd)
- [renpy/gl2/gl2draw.pyx](renpy/gl2/gl2draw.pyx)
- [renpy/gl2/gl2shader.pxd](renpy/gl2/gl2shader.pxd)
- [renpy/gl2/gl2shader.pyx](renpy/gl2/gl2shader.pyx)
- [renpy/gl2/gl2shadercache.py](renpy/gl2/gl2shadercache.py)
- [renpy/gl2/gl2statecache.pxd](renpy/gl2/gl2statecache.pxd)
- [renpy/gl2/gl2statecache.pyx](renpy/gl2/gl2statecache.pyx)
- [renpy/gl2/gl2texture.pxd](renpy/gl2/gl2texture.pxd)
- [renpy/gl2/gl2texture.pyx](renpy/gl2/gl2texture.pyx)
- [renpy/gl2/gl2uniform.pxd](renpy/gl2/gl2uniform.pxd)
- [renpy/gl2/gl2uniform.pyx](renpy/gl2/gl2uniform.pyx)
- [renpy/text/shader.py](renpy/text/shader.py)

</details>



## Purpose and Scope

This parent section covers all subsystems responsible for converting Ren'Py displayables into hardware-accelerated pixels on screen. This includes the OpenGL rendering pipeline, the text layout and styling system, the core display and interaction loop, image composition and displayables, video playback, 3D transformations, and Live2D/GLTF integration.

For script execution and AST evaluation that produce displayables, see [Core Engine](#2). For audio management, see [Audio System](#4). For user interface styling and screens, see [User Interface](#5).

---

## System Architecture

Ren'Py's rendering engine is **model-based**. Displayables first evaluate into a tree of `Render` objects `[renpy/gl2/gl2draw.pyx:50-53]()`, which are subsequently compiled or converted into `GL2Model` instances. Each model combines triangle geometry (`Mesh`), textures (`GLTexture`), a list of shader part names `[renpy/gl2/gl2shadercache.py:34-36]()`, and uniform variables `[renpy/gl2/gl2uniform.pyx:37-51]()` that are submitted to the GPU via a compiled `Program` `[renpy/gl2/gl2shader.pxd:28-50]()`.

```mermaid
graph TD
    A["Displayable tree\n(renpy/display/displayable.py)"] --> B["Render tree\n(renpy/display/render.pyx)"]
    B --> C["GL2Draw\n(renpy/gl2/gl2draw.pyx:142)"]
    C --> D["TextureLoader\n(renpy/gl2/gl2texture.pyx:77)"]
    C --> E["ShaderCache\n(renpy/gl2/gl2shadercache.py)"]
    C --> F["GL2DrawingContext\n(renpy/gl2/gl2draw.pxd:120)"]
    D --> G["GLTexture\n(renpy/gl2/gl2texture.pxd:56)"]
    F --> H["GL2Model\n(renpy/gl2/gl2model.pyx)"]
    H --> I["Mesh / Mesh2 / Mesh3\n(renpy/gl2/gl2mesh.pxd)"]
    H --> J["Program\n(renpy/gl2/gl2shader.pxd:28)"]
    E --> J
    J --> K["OpenGL GPU"]
    G --> K
```

Sources: `[renpy/gl2/gl2draw.pyx:142-227]()`, `[renpy/gl2/gl2texture.pyx:77-120]`, `[renpy/gl2/gl2shader.pxd:28-50]()`

---

## Rendering Subsystems

### 3.1 — OpenGL Rendering Pipeline
The OpenGL pipeline manages the underlying graphics context, shader compilation, framebuffers, and geometry submission. `GL2Draw` controls the window, DPI scaling, and framebuffer objects (FBOs) `[renpy/gl2/gl2draw.pyx:142-192]()`, while `TextureLoader` handles surface uploads and texture tiling `[renpy/gl2/gl2texture.pyx:77-120]()`. Shaders are dynamically assembled from modular parts via `ShaderCache` and compiled into `Program` objects `[renpy/gl2/gl2shader.pxd:28-50]()`. State changes are minimized using `GLStateCache` `[renpy/gl2/gl2statecache.pxd:29-107]()`.

For full details, see [OpenGL Rendering Pipeline](#3.1).

### 3.2 — Text Rendering
Text rendering transforms string data and text tags into layout segments, glyph meshes, and specialized text shaders. It handles font discovery via `get_font`, FreeType/HarfBuzz integration for complex shaping, bitmap fonts (SFont, BMFont), and slow-text progression. Shaders like `TextShader` `[renpy/text/shader.py:121-194]()` apply custom per-character effects and animations.

For full details, see [Text Rendering](#3.2).

### 3.3 — Display Core and Render Pipeline
The display core coordinates the interaction loop, layer lists, and redraw scheduling via the `Interface` class and `Render` objects. Displayables form a hierarchical tree where each node calculates its bounding box, children layout, and rendering operations. Render caching avoids redundant subtree re-evaluation across frames.

For full details, see [Display Core and Render Pipeline](#3.3).

### 3.4 — Image Composition and Displayables
This subsystem governs complex image displayables like `LayeredImage`, caching mechanisms (`im.Cache`, `CacheEntry`), particle systems, and core layout and imagelike displayables (`Solid`, `Image`, etc.). It bridges high-level displayable logic with the underlying texture loading pipeline.

For full details, see [Image Composition and Displayables](#3.4).

### 3.5 — Video Playback
Video rendering is driven by the `Movie` displayable, integrating frame extraction (`movie_start`, `movie_stop`, `get_movie_texture`) with side masks, oversampling, group textures, keep-last-frame behaviors, custom play callbacks, and hardware-accelerated YUV-to-RGB conversion shaders (`renpy.movie_yuv`) `[renpy/common/_shaders.rpym:35-52]()`.

For full details, see [Video Playback](#3.5).

### 3.6 — 3D Stage, Matrix Transforms, and Perspective
Ren'Py provides a 3D stage subsystem supporting camera statements, perspective projection (`config.perspective`, `zpos`/`zzoom`), 3D transformation matrices (`TransformMatrix` subclasses), and color manipulation matrices (`ColorMatrix` subclasses) for advanced spatial and color staging.

For full details, see [3D Stage, Matrix Transforms, and Perspective](#3.6).

### 3.7 — Live2D Integration and GLTF Model Loading
This subsystem integrates Live2D Cubism models (`Live2D` displayable, `Live2DModel`, motions, expressions, physics, SDK installation) alongside 3D GLTF model loading through the Assimp model loader backend.

For full details, see [Live2D Integration and GLTF Model Loading](#3.7).

---
Sources: `[renpy/gl2/gl2draw.pyx:142-192]()`, `[renpy/gl2/gl2texture.pyx:77-120]`, `[renpy/gl2/gl2shader.pxd:28-50]()`, `[renpy/gl2/gl2statecache.pxd:29-107]()`, `[renpy/text/shader.py:121-194]()`, `[renpy/common/_shaders.rpym:35-52]()`

---

