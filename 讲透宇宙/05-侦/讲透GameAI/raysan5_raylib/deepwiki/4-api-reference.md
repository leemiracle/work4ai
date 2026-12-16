<!-- source: DeepWiki mcp.deepwiki.com · repo raysan5/raylib · page 4 API Reference · fetched 2026-11-12 -->

# API Reference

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
- tools/rlparser/LICENSE
- tools/rlparser/Makefile
- tools/rlparser/README.md
- tools/rlparser/output/raylib_api.json
- tools/rlparser/output/raylib_api.lua
- tools/rlparser/output/raylib_api.sexpr
- tools/rlparser/output/raylib_api.txt
- tools/rlparser/output/raylib_api.xml
- tools/rlparser/rlparser.c
- tools/rlparser/rlparser.ico

</details>



This page documents the organization, data types, naming conventions, and `RLAPI` macro used across the raylib public API. It serves as an index page for the module-specific sub-pages listed below. For architecture context, see page 2 (Core Architecture).

## Module Reference Index

| Sub-page | Module | Source File | Description |
|----------|--------|-------------|-------------|
| 4.1 | [Window and Core Functions](#4.1) | `src/rcore.c` | Window, input, timing, shaders, file I/O, compression, automation |
| 4.2 | [Shapes and 2D Drawing](#4.2) | `src/rshapes.c` | Primitive drawing, splines, 2D collision detection |
| 4.3 | [Textures and Images](#4.3) | `src/rtextures.c` | Image loading/manipulation, `Texture2D`, `RenderTexture2D` |
| 4.4 | [3D Models and Camera](#4.4) | `src/rmodels.c` | 3D models, mesh generation, animation, ray collision, `Camera3D` |
| 4.5 | [Audio System](#4.5) | `src/raudio.c` | Audio device, `Wave`/`Sound`/`Music`/`AudioStream` |
| 4.6 | [Input Handling](#4.6) | `src/rcore.c` | Keyboard, mouse, gamepad, touch, gestures |

Sources: [src/raylib.h:1-81](), [src/rcore.c:1-95]()

## API Overview and Design

Raylib provides a flat, single-header public API. All public symbols live in `src/raylib.h` and are tagged with the `RLAPI` macro. Implementation is split across six primary `.c` modules plus the lower-level `rlgl.h` abstraction layer.

### The `RLAPI` Macro

Every public function declaration is prefixed with `RLAPI`. The macro expands differently depending on how the library is built (shared vs. static) and the target platform:

| Build scenario | Expansion |
|---|---|
| Static library (default) | empty — treated as `extern` |
| Windows DLL export (`BUILD_LIBTYPE_SHARED`) | `__declspec(dllexport)` |
| Windows DLL import (`USE_LIBTYPE_SHARED`) | `__declspec(dllimport)` |
| Unix shared library (`BUILD_LIBTYPE_SHARED`) | `__attribute__((visibility("default")))` |

Sources: [src/raylib.h:94-114]()

### Naming Conventions

Raylib follows a strict naming convention based on **PascalCase** for types and **camelCase** for members, with specific prefixes for functions to indicate their role.

| Category | Convention | Examples |
|----------|-----------|---------|
| Functions | `PascalCase` | `InitWindow()`, `DrawCircle()` |
| Structs | `PascalCase` | `Vector2`, `Texture2D`, `Mesh` |
| Struct members | `camelCase` | `width`, `sampleRate`, `vaoId` |
| Enums (type) | `PascalCase` | `ConfigFlags`, `KeyboardKey` |
| Enum values | `UPPER_SNAKE_CASE` | `FLAG_FULLSCREEN_MODE`, `KEY_SPACE` |
| Defines | `UPPER_SNAKE_CASE` | `PI`, `MAX_MATERIAL_MAPS` |

Sources: [src/raylib.h:8-10](), [src/raylib.h:212-500]()

## Code Entity Map

The following diagrams bridge the natural language concepts to the specific identifiers used in the codebase.

### Core System to Code Entities
This diagram maps high-level system responsibilities to the functions and structs defined in `src/raylib.h` and implemented in `src/rcore.c`.

```mermaid
graph TD
    subgraph "Window & Context [rcore.c]"
        W1["InitWindow()"]
        W2["CloseWindow()"]
        W3["WindowShouldClose()"]
        W4["SetTargetFPS()"]
        W5["ConfigFlags (enum)"]
    end

    subgraph "Drawing Lifecycle"
        D1["BeginDrawing()"]
        D2["EndDrawing()"]
        D3["ClearBackground()"]
    end

    subgraph "Data Entities [raylib.h]"
        S1["struct Vector2"]
        S2["struct Color"]
        S3["struct Rectangle"]
    end

    W1 --> D1
    D2 --> W3
    S2 --> D3
```
Sources: [src/raylib.h:212-258](), [src/rcore.c:1-95]()

### Resource Management to Code Entities
This diagram maps resource types to their respective loading/unloading functions and internal structures.

```mermaid
graph LR
    subgraph "Textures [rtextures.c]"
        T_S["struct Texture2D"]
        T_L["LoadTexture()"]
        T_U["UnloadTexture()"]
    end

    subgraph "Models [rmodels.c]"
        M_S["struct Model"]
        M_L["LoadModel()"]
        M_U["UnloadModel()"]
    end

    subgraph "Audio [raudio.c]"
        A_S["struct Sound"]
        A_L["LoadSound()"]
        A_U["UnloadSound()"]
    end

    T_L -- "returns" --> T_S
    M_L -- "returns" --> M_S
    A_L -- "returns" --> A_S
```
Sources: [src/raylib.h:270-280](), [src/raylib.h:415-430](), [src/raylib.h:486-490]()

## API Module Index

### 4.1 Window and Core Functions
The core module handles the application lifecycle, platform abstraction, and global state. Key functions include `InitWindow()` and `BeginDrawing()`. It also manages the redesigned File API and automation events.
For details, see [Window and Core Functions](#4.1).
Sources: [src/rcore.c:1-95]()

### 4.2 Shapes and 2D Drawing
Provides functions for drawing 2D primitives (circles, rectangles, triangles) and advanced splines (Bezier, Catmull-Rom). It also includes the basic 2D collision detection suite.
For details, see [Shapes and 2D Drawing](#4.2).
Sources: [src/rshapes.c:1-45]()

### 4.3 Textures and Images
Manages CPU-side `Image` data and GPU-side `Texture2D` objects. Includes image manipulation (resizing, cropping, format conversion) and support for GPU-compressed formats via `rltexgpu.h`.
For details, see [Textures and Images](#4.3).
Sources: [src/rtextures.c:1-59]()

### 4.4 3D Models and Camera
Handles 3D geometry, including `Mesh` generation, `Model` loading (OBJ, GLTF, IQM), and skeletal animation. It also defines `Camera3D` and `Camera2D` for perspective and orthographic views.
For details, see [3D Models and Camera](#4.4).
Sources: [src/rmodels.c:1-42]()

### 4.5 Audio System
Wraps `miniaudio` to provide simple loading and playback of `Wave`, `Sound`, and `Music`. Supports streaming for long tracks and raw `AudioStream` for real-time PCM synthesis.
For details, see [Audio System](#4.5).
Sources: [src/raudio.c:1-70]()

### 4.6 Input Handling
A unified interface for keyboard, mouse, gamepad, and touch input. It utilizes `rgestures.h` for complex gesture detection (tap, swipe, drag) across all supported platforms.
For details, see [Input Handling](#4.6).
Sources: [src/rcore.c:130-138]()

---

