<!-- source: DeepWiki mcp.deepwiki.com · repo raysan5/raylib · page 1 Overview · fetched 2026-11-12 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/ISSUE_TEMPLATE/new-issue-template.md
- CHANGELOG
- CONTRIBUTING.md
- CONVENTIONS.md
- FAQ.md
- HISTORY.md
- README.md
- ROADMAP.md
- examples/core/core_custom_frame_control.c
- examples/core/core_custom_frame_control.png
- logo/raylib.ico
- logo/raylib_1024x1024.png
- logo/raylib_144x144.png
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



Raylib is a simple and easy-to-use library designed for videogames programming, with a focus on making the learning and development process enjoyable. Highly inspired by the Borland BGI graphics library and the XNA framework, it is especially well-suited for prototyping, tooling, graphical applications, embedded systems, and education.

## Purpose and Scope

Raylib is designed to be:

- A programming library for enjoying videogames development without "fancy interfaces" or "visual helpers" [README.md:3-9]().
- Written in plain C code (C99) using `PascalCase`/`camelCase` notation [src/raylib.h:8]().
- **NO external dependencies**: All required libraries are bundled within the `src/external` directory [src/raylib.h:6](), [README.md:37]().
- Hardware accelerated via OpenGL (1.1, 2.1, 3.3, 4.3, ES2, ES3) [src/raylib.h:9]().
- Software renderer optional for systems without a GPU via the `rlsw` backend [src/raylib.h:10]().

