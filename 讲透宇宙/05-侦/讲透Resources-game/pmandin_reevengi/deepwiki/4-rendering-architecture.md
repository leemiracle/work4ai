<!-- source: DeepWiki mcp.deepwiki.com · repo pmandin/reevengi · page 4 Rendering Architecture · fetched 2026-11-16 -->

# Rendering Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/r_common/Makefile.am](src/r_common/Makefile.am)
- [src/r_common/render.c](src/r_common/render.c)
- [src/r_common/render.h](src/r_common/render.h)
- [src/r_opengl/Makefile.am](src/r_opengl/Makefile.am)
- [src/r_opengl/render.c](src/r_opengl/render.c)
- [src/r_soft/Makefile.am](src/r_soft/Makefile.am)
- [src/r_soft/render.c](src/r_soft/render.c)
- [src/r_soft/render_texture.c](src/r_soft/render_texture.c)

</details>



## Purpose and Scope

This page provides an overview of the rendering architecture in `reevengi`. The engine uses a polymorphic rendering abstraction (`render_t`) that decouples high-level geometry submission and asset management from backend-specific drawing implementations. Rendering can be executed via a custom software rasterizer (`r_soft`) or an OpenGL hardware backend (`r_opengl`), with shared data structures and helpers residing in `r_common`.

For low-level details, refer to the following child pages:
- [Video Backends and Display](#4.1) — video_t abstraction, software surfaces vs OpenGL context, viewport/aspect, dirty rects, screenshots.
- [Common Render Objects](#4.2) — `render_texture`, `render_mesh`, `render_skel`, bitmaps, masks, text, lists and misc helpers in `r_common`.
- [Software Renderer](#4.3) — Overview of `r_soft`: matrices, dithering, masks, bitmaps and the SBuffer rasterizer.
- [OpenGL Renderer](#4.4) — `r_opengl` backend: dynamic GL loading (`dyngl`), textures, skel/mesh, bitmaps, masks.

---

## The Renderer Abstraction (`render_t`)

The core of the rendering system is the `render_t` structure defined in `[src/r_common/render.h:68-139]()`. It functions as an interface containing function pointers for frame lifecycle control, matrix operations, rendering states, and asset factory methods:

```mermaid
graph TD
    subgraph "Code Entity Space: Rendering Abstraction"
        A["render_t"] --> B["render_init()"]
        B --> C["render_soft_init()"]
        B --> D["render_opengl_init()"]
        
        C --> E["src/r_soft/render.c"]
        D --> F["src/r_opengl/render.c"]
        
        A --> G["createTexture()"]
        A --> B1["createMesh()"]
        A --> I["createSkel()"]
        A --> J["createMask()"]
    end
```
*Sources: [src/r_common/render.h:68-139](), [src/r_common/render.c:82-138](), [src/r_soft/render.c:114-167](), [src/r_opengl/render.c:100-140]()*

Base initialization sets up default wireframe modes, matrix stacks, and unpopulated stubs [src/r_common/render.c:82-138](). Concrete backends override these function pointers during their initialization phase.

---

## Rendering Subsystems and Backends

The architecture separates common data management from backend-specific rasterization pipelines.

```mermaid
graph TD
    subgraph "Code Entity Space: Pipeline Architecture"
        Client["Game / Room Logic"] --> Common["r_common Module"]
        Common --> RenderT["render_t Interface"]
        
        RenderT --> Soft["r_soft Module"]
        RenderT --> OpenGL["r_opengl Module"]
        
        Soft --> SBuffer["draw_sbuffer.c Rasterizer"]
        Soft --> M68K["span_textured.m68k.inc.c"]
        
        OpenGL --> Dyngl["dyngl.c Dynamic Loader"]
        OpenGL --> GL["SDL_opengl.h Context"]
    end
```
*Sources: [src/r_common/Makefile.am:1-13](), [src/r_soft/Makefile.am:1-17](), [src/r_opengl/Makefile.am:1-15]()*, [src/r_common/render.h:68-139]()

### 1. Common Render Objects (`r_common`)
The common layer implements platform-independent containers and managers for textures, meshes, skeletons, masks, bitmaps, and text rendering. These objects are managed via utility lists (`render_texture_list.c`, `render_skel_list.c`) and exposed through standard allocation routines [src/r_common/Makefile.am:1-13](). For details, see [Common Render Objects](#4.2).

### 2. Software Renderer (`r_soft`)
The software backend provides a complete software pipeline including matrix calculations, perspective correction, dithering, and span-based rasterization [src/r_soft/render.c:45-167](), [src/r_soft/Makefile.am:1-17](). It uses an SBuffer (segment/span buffer) algorithm for z-buffer hidden surface removal across various bit depths (8, 16, 24, 32 bpp), optionally leveraging optimized Motorola 68k assembly routines. For details, see [Software Renderer](#4.3).

### 3. OpenGL Renderer (`r_opengl`)
The OpenGL backend maps `render_t` primitives directly to OpenGL hardware calls [src/r_opengl/render.c:100-249](), [src/r_opengl/Makefile.am:1-15](). It features dynamic function loading through `dyngl.c` to handle various OpenGL driver environments, hardware-accelerated texture binding, and matrix stack emulation. For details, see [OpenGL Renderer](#4.4).

### 4. Video Backends and Display (`video.h`)
The display layer abstracts window creation, surface management, aspect ratio correction, viewport scaling, dirty rectangle tracking for software frame updates, and screenshot generation [src/r_soft/render.c:213-219](), [src/r_opengl/render.c:169-172](). For details, see [Video Backends and Display](#4.1).

---
*Sources: [src/r_common/render.h:68-139](), [src/r_common/render.c:82-138](), [src/r_soft/render.c:114-167](), [src/r_opengl/render.c:100-140]()

---

