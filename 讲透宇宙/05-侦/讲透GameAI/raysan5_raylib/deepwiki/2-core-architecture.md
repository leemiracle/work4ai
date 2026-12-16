<!-- source: DeepWiki mcp.deepwiki.com · repo raysan5/raylib · page 2 Core Architecture · fetched 2026-11-12 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/config.h
- src/raudio.c
- src/raylib.h
- src/raymath.h
- src/rcore.c
- src/rlgl.h
- src/rmodels.c
- src/rshapes.c
- src/rtext.c
- src/rtextures.c

</details>



This page describes raylib's modular source layout, how the public API in `src/raylib.h` maps to individual `.c` modules, and the layered dependency structure from platform backends up through `rlgl` to the public API. As a parent overview page, it highlights core architectural concepts and links to child pages for deep technical details.

For child page navigation:
- Core Modules: See [Core Modules](#2.1)
- Platform Abstraction Layer: See [Platform Abstraction Layer](#2.2)
- Rendering Pipeline: See [Rendering Pipeline](#2.3)
- Math and Utility Headers: See [Math and Utility Headers](#2.4)

Sources: [src/raylib.h:1-115](), [src/config.h:31-43]()

## Overview of Architectural Design

raylib is designed as a modular, cross-platform library focused on simplicity with minimal external dependencies. It uses a layered architecture where higher-level modules build upon lower-level ones. All public functions are declared in `src/raylib.h` using the `RLAPI` macro [src/raylib.h:89-115](), and implemented across primary source modules.

**Layered Architecture Overview**

```mermaid
flowchart TD
    app["User Application"]

    subgraph "Public API"
        raylib_h["raylib.h (RLAPI declarations)"]
    end

    subgraph "Source Modules (src/*.c)"
        rcore["rcore.c"]
        rshapes["rshapes.c"]
        rtextures["rtextures.c"]
        rtext["rtext.c"]
        rmodels["rmodels.c"]
        raudio["raudio.c"]
    end

    subgraph "Abstraction Headers (src/*.h)"
        rlgl_h["rlgl.h (OpenGL abstraction)"]
        raymath_h["raymath.h (math)"]
        rcamera_h["rcamera.h (camera)"]
        rgestures_h["rgestures.h (gestures)"]
    end

    subgraph "Platform Backends (src/platforms/)"
        rcore_glfw["rcore_desktop_glfw.c"]
        rcore_sdl["rcore_desktop_sdl.c"]
        rcore_rgfw["rcore_desktop_rgfw.c"]
        rcore_web["rcore_web.c"]
        rcore_drm["rcore_drm.c"]
        rcore_android["rcore_android.c"]
        rcore_mem["rcore_memory.c"]
    end

    subgraph "Bundled External Libs (src/external/)"
        glad["glad.h"]
        miniaudio["miniaudio.h"]
        stb["stb_image.h / stb_truetype.h / ..."]
        cgltf["cgltf.h / tinyobj_loader_c.h / ..."]
    end

    app --> raylib_h
    raylib_h --> rcore & rshapes & rtextures & rtext & rmodels & raudio

    rcore --> rlgl_h & raymath_h & rcamera_h & rgestures_h
    rcore --> rcore_glfw & rcore_sdl & rcore_rgfw & rcore_web & rcore_drm & rcore_android & rcore_mem

    rshapes --> rlgl_h
    rtextures --> rlgl_h
    rtext --> rlgl_h
    rmodels --> rlgl_h & raymath_h

    rlgl_h --> glad
    raudio --> miniaudio
    rtextures --> stb
    rtext --> stb
    rmodels --> cgltf
```

Sources: [src/raylib.h:1-115](), [src/config.h:31-43](), [src/rcore.c:109-151]()

## Modular Design

raylib is organized into six main source modules. Only `rcore.c` and `rlgl.h` are mandatory; the rest are controlled by `SUPPORT_MODULE_*` feature flags in `src/config.h` [src/config.h:39-53](). For deep technical details on each module, feature flags, and internal data structures, see [Core Modules](#2.1).

| Module | Source File | `config.h` Guard | Primary Responsibilities |
|--------|-------------|-----------------|----------------------|
| **Core** | `rcore.c` | Mandatory | Window/Display, Input, Timing, Files [src/rcore.c:3-4](). |
| **Shapes** | `rshapes.c` | `SUPPORT_MODULE_RSHAPES` | 2D primitives (lines, circles, splines) [src/rshapes.c:3-4](). |
| **Textures** | `rtextures.c` | `SUPPORT_MODULE_RTEXTURES` | Image/Texture loading, manipulation, drawing [src/rtextures.c:3-4](). |
| **Text** | `rtext.c` | `SUPPORT_MODULE_RTEXT` | Font loading (TTF/BDF/FNT) and text rendering [src/rtext.c:3-4](). |
| **Models** | `rmodels.c` | `SUPPORT_MODULE_RMODELS` | 3D shapes, model loading (OBJ/GLTF), animation [src/rmodels.c:3-4](). |
| **Audio** | `raudio.c` | `SUPPORT_MODULE_RAUDIO` | Device management, Sound/Music streaming [src/raudio.c:3-4](). |

**How `raylib.h` Maps to Implementation Modules**

```mermaid
graph LR
    raylib_h["raylib.h\n(RLAPI declarations)"]

    subgraph "Module implementations (each #includes raylib.h)"
        rcore_c["rcore.c\nInitWindow, BeginDrawing, GetKeyPressed, ..."]
        rshapes_c["rshapes.c\nDrawCircle, DrawRectangle, CheckCollision, ..."]
        rtextures_c["rtextures.c\nLoadImage, LoadTexture, DrawTexture, ..."]
        rtext_c["rtext.c\nLoadFont, DrawText, MeasureText, ..."]
        rmodels_c["rmodels.c\nLoadModel, DrawModel, GenMeshCube, ..."]
        raudio_c["raudio.c\nInitAudioDevice, LoadSound, PlaySound, ..."]
    end

    raylib_h --> rcore_c
    raylib_h --> rshapes_c
    raylib_h --> rtextures_c
    raylib_h --> rtext_c
    raylib_h --> rmodels_c
    raylib_h --> raudio_c
```

Sources: [src/raylib.h:34-62](), [src/config.h:34-41](), [src/rcore.c:109-111](), [src/rshapes.c:47-53](), [src/rmodels.c:43-50](), [src/raudio.c:75-78]()

## Platform Abstraction Layer

Cross-platform support is achieved by separating platform-specific backend code into individual files under `src/platforms/`. The main `rcore.c` module contains platform-independent logic and delegates window creation, context initialization, and input polling to the active platform backend through functions like `InitPlatform()` and `ClosePlatform()` [src/rcore.c:512-513]().

For detailed coverage of GLFW, SDL, RGFW, DRM, Android, Web/Emscripten, and the software-renderer backend (`rcore_memory.c`), see [Platform Abstraction Layer](#2.2).

Sources: [src/rcore.c:5-36](), [src/rcore.c:512-513]()

## Rendering Pipeline (rlgl)

`src/rlgl.h` is a multi-OpenGL abstraction layer providing an immediate-mode style API (`rlVertex`, `rlTranslate`, `rlRotate`) over various OpenGL versions (1.1, 2.1, 3.3 Core, 4.3 Core, ES 2.0, ES 3.0) [src/rlgl.h:3-7](). It manages internal vertex buffers, render batches, and default shaders.

For information on render batch flushing, state management, and the GPU-less fallback `rlsw` (`src/external/rlsw.h`), see [Rendering Pipeline](#2.3).

**rlgl Internal Structure**

```mermaid
flowchart TD
    caller["rshapes.c / rtext.c / rmodels.c\n(call rlBegin / rlVertex3f / rlEnd)"]

    subgraph "rlgl.h internals"
        imm["Immediate-mode API\n(rlBegin, rlVertex3f, rlColor4ub, rlEnd)"]
        batch["rlRenderBatch\n(rlVertexBuffer[] + rlDrawCall[])"]
        state["RLGL global state\n(currentShaderId, currentTextureId, etc.)"]
    end

    subgraph "Graphics Backends"
        gl33["GRAPHICS_API_OPENGL_33"]
        gles2["GRAPHICS_API_OPENGL_ES2"]
        rlsw["GRAPHICS_API_OPENGL_SOFTWARE (rlsw)"]
    end

    caller --> imm
    imm --> batch
    imm --> state
    batch --> gl33 & gles2 & rlsw
```

Sources: [src/rlgl.h:1-30](), [src/rlgl.h:382-424](), [src/rcore.c:123-124]()

## Math and Utility Headers

raylib relies on several header-only support libraries for mathematical operations and specialized input logic:
- **raymath.h**: Provides `Vector2`, `Vector3`, `Matrix`, and `Quaternion` operations [src/raylib.h:18]().
- **rcamera.h**: Manages 3D camera modes (Free, Orbital, 1st/3rd Person) [src/rcore.c:38-40]().
- **rgestures.h**: Handles touch and mouse gesture detection (Tap, Swipe, Drag) [src/rcore.c:42-43]().

For detailed function listings and conventions, see [Math and Utility Headers](#2.4).

Sources: [src/rcore.c:127-138](), [src/raylib.h:18]()

## Configuration System

`src/config.h` centralizes all compile-time feature flags [src/config.h:5-8](). Each `.c` module includes it to determine which features and file formats to compile.

**Flag Categories**

| Category | Example Flags | Effect |
|---|---|---|
| **Module selection** | `SUPPORT_MODULE_RSHAPES` | Excludes entire module from build [src/config.h:39-41](). |
| **rcore features** | `SUPPORT_CAMERA_SYSTEM` | Includes `rcamera.h` logic [src/config.h:62-66](). |
| **File formats** | `SUPPORT_FILEFORMAT_PNG` | Controls which `stb` decoders are compiled [src/config.h:147](). |
| **Input features** | `SUPPORT_GESTURES_SYSTEM` | Enables gesture detection logic [src/config.h:67-70](). |

Sources: [src/config.h:31-170](), [src/rshapes.c:51](), [src/rmodels.c:47](), [src/raudio.c:80]()

---