For practical first steps on setting up your environment, cloning the repository, and building your first program, see [Getting Started](#1.1). To understand how the codebase is organized across directories such as `src/`, `examples/`, and `projects/`, see [Repository Layout](#1.2).

Sources: [src/raylib.h:1-22](), [README.md:1-56](), [HISTORY.md:3-18]()

## Library Architecture

Raylib follows a modular architecture where the public API in `raylib.h` maps to specific internal modules. This structure allows developers to toggle features via `config.h` [src/config.h:39-53]().

### Modular Structure

```mermaid
graph TD
    subgraph "Public API Layer"
        RLAPI["raylib.h"]
    end
    
    subgraph "Core Logic & Platform"
        rcore["rcore.c"]
        rlgl["rlgl.h"]
        rlsw["rlsw.h"]
    end
    
    subgraph "Specialized Modules"
        rshapes["rshapes.c"]
        rtextures["rtextures.c"]
        rtext["rtext.c"]
        rmodels["rmodels.c"]
        raudio["raudio.c"]
    end

    RLAPI --> rcore
    RLAPI --> rshapes
    RLAPI --> rtextures
    RLAPI --> rtext
    RLAPI --> rmodels
    RLAPI --> raudio

    rcore --> rlgl
    rshapes --> rlgl
    rtextures --> rlgl
    rmodels --> rlgl
    rtext --> rtextures
    rlgl -.-> |"Optional Backend"| rlsw
```

Sources: [src/raylib.h:30-33](), [src/config.h:35-54](), [src/rcore.c:124-138]()

### Layered Dependency Structure

The library is built upon a foundation of single-header libraries located in `src/external/`.

| Layer | Primary Responsibility | Key Files |
| :--- | :--- | :--- |
| **Application** | User logic and game loop | `main.c` |
| **Public API** | High-level intuitive functions | `raylib.h` [src/raylib.h:89-115]() |
| **Middleware** | Math, Cameras, Gestures | `raymath.h`, `rcamera.h`, `rgestures.h` |
| **Abstraction** | Hardware/Software Graphics API | `rlgl.h` [src/rlgl.h:3-21](), `rlsw.h` |
| **Backend** | Platform & Device management | `rcore.c`, `raudio.c` |
| **External** | Third-party decoders/utilities | `stb_image.h`, `miniaudio.h`, `cgltf.h` |

Sources: [src/raylib.h:34-58](), [src/rcore.c:105-152](), [src/raudio.c:31-39]()

## Core Features

### Hardware & Software Rendering
Raylib utilizes a unique OpenGL abstraction layer called `rlgl`, which provides a pseudo-OpenGL 1.1 immediate-mode API (e.g., `rlVertex2f`, `rlBegin`) that translates to modern OpenGL versions or GLES [src/rlgl.h:3-15](). For environments without a GPU, such as the `PLATFORM_MEMORY` target, it integrates `rlsw` for software rendering [src/rcore.c:34-36](), [src/raylib.h:10]().

### Feature List
- **3D Support**: Models (OBJ, GLTF, IQM, M3D, VOX), skeletal animation, and PBR materials [src/raylib.h:14-16](), [src/rmodels.c:9-16]().
- **Textures**: Supports compressed formats like DXT, ETC, and ASTC [src/raylib.h:13](), [src/rtextures.c:104-118]().
- **Audio**: Multi-format support (WAV, OGG, MP3, FLAC, QOA, XM, MOD) via `miniaudio` [src/raylib.h:19](), [src/raudio.c:21-27]().
- **Automation**: Support for recording and playing back input events for testing or AI [src/config.h:106-109]().

Sources: [src/raylib.h:5-21](), [src/config.h:56-125]()

## Minimal Getting-Started Example

The following example demonstrates the standard lifecycle: `InitWindow`, the main loop with `WindowShouldClose`, the drawing block (`BeginDrawing`/`EndDrawing`), and cleanup with `CloseWindow`.

```c
#include "raylib.h"

int main(void)
{
    // Initialize window and OpenGL context
    InitWindow(800, 450, "raylib [core] example - basic window");

    SetTargetFPS(60);               // Set our game to run at 60 frames-per-second

    while (!WindowShouldClose())    // Detect window close button or ESC key
    {
        // Update logic here...

        BeginDrawing();
            ClearBackground(RAYWHITE);
            DrawText("Congrats! You created your first window!", 190, 200, 20, LIGHTGRAY);
        EndDrawing();
    }

    CloseWindow();        // Close window and unload OpenGL context

    return 0;
}
```

Sources: [README.md:68-90](), [src/raylib.h:536-545]()

## Supported Platforms

Raylib is highly portable, abstracting platform differences in `rcore.c` backends.

| Platform | Backend / Method |
| :--- | :--- |
| **Desktop** | Windows, Linux, macOS, FreeBSD (via GLFW, SDL, or RGFW) [src/rcore.c:6-21]() |
| **Web** | HTML5 / WebAssembly (via Emscripten) [src/rcore.c:22-27]() |
| **Mobile** | Android (Native NDK) [src/rcore.c:32-33]() |
| **Embedded** | Raspberry Pi (DRM/KMS), Linux DRM subsystem [src/rcore.c:28-31]() |
| **Headless** | `PLATFORM_MEMORY` (Software renderer) [src/rcore.c:34-36]() |

Sources: [src/rcore.c:5-36](), [README.md:38]()

## Child Sections and Further Reading

For deep dives into specific subsystems and workflows, refer to the following wiki sections:
- [Getting Started](#1.1) — Practical first steps: cloning, build configuration, and compilation loop.
- [Repository Layout](#1.2) — Structural map of the repository directories.
- **Core Architecture** — Modular source layout, platform abstraction layer, rendering pipeline (`rlgl`/`rlsw`), and math/utility headers.
- **Build System** — Documentation for Makefile, CMake, Zig, and Visual Studio build flows.
- **API Reference** — Detailed guide to window/core, shapes, textures, models, audio, and input handling functions.
- **External Dependencies** — Overview of bundled third-party libraries (`miniaudio`, `stb`, `glfw`, etc.).
- **Examples and Usage** — Walkthrough of the bundled code examples categories.
- **Tools and Utilities** — API parser, IDE integrations, and example manager (`rexm`).
- **Project, Bindings and Contributing** — Language bindings, contribution guidelines, and CI pipelines.

Sources: [README.md:52-54](), [CONTRIBUTING.md:1-25]()

---

