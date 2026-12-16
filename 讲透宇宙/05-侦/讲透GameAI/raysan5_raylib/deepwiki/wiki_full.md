# Page: Overview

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

# Page: Getting Started

# Getting Started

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
- examples/core/core_basic_window.c
- examples/core/core_custom_frame_control.c
- examples/core/core_custom_frame_control.png
- examples/shaders/resources/mask.png
- examples/shaders/resources/models/barracks_diffuse.png
- examples/shaders/resources/models/church_diffuse.png
- examples/shaders/resources/models/watermill_diffuse.png
- examples/shaders/resources/plasma.png
- examples/shaders/resources/texel_checker.png
- examples/shaders/shaders_simple_mask.c
- examples/textures/resources/boom.wav
- examples/textures/resources/explosion.png
- examples/textures/resources/spark_flame.png
- projects/CodeBlocks/README.md
- projects/CodeBlocks/compiler_settings.png
- projects/CodeBlocks/core_basic_window.c
- projects/CodeBlocks/core_basic_window.cbp
- projects/scripts/README.md
- projects/scripts/build-linux.sh
- projects/scripts/build-osx.sh
- projects/scripts/build-rpi.sh
- projects/scripts/build-windows.bat
- projects/scripts/core_basic_window.c

</details>



## Purpose and Scope
This page outlines the practical first steps for onboarding with raylib. It covers cloning the repository, selecting an appropriate build system, compiling the canonical first program (`core_basic_window`), understanding the core execution loop (`InitWindow`, `BeginDrawing`, `EndDrawing`), and navigating to subsequent resources.

Sources: `README.md:1-107` []()

---

## 1. Repository Cloning and Source Acquisition
To obtain the raylib source code, clone the official GitHub repository using git:

```bash
git clone https://github.com/raysan5/raylib.git
cd raylib
```

The repository structure places core library modules in `src/`, bundled third-party libraries in `src/external/`, and reference programs in `examples/`. 

Sources: `README.md:35-55` [], `CONTRIBUTING.md:1-30` []()

---

## 2. Picking a Build System
raylib supports multiple build systems depending on the target platform and toolchain preference. 

```mermaid
graph TD
    A["Source Repository"] --> B["Build System Choice"]
    B --> C["Makefile (GNU Make / MinGW)"]
    B --> D["CMake (Cross-Platform)"]
    B --> E["Zig Build System (build.zig)"]
    B --> F["MSVC Batch Scripts (build-windows.bat)"]
    C --> G["Desktop/RPI Binary"]
    D --> G
    E --> G
    F --> G
```
*Diagram: Build System Selection Architecture*

Sources: `projects/scripts/build-windows.bat:1-50` []()

---

## 3. Compiling Your First Program (`core_basic_window`)
The standard introductory example is `examples/core/core_basic_window.c` [examples/core/core_basic_window.c:1-72](). This program initializes an 800x450 graphics window, sets a target frame rate of 60 FPS, enters a rendering loop, clears the background, draws text, and terminates cleanly upon window close.

Sources: `examples/core/core_basic_window.c:1-72` []()

---

## 4. The Core Execution Loop (`InitWindow`, `BeginDrawing`, `EndDrawing`)
raylib applications revolve around a window initialization, update/draw frame loop, and teardown sequence. 

```mermaid
sequenceDiagram
    participant Main as "main()"
    participant Core as "rcore.c"
    participant RLGL as "rlgl.h"

    Main->>Core: InitWindow(800, 450, "Title")
    Core->>RLGL: rlInitGraphics()
    
    loop WindowShouldClose() == false
        Main->>Core: WindowShouldClose()
        Main->>Core: BeginDrawing()
        Core->>RLGL: rlDrawRenderBatchActive()
        Main->>Core: ClearBackground(RAYWHITE)
        Main->>Core: DrawText(...)
        Main->>Core: EndDrawing()
        Core->>RLGL: SwapScreenBuffer()
        Core->>Core: PollInputEvents()
    end
    
    Main->>Core: CloseWindow()
    Core->>RLGL: rlCloseGraphics()
```
*Diagram: Natural Language Space to Code Entity Space - Core Execution Loop*

Sources: `examples/core/core_basic_window.c:34-71` [], `examples/core/core_custom_frame_control.c:8-13` []()

---

## 5. Where to Go Next
After successfully compiling and executing `core_basic_window`, developers can explore:
- The extensive collection of modular samples under `examples/` [README.md:35-55]().
- The public API reference mappings for windows, shapes, textures, models, and audio.
- The build system configurations in CMake (`CMakeLists.txt`) and GNU Make (`src/Makefile`).

Sources: `README.md:35-55` [], `FAQ.md:1-50` []()

---

# Page: Repository Layout

# Repository Layout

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
- examples/core/core_compute_hash.png
- examples/core/core_custom_frame_control.c
- examples/core/core_custom_frame_control.png
- logo/raylib_128x128.png
- logo/raylib_16x16.png
- logo/raylib_180x180.png
- logo/raylib_24x24.png
- logo/raylib_256x256.png
- logo/raylib_32x32.png
- logo/raylib_36x36.png
- logo/raylib_48x48.png
- logo/raylib_512x512.png
- logo/raylib_64x64.png
- logo/raylib_72x72.png
- logo/raylib_96x96.png
- projects/VS2022/raylib/raylib.vcxproj
- projects/VS2022/raylib/raylib.vcxproj.filters

</details>



The purpose of this document is to provide a complete technical map of the raylib source repository structure. It breaks down the role of each top-level directory—including `src/`, `examples/`, `projects/`, `tools/`, `cmake/`, `logo/`, and `.github/`—and correlates them with the relevant architectural components and wiki pages.

---

## 1. Top-Level Directory Overview

The raylib repository is organized into distinct functional directories separating core runtime code, build scripts, platform implementations, examples, and developer tooling. 

```mermaid
graph TD
    Root["raylib Repository Root"] --> Src["src/"]
    Root --> Examples["examples/"]
    Root --> Projects["projects/"]
    Root --> Tools["tools/"]
    Root --> Cmake["cmake/"]
    Root --> Logo["logo/"]
    Root --> Github[".github/"]

    Src --> CoreModules["Core Modules & Platforms"]
    Examples --> ExCategories["Categorized Code Examples"]
    Projects --> IDEs["IDE Templates & VS2022 Solution"]
    Tools --> DevTools["API Parser & Utilities"]
    Cmake --> BuildModules["Custom CMake Modules"]
    Logo --> BrandAssets["Brand & Logo Assets"]
    Github --> Workflows["CI/CD Pipelines"]

    subgraph "Code Entity Space"
        CoreModules --> CCode["rcore.c, rlgl.h, raudio.c"]
        IDEs --> Vcxproj["projects/VS2022/raylib/raylib.vcxproj"]
    end
```
*Diagram 1: Top-level repository structure bridging to code entity space.*

Sources: `[projects/VS2022/raylib/raylib.vcxproj:1-58]`, `[README.md:37-53]()`

---

## 2. Source Code Directory (`src/`)

The `src/` directory contains the complete source code of the raylib library, including public API definitions, internal modules, platform backends, math utilities, and bundled third-party libraries.

### Core Modules and Public API
Raylib's public interface and primary runtime modules are defined directly in `src/`:
* `raylib.h`: The main public header exposing all API functions (`InitWindow()`, `BeginDrawing()`, etc.), structs (`Texture2D`, `Camera3D`), and enums. Covered by Wiki Page 4 (API Reference).
* `rcore.c`: Window management, input handling, timer logic, and platform dispatching. Covered by Wiki Page 2.1.
* `rshapes.c`: 2D shape drawing primitives (rectangles, polygons, splines). Covered by Wiki Page 4.2.
* `rtextures.c`: Image and texture loading, scaling, GPU upload, and pixel format management. Covered by Wiki Page 4.3.
* `rtext.c`: Font loading, text rendering, and codepoint manipulation. Covered by Wiki Page 4.2 / 4.3.
* `rmodels.c`: 3D model loading (OBJ, glTF, IQM), mesh generation, and skeletal animation. Covered by Wiki Page 4.4.
* `raudio.c`: Audio device initialization, waveform loading, and streaming buffers using `miniaudio`. Covered by Wiki Page 4.5.

Sources: `[projects/VS2022/raylib/raylib.vcxproj.filters:4-24]()`

### Graphics, Math, and Helper Headers
* `rlgl.h`: Pseudo-OpenGL 1.1 immediate-mode rendering abstraction layer (`rlBegin()`, `rlVertex3f()`). Covered by Wiki Page 2.3.
* `raymath.h`: Header-only math library for vectors, matrices, and quaternions (`Vector2`, `Matrix`). Covered by Wiki Page 2.4.
* `rcamera.h`: Pre-configured 3D camera modes (free, first-person, third-person). Covered by Wiki Page 2.4.
* `rgestures.h`: Touch and mouse gesture state machine. Covered by Wiki Page 2.4.
* `config.h`: Compile-time feature flags controlling module inclusion (`SUPPORT_MODULE_RSHAPES`, `SUPPORT_CUSTOM_FRAME_CONTROL`). Covered by Wiki Page 2.1.

Sources: `[projects/VS2022/raylib/raylib.vcxproj.filters:57-113]()`, `[examples/core/core_custom_frame_control.c:14-20]()`

### Platform Implementation Directory (`src/platforms/`)
Platform-specific entry points and loop handlers are isolated under `src/platforms/`:
* `rcore_desktop_win32.c`: Win32 native window backend.
* `rcore_desktop_glfw.c`: Desktop backend powered by GLFW via `rglfw.c`.
* `rcore_desktop_rgfw.c`: RGFW-based lightweight desktop backend.
* `rcore_desktop_sdl.c`: SDL-based desktop backend.
* `rcore_drm.c`: Direct Rendering Manager (DRM/KMS) backend for headless or Raspberry Pi console execution.
* `rcore_web.c`: WebAssembly / Emscripten browser platform backend.
* `rcore_android.c`: Android native activity lifecycle backend.
* `rcore_memory.c`: Headless software rendering backend backed by `rlsw.h`.
* `rcore_template.c`: Boilerplate template for custom platform ports.

Covered by Wiki Page 2.2 and Wiki Page 3.4.

```mermaid
graph TD
    RCore["rcore.c"] --> PlatformLayer["src/platforms/"]
    PlatformLayer --> Win32["rcore_desktop_win32.c"]
    PlatformLayer --> GLFW["rcore_desktop_glfw.c"]
    PlatformLayer --> SDL["rcore_desktop_sdl.c"]
    PlatformLayer --> Web["rcore_web.c"]
    PlatformLayer --> DRM["rcore_drm.c"]
    PlatformLayer --> Memory["rcore_memory.c"]

    subgraph "Execution Target"
        Win32 --> WinAPI["Win32 API / WGL"]
        GLFW --> GLFWLib["rglfw.c / OpenGL"]
        Web --> Emscripten["Emscripten / WASM"]
        Memory --> Software["rlsw.h Software Renderer"]
    end
```
*Diagram 2: Platform dispatch structure in `src/platforms/`.*

Sources: `[projects/VS2022/raylib/raylib.vcxproj.filters:25-51]()`

### External Dependencies (`src/external/`)
To maintain zero external system-level requirements, raylib bundles third-party utility and decoder headers in `src/external/`:
* Audio: `miniaudio.h`, `dr_wav.h`, `stb_vorbis.h`, `jar_xm.h`, `jar_mod.h`. Covered by Wiki Page 5.1.
* Graphics / Models: `stb_image.h`, `cgltf.h`, `stb_truetype.h`, `rlsw.h`. Covered by Wiki Page 5.2.
* Windowing / Utility: GLFW source tree, `glad.h`, `rprand.h`. Covered by Wiki Pages 5.3 and 5.4.

Sources: `[projects/VS2022/raylib/raylib.vcxproj.filters:54-114]()`, `[README.md:37-42]()`

---

## 3. Examples Directory (`examples/`)

The `examples/` directory contains over 220 standalone self-documenting code examples demonstrating every module and feature of raylib. Each subdirectory represents a specific functional domain:
* `examples/core/`: Window creation, input handling, custom frame pacing (`core_custom_frame_control.c`), and camera modes. Covered by Wiki Page 6.1.
* `examples/shapes/`: 2D primitive rendering and collision testing. Covered by Wiki Page 6.2.
* `examples/textures/`: Image manipulation, sprite drawing, and render textures. Covered by Wiki Page 6.2.
* `examples/text/`: Font loading, SDF rendering, and text layout. Covered by Wiki Page 6.2.
* `examples/models/`: 3D mesh generation, model loading, skeletal animation, and shaders. Covered by Wiki Page 6.3.
* `examples/shaders/`: Advanced GLSL post-processing and lighting effects. Covered by Wiki Page 6.4.
* `examples/audio/`: Sound effects, music streaming, and audio analysis. Covered by Wiki Page 6.5.

Sources: `[examples/core/core_custom_frame_control.c:3-13]()`, `[README.md:52]()`

---

## 4. Projects Directory (`projects/`)

The `projects/` directory houses IDE configuration templates, project files, and solution files used to build raylib outside of standard Makefiles or CMake:
* `projects/VS2022/`: Visual Studio 2022 solution and project files (`raylib.vcxproj`, `raylib.vcxproj.filters`). Configured to build both static libraries (`.lib`) and dynamic link libraries (`.dll`) across `Win32`, `x64`, and `ARM64` architectures. Covered by Wiki Page 3 and Wiki Page 7.2.
* Additional directories provide templates for Code::Blocks, Geany, and other editors.

Sources: `[projects/VS2022/raylib/raylib.vcxproj:1-58]`, `[projects/VS2022/raylib/raylib.vcxproj.filters:1-128]()`

---

## 5. Tools, CMake, Logo, and Workflows

* `tools/`: Contains internal developer tools, notably `rlparser.c` (the API parser that reads `raylib.h` for bindings generation) and `rexm/` (the example manager tool). Covered by Wiki Page 7.1 and 7.3.
* `cmake/`: Custom CMake helper modules (`LibraryConfigurations.cmake`, `GlfwImport.cmake`, `CompileDefinitions.cmake`, `InstallConfigurations.cmake`) supporting robust downstream integration via `find_package(raylib)`. Covered by Wiki Page 3.2.
* `logo/`: Visual brand assets, high-resolution raylib logos (`logo/raylib_256x256.png`), and animation GIFs used across documentation and web portals.
* `.github/`: CI/CD automation workflows (`build_windows.yml`, `build_linux.yml`, `build_webassembly.yml`) and issue templates (`.github/ISSUE_TEMPLATE/new-issue-template.md`). Covered by Wiki Page 8.3.

Sources: `[.github/ISSUE_TEMPLATE/new-issue-template.md:1-10]`, `[README.md:26-31]`, `[HISTORY.md:1]`

---

# Page: Core Architecture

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

# Page: Core Modules

# Core Modules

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



This page documents the six primary source modules that make up the raylib library, their responsibilities, internal data structures, and the compile-time feature flags in `config.h` that control what is built. For the OpenGL abstraction layer (`rlgl`) that these modules depend on, see [Rendering Pipeline](#2.3). For the platform-specific backends that `rcore` delegates to, see [Platform Abstraction Layer](#2.2). For the header-only math and utility libraries, see [Math and Utility Headers](#2.4).

---

## Module Overview

raylib's source is split into one mandatory module (`rcore`) and five optional modules. All modules include `raylib.h` for their public declarations and `config.h` for compile-time flags.

| Module | Source File | Enable Flag | Responsibility |
|---|---|---|---|
| rcore | `src/rcore.c` | *(mandatory)* | Window, timing, input, file I/O, VR |
| rshapes | `src/rshapes.c` | `SUPPORT_MODULE_RSHAPES` | 2D primitive drawing, collisions |
| rtextures | `src/rtextures.c` | `SUPPORT_MODULE_RTEXTURES` | Image/texture loading and manipulation |
| rtext | `src/rtext.c` | `SUPPORT_MODULE_RTEXT` | Font loading and text rendering |
| rmodels | `src/rmodels.c` | `SUPPORT_MODULE_RMODELS` | 3D shapes, model loading, animation |
| raudio | `src/raudio.c` | `SUPPORT_MODULE_RAUDIO` | Audio device, sound/music playback |

Each optional module wraps its entire implementation body in a `#if defined(SUPPORT_MODULE_*)` guard, so removing the flag from `config.h` produces an empty translation unit.

Sources: [src/config.h:35-53](), [src/rshapes.c:51-51](), [src/rtextures.c:65-65](), [src/rtext.c:56-56](), [src/rmodels.c:48-48](), [src/raudio.c:80-80]()

---

**Module Source Files and Their Key Exports**

```mermaid
graph LR
    rcore_c["rcore.c"] --> InitWindow["InitWindow() / CloseWindow()"]
    rcore_c --> BeginDrawing["BeginDrawing() / EndDrawing()"]
    rcore_c --> CoreData_t["CoreData struct (CORE global)"]
    rcore_c --> FileIO["LoadFileData() / SaveFileData()"]

    rshapes_c["rshapes.c"] --> DrawCircle["DrawCircle() / DrawRectangle()"]
    rshapes_c --> DrawSpline["DrawSplineLinear() / DrawSplineBezier()"]
    rshapes_c --> CheckCollision["CheckCollisionRecs() / CheckCollisionCircles()"]
    rshapes_c --> texShapes["texShapes / texShapesRec globals"]

    rtextures_c["rtextures.c"] --> LoadImage["LoadImage() / UnloadImage()"]
    rtextures_c --> LoadTexture["LoadTexture() / UnloadTexture()"]
    rtextures_c --> DrawTexture["DrawTexture() / DrawTexturePro()"]
    rtextures_c --> GenImageColor["GenImageColor() / GenImageGradient()"]

    rtext_c["rtext.c"] --> LoadFont["LoadFont() / UnloadFont()"]
    rtext_c --> DrawText["DrawText() / DrawTextEx()"]
    rtext_c --> defaultFont["defaultFont global"]

    rmodels_c["rmodels.c"] --> LoadModel["LoadModel() / UnloadModel()"]
    rmodels_c --> DrawModel["DrawModel() / DrawMesh()"]
    rmodels_c --> GenMesh["GenMeshCube() / GenMeshSphere()"]
    rmodels_c --> UpdateModelAnimation["UpdateModelAnimation()"]

    raudio_c["raudio.c"] --> InitAudioDevice["InitAudioDevice() / CloseAudioDevice()"]
    raudio_c --> LoadSound["LoadSound() / PlaySound()"]
    raudio_c --> LoadMusicStream["LoadMusicStream() / UpdateMusicStream()"]
    raudio_c --> AudioData_t["AudioData struct (AUDIO global)"]
```

Sources: [src/rcore.c:297-400](), [src/rshapes.c:79-120](), [src/rtextures.c:266-297](), [src/rtext.c:126-131](), [src/rmodels.c:176-184](), [src/raudio.c:384-412]()

---

**Module Dependency Graph**

```mermaid
graph TB
    raylib_h["raylib.h"] --> rcore_c["rcore.c"]
    raylib_h --> rshapes_c["rshapes.c"]
    raylib_h --> rtextures_c["rtextures.c"]
    raylib_h --> rtext_c["rtext.c"]
    raylib_h --> rmodels_c["rmodels.c"]
    raylib_h --> raudio_c["raudio.c"]

    config_h["config.h"] --> rcore_c
    config_h --> rshapes_c
    config_h --> rtextures_c
    config_h --> rtext_c
    config_h --> rmodels_c
    config_h --> raudio_c

    rcore_c -->|"RLGL_IMPLEMENTATION"| rlgl_h["rlgl.h"]
    rcore_c -->|"RAYMATH_IMPLEMENTATION"| raymath_h["raymath.h"]
    rcore_c -->|"RGESTURES_IMPLEMENTATION"| rgestures_h["rgestures.h"]
    rcore_c -->|"RCAMERA_IMPLEMENTATION"| rcamera_h["rcamera.h"]
    rcore_c --> plat["src/platforms/rcore_*.c"]

    rshapes_c --> rlgl_h
    rtextures_c --> rlgl_h
    rtext_c --> rlgl_h
    rmodels_c --> rlgl_h
    rmodels_c --> raymath_h

    rtext_c -->|"LoadFontDefault() cross-call"| rtextures_c
```

Sources: [src/rcore.c:105-138](), [src/rshapes.c:47-53](), [src/rtextures.c:61-67](), [src/rtext.c:52-58](), [src/rmodels.c:44-50](), [src/raudio.c:72-78]()

---

## rcore

**Source:** `src/rcore.c`

`rcore` is the mandatory heart of raylib. It owns:

- Window creation and lifecycle (`InitWindow`, `CloseWindow`, `WindowShouldClose`)
- Frame loop management (`BeginDrawing`, `EndDrawing`, `SetTargetFPS`)
- All input state (keyboard, mouse, touch, gamepad)
- File system utilities (`LoadFileData`, `LoadFileText`, `GetDirectoryFiles`)
- Timing (`GetTime`, `GetFrameTime`, `WaitTime`)
- Compression / encoding (`CompressData`, `DecompressData`, `EncodeDataBase64`)
- Automation event recording and playback

### Implementation Hosting

`rcore.c` is also responsible for compiling the implementations of four header-only modules by defining their `_IMPLEMENTATION` macros before inclusion. This means their implementations exist in `rcore.c`'s translation unit [src/rcore.c:124-152]():

| Implementation Macro | Header |
|---|---|
| `RLGL_IMPLEMENTATION` | `rlgl.h` |
| `RAYMATH_IMPLEMENTATION` | `raymath.h` |
| `RGESTURES_IMPLEMENTATION` | `rgestures.h` (conditional on `SUPPORT_GESTURES_SYSTEM`) |
| `RCAMERA_IMPLEMENTATION` | `rcamera.h` (conditional on `SUPPORT_CAMERA_SYSTEM`) |

### `CoreData` Struct

The entire runtime state of `rcore` lives in a single global `CoreData CORE` [src/rcore.c:297-400](). Its nested sub-structs are:

```mermaid
graph TB
    CORE["CoreData CORE (global)"] --> W["Window"]
    CORE --> Storage["Storage"]
    CORE --> Input["Input"]
    CORE --> Time["Time"]

    W --> wflags["flags (ConfigFlags bitmask)"]
    W --> wdims["display / screen / render Size"]
    W --> wscale["screenScale Matrix"]
    W --> wdrops["dropFilepaths[]"]

    Input --> Keyboard["Keyboard"]
    Input --> Mouse["Mouse"]
    Input --> Touch["Touch"]
    Input --> Gamepad["Gamepad"]

    Keyboard --> kstate["currentKeyState[MAX_KEYBOARD_KEYS]"]
    Keyboard --> kqueue["keyPressedQueue[MAX_KEY_PRESSED_QUEUE]"]

    Mouse --> mpos["currentPosition Vector2"]
    Mouse --> mbuttons["currentButtonState[MAX_MOUSE_BUTTONS]"]
    Mouse --> mwheel["currentWheelMove Vector2"]

    Touch --> tpoints["position[MAX_TOUCH_POINTS]"]
    Touch --> tstate["currentTouchState[MAX_TOUCH_POINTS]"]

    Gamepad --> gaxes["axisState[MAX_GAMEPADS][MAX_GAMEPAD_AXES]"]
    Gamepad --> gbuttons["currentButtonState[MAX_GAMEPADS][MAX_GAMEPAD_BUTTONS]"]

    Time --> tcurrent["current / previous double"]
    Time --> tframe["frame / target double"]
    Time --> tcounter["frameCounter unsigned int"]
```

Sources: [src/rcore.c:297-393]()

### Cross-Module Dependencies

`rcore` declares two `extern` functions that must be provided by `rtext` and the selected platform backend [src/rcore.c:507-513]():

- `extern void LoadFontDefault(void)` — called at the end of `InitWindow()` when `SUPPORT_DEFAULT_FONT` is set [src/rcore.c:507-510]()
- `extern void UnloadFontDefault(void)` — called by `CloseWindow()` [src/rcore.c:512-513]()
- `extern int InitPlatform(void)` and `extern void ClosePlatform(void)` — provided by the active `src/platforms/rcore_*.c`

### `config.h` Flags for rcore

| Flag | Default | Effect |
|---|---|---|
| `SUPPORT_CAMERA_SYSTEM` | on | Includes `rcamera.h` implementation [src/config.h:62-66]() |
| `SUPPORT_GESTURES_SYSTEM` | on | Includes `rgestures.h` implementation [src/config.h:67-70]() |
| `SUPPORT_MOUSE_GESTURES` | on | Maps mouse events into the gestures system [src/config.h:75-78]() |
| `SUPPORT_COMPRESSION_API` | on | Includes `sinfl.h`/`sdefl.h` for `CompressData`/`DecompressData` [src/config.h:102-105]() |
| `SUPPORT_SCREEN_CAPTURE` | on | F12 screenshot via `KeyCallback` [src/config.h:97-101]() |
| `SUPPORT_AUTOMATION_EVENTS` | on | `AutomationEventList` recording/playback [src/config.h:106-109]() |
| `SUPPORT_RPRAND_GENERATOR` | on | Includes `rprand.h` for `GetRandomValue()` [src/config.h:71-74]() |
| `SUPPORT_CLIPBOARD_IMAGE` | on | Clipboard image read (SDL3/GLFW/RGFW Windows) [src/config.h:116-125]() |

Sources: [src/config.h:58-125](), [src/rcore.c:38-64]()

---

## rshapes

**Source:** `src/rshapes.c`

`rshapes` provides all 2D primitive drawing and 2D collision detection. It calls `rlgl.h` functions directly (`rlBegin`, `rlVertex2f`, `rlColor4ub`, etc.) to emit geometry into the render batch.

### Shapes Texture

All filled shapes use a shared `Texture2D texShapes` and `Rectangle texShapesRec` [src/rshapes.c:79-80](). By default these point to the 1×1 white pixel loaded by `rlgl`. Calling `SetShapesTexture()` replaces this with any texture (e.g., a font atlas white region), which allows shapes and text to be drawn in a single draw call.

```c
// src/rshapes.c:79-80
static Texture2D texShapes = { 1, 1, 1, 1, 7 };
static Rectangle texShapesRec = { 0.0f, 0.0f, 1.0f, 1.0f };
```

### Drawing Modes

When `SUPPORT_QUADS_DRAW_MODE` is defined, filled shapes are emitted as `RL_QUADS` instead of `RL_TRIANGLES`. Line-based shapes always use `RL_LINES`. Both paths are present in the source under `#if defined(SUPPORT_QUADS_DRAW_MODE)` guards [src/rshapes.c:131-169]().

### Spline Support

`rshapes` includes Bezier, Catmull-Rom, B-Spline, and linear spline drawing. Segment count is controlled by `SPLINE_SEGMENT_DIVISIONS` (default 24) [src/rshapes.c:67-69]().

### `config.h` Flags for rshapes

| Flag | Default | Effect |
|---|---|---|
| `SUPPORT_MODULE_RSHAPES` | on | Entire module compiled [src/config.h:39-41]() |
| `SUPPORT_QUADS_DRAW_MODE` | on | Draw filled shapes with quads [src/rshapes.c:22-23]() |
| `SPLINE_SEGMENT_DIVISIONS` | 24 | Subdivision count for spline curves [src/rshapes.c:68-68]() |

Sources: [src/rshapes.c:1-85](), [src/config.h:39-41]()

---

## rtextures

**Source:** `src/rtextures.c`

`rtextures` manages image data in CPU memory (`Image`) and GPU texture objects (`Texture2D`, `TextureCubemap`, `RenderTexture2D`). It also provides procedural image generation and image manipulation utilities.

### Responsibilities

- **Image loading:** CPU-side via `LoadImage()`, `LoadImageFromMemory()`, `LoadImageAnim()`
- **Image export:** `ExportImage()`, `ExportImageToMemory()`
- **GPU upload/download:** `LoadTexture()` (calls into `rlgl`), `LoadTextureFromImage()`, `LoadRenderTexture()`
- **Image manipulation:** crop, resize, flip, color adjustment, drawing into images (`ImageDraw`, `ImageDrawText`)
- **Procedural generation:** `GenImageColor()`, `GenImageGradientLinear()`, `GenImagePerlinNoise()`, `GenImageCellular()`
- **Texture drawing:** `DrawTexture()`, `DrawTexturePro()`, `DrawTextureNPatch()`

### Bundled Libraries

rtextures bundles multiple image codec libraries, each guarded by a format flag [src/rtextures.c:76-202]():

| Library | Flag | Formats |
|---|---|---|
| `stb_image.h` | `SUPPORT_FILEFORMAT_PNG` etc. | BMP, PNG, TGA, JPG, GIF, HDR, PIC, PNM, PSD [src/rtextures.c:147-147]() |
| `rltexgpu.h` | `SUPPORT_FILEFORMAT_DDS` etc. | DDS, PKM, KTX, PVR, ASTC [src/rtextures.c:171-171]() |
| `qoi.h` | `SUPPORT_FILEFORMAT_QOI` | QOI [src/rtextures.c:188-188]() |
| `pep.h` | `SUPPORT_FILEFORMAT_PEP` | PEP (Pixel Art) [src/rtextures.c:201-201]() |
| `stb_perlin.h` | `SUPPORT_IMAGE_GENERATION` | Perlin noise generation |

### `config.h` Flags for rtextures

| Flag | Default | Effect |
|---|---|---|
| `SUPPORT_MODULE_RTEXTURES` | on | Entire module compiled [src/config.h:42-44]() |
| `SUPPORT_FILEFORMAT_PNG` | on | PNG loading via stb_image [src/rtextures.c:10-10]() |
| `SUPPORT_FILEFORMAT_GIF` | on | GIF loading and animation [src/rtextures.c:13-13]() |
| `SUPPORT_FILEFORMAT_QOI` | on | QOI format support [src/rtextures.c:14-14]() |
| `SUPPORT_FILEFORMAT_DDS` | on | DDS compressed textures [src/rtextures.c:20-20]() |
| `SUPPORT_IMAGE_EXPORT` | on | `ExportImage()` function family [src/rtextures.c:28-29]() |
| `SUPPORT_IMAGE_GENERATION` | on | Procedural image generation [src/rtextures.c:31-32]() |

Sources: [src/rtextures.c:1-228](), [src/config.h:42-44]()

---

## rtext

**Source:** `src/rtext.c`

`rtext` handles font loading, glyph atlas generation, and all text rendering. It depends on `rtextures` for atlas texture upload and on `rlgl` for the final `DrawTextPro()` geometry submission.

### Default Font

`rtext` owns a `static Font defaultFont` [src/rtext.c:128]() that is loaded via `LoadFontDefault()`. The font data is embedded as a hard-coded pixel bitmap array directly in the source [src/rtext.c:155-217](), avoiding any file I/O at startup.

### Font Loading

`LoadFont()` / `LoadFontEx()` dispatch to format-specific loaders:

| Format | Flag | Library |
|---|---|---|
| `.ttf` / `.otf` | `SUPPORT_FILEFORMAT_TTF` | `stb_truetype.h` [src/rtext.c:93-93]() |
| `.fnt` (BMFont) | `SUPPORT_FILEFORMAT_FNT` | Internal `LoadBMFont()` [src/rtext.c:142-142]() |
| `.bdf` | `SUPPORT_FILEFORMAT_BDF` | Internal `LoadFontDataBDF()` [src/rtext.c:145-145]() |

Glyph rectangle packing uses `stb_rect_pack.h` when TTF or BDF support is enabled [src/rtext.c:73-73]().

### Key Types

| Type | Defined In | Role |
|---|---|---|
| `Font` | `raylib.h` | Texture atlas + `GlyphInfo[]` + `Rectangle[]` [src/raylib.h:306-313]() |
| `GlyphInfo` | `raylib.h` | Per-codepoint metrics and bitmap [src/raylib.h:296-302]() |

### `config.h` Flags for rtext

| Flag | Default | Effect |
|---|---|---|
| `SUPPORT_MODULE_RTEXT` | on | Entire module compiled [src/config.h:45-47]() |
| `SUPPORT_FILEFORMAT_TTF` | on | TTF/OTF font loading [src/rtext.c:10-10]() |
| `SUPPORT_FILEFORMAT_FNT` | on | BMFont `.fnt` loading [src/rtext.c:9-9]() |
| `SUPPORT_FILEFORMAT_BDF` | off | BDF bitmap font loading [src/rtext.c:11-11]() |
| `FONT_ATLAS_CORNER_REC_SIZE` | 3 | Embeds NxN white rect in atlas for shape/text single-draw optimization [src/rtext.c:115-115]() |

Sources: [src/rtext.c:1-131](), [src/config.h:45-47]()

---

## rmodels

**Source:** `src/rmodels.c`

`rmodels` provides 3D primitive drawing, model file loading, mesh generation, material management, and skeletal animation.

### Responsibilities

- **3D primitives:** `DrawLine3D`, `DrawCube`, `DrawSphere`, `DrawCylinder`, `DrawGrid`, etc.
- **Model I/O:** `LoadModel()`, `UnloadModel()` dispatching to format-specific loaders
- **Mesh generation:** `GenMeshCube()`, `GenMeshSphere()`, `GenMeshHeightmap()`, etc. (requires `par_shapes.h`)
- **Material system:** `LoadMaterialDefault()`, `SetModelMeshMaterial()`
- **Skeletal animation:** `LoadModelAnimations()`, `UpdateModelAnimation()`, `IsModelAnimationValid()`
- **Ray collision:** `GetRayCollisionMesh()`, `GetRayCollisionBox()`, `GetRayCollisionTriangle()`

### Model File Format Support

| Format | Flag | Library |
|---|---|---|
| `.obj` / `.mtl` | `SUPPORT_FILEFORMAT_OBJ` | `tinyobj_loader_c.h` [src/rmodels.c:65-65]() |
| `.iqm` | `SUPPORT_FILEFORMAT_IQM` | Internal parser [src/rmodels.c:163-166]() |
| `.gltf` / `.glb` | `SUPPORT_FILEFORMAT_GLTF` | `cgltf.h` [src/rmodels.c:73-73]() |
| `.vox` | `SUPPORT_FILEFORMAT_VOX` | `vox_loader.h` [src/rmodels.c:88-88]() |
| `.m3d` | `SUPPORT_FILEFORMAT_M3D` | `m3d.h` [src/rmodels.c:97-97]() |

Procedural mesh generation uses `par_shapes.h` when `SUPPORT_MESH_GENERATION` is enabled [src/rmodels.c:113-113]().

### Key Types

| Type | Defined In | Key Fields |
|---|---|---|
| `Mesh` | `raylib.h` | `vertices`, `normals`, `texcoords`, `indices`, `vaoId`, `vboId[]` [src/raylib.h:342-358]() |
| `Model` | `raylib.h` | `meshes`, `materials`, `meshMaterial`, `boneCount`, `bones`, `bindPose` [src/raylib.h:373-383]() |
| `Material` | `raylib.h` | `shader`, `maps`, `params` [src/raylib.h:327-332]() |
| `ModelAnimation` | `raylib.h` | `boneCount`, `frameCount`, `bones`, `framePoses`, `name` [src/raylib.h:388-396]() |

Sources: [src/raylib.h:327-396]()

### `config.h` Flags for rmodels

| Flag | Default | Effect |
|---|---|---|
| `SUPPORT_MODULE_RMODELS` | on | Entire module compiled [src/config.h:48-50]() |
| `SUPPORT_FILEFORMAT_OBJ` | on | OBJ/MTL loading [src/rmodels.c:9-10]() |
| `SUPPORT_FILEFORMAT_IQM` | on | IQM loading and animation [src/rmodels.c:11-11]() |
| `SUPPORT_FILEFORMAT_GLTF` | on | glTF loading and animation [src/rmodels.c:12-12]() |
| `SUPPORT_FILEFORMAT_VOX` | on | MagicaVoxel VOX loading [src/rmodels.c:14-14]() |
| `SUPPORT_FILEFORMAT_M3D` | on | Model3D M3D loading [src/rmodels.c:15-15]() |
| `SUPPORT_MESH_GENERATION` | on | Procedural mesh generation via `par_shapes` [src/rmodels.c:18-19]() |

Sources: [src/rmodels.c:1-118](), [src/config.h:48-50]()

---

## raudio

**Source:** `src/raudio.c`

`raudio` manages the audio device lifecycle and provides two playback models: fully-buffered `Sound` (static) and streaming `Music`. It is the only module with no dependency on `rlgl`.

### Key Internal Structures

All audio state lives in a single `static AudioData AUDIO` global [src/raudio.c:404-412]():

```mermaid
graph TB
    AUDIO["AudioData AUDIO (global)"] --> System["System"]
    AUDIO --> Buffer["Buffer"]
    AUDIO --> mixedProc["mixedProcessor (rAudioProcessor*)"]

    System --> maContext["context (ma_context)"]
    System --> maDevice["device (ma_device)"]
    System --> maLock["lock (ma_mutex)"]
    System --> pcmBuf["pcmBuffer (pre-allocated)"]

    Buffer --> first["first (rAudioBuffer*)"]
    Buffer --> last["last (rAudioBuffer*)"]
    Buffer --> defSize["defaultSize (int)"]

    first --> rAB["rAudioBuffer"]
    rAB --> conv["converter (ma_data_converter)"]
    rAB --> vol["volume / pitch / pan"]
    rAB --> state["playing / paused / looping"]
    rAB --> usage["usage (STATIC | STREAM)"]
    rAB --> data["data (unsigned char*)"]
    rAB --> proc["processor (rAudioProcessor*)"]
    rAB --> next["next / prev (linked list)"]
```

`rAudioBuffer` (aliased as `AudioBuffer` internally) [src/raudio.c:345-371]() is the core structure used for both `Sound` (static) and `Music` stream.

### Audio Mixing

The miniaudio device callback `OnSendAudioDataToDevice` [src/raudio.c:423]() iterates the `rAudioBuffer` linked list on each audio period. Each buffer can carry a chain of `rAudioProcessor` callbacks for real-time effects.

### Audio File Format Support

| Format | Flag | Library |
|---|---|---|
| `.wav` | `SUPPORT_FILEFORMAT_WAV` | `dr_wav.h` [src/raudio.c:34-34]() |
| `.ogg` | `SUPPORT_FILEFORMAT_OGG` | `stb_vorbis.h` [src/raudio.c:33-33]() |
| `.mp3` | `SUPPORT_FILEFORMAT_MP3` | `dr_mp3.h` [src/raudio.c:35-35]() |
| `.flac` | `SUPPORT_FILEFORMAT_FLAC` | `dr_flac.h` [src/raudio.c:36-36]() |
| `.qoa` | `SUPPORT_FILEFORMAT_QOA` | `qoa.h` [src/raudio.c:24-24]() |
| `.xm` | `SUPPORT_FILEFORMAT_XM` | `jar_xm.h` [src/raudio.c:37-37]() |
| `.mod` | `SUPPORT_FILEFORMAT_MOD` | `jar_mod.h` [src/raudio.c:38-38]() |

`raudio` can also be compiled as a standalone library (`RAUDIO_STANDALONE`) independent of the rest of raylib [src/raudio.c:72-78]().

### `config.h` Flags for raudio

| Flag | Default | Effect |
|---|---|---|
| `SUPPORT_MODULE_RAUDIO` | on | Entire module compiled [src/config.h:51-53]() |
| `SUPPORT_FILEFORMAT_WAV` | on | WAV loading [src/raudio.c:21-21]() |
| `SUPPORT_FILEFORMAT_OGG` | on | OGG/Vorbis loading [src/raudio.c:22-22]() |
| `SUPPORT_FILEFORMAT_MP3` | on | MP3 loading [src/raudio.c:23-23]() |
| `SUPPORT_FILEFORMAT_FLAC` | off | FLAC loading [src/raudio.c:25-25]() |
| `SUPPORT_FILEFORMAT_XM` | on | XM module playback [src/raudio.c:26-26]() |
| `SUPPORT_FILEFORMAT_MOD` | on | MOD tracker playback [src/raudio.c:27-27]() |

Sources: [src/raudio.c:1-412](), [src/config.h:51-53]()

---

## config.h Feature Flag System

**Source:** `src/config.h`

`config.h` is included by every module immediately after `raylib.h`. It centralizes all compile-time knobs.

### Override Mechanism

If `EXTERNAL_CONFIG_FLAGS` is defined on the compiler command line, the `#if !defined(EXTERNAL_CONFIG_FLAGS)` guards are skipped, allowing all flags to be supplied externally (e.g., via `-D` flags in a build system) [src/config.h:33-35]().

### Flag Categories

```mermaid
graph LR
    config_h["config.h"] --> modflags["Module Inclusion Flags"]
    config_h --> rcoreflags["rcore Flags"]
    config_h --> rshapesflags["rshapes Flags"]
    config_h --> rtexturesflags["rtextures Flags"]
    config_h --> rtextflags["rtext Flags"]
    config_h --> rmodelsflags["rmodels Flags"]
    config_h --> raudioflags["raudio Flags"]

    modflags --> sm_rs["SUPPORT_MODULE_RSHAPES"]
    modflags --> sm_rt["SUPPORT_MODULE_RTEXTURES"]
    modflags --> sm_rtext["SUPPORT_MODULE_RTEXT"]
    modflags --> sm_rm["SUPPORT_MODULE_RMODELS"]
    modflags --> sm_ra["SUPPORT_MODULE_RAUDIO"]
```

Sources: [src/config.h:30-125]()

### Notable Interdependencies

- `SUPPORT_MODULE_RTEXT` requires `SUPPORT_MODULE_RTEXTURES` to load sprite font textures [src/config.h:45-47]().
- `SUPPORT_CLIPBOARD_IMAGE` requires `SUPPORT_MODULE_RTEXTURES` and specific file formats (BMP for Windows, PNG for Wayland) [src/config.h:116-125]().
- `SUPPORT_SCREEN_CAPTURE` requires `SUPPORT_FILEFORMAT_PNG` [src/config.h:97-101]().

Sources: [src/config.h:30-125]()

---

# Page: Platform Abstraction Layer

# Platform Abstraction Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/external/glfw/README.md
- src/external/glfw/src/cocoa_init.m
- src/external/glfw/src/cocoa_window.m
- src/external/glfw/src/null_window.c
- src/external/glfw/src/win32_init.c
- src/external/glfw/src/win32_window.c
- src/external/glfw/src/wl_init.c
- src/external/glfw/src/wl_window.c
- src/external/glfw/src/x11_init.c
- src/external/glfw/src/x11_window.c
- src/platforms/rcore_android.c
- src/platforms/rcore_desktop_glfw.c
- src/platforms/rcore_desktop_rgfw.c
- src/platforms/rcore_desktop_sdl.c
- src/platforms/rcore_desktop_win32.c
- src/platforms/rcore_drm.c
- src/platforms/rcore_memory.c
- src/platforms/rcore_template.c
- src/platforms/rcore_web.c
- src/platforms/rcore_web_emscripten.c
- src/rglfw.c

</details>



The Platform Abstraction Layer in raylib provides a unified interface for managing platform-specific functionality across multiple operating systems and hardware configurations. This layer allows raylib to maintain a consistent API while handling the unique aspects of each supported platform, creating a seamless experience for developers regardless of their target environment.

For information about the rendering pipeline that builds on this abstraction layer, see [Rendering Pipeline](#2.3).

## Overview

The `src/platforms/` directory contains one source file per supported backend. Exactly one platform file is compiled with `rcore.c` at build time, selected by a `PLATFORM_*` preprocessor flag. Each platform file:

- Defines a file-local `PlatformData` struct holding platform-specific handles and state.
- Implements `InitPlatform()` and `ClosePlatform()`.
- Implements all window management, input, clipboard, cursor, and timing functions declared in `raylib.h`.
- Implements `PollInputEvents()` and `SwapScreenBuffer()`.

The platform files access shared application state through the global `CoreData CORE` struct defined in `rcore.c`, referenced as `extern CoreData CORE`.

| File | Backend | Target Platforms |
|------|---------|-----------------|
| `rcore_desktop_glfw.c` | GLFW 3 | Windows, Linux (X11/Wayland), macOS, BSD `[src/platforms/rcore_desktop_glfw.c:5-9]()` |
| `rcore_desktop_sdl.c` | SDL 2/3 | Windows, Linux, others `[src/platforms/rcore_desktop_sdl.c:5-8]()` |
| `rcore_desktop_rgfw.c` | RGFW | Windows, Linux, macOS, Web `[src/platforms/rcore_desktop_rgfw.c:5-9]()` |
| `rcore_desktop_win32.c` | Win32 API | Windows only (native, no GLFW/SDL) `[src/platforms/rcore_desktop_win32.c:5-6]()` |
| `rcore_web.c` | GLFW + Emscripten | HTML5/WebAssembly `[src/platforms/rcore_web.c:5-6]()` |
| `rcore_web_emscripten.c` | Emscripten only | HTML5/WebAssembly `[src/platforms/rcore_web_emscripten.c:5-6]()` |
| `rcore_drm.c` | DRM/KMS + evdev | Raspberry Pi 0–5, Linux DRM/KMS `[src/platforms/rcore_drm.c:5-7]()` |
| `rcore_android.c` | Android NDK | Android (ARM, ARM64) `[src/platforms/rcore_android.c:5-6]()` |
| `rcore_memory.c` | Memory framebuffer | No-OS / bare-metal (software renderer) `[src/platforms/rcore_memory.c:5-6]()` |
| `rcore_template.c` | Template | Starting point for new platform ports `[src/platforms/rcore_template.c:3-6]()` |

Sources: `[src/platforms/rcore_desktop_glfw.c:112-127]()`, `[src/platforms/rcore_desktop_sdl.c:104-125]()`, `[src/platforms/rcore_drm.c:106-171]()`, `[src/platforms/rcore_android.c:60-88]()`, `[src/platforms/rcore_memory.c:65-77]`, `[src/platforms/rcore_desktop_win32.c:85-113]()`

## Architecture and Platform Implementations

The Platform Abstraction Layer bridges high-level core logic to underlying windowing and system APIs. The following diagram maps system target descriptions to their concrete implementation files and `PlatformData` code entities.

Diagram: Platform Backend to Code Entity Mapping
```mermaid
flowchart TD
    subgraph NaturalLanguage["System Targets"]
        T1["GLFW Desktop"]
        T2["SDL Desktop"]
        T3["Win32 Desktop"]
        T4["WebAssembly Browser"]
        T5["Linux DRM/KMS"]
        T6["Android NDK"]
        T7["Memory Headless"]
    end

    subgraph CodeSpace["Code Entities"]
        F1["rcore_desktop_glfw.c\nPlatformData handle"]
        F2["rcore_desktop_sdl.c\nPlatformData window/glContext"]
        F3["rcore_desktop_win32.c\nPlatformData hwnd/hGlContext"]
        F4["rcore_web_emscripten.c\nPlatformData glContext/pixels"]
        F5["rcore_drm.c\nPlatformData fd/connector/crtc"]
        F6["rcore_android.c\nPlatformData app/device/surface"]
        F7["rcore_memory.c\nPlatformData pixels"]
    end

    T1 --> F1
    T2 --> F2
    T3 --> F3
    T4 --> F4
    T5 --> F5
    T6 --> F6
    T7 --> F7
```

Sources: `[src/platforms/rcore_desktop_glfw.c:112-120]()`, `[src/platforms/rcore_desktop_sdl.c:104-118]`, `[src/platforms/rcore_desktop_win32.c:85-107]()`, `[src/platforms/rcore_web_emscripten.c:64-68]()`, `[src/platforms/rcore_drm.c:110-131]()`, `[src/platforms/rcore_android.c:60-72]()`, `[src/platforms/rcore_memory.c:65-70]()`

### Backend Summary

- **Desktop Backends**:
  - `rcore_desktop_glfw.c`: Uses bundled `rglfw.c` which includes GLFW sources `[src/rglfw.c:73-82]()`. Supports native window handles across Win32, X11, Wayland, and Cocoa `[src/platforms/rcore_desktop_glfw.c:54-105]()`.
  - `rcore_desktop_sdl.c`: Supports SDL2 and SDL3 `[src/platforms/rcore_desktop_sdl.c:48-68]()`. Maps SDL scancodes to raylib keys via `mapScancodeToKey` `[src/platforms/rcore_desktop_sdl.c:127-182]()`.
  - `rcore_desktop_rgfw.c`: Single-header windowing alternative `[src/platforms/rcore_desktop_rgfw.c:152]()` utilizing `minigamepad.h` for inputs `[src/platforms/rcore_desktop_rgfw.c:145]()`.
  - `rcore_desktop_win32.c`: Direct Win32 API implementation using `windows.h` without external windowing dependencies `[src/platforms/rcore_desktop_win32.c:21]()`.

- **Embedded & Mobile Backends**:
  - `rcore_drm.c`: Targets Linux DRM subsystem, using `gbm.h` for buffer management, `egl.h` for context creation `[src/platforms/rcore_drm.c:68-71]()`, and `evdev` for inputs `[src/platforms/rcore_drm.c:98]()`.
  - `rcore_android.c`: Uses Android NDK `android_native_app_glue.h` `[src/platforms/rcore_android.c:46]()` and manages EGL context bindings `[src/platforms/rcore_android.c:68-71]()`.

- **Web Backends**:
  - `rcore_web.c` / `rcore_web_emscripten.c`: Interfaces with browser APIs via Emscripten `[src/platforms/rcore_web.c:47]()`, `[src/platforms/rcore_web_emscripten.c:46]()`.

- **Memory Backend & Port Template**:
  - `rcore_memory.c`: Headless buffer renderer using `rlsw` `[src/platforms/rcore_memory.c:9-10]()`, offering `kbhit()` for basic input interaction `[src/platforms/rcore_memory.c:93-96]()`.
  - `rcore_template.c`: Provides the canonical baseline structure for creating new platform ports `[src/platforms/rcore_template.c:3-6]()`.

Sources: `[src/platforms/rcore_desktop_glfw.c:1-9]()`, `[src/platforms/rcore_desktop_sdl.c:1-23]`, `[src/platforms/rcore_desktop_rgfw.c:1-25]`, `[src/platforms/rcore_desktop_win32.c:5-22]()`, `[src/platforms/rcore_drm.c:1-23]()`, `[src/platforms/rcore_android.c:1-23]`, `[src/platforms/rcore_memory.c:1-21]`, `[src/platforms/rcore_template.c:1-25]()`

## Subsystem Details and Interface Functions

Each platform file implements initialization, closure, and polling hooks that conform to the core execution loop. The diagram below maps platform interface requirements to their exact function symbols in code.

Diagram: Platform Interface to Function Symbols
```mermaid
flowchart LR
    subgraph Interface["Platform Operations"]
        O1["Initialization"]
        O2["Teardown"]
        O3["Event Polling"]
        O4["Buffer Swap"]
    end

    subgraph Symbols["Code Functions"]
        S1["InitPlatform()\nInitGraphicsDevice()"]
        S2["ClosePlatform()"]
        S3["PollInputEvents()"]
        S4["SwapScreenBuffer()"]
    end

    O1 --> S1
    O2 --> S2
    O3 --> S3
    O4 --> S4
```

Sources: `[src/platforms/rcore_desktop_glfw.c:132-133]()`, `[src/platforms/rcore_template.c:69-70]()`, `[src/platforms/rcore_memory.c:82-83]()`

### Input Polling and Event Mapping

Platforms translate native input events into raylib enums and state arrays:
- **SDL**: Maps `SDL_SCANCODE_*` to `KeyboardKey` `[src/platforms/rcore_desktop_sdl.c:127-182]()`.
- **Android**: Maps `AKEYCODE_*` to `KeyboardKey` via `mapKeycode` `[src/platforms/rcore_android.c:94-166]()`.
- **Emscripten**: Maps `DOM_PK_*` codes to `KeyboardKey` `[src/platforms/rcore_web_emscripten.c:77-166]()`.
- **DRM**: Uses a `pthread` loop to read `evdev` keyboard/mouse events `[src/platforms/rcore_drm.c:51]()`.

Sources: `[src/platforms/rcore_desktop_sdl.c:127-182]()`, `[src/platforms/rcore_android.c:94-166]()`, `[src/platforms/rcore_web_emscripten.c:77-166]`, `[src/platforms/rcore_drm.c:51-59]()`

## Data Flow: Window Initialization

```mermaid
sequenceDiagram
    participant Core as rcore.c
    participant Platform as rcore_platform.c
    participant API as Native API (GLFW/SDL/DRM)

    Core->>Platform: InitPlatform()
    Platform->>API: Initialize Window/Context
    API-->>Platform: Window Handle / Context
    Platform->>Platform: Store in static PlatformData platform
    Platform->>Core: Set CORE.Window.ready = true
    Core->>Platform: InitGraphicsDevice()
    Platform->>API: Setup GL Surface
```

Sources: `[src/platforms/rcore_template.c:69-70]()`, `[src/platforms/rcore_desktop_glfw.c:132-133]()`

---

# Page: Rendering Pipeline

# Rendering Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- examples/audio/audio_sound_positioning.c
- examples/audio/audio_sound_positioning.png
- examples/core/core_highdpi_testbed.c
- examples/models/models_decals.c
- examples/models/models_loading_iqm.c
- examples/models/models_loading_m3d.c
- examples/others/rlgl_standalone.c
- examples/textures/resources/road.png
- examples/textures/textures_textured_curve.c
- examples/textures/textures_textured_curve.png
- projects/VS2022/examples/textures_textured_curve.vcxproj
- src/config.h
- src/external/rlsw.h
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



This page describes `rlgl` [src/rlgl.h:1-3](), the OpenGL abstraction layer at the heart of raylib's rendering, its internal render batch system, state management, default shaders, and how higher-level modules (`rshapes.c`, `rmodels.c`, `rtext.c`, `rtextures.c`) feed geometry into it. It also covers the software rendering fallback, `rlsw` [src/external/rlsw.h:1-9]().

For the public API exposed to users (drawing functions, shader loading, texture management), see pages 4.2, 4.3, and 4.4. For the platform backends that create and present the OpenGL context, see 2.2. For math utilities used throughout the pipeline, see 2.4.

---

## rlgl: The OpenGL Abstraction Layer

`rlgl` [src/rlgl.h:1-3]() is a standalone, single-header library that provides a **pseudo-OpenGL 1.1 immediate-mode API** (e.g., `rlVertex3f`, `rlTranslatef`, `rlRotatef`) on top of multiple OpenGL backends. It is the only part of raylib that directly issues graphics API calls.

### Supported Backends

The graphics backend is selected at compile time by defining exactly one preprocessor flag in `rlgl.h` or via build configuration:

| Define | Backend | GLSL Version |
|---|---|---|
| `GRAPHICS_API_OPENGL_11` | OpenGL 1.1 (fixed-function pipeline, no shaders, no VAO/VBO) | — |
| `GRAPHICS_API_OPENGL_21` | OpenGL 2.1 (aliased to 3.3 path) | 120 |
| `GRAPHICS_API_OPENGL_33` | OpenGL 3.3 Core | 330 |
| `GRAPHICS_API_OPENGL_43` | OpenGL 4.3 Core (aliased to 3.3 path) | 330 |
| `GRAPHICS_API_OPENGL_ES2` | OpenGL ES 2.0 | 100 |
| `GRAPHICS_API_OPENGL_ES3` | OpenGL ES 3.0 (aliased to ES2 path) | 300 es |
| `GRAPHICS_API_OPENGL_SOFTWARE` | Software Renderer ([rlsw]) | — |

Sources: [src/rlgl.h:24-30](), [src/raylib.h:9-11]()

The default graphics backend when none is specified is `GRAPHICS_API_OPENGL_33`.

### Integration into rcore

`rlgl` is embedded directly into `rcore.c` rather than compiled as a separate library translation unit. `rcore.c` defines `#define RLGL_IMPLEMENTATION` before including `rlgl.h`:

[src/rcore.c:124-125]()

All other modules (`rshapes.c`, `rmodels.c`, `rtext.c`, `rtextures.c`) include `rlgl.h` without `RLGL_IMPLEMENTATION` and link against the symbols emitted by `rcore.c`.

Sources: [src/rcore.c:124-125](), [src/rshapes.c:53](), [src/rmodels.c:50](), [src/rtext.c:58](), [src/rtextures.c:67]()

---

## Architectural Position of rlgl

**Diagram: Module dependency and code entity mapping for rlgl**

```mermaid
graph TD
    rshapes["rshapes.c (DrawPixelV)"] --> rlgl["rlgl.h (rlBegin / rlVertex2f)"]
    rmodels["rmodels.c (DrawMesh)"] --> rlgl
    rtext["rtext.c (DrawTextPro)"] --> rlgl
    rtextures["rtextures.c (LoadTexture)"] --> rlgl
    rcore["rcore.c (RLGL_IMPLEMENTATION)"] --> rlgl
    rlgl --> gl11["OpenGL 1.1"]
    rlgl --> gl33["OpenGL 3.3 Core"]
    rlgl --> es2["OpenGL ES 2.0"]
    rlgl --> rlsw["rlsw.h (sw_init / sw_draw)"]
```
Sources: [src/rlgl.h:5-8](), [src/rcore.c:124-125](), [src/external/rlsw.h:1-9]()

---

## Default Resources

When `rlglInit()` is executed, it initializes several global resources that persist throughout application execution:

| Resource | Symbol / Field | Description |
|---|---|---|
| Default batch | `RLGL.defaultBatch` | Pre-allocated `rlRenderBatch` structure for immediate-mode vertex accumulation [src/rlgl.h:17]() |
| Default texture | `RLGL.defaultTextureId` | 1x1 white pixel texture (`R8G8B8A8`), bound when no texture is active [src/rlgl.h:18]() |
| Default shader | `RLGL.State.defaultShaderId` / `RLGL.State.defaultShaderLocs` | Built-in vertex and fragment shader programs configured for OpenGL 3.3 / ES2 [src/rlgl.h:19]() |

Sources: [src/rlgl.h:16-20](), [src/raylib.h:25-27]()

---

## The Render Batch System

For modern OpenGL backends, `rlgl` avoids immediate-mode driver overhead by accumulating vertex attributes into CPU-side buffers and issuing batched draw calls.

### Core Data Structures

**Diagram: Render batch data structures mapped to code entities**

```mermaid
classDiagram
    class rlRenderBatch {
        int bufferCount
        int currentBuffer
        rlVertexBuffer* vertexBuffer
        rlDrawCall* draws
        int drawCounter
        float currentDepth
    }
    class rlVertexBuffer {
        int elementCount
        float* vertices
        float* texcoords
        float* normals
        unsigned char* colors
        unsigned int* indices
        unsigned int vaoId
        unsigned int vboId[5]
    }
    class rlDrawCall {
        int mode
        int vertexCount
        int vertexAlignment
        unsigned int textureId
    }
    rlRenderBatch "1" --> "N" rlVertexBuffer : "vertexBuffer[]"
    rlRenderBatch "1" --> "N" rlDrawCall : "draws[]"
```
Sources: [src/rlgl.h:425-470]()

### Configurable Batch Limits

Batch capacities can be adjusted via preprocessor macros defined in `rlgl.h` or overridden in `config.h`:

| Macro Constant | Default Value | Description |
|---|---|---|
| `RL_DEFAULT_BATCH_BUFFER_ELEMENTS` | 8192 | Maximum number of elements per vertex buffer [src/rlgl.h:49]() |
| `RL_DEFAULT_BATCH_BUFFERS` | 1 | Number of vertex buffers for multi-buffering [src/rlgl.h:50]() |
| `RL_DEFAULT_BATCH_DRAWCALLS` | 256 | Maximum draw calls per batch before forced flush [src/rlgl.h:51]() |
| `RL_DEFAULT_BATCH_MAX_TEXTURE_UNITS` | 4 | Maximum active texture units during batch drawing [src/rlgl.h:52]() |

Sources: [src/rlgl.h:49-52](), [src/config.h:143-146]()

### Batch Flush Triggers

A batch flush (`rlDrawRenderBatchActive()`) sends accumulated vertex data to the GPU driver. Flushes are triggered under specific state transition conditions:
1. **Texture binding change**: Calling `rlSetTexture()` with a different texture ID.
2. **Primitive mode change**: Switching draw modes (e.g., from `RL_TRIANGLES` to `RL_LINES`).
3. **Buffer capacity exhaustion**: Vertex buffer element count exceeds `RL_DEFAULT_BATCH_BUFFER_ELEMENTS`.
4. **Frame end**: `EndDrawing()` in `rcore.c` invokes `rlDrawRenderBatchActive()` prior to buffer swapping.

Sources: [src/rlgl.h:13-15]()

---

## Software Renderer Backend: rlsw

When compiling for `PLATFORM_MEMORY` or defining `GRAPHICS_API_OPENGL_SOFTWARE`, raylib incorporates `rlsw` [src/external/rlsw.h:1-9](), a standalone OpenGL 1.1-style software renderer written by Le Juez Victor (`@Bigfoot71`).

### Characteristics of rlsw
- **GPU-less Operation**: Implements software rasterization for headless environments or embedded systems without GPU hardware [src/external/rlsw.h:6-9]().
- **Framebuffer Configuration**: Renders into a customizable software color buffer (`R8G8B8A8`, `R5G6B5`, `R3G3B2`) and depth buffer (`D8`, `D16`, `D32`) [src/external/rlsw.h:12-14]().
- **Pipeline Features**: Fully supports point, line, triangle, and quad rasterization, clipping, depth testing, face culling, blend modes, and texture filtering (point and bilinear) [src/external/rlsw.h:15-32]().
- **Integration**: `rlgl` redirects its immediate-mode and state-management commands directly to `sw*` functions defined in `rlsw.h` when the software backend is active.

Sources: [src/external/rlsw.h:1-33](), [src/rcore.c:34-35]()

---

## Immediate-Mode API & Matrix Stack

`rlgl` provides a set of immediate-mode drawing functions and matrix stack operations mirroring OpenGL 1.1.

### Immediate-Mode Functions
- `rlBegin(int mode)`: Begins drawing primitives (`RL_LINES`, `RL_TRIANGLES`, `RL_QUADS`) [src/rlgl.h:814]()
- `rlEnd(void)`: Ends primitive vertex collection and flushes if necessary [src/rlgl.h:815]()
- `rlVertex3f(float x, float y, float z)`: Emits a 3D vertex coordinate [src/rlgl.h:818]()
- `rlTexCoord2f(float u, float v)`: Sets texture coordinates for subsequent vertices [src/rlgl.h:825]()
- `rlColor4ub(unsigned char r, unsigned char g, unsigned char b, unsigned char a)`: Sets vertex color [src/rlgl.h:832]()

Sources: [src/rlgl.h:814-835]()

### Matrix Stack Management
`rlgl` maintains internal matrix stacks up to `RL_MAX_MATRIX_STACK_SIZE` (default 32) for transformation hierarchies [src/rlgl.h:54]().
- `rlPushMatrix(void)`, `rlPopMatrix(void)` [src/rlgl.h:843-844]()
- `rlMatrixMode(int mode)` (`RL_MODELVIEW`, `RL_PROJECTION`, `RL_TEXTURE`) [src/rlgl.h:845]()
- `rlLoadIdentity(void)`, `rlTranslatef(float x, float y, float z)`, `rlRotatef(float angle, float x, float y, float z)` [src/rlgl.h:846-851]()

Sources: [src/rlgl.h:54](), [src/rlgl.h:843-851]()

---

## Default Shader System

For programmable pipelines (`GRAPHICS_API_OPENGL_33`, `GRAPHICS_API_OPENGL_ES2`), `rlgl` automatically binds pre-defined vertex attributes and uniform locations.

### Default Attribute Locations
- Location 0: `vertexPosition` (XYZ position) [src/rlgl.h:62]()
- Location 1: `vertexTexCoord` (UV coordinate) [src/rlgl.h:63]()
- Location 2: `vertexNormal` (Normal vector) [src/rlgl.h:64]()
- Location 3: `vertexColor` (RGBA color) [src/rlgl.h:65]()

Sources: [src/rlgl.h:62-65]()

### Default Uniform Names
- `mvp`: Model-View-Projection matrix (`mat4`) [src/rlgl.h:72]()
- `matModel`: Model transformation matrix (`mat4`) [src/rlgl.h:75]()
- `colDiffuse`: Base tint color (`vec4`) [src/rlgl.h:77]()
- `texture0`: Primary texture sampler (`sampler2D`) [src/rlgl.h:80]()

Sources: [src/rlgl.h:72-80]()

---

## How Modules Drive rlgl

**Diagram: Module-to-rlgl execution flow mapping code functions**

```mermaid
flowchart LR
    subgraph "rshapes.c"
        A1["DrawPixelV()"] -->|rlBegin/rlVertex2f| RL["rlRenderBatch"]
    end
    subgraph "rmodels.c"
        B1["DrawMesh()"] -->|rlEnableVertexArray/DrawElements| GPU["GPU Driver / VAO/VBO"]
    end
    subgraph "rtext.c"
        C1["DrawTextPro()"] -->|rlBegin/rlVertex2f| RL
    end
    subgraph "rtextures.c"
        D1["DrawTexturePro()"] -->|rlSetTexture/rlBegin| RL
    end
    RL -->|rlDrawRenderBatchActive| GPU
```
Sources: [src/rshapes.c:129-176](), [src/rmodels.c:134-141](), [src/rtext.c:58](), [src/rtextures.c:67]()

### rshapes
`rshapes.c` implements 2D primitives using `rlBegin()` and `rlVertex2f()`. It calls `SetShapesTexture()` to assign font atlas sub-rectangles or white pixels, allowing 2D shapes and text to share draw calls [src/rshapes.c:79-108]().

### rmodels
Simple 3D shapes utilize immediate-mode `rlBegin`/`rlEnd`, while complex 3D meshes (`LoadModel()`) upload vertex data to VBOs and render via `rlEnableVertexArray()` and `rlDrawVertexArrayElements()` [src/rmodels.c:134-141]().

Sources: [src/rshapes.c:79-108](), [src/rmodels.c:134-141]()

---
Sources: [src/raylib.h:1-82](), [src/rlgl.h:1-103](), [src/rcore.c:30-36](), [src/rshapes.c:79-108](), [src/rmodels.c:134-141](), [src/rtext.c:55-60](), [src/rtextures.c:65-70](), [src/external/rlsw.h:1-35]()

---

# Page: Math and Utility Headers

# Math and Utility Headers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/config.h
- src/raudio.c
- src/raylib.h
- src/raymath.h
- src/rcamera.h
- src/rcore.c
- src/rgestures.h
- src/rlgl.h
- src/rmodels.c
- src/rshapes.c
- src/rtext.c
- src/rtextures.c

</details>



This page covers three header-only support libraries shipped with raylib: `src/raymath.h` (vector, matrix, and quaternion operations), `src/rcamera.h` (3D camera update modes and projection matrices), and `src/rgestures.h` (touch and mouse gesture detection). These headers operate independently of platform backends and can be integrated into raylib or compiled as standalone components. For details on the rendering pipeline that consumes the matrices generated here, see [2.3 Rendering Pipeline](). For user-facing API functions, see [4.4 3D Models and Camera]() and [4.6 Input Handling]().

---

## Inclusion and Activation

All three support headers use a single-header implementation pattern: by default, inclusion provides function declarations only. Defining specific `_IMPLEMENTATION` preprocessor macros before inclusion compiles the function bodies. In the standard raylib build, these macros are defined in `src/rcore.c`:

[src/rcore.c:127-138]()

```c
#define RAYMATH_IMPLEMENTATION
#include "raymath.h"

#if SUPPORT_GESTURES_SYSTEM
    #define RGESTURES_IMPLEMENTATION
    #include "rgestures.h"
#endif

#if SUPPORT_CAMERA_SYSTEM
    #define RCAMERA_IMPLEMENTATION
    #include "rcamera.h"
#endif
```

The feature switches `SUPPORT_GESTURES_SYSTEM` and `SUPPORT_CAMERA_SYSTEM` are enabled by default in `src/config.h` [src/config.h:62-70]().

**Diagram: Header Inclusion and Implementation Flow (Code Entity Space)**
```mermaid
graph TD
    rcore_c["src/rcore.c"]
    config_h["src/config.h"]
    raymath_h["src/raymath.h"]
    rcamera_h["src/rcamera.h"]
    rgestures_h["src/rgestures.h"]
    rmodels_c["src/rmodels.c"]

    config_h -->|"#define SUPPORT_CAMERA_SYSTEM\n#define SUPPORT_GESTURES_SYSTEM"| rcore_c
    rcore_c -->|"#define RAYMATH_IMPLEMENTATION"| raymath_h
    rcore_c -->|"#define RCAMERA_IMPLEMENTATION"| rcamera_h
    rcore_c -->|"#define RGESTURES_IMPLEMENTATION"| rgestures_h
    rmodels_c -->|"#include \"raymath.h\""| raymath_h
    rcamera_h -->|"uses Vector3/Matrix"| raymath_h
```
Sources: [src/rcore.c:127-138](), [src/config.h:62-70](), [src/rmodels.c:50-51]()

When used outside raylib, each header provides a `_STANDALONE` macro (`RCAMERA_STANDALONE`, `RGESTURES_STANDALONE`) that defines internal types locally rather than relying on `raylib.h` [src/rcamera.h:67-126](), [src/rgestures.h:11-13]().

---

## Shared Type Guard System

To avoid duplicate type definitions when multiple headers are included together, raylib uses preprocessor sentinel macros for core geometry types:

| Sentinel Macro | Guarded Type |
|---|---|
| `RL_VECTOR2_TYPE` | `Vector2` [src/raymath.h:120-127]() |
| `RL_VECTOR3_TYPE` | `Vector3` [src/raymath.h:129-136]() |
| `RL_VECTOR4_TYPE` | `Vector4` [src/raymath.h:139-147]() |
| `RL_QUATERNION_TYPE` | `Quaternion` [src/raymath.h:150-154]() |
| `RL_MATRIX_TYPE` | `Matrix` [src/raymath.h:156-164]() |

`raylib.h` defines these guards upon declaring the types [src/raylib.h:84-180](). Each support header checks `#if !defined(...)` before defining its own structs [src/raymath.h:120-164]().

Sources: [src/raylib.h:84-180](), [src/raymath.h:120-164]()

---

## raymath.h

`src/raymath.h` supplies vector, matrix, and quaternion operations [src/raymath.h:3-4](). Functions are declared with the `RMAPI` specifier, which resolves to `extern inline`, `static inline`, or DLL linkage macros [src/raymath.h:68-85]().

### Design Conventions

- **Self-Contained**: No `raymath` function calls another `raymath` function internally; required routines are re-implemented [src/raymath.h:13-14]().
- **Value Passing**: Input parameters are passed by value, avoiding pointer aliasing issues [src/raymath.h:15]().
- **Float-Only**: All calculations use single-precision `float` [src/raymath.h:12]().
- **Angle Units**: All trigonometric functions expect and return **radians** (`DEG2RAD` and `RAD2DEG` macros are provided) [src/raymath.h:18]().
- **C++ Compatibility**: Compound literals are omitted to ensure compatibility with C++ compilers [src/raymath.h:19]().

### Configuration Macros

| Macro | Description |
|---|---|
| `RAYMATH_IMPLEMENTATION` | Emits function bodies [src/raymath.h:21-23]() |
| `RAYMATH_STATIC_INLINE` | Forces all functions to be `static inline` [src/raymath.h:27-29]() |
| `RAYMATH_DISABLE_CPP_OPERATORS` | Disables C++ operator overloads [src/raymath.h:31-33]() |
| `RAYMATH_USE_SIMD_INTRINSICS` | Enables SSE instructions in `MatrixMultiply()` [src/raymath.h:34-37]() |

### Helper Types and Matrix Layout

To return fixed-size float arrays without compound literals, helper structures `float3` and `float16` wrap underlying arrays [src/raymath.h:167-180](). Macros `Vector3ToFloat()` and `MatrixToFloat()` extract the array member [src/raymath.h:108-115]().

`Matrix` is stored in **row-major memory order** but structured for **column-major semantic math** (matching OpenGL requirements) [src/raymath.h:5-11]().

Sources: [src/raymath.h:1-180]()

---

## rcamera.h

`src/rcamera.h` implements 3D camera control and projection matrix calculations operating on `Camera3D` [src/rcamera.h:3-108]().

### Camera Modes and Projections

The `UpdateCamera()` function processes inputs based on the `CameraMode` enum [src/rcamera.h:119-125]():

| Mode Constant | Description |
|---|---|
| `CAMERA_CUSTOM` | User-controlled; `UpdateCamera()` performs no updates [src/rcamera.h:120]() |
| `CAMERA_FREE` | Free-look camera with WASD navigation [src/rcamera.h:121]() |
| `CAMERA_ORBITAL` | Orbits around `camera.target` [src/rcamera.h:122]() |
| `CAMERA_FIRST_PERSON` | First-person head movement [src/rcamera.h:123]() |
| `CAMERA_THIRD_PERSON` | Third-person follow camera relative to target [src/rcamera.h:124]() |

Projection is controlled by `CameraProjection` [src/rcamera.h:113-116]():
- `CAMERA_PERSPECTIVE`: Uses vertical field of view (`camera.fovy`) [src/rcamera.h:114]()
- `CAMERA_ORTHOGRAPHIC`: Treats `camera.fovy` as near plane width [src/rcamera.h:115]()

**Diagram: Camera Mode Dispatch in UpdateCamera (Code Entity Space)**
```mermaid
graph TD
    UpdateCamera["UpdateCamera(Camera *camera, int mode)"] --> checkMode{mode}
    checkMode -->|CAMERA_CUSTOM| custom["No operation"]
    checkMode -->|CAMERA_FREE| free["CameraYaw / CameraPitch\nCameraMoveForward"]
    checkMode -->|CAMERA_ORBITAL| orbital["CameraYaw / CameraPitch\nVector3Add"]
    checkMode -->|CAMERA_FIRST_PERSON| fp["CameraYaw / CameraPitch\nCameraMoveForward"]
    checkMode -->|CAMERA_THIRD_PERSON| tp["CameraYaw / CameraPitch\nCameraMoveToTarget"]
```
Sources: [src/rcamera.h:119-125]()

Sources: [src/rcamera.h:1-158]()

---

## rgestures.h

`src/rgestures.h` converts raw touch and mouse events (`GestureEvent`) into higher-level gesture state flags [src/rcamera.h:3](), [src/rgestures.h:104-110]().

### Gesture Types and Event Processing

Supported gestures are defined as a bitmask enum `Gesture` [src/rgestures.h:82-94]():
- `GESTURE_TAP` (1) [src/rgestures.h:84]()
- `GESTURE_DOUBLETAP` (2) [src/rgestures.h:85]()
- `GESTURE_HOLD` (4) [src/rgestures.h:86]()
- `GESTURE_DRAG` (8) [src/rgestures.h:87]()
- `GESTURE_SWIPE_RIGHT` / `LEFT` / `UP` / `DOWN` (16–128) [src/rgestures.h:88-91]()
- `GESTURE_PINCH_IN` / `PINCH_OUT` (256, 512) [src/rgestures.h:92-93]()

**Diagram: Gesture Event Pipeline (Code Entity Space)**
```mermaid
graph TD
    rawEvent["GestureEvent struct\n{ touchAction, pointCount, position }"] --> processFunc["ProcessGestureEvent(GestureEvent event)"]
    processFunc --> stateUpdate["Internal State Machine"]
    updateFunc["UpdateGestures()"] --> stateUpdate
    stateUpdate --> query1["GetGestureDetected()"]
    stateUpdate --> query2["IsGestureDetected(int gesture)"]
    stateUpdate --> query3["GetGestureDragVector()"]
```
Sources: [src/rgestures.h:104-138]()

Sources: [src/rgestures.h:1-144]()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitignore
- CMakeLists.txt
- CMakeOptions.txt
- build.zig
- build.zig.zon
- cmake/CompileDefinitions.cmake
- cmake/GlfwImport.cmake
- cmake/InstallConfigurations.cmake
- cmake/LibraryConfigurations.cmake
- cmake/LibraryPathToLinkerFlags.cmake
- cmake/ParseConfigHeader.cmake
- cmake/PopulateConfigVariablesLocally.cmake
- cmake/raylib-config-version.cmake
- cmake/raylib-config.cmake
- examples/CMakeLists.txt
- examples/Makefile
- examples/Makefile.Web
- examples/README.md
- examples/core/core_clipboard_text.c
- examples/core/core_clipboard_text.png
- examples/example_resources.zon
- examples/examples_list.txt
- examples/shapes/shapes_easings_testbed.c
- examples/shapes/shapes_easings_testbed.png
- projects/CMake/CMakeLists.txt
- projects/CMake/README.md
- projects/CMake/core_basic_window.c
- projects/README.md
- projects/VS2022/raylib.sln
- projects/Zig/README.md
- projects/Zig/build.zig
- projects/Zig/build.zig.zon
- projects/Zig/src/core_basic_window.c
- projects/Zig/src/core_basic_window.zig
- src/CMakeLists.txt
- src/Makefile
- tools/rexm/reports/examples_issues.md
- tools/rexm/reports/examples_validation.md

</details>



This page provides an overview of the four build systems supported by raylib: GNU Make, CMake, Zig, and Visual Studio. The build system compiles the core source modules (`rcore.c`, `rshapes.c`, `rtextures.c`, `rtext.c`, `rmodels.c`, `raudio.c`) into static or shared libraries, and builds the accompanying example programs [src/Makefile:1-38](), [src/CMakeLists.txt:32-47](), [build.zig:1-3](), [projects/VS2022/raylib.sln:6-24](). 

Depending on your target platform and toolchain preference, you can choose the build system that best fits your workflow. Detailed instructions and deep technical specifics are documented in the respective child pages:
- For GNU Make configuration, variables, and platform detection, see [Makefile Build System](#3.1).
- For CMake integration, options, and downstream usage via `find_package()`, see [CMake Build System](#3.2).
- For Zig build options and Emscripten integration, see [Zig Build System](#3.3).
- For cross-compilation guides across desktop, DRM, Web, Android, and headless targets, see [Building for Different Platforms](#3.4).

---

## The Four Build Systems at a Glance

| Build System | Entry Point | Primary Use Case |
|---|---|---|
| GNU Make | `src/Makefile`, `examples/Makefile` | Linux, macOS, MinGW CLI, and CI pipelines [src/Makefile:3-38](), [examples/Makefile:5-34]() |
| CMake | `CMakeLists.txt`, `src/CMakeLists.txt` | Cross-platform IDE integration and downstream `FetchContent` / `find_package` [CMakeLists.txt:1-55](), [src/CMakeLists.txt:2-76]() |
| Zig | `build.zig`, `build.zig.zon` | Zig toolchain consumers, powerful cross-compilation, and Emscripten builds [build.zig:4-178]() |
| Visual Studio | `projects/VS2022/raylib.sln` | Windows GUI development and native MSVC debugging [projects/VS2022/raylib.sln:2-24]() |

Sources: [src/Makefile:3-38](), [CMakeLists.txt:1-55](), [build.zig:4-178](), [projects/VS2022/raylib.sln:2-24]()

---

## Supported Platforms and Graphics APIs

All build systems map user-facing options to common target platforms and graphics backend definitions [src/Makefile:7-38](), [cmake/LibraryConfigurations.cmake:36-163](), [build.zig:145-200]().

**Platform Identifiers**
- `PLATFORM_DESKTOP`: Default desktop platform using GLFW (`PLATFORM_DESKTOP_GLFW`) [src/Makefile:7-13]()
- `PLATFORM_DESKTOP_SDL`: Desktop platform utilizing an external SDL backend [src/Makefile:14-17]()
- `PLATFORM_DESKTOP_RGFW`: Desktop platform utilizing the RGFW windowing backend [src/Makefile:18-22]()
- `PLATFORM_WEB`: HTML5 / WebAssembly target using Emscripten [src/Makefile:25-28]()
- `PLATFORM_DRM`: Linux DRM/KMS for embedded devices and Raspberry Pi [src/Makefile:31-34]()
- `PLATFORM_ANDROID`: Native Android NDK target [src/Makefile:35-36]()
- `PLATFORM_MEMORY`: Software-rendered headless framebuffer with no OS requirement [src/Makefile:37-38]()

Sources: [src/Makefile:7-38](), [cmake/LibraryConfigurations.cmake:36-163]()

---

## How Each Build System Maps to Source Files

The following diagram illustrates how each build system orchestrates compilation of core source modules into library artifacts.

**Diagram: Build System Compilation Flow**

```mermaid
graph TD
    subgraph "Build Systems"
        SM["src/Makefile"]
        SC["src/CMakeLists.txt"]
        BZ["build.zig"]
        VCX["raylib.vcxproj"]
    end

    subgraph "Core Source Modules"
        RC["rcore.c"]
        RS["rshapes.c"]
        RT["rtextures.c"]
        RTX["rtext.c"]
        RM["rmodels.c"]
        RA["raudio.c"]
    end

    subgraph "Compiled Outputs"
        LA["libraylib.a"]
        LD["libraylib.so / raylib.dll"]
    end

    SM --> RC & RS & RT & RTX & RM & RA
    SC --> RC & RS & RT & RTX & RM & RA
    BZ --> RC & RS & RT & RTX & RM & RA
    VCX --> RC & RS & RT & RTX & RM & RA

    SM --> LA & LD
    SC --> LA & LD
    BZ --> LA
    VCX --> LA & LD
```

Sources: [src/Makefile:89-92](), [src/CMakeLists.txt:32-47](), [build.zig:145-200](), [projects/VS2022/raylib.sln:6-24]()

---

## GNU Make

The GNU Make system provides lightweight, shell-scriptable builds without external toolchain dependencies beyond standard compilers (`gcc`, `clang`, or `mingw`). For comprehensive coverage of variables like `PLATFORM`, `RAYLIB_LIBTYPE`, and `BUILD_MODE`, see [Makefile Build System](#3.1).

Sources: [src/Makefile:70-112](), [examples/Makefile:59-92]()

---

## CMake

CMake is the standard choice for modern C/C++ projects embedding raylib via `add_subdirectory()` or consuming it externally via `find_package(raylib)`. For full details on top-level structures and `cmake/` helper modules, see [CMake Build System](#3.2).

Sources: [CMakeLists.txt:1-55](), [src/CMakeLists.txt:2-76](), [cmake/raylib-config.cmake:1-1]()

---

## Zig

The Zig build system integrates raylib seamlessly using Zig's build package configuration and bundled Clang compiler toolchain, offering robust cross-compilation and Emscripten integration (`emsdk`) [build.zig:4-178](). For complete documentation on `build.zig`, see [Zig Build System](#3.3).

Sources: [build.zig:4-178](), [build.zig.zon:1-10]()

---

## Visual Studio

For Windows developers preferring a graphical IDE environment, the pre-configured solution file `projects/VS2022/raylib.sln` provides a turnkey workspace containing both the library project and all 200+ examples organized into category folders [projects/VS2022/raylib.sln:2-24]().

Sources: [projects/VS2022/raylib.sln:2-24]()

---

## Decision Guide

```mermaid
flowchart TD
    Q["Select a Build System"] --> L["Linux / macOS CLI or CI\n-> GNU Make"]
    Q --> W["Windows CLI or MinGW\n-> GNU Make"]
    Q --> C["Downstream CMake project\n-> CMake"]
    Q --> Z["Zig project / Cross-compilation\n-> Zig Build"]
    Q --> V["Windows MSVC Development\n-> Visual Studio"]
```

Sources: [src/Makefile:7-38](), [CMakeLists.txt:1-55](), [build.zig:4-178](), [projects/VS2022/raylib.sln:2-24]()

---

## Common Configuration Shared Across All Build Systems

Regardless of the selected build system, raylib honors several global configuration patterns:
- **Feature Flags (`src/config.h`)**: Controls optional subsystems and features, which can be overridden via command-line definitions or build options [src/Makefile:103-103](), [src/CMakeLists.txt:143-145]().
- **Shared vs. Static Linking**: Shared library targets define `BUILD_LIBTYPE_SHARED` to correctly manage symbol visibility (`RLAPI`) across translation units [src/CMakeLists.txt:72-75]().
- **Module Selection**: Individual modules like `raudio` and `rmodels` can be excluded to reduce binary size [src/Makefile:109-110](), [src/CMakeLists.txt:39-47]().

For platform-specific guidance, target deployment steps, and resource embedding (`raylib.rc`), refer to [Building for Different Platforms](#3.4).

Sources: [src/Makefile:89-112](), [src/CMakeLists.txt:39-76](), [build.zig:145-200]()

---

# Page: Makefile Build System

# Makefile Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- examples/Makefile
- examples/Makefile.Web
- examples/README.md
- examples/build_example_web.bat
- examples/core/core_clipboard_text.c
- examples/core/core_clipboard_text.png
- examples/examples_list.txt
- examples/shapes/shapes_easings_testbed.c
- examples/shapes/shapes_easings_testbed.png
- projects/CodeBlocks/README.md
- projects/CodeBlocks/compiler_settings.png
- projects/CodeBlocks/core_basic_window.c
- projects/CodeBlocks/core_basic_window.cbp
- projects/VS2022/raylib.sln
- projects/scripts/README.md
- projects/scripts/build-linux.sh
- projects/scripts/build-osx.sh
- projects/scripts/build-rpi.sh
- projects/scripts/build-windows.bat
- projects/scripts/core_basic_window.c
- src/Makefile
- tools/rexm/reports/examples_issues.md
- tools/rexm/reports/examples_validation.md

</details>



This document describes the GNU Make build system for raylib, which provides a flexible way to compile the library and its examples for multiple platforms including desktop, web, Android, and Raspberry Pi.

## Overview

The raylib Makefile build system is designed to be platform-agnostic, allowing users to compile raylib for various target platforms from different host operating systems. It uses a set of hierarchical variables and conditional logic to select compilers, flags, and link libraries.

### Build System Flow

```mermaid
flowchart TD
    subgraph "Make Entry Points"
        src_mk["src/Makefile"]
        ex_mk["examples/Makefile"]
        ex_web_mk["examples/Makefile.Web"]
    end
    
    subgraph "Platform Detection Logic"
        detect_host["Detect HOST_PLATFORM_OS (uname/OS env)"]
        set_target["Set TARGET_PLATFORM (PLATFORM variable)"]
    end
    
    subgraph "Variable Configuration"
        cflags["Set CFLAGS (BUILD_MODE, INCLUDE_PATHS)"]
        ldlibs["Set LDLIBS (OS-specific libraries)"]
        arch["Set ARCH (Android/Web specific)"]
    end
    
    subgraph "Compilation Targets"
        all["target: all (Build Library/Examples)"]
        clean["target: clean (Remove .o, .a, .so)"]
        install["target: install (Copy to /usr/local)"]
    end
    
    src_mk --> detect_host
    ex_mk --> detect_host
    ex_web_mk --> detect_host
    
    detect_host --> set_target
    set_target --> cflags
    cflags --> ldlibs
    ldlibs --> arch
    arch --> all
    all --> install
    clean
```

Sources: [src/Makefile:65-93](), [src/Makefile:138-177](), [examples/Makefile:54-70]()

## Key Build Variables

The Makefile behavior is controlled primarily through variables defined at the top of the makefiles, which can be overridden via command-line arguments (e.g., `make PLATFORM=PLATFORM_WEB RAYLIB_LIBTYPE=SHARED`) [src/Makefile:70-116](), [examples/Makefile:59-90]().

| Variable | Description | Default Value |
| :--- | :--- | :--- |
| `PLATFORM` | Target platform (`PLATFORM_DESKTOP`, `PLATFORM_WEB`, `PLATFORM_ANDROID`, `PLATFORM_DRM`, `PLATFORM_MEMORY`) | `PLATFORM_DESKTOP` [src/Makefile:70]() |
| `RAYLIB_LIBTYPE` | Library linkage: `STATIC` (`.a`) or `SHARED` (`.so`/`.dll`) | `STATIC` [src/Makefile:89]() |
| `RAYLIB_BUILD_MODE` | Optimization level: `RELEASE` or `DEBUG` | `RELEASE` [src/Makefile:92]() |
| `RAYLIB_MODULE_AUDIO` | Include audio module (`raudio.c`) | `TRUE` [src/Makefile:109]() |
| `RAYLIB_MODULE_MODELS`| Include models module (`rmodels.c`) | `TRUE` [src/Makefile:110]() |
| `RAYLIB_RES_FILE` | Windows resource file for DLL metadata | `./raylib.dll.rc.data` [src/Makefile:98]() |

Sources: [src/Makefile:70-116](), [examples/Makefile:59-90]()

## Platform Detection and Toolchains

The Makefile performs detection to identify the host operating system (`PLATFORM_OS`) and target platform, configuring compiler flags and selecting appropriate toolchains accordingly [src/Makefile:138-179]().

### Host OS Detection
The system inspects the `OS` environment variable on Windows or invokes the `uname` command on POSIX-compliant systems to set `PLATFORM_OS` to `WINDOWS`, `LINUX`, `BSD`, or `OSX` [src/Makefile:138-179]().

### Toolchain Assignment
- **Desktop (Windows / MinGW)**: Uses `gcc` [src/Makefile:563-567]().
- **Desktop (Linux / FreeBSD)**: Uses `gcc` [src/Makefile:570-575]().
- **Desktop (macOS)**: Uses `clang` [src/Makefile:273-277]().
- **Web (Emscripten)**: Uses `emcc` [src/Makefile:183-193]().
- **Android NDK**: Uses target-specific `clang` from the Android NDK toolchain [src/Makefile:215-233]().

Sources: [src/Makefile:138-233](), [src/Makefile:273-277](), [src/Makefile:563-575]()

## Linker Libraries (LDLIBS) per OS

Linking requirements vary across operating systems. The makefiles assign these libraries to the `LDLIBS` variable based on the target configuration [src/Makefile:412-550]().

| OS / Platform | Essential Link Libraries (`LDLIBS`) |
| :--- | :--- |
| **Windows** | `-lopengl32 -lgdi32 -lwinmm -lcomdlg32 -lole32` [src/Makefile:412-431]() |
| **Linux (X11)** | `-lGL -lm -lpthread -ldl -lrt -lX11` [src/Makefile:433-461]() |
| **Linux (Wayland)** | `-lGL -lm -lpthread -ldl -lrt -lwayland-client -lwayland-cursor -lwayland-egl -lxkbcommon` [src/Makefile:433-461]() |
| **macOS** | `-framework Foundation -framework CoreVideo -framework OpenGL -framework Cocoa -framework IOKit -framework CoreAudio -framework AudioToolbox` [src/Makefile:476-490]() |
| **FreeBSD / BSD** | `-lGL -lpthread -lm -lX11 -lXrandr -lXinerama -lXi -lXcursor` [src/Makefile:504-518]() |
| **Android** | `-llog -landroid -lEGL -lGLESv2 -lOpenSLES -lm` [src/Makefile:538-550]() |

Sources: [src/Makefile:412-550]()

## Build Targets and Data Flow

The `src/Makefile` defines how the source files in `src/` are compiled into object files and archived into static libraries or linked into shared libraries [src/Makefile:65-665]().

```mermaid
graph LR
    subgraph "Source Space"
        rcore["src/rcore.c"]
        rshapes["src/rshapes.c"]
        rtextures["src/rtextures.c"]
        rtext["src/rtext.c"]
        rmodels["src/rmodels.c"]
        raudio["src/raudio.c"]
        rglfw["src/rglfw.c"]
    end

    subgraph "Object Space"
        obj["*.o object files"]
    end

    subgraph "Binary Space"
        static["libraylib.a"]
        shared["libraylib.so / raylib.dll"]
    end

    rcore & rshapes & rtextures & rtext & rmodels & raudio & rglfw --> obj
    obj -- "RAYLIB_LIBTYPE=STATIC" --> static
    obj -- "RAYLIB_LIBTYPE=SHARED" --> shared
```

### Key Targets
- **`all`**: Compiles all enabled source modules and generates the target library (`libraylib.a`, `libraylib.so`, or `raylib.dll`) [src/Makefile:664-665]().
- **`clean`**: Removes all compiled object files (`*.o`), static archives, and shared libraries [src/Makefile:866-881]().
- **`install`**: Copies `raylib.h` and the built library binaries to installation paths such as `/usr/local/lib` and `/usr/local/include` [src/Makefile:784-835]().

Sources: [src/Makefile:65-665](), [src/Makefile:784-835](), [src/Makefile:866-881]()

## Example Build System

The `examples/Makefile` enables batch and individual compilation of the example suite [examples/Makefile:1-52](). It supports multiple levels of granularity:
- **Global Build**: `make` builds all examples [examples/README.md:7]().
- **Module Build**: `make core` compiles all examples belonging to the `core` category [examples/README.md:8]().
- **Individual Build**: `make core/core_basic_window` compiles a single specific example [examples/README.md:9]().

### Web-Specific Wrapper
`examples/Makefile.Web` provides a tailored workflow for compiling examples to WebAssembly via Emscripten. It handles shell generation (`shell.html` / `minshell.html`), asynchronous compilation flags (`BUILD_WEB_ASYNCIFY`), and asset bundling (`--preload-file`) [examples/Makefile.Web:103-124]().

Sources: [examples/Makefile:1-52](), [examples/Makefile.Web:1-124](), [examples/README.md:1-10]()

## Batch and Shell Wrapper Scripts

In addition to GNU Make, raylib provides shell and batch wrapper scripts in `projects/scripts/` to simplify cross-platform compilation without requiring manual make invocations. For instance, `build-windows.bat` sets up the MSVC environment via `vswhere.exe` and `vcvarsall.bat`, compiles core modules into a temporary cache directory, and links game executables [projects/scripts/build-windows.bat:27-191](). Similarly, `build_example_web.bat` automates Emscripten path resolution and invokes `Makefile.Web` [examples/build_example_web.bat:13-41]().

Sources: [projects/scripts/build-windows.bat:1-191](), [examples/build_example_web.bat:1-44]()

## Resource Embedding (Windows)

For Windows builds, the Makefile incorporates resource compilation using Windows resource scripts (`raylib.dll.rc.data` and `raylib.rc`) to embed file metadata, application icons, and version details into DLLs and executables [src/Makefile:97-99]().

Sources: [src/Makefile:97-99]()

---

# Page: CMake Build System

# CMake Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CMakeLists.txt
- CMakeOptions.txt
- cmake/CompileDefinitions.cmake
- cmake/GlfwImport.cmake
- cmake/InstallConfigurations.cmake
- cmake/JoinPaths.cmake
- cmake/LibraryConfigurations.cmake
- cmake/LibraryPathToLinkerFlags.cmake
- cmake/ParseConfigHeader.cmake
- cmake/PopulateConfigVariablesLocally.cmake
- cmake/raylib-config-version.cmake
- cmake/raylib-config.cmake
- examples/CMakeLists.txt
- raylib.pc.in
- src/CMakeLists.txt
- src/external/glfw/CMakeLists.txt
- src/external/glfw/include/GLFW/glfw3.h
- src/external/glfw/src/CMakeLists.txt
- src/external/glfw/src/init.c
- src/external/glfw/src/input.c
- src/external/glfw/src/internal.h
- src/external/glfw/src/win32_platform.h
- src/external/glfw/src/window.c

</details>



This page documents the CMake build system for raylib: the structure of its `CMakeLists.txt` files, the role of each module in the `cmake/` directory, the available build options, and how downstream projects integrate raylib via `find_package` or `FetchContent`.

For the Makefile-based build system, see [3.1](). For the Zig build system, see [3.3](). For platform-specific build instructions (Android, Web/Emscripten, DRM), see [3.4]().

---

## Repository Layout

The CMake build is split across two primary `CMakeLists.txt` files and a collection of helper modules in the `cmake/` directory. The root `CMakeLists.txt` serves as the entry point, while `src/CMakeLists.txt` handles the actual library target construction.

**Diagram: CMake Build System File Architecture**
```mermaid
graph TD
    Root["CMakeLists.txt"] --> Opts["cmake/CMakeOptions.txt"]
    Root --> CompFlags["cmake/CompilerFlags.cmake"]
    Root --> SubSrc["src/CMakeLists.txt"]
    SubSrc --> LibConfig["cmake/LibraryConfigurations.cmake"]
    SubSrc --> GlfwImp["cmake/GlfwImport.cmake"]
    SubSrc --> CompileDefs["cmake/CompileDefinitions.cmake"]
    SubSrc --> InstallConfig["cmake/InstallConfigurations.cmake"]
```
Sources: [CMakeLists.txt:23-38](), [src/CMakeLists.txt:49-57](), [src/CMakeLists.txt:145-178]()

---

## Top-Level CMakeLists.txt

`CMakeLists.txt` is the entry point for any CMake invocation [CMakeLists.txt:1-57](). It performs the following operations in order:

1. Sets `cmake_minimum_required(VERSION 3.22)` and declares the `raylib` project [CMakeLists.txt:1-2]().
2. Applies CMake policies `CMP0054` (preventing unwanted variable expansion in `if()` conditions) and `CMP0063` (respecting hidden visibility presets on static libraries) [CMakeLists.txt:14-19]().
3. Appends `${CMAKE_CURRENT_SOURCE_DIR}/cmake` to `CMAKE_MODULE_PATH` so all helper modules can be `include()`-d by name [CMakeLists.txt:23-23]().
4. Includes `CompilerFlags` to configure compiler options and language standards [CMakeLists.txt:26-26]().
5. Includes `CMakeOptions.txt` to register user-facing options [CMakeLists.txt:29-29]().
6. Validates platform-specific requirements, such as ensuring that both Wayland and X11 are not simultaneously disabled on Linux Desktop builds [CMakeLists.txt:31-35]().
7. Calls `add_subdirectory(src raylib)` to build the library target [CMakeLists.txt:38-38]().
8. Optionally creates an `uninstall` target via `cmake/Uninstall.cmake` when building raylib as a top-level project [CMakeLists.txt:42-50]().
9. Conditionally invokes `add_subdirectory(examples)` if `BUILD_EXAMPLES` is enabled [CMakeLists.txt:52-55]().

Sources: [CMakeLists.txt:1-57]()

---

## Build Options (CMakeOptions.txt)

All user-configurable cache variables are declared in `cmake/CMakeOptions.txt` [cmake/CMakeOptions.txt:1-44](). The file utilizes an `enum_option` macro for parameters with constrained sets of valid values.

| Variable | Type | Default | Description |
|---|---|---|---|
| `PLATFORM` | enum | `Desktop` | Target platform. Allowed: `Desktop`, `Win32`, `Web`, `WebRGFW`, `Android`, `Raspberry Pi`, `DRM`, `SDL`, `RGFW`, `Memory`. Automatically defaults to `Web` when `EMSCRIPTEN` is detected [cmake/CMakeOptions.txt:5-9](). |
| `OPENGL_VERSION` | enum | `OFF` | Forces a specific OpenGL version. Allowed: `OFF`, `4.3`, `3.3`, `2.1`, `1.1`, `ES 2.0`, `ES 3.0`, `Software` [cmake/CMakeOptions.txt:11-11](). |
| `BUILD_EXAMPLES` | bool | `ON` (top-level) | Build the examples alongside the library [cmake/CMakeOptions.txt:14-14](). |
| `BUILD_SHARED_LIBS` | bool | `OFF` | Build raylib as a shared library instead of static [cmake/CMakeOptions.txt:22-22](). |
| `WITH_PIC` | bool | `OFF` | Compile static library as position-independent code [cmake/CMakeOptions.txt:21-21](). |
| `CUSTOMIZE_BUILD` | bool | `OFF` | Enables custom feature compilation flags derived from `config.h` [cmake/CMakeOptions.txt:15-15](). |
| `USE_EXTERNAL_GLFW` | enum | `OFF` | `OFF`=bundled, `IF_POSSIBLE`=prefer system, `ON`=require system GLFW [cmake/CMakeOptions.txt:25-25](). |
| `GLFW_BUILD_WAYLAND` | bool | `OFF` | Build bundled GLFW with Wayland support [cmake/CMakeOptions.txt:28-28](). |
| `GLFW_BUILD_X11` | bool | `ON` | Build bundled GLFW with X11 support [cmake/CMakeOptions.txt:29-29](). |
| `USE_AUDIO` | bool | `ON` | Build raylib with the audio module (dependent on `CUSTOMIZE_BUILD`) [cmake/CMakeOptions.txt:23-23](). |

When `CUSTOMIZE_BUILD` is active, all `SUPPORT_*` flags from `src/config.h` are parsed via `ParseConfigHeader.cmake` and exposed as individual CMake cache options [cmake/CMakeOptions.txt:33-43]().

Sources: [cmake/CMakeOptions.txt:1-44]()

---

## Platform and Graphics Configuration (LibraryConfigurations.cmake)

`cmake/LibraryConfigurations.cmake` associates the `PLATFORM` cache option with preprocessor definitions (`PLATFORM_CPP`, `GRAPHICS`) and platform-specific link libraries (`LIBS_PRIVATE`, `LIBS_PUBLIC`) [cmake/LibraryConfigurations.cmake:36-184]().

**Diagram: Platform Configuration Mapping**
```mermaid
flowchart TD
    PlatformOption["PLATFORM Option"] --> Desktop["Desktop\nPLATFORM_CPP=PLATFORM_DESKTOP\nOPENGL / winmm / pthread"]
    PlatformOption --> Web["Web\nPLATFORM_CPP=PLATFORM_WEB\nGRAPHICS_API_OPENGL_ES2"]
    PlatformOption --> Android["Android\nPLATFORM_CPP=PLATFORM_ANDROID\nLIBS: log android EGL GLESv2 OpenSLES atomic"]
    PlatformOption --> DRM["DRM\nPLATFORM_CPP=PLATFORM_DRM\nLIBS: drm gbm EGL GLESv2 atomic"]
    PlatformOption --> SDL["SDL\nPLATFORM_CPP=PLATFORM_DESKTOP_SDL\nLIBS: SDL2::SDL2 or SDL3::SDL3"]
```
Sources: [cmake/LibraryConfigurations.cmake:36-184]()

The configuration checks atomic requirements via `raylib_check_libatomic_required` [cmake/LibraryConfigurations.cmake:13-32](), enforces OpenGL 3.3 on macOS [cmake/LibraryConfigurations.cmake:40-42](), and configures Android native application glue and linker flags [cmake/LibraryConfigurations.cmake:116-135]().

Sources: [cmake/LibraryConfigurations.cmake:1-184]()

---

## GLFW Handling (GlfwImport.cmake)

`cmake/GlfwImport.cmake` controls how GLFW is resolved for desktop platforms:
1. **System GLFW**: If `USE_EXTERNAL_GLFW` is set to `ON` or `IF_POSSIBLE`, `find_package(glfw3 3.4)` is invoked [cmake/GlfwImport.cmake:2-6]().
2. **Bundled GLFW**: If no external GLFW is located and `PLATFORM` is `Desktop`, `external/glfw` is added via `add_subdirectory` as an `OBJECT` library, and its object files are appended to `raylib_sources` [cmake/GlfwImport.cmake:13-29]().
3. **Web Platform**: GLFW handling is bypassed in favor of Emscripten build flags (`-sUSE_GLFW=3`) [src/CMakeLists.txt:50-52](), [src/CMakeLists.txt:78-79]().

Sources: [cmake/GlfwImport.cmake:1-36](), [src/CMakeLists.txt:50-52](), [src/CMakeLists.txt:78-79]()

---

## Library Target (src/CMakeLists.txt)

`src/CMakeLists.txt` builds the `raylib` target by collecting core sources and conditionally appending optional modules such as `raudio.c` and `rmodels.c` [src/CMakeLists.txt:32-47]().

**Diagram: Target Configuration and Linking Pipeline**
```mermaid
graph LR
    Sources["src/CMakeLists.txt\nraylib_sources"] --> Target["add_library(raylib)"]
    LibConfig["cmake/LibraryConfigurations.cmake\nLIBS_PRIVATE / LIBS_PUBLIC"] --> Target
    CompileDefs["cmake/CompileDefinitions.cmake\ntarget_compile_definitions"] --> Target
    Target --> Shared["BUILD_SHARED_LIBS=ON\nraylib (SHARED)"]
    Target --> Static["BUILD_SHARED_LIBS=OFF\nraylib_static (STATIC ALIAS)"]
```
Sources: [src/CMakeLists.txt:32-76](), [src/CMakeLists.txt:107-108](), [src/CompileDefinitions.cmake:1-4]()

Key target properties include:
- **Symbol Visibility**: On shared library builds, `C_VISIBILITY_PRESET` is set to `hidden`, allowing `RLAPI` to explicitly expose public entry points [src/CMakeLists.txt:102-105]().
- **Linker Options**: Emscripten link flags (`-sUSE_GLFW=3`, `-sEXPORTED_RUNTIME_METHODS=ccall`) and Android `fopen` wrapping (`-Wl,--wrap=fopen`) are applied when appropriate [src/CMakeLists.txt:78-90]().
- **Include Directories**: Public include paths are registered for consumers, while private paths include OpenGL and audio headers [src/CMakeLists.txt:148-156]().

Sources: [src/CMakeLists.txt:1-174]()

---

## Installation and Packaging

Installation rules are defined in `cmake/InstallConfigurations.cmake` [cmake/InstallConfigurations.cmake:1-37](). 
- **Targets**: Installs the `raylib` target and exports it as `raylib-targets` [cmake/InstallConfigurations.cmake:1-7]().
- **Pkg-Config**: Generates `raylib.pc` using `raylib.pc.in` with appropriate static/shared linking flags [cmake/InstallConfigurations.cmake:9-23]().
- **CMake Package Files**: Configures and installs `raylib-config.cmake` and `raylib-config-version.cmake` to support `find_package(raylib)` [cmake/InstallConfigurations.cmake:20-29]().

Sources: [cmake/InstallConfigurations.cmake:1-37](), [raylib.pc.in:1-13]()

---

## Example Build System

The `examples/` directory contains an independent `CMakeLists.txt` [examples/CMakeLists.txt:1-3]() that can be configured standalone (`cd examples && cmake .`) or alongside the main library [examples/CMakeLists.txt:5-7]().
- **Source Discovery**: Globs all `.c` files across subdirectories (`audio`, `core`, `models`, `shaders`, `shapes`, `text`, `textures`) [examples/CMakeLists.txt:17-26](), [examples/CMakeLists.txt:63-71]().
- **Platform Filtering**: Removes incompatible examples based on the selected `PLATFORM` (e.g., stripping unsupported 3D or shader demos on Android and Web) [examples/CMakeLists.txt:78-133]().
- **Thread Support**: Checks for `pthreads` and `stdatomic.h` to conditionally compile threaded demos [examples/CMakeLists.txt:40-52]().

Sources: [examples/CMakeLists.txt:1-144]()

---

## Downstream Integration

Downstream projects integrate raylib via standard CMake package discovery:

```cmake
find_package(raylib REQUIRED)
target_link_libraries(my_game PRIVATE raylib)
```

When `find_package(raylib)` executes, CMake loads `raylib-config.cmake` [cmake/raylib-config.cmake:1-4](), which initializes package variables, processes dependencies [cmake/raylib-config.cmake:1-2](), and imports `raylib-targets.cmake`.

Sources: [cmake/raylib-config.cmake:1-4](), [cmake/InstallConfigurations.cmake:1-37]()

---

# Page: Zig Build System

# Zig Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitignore
- build.zig
- build.zig.zon
- examples/example_resources.zon
- projects/CMake/CMakeLists.txt
- projects/CMake/README.md
- projects/CMake/core_basic_window.c
- projects/README.md
- projects/Zig/README.md
- projects/Zig/build.zig
- projects/Zig/build.zig.zon
- projects/Zig/src/core_basic_window.c
- projects/Zig/src/core_basic_window.zig

</details>



This page documents the Zig build system for raylib, implemented in [build.zig](). It covers the public API exported by `build.zig` for downstream consumers, configuration options via the `Options` struct, platform-specific linking logic, Emscripten/WASM integration via `emsdk`, `raygui` integration, and the `addExamples` per-module compilation pattern.

---

## Overview

The Zig build file at [build.zig]() serves two primary roles:

1. **Library Build**: Compiles `libraylib` from C sources and installs its headers [build.zig:145-388]().
2. **Downstream Integration**: Exposes functions like `compileRaylib`, `addRaygui`, and the `emsdk` namespace so that Zig projects adding raylib as a dependency in [build.zig.zon]() can integrate it without duplicating platform logic [build.zig:1-85]().

The package manifest at [build.zig.zon]() declares the version (`6.0.0`), the minimum Zig version (`0.17.0`), and dependencies including `emsdk` and lazy-loaded `xcode_frameworks` and `raygui` [build.zig.zon:1-27]().

Sources: [build.zig](), [build.zig.zon]()

---

## Public Types and Configuration

### `Options` struct

The `Options` struct defines the configuration surface for building raylib.

| Field | Type | Default | Description |
|---|---|---|---|
| `raudio` | `bool` | `true` | Include `src/raudio.c` [build.zig:205-210]() |
| `rmodels` | `bool` | `true` | Include `src/rmodels.c` [build.zig:200-204]() |
| `rshapes` | `bool` | `true` | Include `src/rshapes.c` [build.zig:193-199]() |
| `rtext` | `bool` | `true` | Include `src/rtext.c` [build.zig:211-216]() |
| `rtextures` | `bool` | `true` | Include `src/rtextures.c` [build.zig:217-222]() |
| `platform` | `PlatformBackend` | `.glfw` | Windowing/platform backend [build.zig:421-427]() |
| `linkage` | `std.builtin.LinkMode` | `.static` | Static or dynamic library [build.zig:152-156]() |
| `linux_display_backend` | `LinuxDisplayBackend` | `.X11` | X11 or Wayland [build.zig:415-419]() |
| `opengl_version` | `OpenglVersion` | `.auto` | OpenGL version override [build.zig:393-413]() |

### `PlatformBackend` enum
[build.zig:421-427]()

| Value | Macro set | Notes |
|---|---|---|
| `.glfw` | `PLATFORM_DESKTOP_GLFW` | Default; uses bundled `src/external/glfw` |
| `.rgfw` | `PLATFORM_DESKTOP_RGFW` | Alternative minimal windowing |
| `.sdl3` | `PLATFORM_DESKTOP_SDL` | Requires `zig-sdl3` dependency |
| `.drm` | `PLATFORM_DRM` | Linux DRM/KMS (native mode) |
| `.android` | `PLATFORM_ANDROID` | NDK cross-compilation |

Sources: [build.zig]()

---

## Core Functions

### `compileRaylib`
[build.zig:145-388]()

This function handles the heavy lifting of C compilation. It:
1. Creates a library artifact with `link_libc = true` [build.zig:146-156]().
2. Sets mandatory C macros like `_GNU_SOURCE` and `GL_SILENCE_DEPRECATION` [build.zig:158-159]().
3. Appends core source `src/rcore.c` and conditionally adds other modules based on `Options` [build.zig:167-222]().
4. Dispatches to platform-specific linking functions: `linkWindows`, `linkLinux`, `linkMacOS`, or `linkBSD` [build.zig:87-143]().

### `addRaygui`
[build.zig:429-440]()

Integrates the `raygui` library. It fetches the `raygui` dependency defined in [build.zig.zon:14-18](), generates a wrapper C file with `#define RAYGUI_IMPLEMENTATION`, and adds it to the raylib compile step.

Sources: [build.zig](), [build.zig.zon]()

---

## Platform-Specific Build Logic

The following diagram maps natural language system requirements to the exact code entities and functions within [build.zig]() that execute platform detection and library linking.

Title: "Platform-Specific Build Dispatch"

```mermaid
flowchart TD
    compileRaylib["compileRaylib()"] --> targetOS{"builtin.target.os.tag"}
    targetOS -->|windows| linkWindows["linkWindows()"]
    targetOS -->|linux| linkLinux["linkLinux()"]
    targetOS -->|macos| linkMacOS["linkMacOS()"]
    targetOS -->|bsd| linkBSD["linkBSD()"]

    linkWindows --> winLibs["Link opengl32, winmm, gdi32"]
    linkLinux --> dispBackend{"LinuxDisplayBackend"}
    dispBackend -->|X11| x11Libs["Link X11, Xrandr, Xi, Xcursor"]
    dispBackend -->|Wayland| wlLibs["Link wayland-client, wayland-egl, xkbcommon"]
    linkMacOS --> macLibs["Link Foundation, AppKit, IOKit, QuartzCore"]
```

### Wayland Support
When Wayland is selected, the build system searches for `wayland-scanner` [build.zig:94-102](). If found, it generates client headers and private code for protocols located in `src/external/glfw/deps/wayland/` [build.zig:694-715]().

Sources: [build.zig]()

---

## Emscripten / WASM Integration

The `emsdk` struct bridges raylib with Emscripten via the `emsdk` package dependency [build.zig:4-85](). The architecture of the Emscripten compilation pipeline is illustrated below, mapping high-level configuration concepts directly to their corresponding Zig code entities.

Title: "Emscripten Build Pipeline Entity Mapping"

```mermaid
flowchart LR
    subgraph OptionsSpace ["Configuration Options"]
        SO["emccDefaultSettings()"]
        FO["emccDefaultFlags()"]
    end

    subgraph StepExecution ["Build Step Functions"]
        ES["emsdk.emccStep()"]
        ER["emsdk.emrunPath()"]
    end

    subgraph DependencyGraph ["Emscripten SDK"]
        ZEM["emsdk.emsdkDep()"]
        CC["emsdk.emccPath()"]
    end

    SO -->|Configures settings| ES
    FO -->|Configures flags| ES
    ZEM -->|Provides tools| CC
    CC -->|Invokes compiler| ES
    ES -->|Generates artifact| ER
```

* **`emccDefaultSettings`**: Configures Emscripten with `FULL_ES3=1`, `USE_GLFW=3`, and `ALLOW_MEMORY_GROWTH` based on `SettingsOptions` [build.zig:37-63]().
* **`emccStep`**: Wires the raylib library and the application WASM together, ensuring the Emscripten SDK is activated [build.zig:65-76]().
* **`emrunStep`**: Provides a convenient way to launch the generated HTML in a browser [build.zig:78-84]().

Sources: [build.zig]()

---

## Example Compilation Pattern

Raylib uses a modular approach to compile its vast library of examples. The `addExamples` function iterates through subdirectories in the `examples/` folder.

**Per-Module Compilation Flow:**
1. **Detection**: Scans a specific category (e.g., `core`, `shapes`, `audio`) [build.zig:553-558]().
2. **Step Creation**: For every `.c` file found, it creates a unique `std.Build.Step.Compile` [build.zig:591-610]().
3. **Linking**: Links the `raylib` artifact and platform-specific system libraries [build.zig:612-632]().
4. **Web Support**: If targeting Emscripten, it automatically applies the `emsdk` steps to produce `.html` files [build.zig:644-672]().

This allows users to run specific examples via the command line:
```bash
zig build run_core_basic_window
```

Sources: [build.zig]()

---

# Page: Building for Different Platforms

# Building for Different Platforms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- examples/Makefile.Android
- examples/examples.rc
- projects/VSCode/.vscode/settings.json
- projects/VSCode/Makefile.Android
- projects/VSCode/main.c
- projects/VSCode/main.code-workspace
- projects/VSCode/resources/LICENSE
- src/minshell.html
- src/platforms/rcore_android.c
- src/platforms/rcore_desktop_glfw.c
- src/platforms/rcore_desktop_rgfw.c
- src/platforms/rcore_desktop_sdl.c
- src/platforms/rcore_desktop_win32.c
- src/platforms/rcore_drm.c
- src/platforms/rcore_memory.c
- src/platforms/rcore_template.c
- src/platforms/rcore_web.c
- src/platforms/rcore_web_emscripten.c
- src/raylib.dll.rc
- src/raylib.dll.rc.data
- src/raylib.ico
- src/raylib.rc
- src/raylib.rc.data
- src/shell.html

</details>



## Purpose and Scope
This document provides a technical guide for compiling and packaging raylib across its diverse target environments. Raylib abstracts platform-specific window creation, graphics contexts, and input handling through discrete backend source files located in `src/platforms/`. This guide covers desktop operating systems (Windows, Linux, macOS) via GLFW, SDL, RGFW, or native Win32; embedded and headless devices using Raspberry Pi and DRM/KMS; web browsers via Emscripten and WASM; Android via the NDK pipeline; and the GPU-less `PLATFORM_MEMORY` software renderer backend. Additionally, it details Windows resource embedding using `raylib.rc`.

---

## 1. Platform Abstraction Architecture

Raylib isolates platform-specific entry points and event loops by conditional compilation of core files. The build system links a specific `rcore_*.c` file to implement platform initialization, graphics device configuration, and input polling.

**Diagram: Platform Backend Code Mapping**
```mermaid
graph TD
    subgraph "Target Platform"
        Desktop["Desktop OS"]
        Web["Web Browser"]
        DRM["Linux DRM/KMS"]
        Android["Android NDK"]
        Memory["Headless Software"]
    end

    subgraph "Implementation Files"
        rcore_desktop_glfw.c["rcore_desktop_glfw.c"]
        rcore_desktop_sdl.c["rcore_desktop_sdl.c"]
        rcore_desktop_rgfw.c["rcore_desktop_rgfw.c"]
        rcore_web.c["rcore_web.c"]
        rcore_web_emscripten.c["rcore_web_emscripten.c"]
        rcore_drm.c["rcore_drm.c"]
        rcore_android.c["rcore_android.c"]
        rcore_memory.c["rcore_memory.c"]
    end

    Desktop --> rcore_desktop_glfw.c
    Desktop --> rcore_desktop_sdl.c
    Desktop --> rcore_desktop_rgfw.c
    Web --> rcore_web.c
    Web --> rcore_web_emscripten.c
    DRM --> rcore_drm.c
    Android --> rcore_android.c
    Memory --> rcore_memory.c
```
Sources: [src/platforms/rcore_desktop_glfw.c:1-120](), [src/platforms/rcore_platforms.c:1-100]()

---

## 2. Desktop Platforms (Windows, Linux, macOS)

Desktop builds manage windows and OpenGL contexts primarily through **GLFW** (`rcore_desktop_glfw.c`), though alternative windowing backends like **SDL** (`rcore_desktop_sdl.c`), **RGFW** (`rcore_desktop_rgfw.c`), or direct **Win32** (`rcore_desktop_win32.c`) can be selected.

### Windowing Backends and Data Structures
- **GLFW (`rcore_desktop_glfw.c`)**: Manages GLFW window handles and native window integration via `PlatformData` [src/platforms/rcore_desktop_glfw.c:112-120]().
- **SDL (`rcore_desktop_sdl.c`)**: Supports SDL2 and SDL3 contexts, mapping gamepads and scancodes through `PlatformData` [src/platforms/rcore_desktop_sdl.c:104-118]().
- **Win32 (`rcore_desktop_win32.c`)**: Provides direct Windows API integration, keeping track of `HWND`, `HDC`, and `HGLRC` context handles [src/platforms/rcore_desktop_win32.c:85-107]().

### Windows Resource Embedding
When building desktop applications on Windows, raylib embeds application metadata, version information, and icons via resource compiler files:
- `src/raylib.rc`: Defines the `GLFW_ICON` and executable `VERSIONINFO` blocks (CompanyName, FileVersion, LegalCopyright) [src/raylib.rc:1-27]().
- `src/raylib.dll.rc`: Configures resource properties specifically for dynamic library outputs.

Sources: [src/platforms/rcore_desktop_glfw.c:1-120](), [src/platforms/rcore_desktop_sdl.c:1-118](), [src/platforms/rcore_desktop_win32.c:1-107](), [src/raylib.rc:1-27]()

---

## 3. Web Platform (Emscripten / WASM)

Web compilation targets HTML5 and WebAssembly via Emscripten using `rcore_web.c` or `rcore_web_emscripten.c`.

### Implementation and Shell Templates
- **Platform Data**: Stores the browser `canvasId`, WebGL context handle (`EMSCRIPTEN_WEBGL_CONTEXT_HANDLE`), and optional software pixel buffers [src/platforms/rcore_web_emscripten.c:64-68]().
- **HTML Shells**: 
  - `src/shell.html`: Full-featured HTML5 wrapper including CSS styling, loading spinners, and logging output [src/shell.html:1-177]().
  - `src/minshell.html`: Minified minimal wrapper designed for clean game embeds.

Sources: [src/platforms/rcore_web.c:1-82](), [src/platforms/rcore_web_emscripten.c:1-68](), [src/shell.html:1-177](), [src/minshell.html:1-91]()

---

## 4. Android Platform (NDK Pipeline)

Android compilation relies on the Android Native Development Kit (NDK) and `rcore_android.c`.

### Pipeline Mechanics
- **`PlatformData` Structure**: Retains pointers to the `android_app` activity context, poll sources, and EGL display configurations (`EGLDisplay`, `EGLSurface`, `EGLContext`) [src/platforms/rcore_android.c:60-72]().
- **Input Management**: Maps Android keycodes (`AKEYCODE_*`) to raylib `KeyboardKey` enums via `mapKeycode` [src/platforms/rcore_android.c:93-153]() and translates multi-touch pointer structures using `TouchRaw` [src/platforms/rcore_android.c:74-82]().

Sources: [src/platforms/rcore_android.c:1-72]()

---

## 5. Raspberry Pi and DRM (Headless / Embedded)

For Linux environments lacking an X11 or Wayland display server (such as Raspberry Pi zero through 5), raylib compiles against `rcore_drm.c`.

### Direct Rendering Manager and GBM
- **Display Initialization**: Opens DRI device files (`/dev/dri/...`), configures mode setting connectors (`drmModeConnector`, `drmModeCrtc`), and sets up Generic Buffer Management (`struct gbm_device`, `struct gbm_surface`) [src/platforms/rcore_drm.c:110-132]().
- **EGL Integration**: Binds EGL displays and rendering surfaces directly to GBM buffer objects (`struct gbm_bo`) for hardware-accelerated OpenGL ES rendering without window managers [src/platforms/rcore_drm.c:121-128]().

Sources: [src/platforms/rcore_drm.c:1-132]()

---

## 6. MEMORY Platform (Headless / Software Rendering)

`PLATFORM_MEMORY` (`src/platforms/rcore_memory.c`) provides a specialized headless backend that requires neither a GPU nor an operating system display server, utilizing software rasterization.

### Architecture and Data Flow
The memory backend interacts directly with raylib drawing routines to rasterize primitives onto an in-memory pixel buffer rather than submitting draw calls to an OpenGL pipeline.

**Diagram: PLATFORM_MEMORY Data Flow and Code Entities**
```mermaid
graph TD
    subgraph "Core API Layer"
        Draw["DrawPixel() / DrawRectangle()"]
    end

    subgraph "Platform Backend: rcore_memory.c"
        Init["InitPlatform()"]
        MemData["platform.pixels (RGBA8888 Buffer)"]
    end

    subgraph "Software Renderer: rlsw.h"
        Rasterizer["rlswRasterize()"]
    end

    Draw --> Rasterizer
    Rasterizer --> MemData
    Init --> MemData
```
Sources: [src/platforms/rcore_memory.c:1-77]()

---

# Page: API Reference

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

# Page: Window and Core Functions

# Window and Core Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- examples/core/core_directory_files.c
- examples/core/core_keyboard_testbed.c
- examples/core/core_window_flags.c
- examples/shapes/shapes_hilbert_curve.c
- examples/shapes/shapes_hilbert_curve.png
- projects/VS2022/examples/core_compute_hash.vcxproj
- projects/VS2022/examples/core_directory_files.vcxproj
- projects/VS2022/examples/models_animation_blending.vcxproj
- projects/VS2022/examples/models_animation_timing.vcxproj
- projects/VS2022/examples/shapes_pie_chart.vcxproj
- src/config.h
- src/external/sdefl.h
- src/external/sinfl.h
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



This page documents the core module API in raylib (`rcore`), which provides the foundation for window management, graphics context initialization, frame timing, input handling, file I/O, and low-level system utilities.

## Window Management and Initialization

The core of raylib revolves around the lifecycle of a window and its associated graphics context. The initialization process sets up the platform-specific backend (e.g., GLFW, SDL, RGFW, or native DRM/Android) and prepares the `rlgl` abstraction layer for rendering.

### Initialization Sequence
```mermaid
flowchart TB
    subgraph "Initialization Sequence"
        InitWindow["InitWindow(width, height, title)"]
        InitPlatform["InitPlatform()"]
        InitTimer["InitTimer()"]
        rlglInit["rlglInit()"]
        LoadDefaultFont["LoadFontDefault()"]
        
        InitWindow --> InitPlatform
        InitPlatform --> InitTimer
        InitPlatform --> rlglInit
        InitWindow --> LoadDefaultFont
    end
    
    subgraph "Global State: CoreData"
        CD_Window["CORE.Window (size, title, flags)"]
        CD_Input["CORE.Input (keyboard, mouse, touch)"]
        CD_Time["CORE.Time (targetFPS, frameTime)"]
    end

    InitWindow -.-> CD_Window
    InitTimer -.-> CD_Time
```
Sources: [src/raylib.h:420-421](), [src/rcore.c:459-523](), [src/rcore.c:284-377]()

### Window Lifecycle Functions
*   `InitWindow(int width, int height, const char *title)`: Initializes the window and OpenGL context [src/rcore.c:459-523]().
*   `CloseWindow(void)`: Closes the window and unloads the OpenGL context [src/rcore.c:1392-1410]().
*   `WindowShouldClose(void)`: Returns `true` if the window should close (e.g., the close button was pressed or `KEY_ESCAPE` was hit) [src/rcore.c:1473-1481]().

Sources: [src/rcore.c:459-523](), [src/rcore.c:1392-1410](), [src/rcore.c:1473-1481]()

### Window Configuration Flags
Window behavior is controlled via `ConfigFlags`. These must be set using `SetConfigFlags(unsigned int flags)` **before** calling `InitWindow()` [src/rcore.c:1371-1390]().

| Flag | Description |
| :--- | :--- |
| `FLAG_FULLSCREEN_MODE` | Set to run program in fullscreen |
| `FLAG_WINDOW_RESIZABLE` | Set to allow resizable window |
| `FLAG_WINDOW_UNDECORATED` | Set to disable window decoration (frame and buttons) |
| `FLAG_WINDOW_HIDDEN` | Set to hide window |
| `FLAG_VSYNC_HINT` | Set to try enabling V-Sync on GPU |
| `FLAG_MSAA_4X_HINT` | Set to try enabling 4x MSAA |

Sources: [src/raylib.h:541-558](), [src/rcore.c:1371-1390](), [src/rcore.c:1546-1572]()

## Drawing Cycle and Frame Control

Raylib uses a double-buffering system. The drawing cycle is explicitly defined between `BeginDrawing()` and `EndDrawing()`.

### Drawing Cycle Flow
```mermaid
sequenceDiagram
    participant App as Application Code
    participant Core as rcore.c
    participant RLGL as rlgl.h
    
    App->>Core: BeginDrawing()
    Core->>RLGL: rlLoadIdentity()
    Note over App: Perform Draw Calls (DrawPixel, etc.)
    App->>Core: EndDrawing()
    Core->>RLGL: rlDrawRenderBatchActive()
    Core->>Core: SwapScreenBuffer()
    Core->>Core: PollInputEvents()
    Core->>Core: WaitTime() (FPS Control)
```
Sources: [src/rcore.c:2252-2311](), [src/rlgl.h:400-426]()

### Timing Functions
*   `SetTargetFPS(int fps)`: Sets the maximum frame rate for the application [src/rcore.c:2192-2200]().
*   `GetFrameTime(void)`: Returns the time in seconds elapsed during the last frame (useful for frame-independent movement) [src/rcore.c:2235-2238]().
*   `GetTime(void)`: Returns the total elapsed time in seconds since `InitWindow()` [src/rcore.c:2241-2244]().

Sources: [src/rcore.c:2192-2200](), [src/rcore.c:2235-2238](), [src/rcore.c:2241-2244]()

## Input and Cursor Management

The core module manages input polling for keyboard, mouse, gamepad, and touch.

### Cursor Management
Raylib provides functions to show/hide the cursor or lock it to the window:
*   `ShowCursor(void)` / `HideCursor(void)`: Toggles cursor visibility [src/rcore.c:1982-1996]().
*   `EnableCursor(void)` / `DisableCursor(void)`: Unlocks or locks the cursor to the window (hiding it and allowing infinite movement for cameras) [src/rcore.c:2010-2024]().
*   `SetMouseCursor(int cursor)`: Changes the cursor icon (e.g., `MOUSE_CURSOR_IBEAM`, `MOUSE_CURSOR_CROSSHAIR`) [src/rcore.c:3407-3424]().

Sources: [src/raylib.h:476-483](), [src/rcore.c:3226-3424]()

## Redesigned File API and Data Processing

Raylib v6.0+ features a redesigned File I/O API that provides consistent return values and safer memory handling.

### File I/O Functions
*   `LoadFileData(const char *fileName, int *dataSize)`: Loads an entire file into a byte buffer. Returns `NULL` on failure [src/rcore.c:2500-2550]().
*   `SaveFileData(const char *fileName, void *data, int dataSize)`: Saves a buffer to a file. Returns `true` on success [src/rcore.c:2566-2605]().
*   `LoadFileText(const char *fileName)`: Loads a file as a null-terminated string [src/rcore.c:2620-2656]().

### Compression and Encoding
If `SUPPORT_COMPRESSION_API` is defined, raylib includes DEFLATE support via `sinfl`/`sdefl`:
*   `CompressData(const unsigned char *data, int dataSize, int *compDataSize)`: Compresses data using DEFLATE [src/rcore.c:2978-3015]().
*   `DecompressData(const unsigned char *compData, int compDataSize, int *decompDataSize)`: Decompresses DEFLATE data [src/rcore.c:3018-3051]().
*   `EncodeDataBase64(const unsigned char *data, int dataSize, int *outputSize)`: Encodes data to Base64 string [src/rcore.c:3054-3075]().

Sources: [src/raylib.h:512-525](), [src/rcore.c:140-147](), [src/config.h:102-105]()

## Automation Events

The Automation Event system allows recording and replaying input events, which is critical for automated testing or tool-assisted speedruns.

*   `LoadAutomationEventList(const char *fileName)`: Loads a list of recorded events from a file [src/rcore.c:3664-3705]().
*   `ExportAutomationEventList(AutomationEventList list, const char *fileName)`: Saves the current event list to a file [src/rcore.c:3717-3746]().
*   `SetAutomationEventList(AutomationEventList *list)`: Sets the active event list for recording or playback [src/rcore.c:3749-3752]().
*   `PlayAutomationEvent(AutomationEvent event)`: Manually triggers a recorded event [src/rcore.c:3770-3814]().

Sources: [src/raylib.h:807-815](), [src/rcore.c:3646-3814](), [src/config.h:106-109]()

## Shader Loading

While `rlgl` handles the low-level shader state, `rcore` provides the public API for loading shaders from files or strings.

*   `LoadShader(const char *vsFileName, const char *fsFileName)`: Loads a shader program from vertex and fragment shader files [src/rcore.c:3821-3844]().
*   `LoadShaderFromMemory(const char *vsCode, const char *fsCode)`: Loads a shader program from strings [src/rcore.c:3847-3855]().
*   `GetShaderLocation(Shader shader, const char *uniformName)`: Retrieves the location of a uniform variable [src/rcore.c:3858-3866]().
*   `SetShaderValue(Shader shader, int locIndex, const void *value, int uniformType)`: Updates a uniform value [src/rcore.c:3881-3908]().

Sources: [src/raylib.h:819-835](), [src/rcore.c:3818-3908]()

---

# Page: Shapes and 2D Drawing

# Shapes and 2D Drawing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- examples/core/core_storage_values.c
- examples/shapes/shapes_bouncing_ball.c
- examples/shapes/shapes_lines_bezier.c
- examples/shapes/shapes_lines_bezier.png
- examples/shapes/shapes_splines_drawing.c
- examples/shapes/shapes_splines_drawing.png
- examples/shapes/shapes_top_down_lights.c
- examples/shapes/shapes_top_down_lights.png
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



## Introduction

The `rshapes` module ([src/rshapes.c]()) provides all 2D primitive drawing and 2D collision detection functions in raylib. It is one of the six primary source modules and sits directly above the `rlgl` rendering abstraction layer.

This page covers:
- Primitive shape drawing (pixels, lines, circles, rectangles, triangles, polygons)
- Spline drawing (Bezier, Catmull-Rom, B-Spline/Basis)
- 2D collision detection

For texture and image functions, see page 4.3. For the `rlgl` batch system that `rshapes` uses internally, see page 2.3.

## Module Architecture

`rshapes.c` is compiled only when `SUPPORT_MODULE_RSHAPES` is defined in `src/config.h` [src/config.h:39-41](). It depends on:

- `src/rlgl.h` — for `rlBegin()`, `rlEnd()`, `rlVertex2f()`, `rlColor4ub()`, etc. [src/rshapes.c:53]()
- `src/raylib.h` — for shared types (`Vector2`, `Rectangle`, `Color`) [src/rshapes.c:47]()

Internally, the module maintains two module-level variables that control the texture used when drawing shapes:

- `texShapes` — a `Texture2D`, defaulting to the 1×1 white pixel loaded by `rlglInit()` [src/rshapes.c:79]()
- `texShapesRec` — a `Rectangle` describing the active region within that texture [src/rshapes.c:80]()

These are set via `SetShapesTexture()` [src/rshapes.c:93-108](). By default, raylib sets both to the white character glyph of the default font so that shapes and text share a single draw call.

Title: rshapes Module Dependencies

```mermaid
flowchart TD
    rshapes["src/rshapes.c"]
    rlgl["src/rlgl.h\n(rlBegin, rlEnd, rlVertex2f,\nrlColor4ub, rlTexCoord2f,\nrlSetTexture)"]
    raylib_h["src/raylib.h\n(Vector2, Rectangle, Color,\nTexture2D)"]
    config_h["src/config.h\n(SUPPORT_MODULE_RSHAPES,\nSUPPORT_QUADS_DRAW_MODE)"]
    rlRenderBatch["rlRenderBatch\n(GPU batch buffer)"]

    rshapes --> rlgl
    rshapes --> raylib_h
    rshapes --> config_h
    rlgl --> rlRenderBatch
```

Sources: [src/rshapes.c:1-90](), [src/config.h:36-41](), [src/rlgl.h:1-30]()

### The Shapes Texture Mechanism

All shape-drawing functions in `rshapes.c` emit textured quads or triangles into the `rlgl` batch. The `texShapes` and `texShapesRec` variables tell the module which portion of a texture to use as the "solid color" source, making it possible to batch shape rendering with text rendering when both use the same font atlas texture.

| Function | Purpose |
|---|---|
| `SetShapesTexture(texture, source)` | Override the texture and source rect used for shapes [src/rshapes.c:93]() |
| `GetShapesTexture()` | Retrieve the currently active shapes texture [src/rshapes.c:111]() |
| `GetShapesTextureRectangle()` | Retrieve the currently active source rectangle [src/rshapes.c:118]() |

Sources: [src/rshapes.c:79-120]()

### Draw Mode

By default, filled shapes are drawn using `RL_TRIANGLES`. Defining `SUPPORT_QUADS_DRAW_MODE` in `config.h` [src/rshapes.c:131]() switches the implementation to use `RL_QUADS`. Line-based variants always use `RL_LINES` [src/rshapes.c:175](). The constant `SMOOTH_CIRCLE_ERROR_RATE` (default `0.5f`) [src/rshapes.c:65]() controls the error threshold used to compute the number of segments for smooth circles and arcs. Spline curves use `SPLINE_SEGMENT_DIVISIONS` (default `24`) [src/rshapes.c:68]() per segment.

Sources: [src/rshapes.c:62-69](), [src/rshapes.c:131-169]()

## Primitive Drawing Functions

Title: rshapes.c Public API by Category

```mermaid
graph TD
    rshapes_c["rshapes.c"]

    rshapes_c --> Pixels["Pixels"]
    rshapes_c --> Lines["Lines"]
    rshapes_c --> Circles["Circles / Ellipses / Rings"]
    rshapes_c --> Rects["Rectangles"]
    rshapes_c --> Tris["Triangles"]
    rshapes_c --> Poly["Polygons"]
    rshapes_c --> Splines["Splines"]
    rshapes_c --> Collision["Collision Detection"]

    Pixels --> DrawPixel["DrawPixel\nDrawPixelV"]
    Lines --> DrawLine["DrawLine / DrawLineV\nDrawLineEx\nDrawLineStrip\nDrawLineBezier"]
    Circles --> DrawCircle["DrawCircle / DrawCircleV\nDrawCircleSector / DrawCircleSectorLines\nDrawCircleGradient\nDrawCircleLines / DrawCircleLinesV\nDrawEllipse / DrawEllipseLines\nDrawRing / DrawRingLines"]
    Rects --> DrawRect["DrawRectangle / DrawRectangleV\nDrawRectangleRec / DrawRectanglePro\nDrawRectangleGradientV / H / Ex\nDrawRectangleLines / DrawRectangleLinesEx\nDrawRectangleRounded\nDrawRectangleRoundedLines\nDrawRectangleRoundedLinesEx"]
    Tris --> DrawTri["DrawTriangle / DrawTriangleLines\nDrawTriangleFan\nDrawTriangleStrip"]
    Poly --> DrawPoly["DrawPoly\nDrawPolyLines\nDrawPolyLinesEx"]
    Splines --> SplineFns["DrawSplineLinear\nDrawSplineBasis\nDrawSplineCatmullRom\nDrawSplineBezierQuadratic\nDrawSplineBezierCubic\n+ Segment variants"]
    Collision --> ColFns["CheckCollisionRecs\nCheckCollisionCircles\nCheckCollisionCircleRec\nCheckCollisionCircleLine\nCheckCollisionPointRec\nCheckCollisionPointCircle\nCheckCollisionPointTriangle\nCheckCollisionPointLine\nCheckCollisionPointPoly\nCheckCollisionLines\nGetCollisionRec"]
```

Sources: [src/rshapes.c:122-1500](), [src/raylib.h:1080-1200]()

### Pixels

| Function | Signature |
|---|---|
| `DrawPixel` | `(int posX, int posY, Color color)` [src/rshapes.c:123]() |
| `DrawPixelV` | `(Vector2 position, Color color)` [src/rshapes.c:129]() |

Both delegate to the same implementation. A "pixel" is actually a 1×1 quad or two triangles depending on `SUPPORT_QUADS_DRAW_MODE` [src/rshapes.c:131-169]().

Sources: [src/rshapes.c:122-170]()

### Lines

| Function | Description |
|---|---|
| `DrawLine` | Integer coordinates, 1-pixel width using `RL_LINES` [src/rshapes.c:173]() |
| `DrawLineV` | Same as above using `Vector2` parameters [src/rshapes.c:184]() |
| `DrawLineEx` | Thick line with `float thick` — rendered as a filled rectangle [src/rshapes.c:195]() |
| `DrawLineStrip` | Polyline through an array of `Vector2` points [src/rshapes.c:238]() |
| `DrawLineBezier` | Cubic Bezier line using `EaseCubicInOut` for interpolation [src/rshapes.c:257]() |

Sources: [src/rshapes.c:172-310]()

### Circles, Ellipses, and Rings

The segment count for smooth circles is computed automatically from `SMOOTH_CIRCLE_ERROR_RATE` and the radius [src/rshapes.c:312-320]().

| Function | Description |
|---|---|
| `DrawCircle` | Filled circle by center and radius [src/rshapes.c:313]() |
| `DrawCircleV` | Same with `Vector2` center [src/rshapes.c:319]() |
| `DrawCircleSector` | Filled arc/sector from `startAngle` to `endAngle` [src/rshapes.c:325]() |
| `DrawCircleSectorLines` | Outline arc/sector [src/rshapes.c:363]() |
| `DrawCircleGradient` | Radial gradient from inner to outer color [src/rshapes.c:401]() |
| `DrawCircleLines` | Outline circle [src/rshapes.c:438]() |
| `DrawCircleLinesV` | Same with `Vector2` center [src/rshapes.c:444]() |
| `DrawEllipse` | Filled ellipse with separate `radiusH` and `radiusV` [src/rshapes.c:450]() |
| `DrawEllipseLines` | Outline ellipse [src/rshapes.c:487]() |
| `DrawRing` | Filled annulus (ring/donut) with inner and outer radius [src/rshapes.c:524]() |
| `DrawRingLines` | Outline ring [src/rshapes.c:565]() |

Sources: [src/rshapes.c:312-600]()

### Rectangles

`DrawRectanglePro` accepts an `origin` point for rotation pivot, enabling rotation around any point [src/rshapes.c:641]().

| Function | Description |
|---|---|
| `DrawRectangle` | Integer position and size [src/rshapes.c:606]() |
| `DrawRectangleV` | `Vector2` position and size [src/rshapes.c:612]() |
| `DrawRectangleRec` | From a `Rectangle` struct [src/rshapes.c:618]() |
| `DrawRectanglePro` | `Rectangle`, `origin` pivot, rotation angle [src/rshapes.c:624]() |
| `DrawRectangleGradientV` | Vertical two-color gradient [src/rshapes.c:683]() |
| `DrawRectangleGradientH` | Horizontal two-color gradient [src/rshapes.c:704]() |
| `DrawRectangleGradientEx` | Four-corner color gradient [src/rshapes.c:725]() |
| `DrawRectangleLines` | 1-pixel outline [src/rshapes.c:755]() |
| `DrawRectangleLinesEx` | Thick outline with `float lineThick` [src/rshapes.c:776]() |
| `DrawRectangleRounded` | Filled rounded-corner rectangle [src/rshapes.c:832]() |
| `DrawRectangleRoundedLines` | Outline rounded-corner rectangle [src/rshapes.c:863]() |

Sources: [src/rshapes.c:600-900]()

### Triangles

| Function | Description |
|---|---|
| `DrawTriangle` | Filled triangle (vertices in counter-clockwise order) [src/rshapes.c:938]() |
| `DrawTriangleLines` | Outline triangle [src/rshapes.c:959]() |
| `DrawTriangleFan` | Filled fan through `pointCount` points [src/rshapes.c:980]() |
| `DrawTriangleStrip` | Filled strip from an array of `Vector2` points [src/rshapes.c:1012]() |

Sources: [src/rshapes.c:930-1040]()

---

## Spline Drawing

`rshapes.c` provides high-level functions for arrays of points and low-level segment functions.

Title: Spline Drawing API Structure

```mermaid
graph TD
    SplineAPI["Spline Drawing API\n(rshapes.c)"]

    SplineAPI --> HighLevel["High-level (full spline)"]
    HighLevel --> DrawSplineLinear["DrawSplineLinear"]
    HighLevel --> DrawSplineBasis["DrawSplineBasis"]
    HighLevel --> DrawSplineCatmullRom["DrawSplineCatmullRom"]
    HighLevel --> DrawSplineBezierQuadratic["DrawSplineBezierQuadratic"]
    HighLevel --> DrawSplineBezierCubic["DrawSplineBezierCubic"]
```

### Spline Types

| Type | High-level function | Segment Function |
|---|---|---|
| Linear | `DrawSplineLinear` [src/rshapes.c:1134]() | `DrawSplineSegmentLinear` [src/rshapes.c:1225]() |
| B-Spline | `DrawSplineBasis` [src/rshapes.c:1145]() | `DrawSplineSegmentBasis` [src/rshapes.c:1232]() |
| Catmull-Rom | `DrawSplineCatmullRom` [src/rshapes.c:1156]() | `DrawSplineSegmentCatmullRom` [src/rshapes.c:1255]() |
| Bezier Quad | `DrawSplineBezierQuadratic` [src/rshapes.c:1167]() | `DrawSplineSegmentBezierQuadratic` [src/rshapes.c:1278]() |
| Bezier Cubic | `DrawSplineBezierCubic` [src/rshapes.c:1178]() | `DrawSplineSegmentBezierCubic` [src/rshapes.c:1301]() |

Sources: [src/rshapes.c:1130-1350](), [examples/shapes/shapes_splines_drawing.c:35-41]()

---

## Collision Detection

All collision functions are pure CPU math operating on `Vector2`, `Rectangle`, and radius values.

| Function | Returns | Notes |
|---|---|---|
| `CheckCollisionRecs` | `bool` | AABB overlap [src/rshapes.c:1473]() |
| `GetCollisionRec` | `Rectangle` | Intersection area [src/rshapes.c:1483]() |
| `CheckCollisionCircles` | `bool` | Distance vs. sum of radii [src/rshapes.c:1506]() |
| `CheckCollisionCircleRec` | `bool` | Circle vs. AABB [src/rshapes.c:1515]() |
| `CheckCollisionCircleLine` | `bool` | Circle vs. line segment [src/rshapes.c:1546]() |
| `CheckCollisionPointRec` | `bool` | Point inside AABB [src/rshapes.c:1591]() |
| `CheckCollisionPointCircle` | `bool` | Point inside circle [src/rshapes.c:1600]() |
| `CheckCollisionPointTriangle` | `bool` | Point inside triangle (barycentric) [src/rshapes.c:1609]() |
| `CheckCollisionPointPoly` | `bool` | Point inside polygon (ray casting) [src/rshapes.c:1652]() |
| `CheckCollisionLines` | `bool` | Segment–segment intersection [src/rshapes.c:1682]() |

Sources: [src/rshapes.c:1470-1750](), [src/raylib.h:1160-1200]()

---

# Page: Textures and Images

# Textures and Images

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- examples/textures/textures_blend_modes.c
- examples/textures/textures_blend_modes.png
- examples/textures/textures_image_processing.c
- examples/textures/textures_image_rotate.c
- examples/textures/textures_image_rotate.png
- examples/textures/textures_logo_raylib.c
- examples/textures/textures_raw_data.c
- examples/textures/textures_to_image.c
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



This page documents the `rtextures` module: its data types, file format support, the CPU-side `Image` manipulation API, the GPU-side `Texture2D` upload/download API, the `RenderTexture2D` framebuffer API, texture drawing functions, and the `PixelFormat` reference.

The `rtextures` module handles the lifecycle of pixel data, from loading encoded files into RAM as `Image` structures to uploading them into VRAM as `Texture2D` objects for hardware-accelerated rendering.

---

## Module Overview

The `rtextures` module is implemented in [src/rtextures.c]() and its public API is declared in [src/raylib.h](). It is guarded by the `SUPPORT_MODULE_RTEXTURES` flag in [src/config.h]().

The module has a clear two-layer design: `Image` holds pixel data in CPU RAM; `Texture` / `Texture2D` holds an OpenGL texture object in GPU VRAM. Most image editing happens on `Image` values, which are then uploaded to the GPU as a `Texture2D` when needed for rendering.

### Data Flow: Image and Texture Lifecycle

```mermaid
flowchart LR
    file["fileOnDisk"]
    mem["memoryBuffer"]
    img["ImageCPU\n(RAM)"]
    tex["TextureGPU\n(VRAM)"]
    rt["RenderTexture2D\n(FBO)"]
    screen["Screen"]

    file -->|"LoadImage()"| img
    mem -->|"LoadImageFromMemory()"| img
    img -->|"LoadTextureFromImage()"| tex
    file -->|"LoadTexture()"| tex
    tex -->|"LoadImageFromTexture()\nor GetTextureData()"| img
    img -->|"Image* manipulation"| img
    tex -->|"DrawTexture*()"| screen
    rt -->|"BeginTextureMode()"| screen
    tex -->|"SetShapesTexture()"| screen
```

Sources: [src/rtextures.c:61-65](), [src/raylib.h:261-293]()

---

## Core Data Types

### `Image` — CPU pixel data

[src/raylib.h:261-267]()

| Field | Type | Description |
|---|---|---|
| `data` | `void *` | Raw pixel bytes in CPU RAM |
| `width` | `int` | Base width in pixels |
| `height` | `int` | Base height in pixels |
| `mipmaps` | `int` | Mipmap levels stored; 1 for a plain image |
| `format` | `int` | `PixelFormat` enum value |

`Image.data` is a heap allocation owned by the caller. Call `UnloadImage()` to free it. Images with multiple mipmaps pack all levels contiguously in `data`.

Sources: [src/raylib.h:261-267]()

### `Texture` / `Texture2D` / `TextureCubemap` — GPU texture

[src/raylib.h:270-282]()

```c
typedef Texture Texture2D;
typedef Texture TextureCubemap;
```

`Texture2D` and `TextureCubemap` are both aliases for `Texture`. The difference is how they are bound internally by rlgl (`GL_TEXTURE_2D` vs `GL_TEXTURE_CUBE_MAP`).

| Field | Type | Description |
|---|---|---|
| `id` | `unsigned int` | OpenGL texture object ID |
| `width` | `int` | Base width |
| `height` | `int` | Base height |
| `mipmaps` | `int` | Number of mipmap levels |
| `format` | `int` | `PixelFormat` enum value |

Sources: [src/raylib.h:270-282]()

### `RenderTexture` / `RenderTexture2D` — Framebuffer object

[src/raylib.h:285-293]()

```c
typedef RenderTexture RenderTexture2D;
```

| Field | Type | Description |
|---|---|---|
| `id` | `unsigned int` | OpenGL FBO ID |
| `texture` | `Texture` | Color attachment |
| `depth` | `Texture` | Depth attachment |

Sources: [src/raylib.h:285-293]()

### `NPatchInfo` — Nine-patch layout descriptor

[src/raylib.h:295-302]()

Used by `DrawTextureNPatch()` to describe how a texture is divided into a 3×3 (or 1×3 / 3×1) border-preserving patch.

| Field | Description |
|---|---|
| `source` | Source `Rectangle` in the texture atlas |
| `left`, `top`, `right`, `bottom` | Border offsets in pixels |
| `layout` | `NPATCH_NINE_PATCH`, `NPATCH_THREE_PATCH_VERTICAL`, `NPATCH_THREE_PATCH_HORIZONTAL` |

Sources: [src/raylib.h:295-302]()

---

## Pixel Formats

The `PixelFormat` enum is declared in [src/raylib.h:478-508]() and mirrored as `rlPixelFormat` in [src/rlgl.h:452-477](). Support for compressed formats depends on the OpenGL version and extensions available at runtime.

### Uncompressed formats

| Enum Value | Bits/pixel | Description |
|---|---|---|
| `PIXELFORMAT_UNCOMPRESSED_GRAYSCALE` | 8 | Single channel, no alpha |
| `PIXELFORMAT_UNCOMPRESSED_GRAY_ALPHA` | 16 | Grayscale + alpha |
| `PIXELFORMAT_UNCOMPRESSED_R5G6B5` | 16 | RGB, no alpha |
| `PIXELFORMAT_UNCOMPRESSED_R8G8B8` | 24 | RGB |
| `PIXELFORMAT_UNCOMPRESSED_R5G5B5A1` | 16 | RGBA, 1-bit alpha |
| `PIXELFORMAT_UNCOMPRESSED_R4G4B4A4` | 16 | RGBA, 4-bit alpha |
| `PIXELFORMAT_UNCOMPRESSED_R8G8B8A8` | 32 | RGBA (most common) |
| `PIXELFORMAT_UNCOMPRESSED_R32` | 32 | Float single channel |
| `PIXELFORMAT_UNCOMPRESSED_R32G32B32` | 96 | Float RGB |
| `PIXELFORMAT_UNCOMPRESSED_R32G32B32A32` | 128 | Float RGBA |
| `PIXELFORMAT_UNCOMPRESSED_R16` | 16 | Half-float single channel |
| `PIXELFORMAT_UNCOMPRESSED_R16G16B16` | 48 | Half-float RGB |
| `PIXELFORMAT_UNCOMPRESSED_R16G16B16A16` | 64 | Half-float RGBA |

### Compressed formats (GPU-only)

| Enum Value | Platform |
|---|---|
| `PIXELFORMAT_COMPRESSED_DXT1_RGB` | Desktop (DirectX/S3TC) |
| `PIXELFORMAT_COMPRESSED_DXT1_RGBA` | Desktop |
| `PIXELFORMAT_COMPRESSED_DXT3_RGBA` | Desktop |
| `PIXELFORMAT_COMPRESSED_DXT5_RGBA` | Desktop |
| `PIXELFORMAT_COMPRESSED_ETC1_RGB` | Android (ETC1) |
| `PIXELFORMAT_COMPRESSED_ETC2_RGB` | Android/Desktop (ETC2) |
| `PIXELFORMAT_COMPRESSED_ETC2_EAC_RGBA` | Android/Desktop |
| `PIXELFORMAT_COMPRESSED_PVRT_RGB` | iOS (PowerVR) |
| `PIXELFORMAT_COMPRESSED_PVRT_RGBA` | iOS |
| `PIXELFORMAT_COMPRESSED_ASTC_4x4_RGBA` | Mobile/Desktop (ASTC) |
| `PIXELFORMAT_COMPRESSED_ASTC_8x8_RGBA` | Mobile/Desktop |

Compressed format files (DDS, PKM, KTX, PVR, ASTC) are loaded via `src/external/rltexgpu.h` [src/rtextures.c:171](), which reads the raw compressed data and passes it to `rlgl` for GPU upload.

Sources: [src/raylib.h:478-508](), [src/rlgl.h:452-477](), [src/rtextures.c:155-176]()

---

## Image File Format Support

File formats are selected at compile time via flags in [src/config.h]() and processed in [src/rtextures.c]().

### File Format Parsing Pipeline

```mermaid
flowchart TD
    LoadImage["LoadImage()"]

    LoadImage --> stbi["stbi_load_from_file\n(external/stb_image.h)"]
    LoadImage --> rltexgpu["rltexgpu\n(external/rltexgpu.h)"]
    LoadImage --> qoi["qoi\n(external/qoi.h)"]

    stbi --> bmpFormat["BMP\n(SUPPORT_FILEFORMAT_BMP)"]
    stbi --> pngFormat["PNG\n(SUPPORT_FILEFORMAT_PNG)"]
    stbi --> tgaFormat["TGA\n(SUPPORT_FILEFORMAT_TGA)"]
    stbi --> jpgFormat["JPG\n(SUPPORT_FILEFORMAT_JPG)"]
    stbi --> gifFormat["GIF\n(SUPPORT_FILEFORMAT_GIF)"]

    rltexgpu --> ddsFormat["DDS\n(SUPPORT_FILEFORMAT_DDS)"]
    rltexgpu --> ktxFormat["KTX\n(SUPPORT_FILEFORMAT_KTX)"]

    qoi --> qoiFormat["QOI\n(SUPPORT_FILEFORMAT_QOI)"]
```

Sources: [src/rtextures.c:76-202](), [src/config.h:42-44]()

---

## Image API

### Loading and Unloading

| Function | Description |
|---|---|
| `LoadImage(fileName)` | Load from file; format detected by extension |
| `LoadImageRaw(fileName, w, h, fmt, header)` | Load raw pixel data, skip `header` bytes |
| `LoadImageAnim(fileName, *frames)` | Load animated GIF; all frames packed in `data` |
| `LoadImageAnimFromMemory(ext, data, size, *frames)` | Same, from memory buffer |
| `LoadImageFromMemory(fileType, data, size)` | Load from memory; `fileType` is e.g. `".png"` |
| `LoadImageFromTexture(texture)` | Download pixels from GPU texture to CPU `Image` |
| `LoadImageFromScreen()` | Capture the current framebuffer as an `Image` |
| `IsImageReady(image)` | Returns `true` if `image.data != NULL` |
| `UnloadImage(image)` | Frees `image.data` |

`LoadImage` internally calls `LoadFileData()` then dispatches to `LoadImageFromMemory()` [src/rtextures.c:569-583]().

Sources: [src/raylib.h:1203-1225](), [src/rtextures.c:569-583]()

### Manipulation

All manipulation functions operate in-place on an `Image`. The caller passes a pointer: e.g. `ImageRotate(&image, 45)` [examples/textures/textures_image_rotate.c:37]().

| Function | Description |
|---|---|
| `ImageCopy(image)` | Return a deep copy |
| `ImageFormat(&image, newFmt)` | Convert pixel format in-place |
| `ImageResize(&image, w, h)` | Resize using `stb_image_resize2` |
| `ImageResizeNN(&image, w, h)` | Resize nearest-neighbour |
| `ImageMipmaps(&image)` | Generate mipmap chain in `image.data` |
| `ImageDither(&image, r, g, b, a)` | Quantise to given bit depths with dithering |
| `ImageCrop(&image, crop)` | Crop to `Rectangle` |
| `ImageFlipVertical(&image)` | Flip Y axis |
| `ImageFlipHorizontal(&image)` | Flip X axis |
| `ImageRotate(&image, degrees)` | Rotate by arbitrary angle |
| `ImageColorTint(&image, color)` | Multiply each pixel by `color` |
| `ImageColorInvert(&image)` | Invert RGB values |
| `ImageColorGrayscale(&image)` | Convert to grayscale |
| `ImageBlurGaussian(&image, blurSize)` | Apply Gaussian blur |

Sources: [src/raylib.h:1203-1259](), [examples/textures/textures_image_processing.c:127-134]()

### Drawing into an Image

These functions modify `Image.data` on the CPU.

| Function | Description |
|---|---|
| `ImageClearBackground(&dst, color)` | Fill entire image |
| `ImageDrawPixel(&dst, x, y, color)` | Draw single pixel |
| `ImageDrawLine(&dst, x1, y1, x2, y2, color)` | Draw line |
| `ImageDrawCircle(&dst, cx, cy, r, color)` | Filled circle |
| `ImageDrawRectangle(&dst, x, y, w, h, color)` | Filled rectangle |
| `ImageDrawTriangle(&dst, v1, v2, v3, color)` | Filled triangle |
| `ImageDraw(&dst, src, srcRec, dstRec, tint)` | Blit `src` region into `dst` |
| `ImageDrawText(&dst, text, x, y, fontSize, color)` | Draw text using default font |

Sources: [src/raylib.h:1261-1274]()

---

## Texture API

### Loading and Configuration

| Function | Description |
|---|---|
| `LoadTexture(fileName)` | Load image file then upload to GPU; returns `Texture2D` |
| `LoadTextureFromImage(image)` | Upload existing CPU `Image` to GPU |
| `LoadTextureCubemap(image, layout)` | Upload cubemap |
| `LoadRenderTexture(width, height)` | Create an FBO with colour and depth attachments |
| `UpdateTexture(texture, pixels)` | Re-upload entire texture from raw pixel pointer |
| `SetTextureFilter(texture, filter)` | Set filter (POINT, BILINEAR, TRILINEAR, etc.) |
| `SetTextureWrap(texture, wrap)` | Set wrap (REPEAT, CLAMP, MIRROR) |

Sources: [src/raylib.h:1278-1300](), [examples/textures/textures_image_processing.c:139]()

### Drawing Textures

All `DrawTexture*` calls are implemented using `rlgl` render batches.

| Function | Description |
|---|---|
| `DrawTexture` | Draw at integer position |
| `DrawTextureV` | Draw at `Vector2` position |
| `DrawTextureEx` | Draw scaled and rotated |
| `DrawTextureRec` | Draw sub-rectangle from texture |
| `DrawTexturePro` | Full control: source rect, dest rect, pivot, rotation |
| `DrawTextureNPatch` | Nine-patch / three-patch draw |

Sources: [src/raylib.h:1305-1313](), [src/rtextures.c:3523-3532]()

---

## RenderTexture2D

A `RenderTexture2D` wraps an OpenGL Framebuffer Object. Rendering is directed into it with `BeginTextureMode` / `EndTextureMode`.

### Framebuffer Object Creation and Binding Sequence

```mermaid
sequenceDiagram
    participant App
    participant rtextures as "LoadRenderTexture"
    participant rlgl as "rlLoadFramebuffer"
    participant GPU

    App->>rtextures: LoadRenderTexture(width, height)
    rtextures->>rlgl: rlLoadFramebuffer()
    rlgl->>GPU: glGenFramebuffers
    rlgl->>GPU: glGenTextures (color)
    rlgl->>GPU: glGenRenderbuffers (depth)
    GPU-->>rtextures: RenderTexture2D.id, .texture, .depth
    rtextures-->>App: RenderTexture2D

    App->>App: BeginTextureMode(target)
    Note over App,GPU: All drawing goes to FBO
    App->>App: EndTextureMode()

    App->>rtextures: DrawTextureRec(target.texture, ...)
    Note over App,GPU: Sample FBO color attachment as texture
```

Sources: [src/raylib.h:285-293](), [src/rtextures.c:3178-3220]()

---

## Color Utility Functions

| Function | Description |
|---|---|
| `Fade(color, alpha)` | Return `color` with alpha set to `alpha` (0.0–1.0) |
| `ColorToInt(color)` | Pack RGBA into `int` |
| `ColorNormalize(color)` | Convert to `Vector4` (0.0–1.0) |
| `ColorAlphaBlend(dst, src, tint)` | Alpha-blend `src` over `dst` |
| `GetPixelDataSize(w, h, fmt)` | Calculate byte size for a pixel buffer |

Sources: [src/raylib.h:1318-1342](), [examples/textures/textures_raw_data.c:47]()

---

# Page: 3D Models and Camera

# 3D Models and Camera

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- examples/models/models_loading.c
- examples/models/models_loading_gltf.c
- examples/models/models_loading_gltf.png
- examples/models/models_loading_m3d.png
- examples/models/models_loading_vox.c
- examples/models/models_yaw_pitch_roll.c
- examples/models/resources/models/gltf/raylib_logo_3d.glb
- examples/models/resources/models/gltf/robot.blend
- examples/models/resources/models/gltf/robot.glb
- examples/models/resources/models/m3d/seagull.m3d
- examples/models/resources/models/m3d/suzanne.m3d
- src/config.h
- src/raudio.c
- src/raylib.h
- src/raymath.h
- src/rcamera.h
- src/rcore.c
- src/rgestures.h
- src/rlgl.h
- src/rmodels.c
- src/rshapes.c
- src/rtext.c
- src/rtextures.c

</details>



## Purpose and Scope

This document provides technical documentation for raylib's `rmodels` module and associated 3D systems. It covers the API design and implementation details for `LoadModel`/`UnloadModel`, procedural mesh generation, material and shader configuration, skeletal animation, bounding box computations, ray-model collision detection, and 3D/2D camera management via `rcamera.h` and `rcore.c`. 

Sources: [src/raylib.h:14-20](), [src/rmodels.c:1-22](), [src/rcamera.h:3-14]()

---

## Model System Architecture & Data Flow

The raylib 3D model architecture revolves around the `Model` struct, which aggregates geometric mesh data, material assignments, and skeletal transformation hierarchies.

```mermaid
graph TD
    subgraph "Model System Code Entities"
    ModelStruct["Model (src/raylib.h)"] --> |"meshes"| MeshStruct["Mesh (src/raylib.h)"]
    ModelStruct --> |"materials"| MaterialStruct["Material (src/raylib.h)"]
    ModelStruct --> |"bones"| BoneInfoStruct["BoneInfo (src/raylib.h)"]
    MeshStruct --> |"vaoId / vboId"| GLBuffers["OpenGL Vertex Buffers (src/rlgl.h)"]
    MaterialStruct --> |"shader"| ShaderStruct["Shader (src/raylib.h)"]
    MaterialStruct --> |"maps"| MaterialMapStruct["MaterialMap (src/raylib.h)"]
    end
```

Sources: [src/raylib.h:345-418](), [src/rmodels.c:131-142]()

### Core Components

- **`Model`**: Container managing transform matrices, an array of `Mesh` structures, an array of `Material` structures, mesh-to-material mappings (`meshMaterial`), and skeletal hierarchy definitions (`bones`, `bindPose`). [src/raylib.h:405-418]()
- **`Mesh`**: Holds raw vertex arrays (`vertices`, `normals`, `texcoords`, `tangents`, `colors`, `indices`) and GPU binding objects (`vaoId`, `vboId`). It also contains skinning data (`boneIds`, `boneWeights`) when GPU skinning is active. [src/raylib.h:345-369]()
- **`Material`**: Associates a `Shader` with an array of `MaterialMap` structures (up to `MAX_MATERIAL_MAPS`, default 12) handling textures, base colors, and scalar parameters. [src/raylib.h:385-396](), [src/rmodels.c:131-133]()

Sources: [src/raylib.h:345-418](), [src/rmodels.c:131-142]()

---

## Model Loading and File Formats

Raylib integrates multiple single-header loaders inside `src/rmodels.c` to parse model formats without external dynamic dependencies.

| Format | Internal Loader Function | Parsing Library / Backend |
|--------|-------------------------|--------------------------|
| **OBJ** | `LoadOBJ()` [src/rmodels.c:161]() | `tinyobj_loader_c.h` [src/rmodels.c:65]() |
| **glTF** | `LoadGLTF()` [src/rmodels.c:168]() | `cgltf.h` [src/rmodels.c:73]() |
| **IQM** | `LoadIQM()` [src/rmodels.c:164]() | Native parser in `rmodels.c` |
| **VOX** | `LoadVOX()` [src/rmodels.c:87]() | `vox_loader.h` [src/rmodels.c:88]() |
| **M3D** | `LoadM3D()` [src/rmodels.c:97]() | `m3d.h` [src/rmodels.c:97]() |

### Resource Lifecycle Management
- **`LoadModel(const char *fileName)`**: Dispatches to format-specific parsers based on file extension, allocates CPU arrays, uploads vertex buffers to the GPU via `rlgl`, and assigns default materials.
- **`UnloadModel(Model model)`**: Frees mesh data, CPU vertex buffers, material maps, textures, and skeleton bones. Note that `UnloadModel()` does not automatically unload textures shared across multiple models unless explicitly requested.

Sources: [src/rmodels.c:160-178](), [src/rmodels.c:750-810]()

---

## Procedural Mesh Generation & Materials

### Mesh Generation
The `rmodels` module supports parametric shape generation utilizing `par_shapes.h` [src/rmodels.c:100-118](). Functions like `GenMeshCube()`, `GenMeshSphere()`, `GenMeshCylinder()`, `GenMeshHeightmap()`, and `GenMeshCubicmap()` construct vertex and index arrays programmatically and upload them to the GPU.

### Material and Shader Assignment
Materials are configured post-load or via model file definitions:
```c
Model model = LoadModel("resources/model.glb");
Texture2D texture = LoadTexture("resources/texture.png");
model.materials[0].maps[MATERIAL_MAP_DIFFUSE].texture = texture;
```
Custom shaders can be assigned directly to `model.materials[i].shader`, overriding default lighting and transformation pipelines.

Sources: [src/rmodels.c:100-118](), [src/rmodels.c:2585-3367]()

---

## Skeletal Animation System

Raylib supports skeletal animations loaded via IQM, glTF, or M3D formats.

### Data Structures
- **`BoneInfo`**: Defines parent-child skeletal hierarchy names and parent indices. [src/raylib.h:421-427]()
- **`ModelAnimation`**: Contains frame counts, bone definitions, and an array of frame transformation matrices (`framePoses`). [src/raylib.h:421-427]()

### Animation Functions
- **`LoadModelAnimations(const char *fileName, int *animCount)`**: Loads all animation clips embedded in a model file. [src/rmodels.c:1083]()
- **`UpdateModelAnimation(Model model, ModelAnimation anim, int frame)`**: Evaluates transformation matrices for the given frame index and updates the model's skeleton bind poses. [src/rmodels.c:1164]()
- **`IsModelAnimationValid(Model model, ModelAnimation anim)`**: Verifies bone count and hierarchy compatibility between a model and an animation clip. [src/rmodels.c:1270]()

Sources: [src/raylib.h:421-427](), [src/rmodels.c:1083-1286]()

---

## 3D Camera System

```mermaid
graph TD
    subgraph "Rendering and Camera Pipeline"
    Cam["Camera3D (src/raylib.h)"] --> |"passed to"| UpdateCam["UpdateCamera (src/rcamera.h)"]
    UpdateCam --> ViewMat["GetCameraViewMatrix (src/rcamera.h)"]
    UpdateCam --> ProjMat["GetCameraProjectionMatrix (src/rcamera.h)"]
    ViewMat --> Mode3D["BeginMode3D (src/rcore.c)"]
    ProjMat --> Mode3D
    Mode3D --> DrawMod["DrawModel (src/rmodels.c)"]
    DrawMod --> RLGL["rlgl Render Batch (src/rlgl.h)"]
    end
```

Sources: [src/raylib.h:326-342](), [src/rcamera.h:141-158](), [src/rcore.c:3036-3068](), [src/rmodels.c:759]()

### Camera3D Structure
The `Camera3D` (alias `Camera`) struct defines position, target, up vector, field of view (`fovy`), and projection type (`CAMERA_PERSPECTIVE` or `CAMERA_ORTHOGRAPHIC`). [src/raylib.h:326-342]()

### Camera Modes and Control (`rcamera.h`)
`rcamera.h` provides built-in movement and rotation logic supporting multiple interaction modes:
- **`CAMERA_FREE`**: Free-roaming spectator camera. [src/rcamera.h:121]()
- **`CAMERA_FIRST_PERSON`**: First-person walkthrough camera constrained to the horizontal ground plane. [src/rcamera.h:123]()
- **`CAMERA_THIRD_PERSON`**: Orbits around a fixed target distance. [src/rcamera.h:124]()
- **`CAMERA_ORBITAL`**: Continuous rotation around the target. [src/rcamera.h:122]()
- **`CAMERA_CUSTOM`**: User-defined camera control. [src/rcamera.h:120]()

Sources: [src/raylib.h:326-342](), [src/rcamera.h:118-126]()

---

## Collision Detection and Ray Picking

Raylib includes spatial intersection routines for bounding boxes, spheres, and rays.

### Ray Casting Structures
```c
typedef struct Ray {
    Vector3 position;       // Ray position (origin)
    Vector3 direction;      // Ray direction (normalized)
} Ray;

typedef struct RayCollision {
    bool hit;               // Did the ray hit something?
    float distance;         // Distance to nearest hit
    Vector3 point;          // Point of nearest hit
    Vector3 normal;         // Surface normal of hit
} RayCollision;
```
Sources: [src/raylib.h:430-450]()

### Key Collision Functions
- **`GetScreenToWorldRay(Vector2 position, Camera camera)`**: Converts 2D screen coordinates into a 3D ray in world space. [src/rcore.c:3134]()
- **`GetRayCollisionMesh(Ray ray, Mesh mesh, Matrix transform)`**: Tests ray-triangle intersections against mesh geometry. [src/rmodels.c:4023]()
- **`GetRayCollisionModel(Ray ray, Model model)`**: Iterates across all meshes in a model to find the closest ray intersection. [src/rmodels.c:4192]()
- **`GetMeshBoundingBox(Mesh mesh)`**: Computes the Axis-Aligned Bounding Box (AABB) enclosing a mesh. [src/rmodels.c:3423]()
- **`CheckCollisionBoxes(BoundingBox box1, BoundingBox box2)`**: Performs fast AABB-AABB intersection tests. [src/rmodels.c:3677]()

Sources: [src/raylib.h:430-466](), [src/rmodels.c:3423-4218](), [src/rcore.c:3134-3165]()

---

# Page: Audio System

# Audio System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- examples/audio/audio_module_playing.c
- examples/audio/audio_module_playing.png
- examples/audio/audio_music_stream.c
- examples/audio/audio_raw_stream.c
- examples/audio/audio_sound_loading.c
- examples/audio/audio_stream_callback.c
- examples/audio/audio_stream_callback.png
- examples/core/core_input_virtual_controls.c
- examples/core/core_input_virtual_controls.png
- examples/text/text_unicode_ranges.c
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



The Audio System in raylib provides a straightforward interface for loading, managing, and playing audio content. Built on top of the **miniaudio** library (`src/external/miniaudio.h`), it abstracts complex platform-specific audio APIs into a simple C99 interface supporting multiple formats, streaming, and real-time manipulation.

## Audio System Architecture

The audio system is implemented in `src/raudio.c` and follows a layered approach. It manages the hardware device via `miniaudio` and uses several single-header libraries for decoding specific audio formats.

**Audio System Architecture**
```mermaid
flowchart TD
    App["Application Code"] --> RaylibAPI["raylib Audio API (src/raylib.h)"]
    RaylibAPI --> RaudioImpl["raudio.c Implementation"]
    RaudioImpl --> MiniAudio["miniaudio Library"]
    MiniAudio --> PlatformAPI["Platform Audio APIs (WASAPI, ALSA, CoreAudio)"]
    
    subgraph Decoders ["Audio Decoders (src/external)"]
        RaudioImpl --> DrWav["dr_wav.h"]
        RaudioImpl --> StbVorbis["stb_vorbis.h"]
        RaudioImpl --> DrMp3["dr_mp3.h"]
        RaudioImpl --> DrFlac["dr_flac.h"]
        RaudioImpl --> JarXmMod["jar_xm.h / jar_mod.h"]
        RaudioImpl --> Qoa["qoa.h"]
    end
```
Sources: [src/raudio.c:1-70](), [src/raylib.h:18-19](), [src/raudio.c:180-283]()

### Internal Data Management
The system uses a global `AudioData` structure to track the device state and a linked list of `rAudioBuffer` objects for active sounds and streams.

**Internal Data Structures**
```mermaid
classDiagram
    class AudioData {
        +System: {context, device, lock, isReady}
        +Buffer: {first, last, defaultSize}
        +mixedProcessor: rAudioProcessor*
    }
    
    class rAudioBuffer {
        +converter: ma_data_converter
        +callback: AudioCallback
        +processor: rAudioProcessor*
        +volume: float
        +pitch: float
        +pan: float
        +playing: bool
        +paused: bool
        +looping: bool
        +data: unsigned char*
        +next: rAudioBuffer*
    }
    
    AudioData --> rAudioBuffer : "manages active list"
```
Sources: [src/raudio.c:342-407]()

## Audio Data Types

Raylib defines specific structures for different audio use cases, mapping high-level concepts to the internal `AudioStream` engine.

| Type | Description | Code Entity |
| :--- | :--- | :--- |
| **Wave** | Raw PCM data in CPU RAM. Not playable directly. | `struct Wave` [src/raylib.h:450-456]() |
| **AudioStream** | Low-level buffer for raw PCM streaming. | `struct AudioStream` [src/raylib.h:465-471]() |
| **Sound** | A playable instance of a short audio clip (static). | `struct Sound` [src/raylib.h:474-477]() |
| **Music** | A streaming audio instance (dynamic loading). | `struct Music` [src/raylib.h:480-487]() |

**Data Entity Mapping**
```mermaid
flowchart LR
    subgraph CPU_RAM ["System Memory"]
        W["Wave (Raw Data)"]
    end
    
    subgraph Playable ["Playable Entities"]
        S["Sound (Static)"]
        M["Music (Streaming)"]
    end
    
    subgraph Internal ["raudio Internals"]
        AS["AudioStream"]
        RB["rAudioBuffer"]
    end
    
    W -- "LoadSoundFromWave()" --> S
    S --> AS
    M --> AS
    AS --> RB
```
Sources: [src/raylib.h:450-487](), [src/raudio.c:1344-1358]()

## Audio Device Management

Initialization and closure are mandatory to prepare the `miniaudio` context and hardware output.

- `InitAudioDevice()`: Initializes the audio device and context. It sets up the internal `AudioData` structure and starts the playback thread [src/raudio.c:458-508]().
- `CloseAudioDevice()`: Stops the audio thread, unloads the context, and frees internal buffers [src/raudio.c:511-536]().
- `SetMasterVolume(float volume)`: Controls the global output gain [src/raudio.c:550-557]().

Sources: [src/raudio.c:458-557]()

## Loading and Playback

### Sound Management
Sounds are loaded entirely into memory. They are ideal for repeated effects (explosions, UI clicks).
- `LoadSound()`: Loads a sound from a file path [src/raudio.c:1320-1342]().
- `PlaySound()`: Adds the sound's buffer to the active mixing list [src/raudio.c:1507-1514]().
- `StopSound()`: Resets the playback position and removes it from the mixer [src/raudio.c:1527-1534]().

### Music Streaming
Music tracks are streamed in chunks, significantly reducing RAM usage for long files.
- `LoadMusicStream()`: Initializes the decoder context (e.g., `dr_mp3` or `stb_vorbis`) [src/raudio.c:1745-1845]().
- `UpdateMusicStream()`: **Critical**: This must be called in the main loop to refill the streaming buffers from the file [src/raudio.c:1917-1996]().
- `PlayMusicStream()`: Starts the streaming process [src/raudio.c:1882-1889]().

### Raw AudioStream
For procedural audio (synths, VOIP), `AudioStream` allows direct PCM data updates as demonstrated in `examples/audio/audio_raw_stream.c` [examples/audio/audio_raw_stream.c:43-46]().
- `LoadAudioStream()`: Creates a raw stream with specific sample rate and bit depth [src/raudio.c:2478-2503]().
- `UpdateAudioStream()`: Uploads new PCM data to the internal buffer for the next mixing cycle [src/raudio.c:2528-2542]().

Sources: [src/raudio.c:1320-2542](), [examples/audio/audio_raw_stream.c:40-105]()

## Audio Manipulation

### Volume, Pitch, and Pan
Raylib provides per-instance control over audio properties. These values are applied during the mixing process in the internal device callbacks.

- **Volume**: Linear gain (0.0 to 1.0+) [src/raudio.c:2264-2281]().
- **Pitch**: Changes the playback speed via the `ma_data_converter` [src/raudio.c:2283-2300]().
- **Pan**: Adjusts the balance between left and right channels (-1.0 to 1.0) [src/raudio.c:2302-2319]().

### 3D Positional Audio
Spatial audio is achieved by manually calculating **Volume** (attenuation) and **Pan** based on the distance and angle between a `Camera` (listener) and a source position.

**Positional Logic Example**
```c
// Calculate direction and distance
Vector3 direction = Vector3Subtract(sourcePos, camera.position);
float distance = Vector3Length(direction);
// Calculate Pan based on listener's Right vector
float pan = Vector3DotProduct(Vector3Normalize(direction), listenerRight);
SetSoundPan(sound, pan);
SetSoundVolume(sound, 1.0f/(1.0f + distance));
```
Sources: [src/raudio.c:2264-2319]()

## Audio Formats Support

Support is determined by `config.h` flags and internal decoders.

| Format | Decoder | Config Flag |
| :--- | :--- | :--- |
| **WAV** | `dr_wav.h` | `SUPPORT_FILEFORMAT_WAV` [src/raudio.c:21] |
| **OGG** | `stb_vorbis.h` | `SUPPORT_FILEFORMAT_OGG` [src/raudio.c:22] |
| **MP3** | `dr_mp3.h` | `SUPPORT_FILEFORMAT_MP3` [src/raudio.c:23] |
| **FLAC** | `dr_flac.h` | `SUPPORT_FILEFORMAT_FLAC` [src/raudio.c:25] |
| **XM/MOD** | `jar_xm.h / jar_mod.h` | `SUPPORT_FILEFORMAT_XM` / `MOD` [src/raudio.c:26-27] |
| **QOA** | `qoa.h` | `SUPPORT_FILEFORMAT_QOA` [src/raudio.c:24] |

Sources: [src/raudio.c:207-283](), [src/config.h:301-330]()

## Implementation Details

### The Mixing Thread
The audio device is initialized in `InitAudioDevice()` using `ma_device_init()`. Miniaudio creates a high-priority system thread that periodically calls a raylib internal callback. This callback iterates through the active buffer linked list, converting and mixing all active `rAudioBuffer` instances into the final hardware output buffer.

Sources: [src/raudio.c:368-508]()

### Thread Safety
Since the mixing thread and the main game thread both access the active buffers, raylib uses a mutex lock managed via `ma_mutex_lock(&AUDIO.System.lock)` before adding, removing, or modifying any active audio stream.

Sources: [src/raudio.c:383-389](), [src/raudio.c:495-501]()

---

# Page: Input Handling

# Input Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- examples/core/core_custom_logging.c
- examples/core/core_custom_logging.png
- examples/core/core_input_gamepad.c
- examples/core/core_input_gestures.c
- examples/core/core_input_mouse.c
- examples/core/core_input_multitouch.c
- examples/core/core_input_multitouch.png
- examples/shapes/shapes_logo_raylib_anim.c
- examples/shapes/shapes_rectangle_advanced.c
- examples/shapes/shapes_rectangle_advanced.png
- examples/shapes/shapes_rectangle_scaling.c
- examples/text/text_writing_anim.c
- examples/textures/textures_particles_blending.c
- examples/textures/textures_particles_blending.png
- examples/textures/textures_srcrec_dstrec.c
- projects/VS2022/examples/core_input_virtual_controls.vcxproj
- projects/VS2022/examples/shapes_rectangle_advanced.vcxproj
- src/rcamera.h
- src/rgestures.h

</details>



This page documents the input API for raylib: how input state is stored, how it is updated each frame, and the full set of functions available for keyboard, mouse, touch, gamepad, and gesture input. For the platform backends that actually deliver raw events to this system, see [Platform Abstraction Layer](#2.2). For camera update modes that consume input internally, see [3D Models and Camera](#4.4).

---

## Architecture Overview

All input state lives in a single global `CoreData` struct named `CORE`, defined in `src/rcore.c` [src/rcore.c:388-393](). The `Input` field of that struct holds four sub-structs: `Keyboard`, `Mouse`, `Touch`, and `Gamepad` [src/rcore.c:327-381]().

**Input State Flow**

```mermaid
flowchart TD
    P["Platform backend\n(GLFW/SDL/RGFW/DRM/Android/Web)"]
    Poll["PollInputEvents()"]
    CORE_Input["CORE.Input\n(CoreData.Input)"]
    KBsub["Keyboard sub-struct\ncurrentKeyState[512]\npreviousKeyState[512]\nkeyPressedQueue[16]\ncharPressedQueue[16]"]
    MBsub["Mouse sub-struct\ncurrentButtonState[8]\ncurrentPosition\ncurrentWheelMove"]
    Tsub["Touch sub-struct\nposition[8]\ncurrentTouchState[8]"]
    GPsub["Gamepad sub-struct\ncurrentButtonState[4][32]\naxisState[4][8]"]
    GestureSys["rgestures.h\nProcessGestureEvent()\nUpdateGestures()"]
    PublicAPI["Public API\nIsKeyPressed / IsKeyDown / IsKeyReleased\nGetMousePosition / GetMouseWheelMove\nGetGamepadAxisMovement\nGetTouchPosition\nIsGestureDetected"]

    P -->|"callbacks / event loop"| Poll
    Poll --> CORE_Input
    CORE_Input --> KBsub
    CORE_Input --> MBsub
    CORE_Input --> Tsub
    CORE_Input --> GPsub
    MBsub -->|"if SUPPORT_MOUSE_GESTURES"| GestureSys
    Tsub --> GestureSys
    KBsub --> PublicAPI
    MBsub --> PublicAPI
    Tsub --> PublicAPI
    GPsub --> PublicAPI
    GestureSys --> PublicAPI
```

Sources: [src/rcore.c:297-393](), [src/config.h:67-78]()

---

## Internal State Structure

The `CoreData.Input` nested struct is the central store for all input. It holds two frames of state for every input type so that transitions (pressed/released) can be detected by comparing frames.

**CoreData.Input Sub-Structures**

```mermaid
classDiagram
    class "CoreData_Input" {
        +Keyboard Keyboard
        +Mouse Mouse
        +Touch Touch
        +Gamepad Gamepad
    }
    class "Keyboard" {
        +int exitKey
        +char currentKeyState[MAX_KEYBOARD_KEYS]
        +char previousKeyState[MAX_KEYBOARD_KEYS]
        +char keyRepeatInFrame[MAX_KEYBOARD_KEYS]
        +int keyPressedQueue[MAX_KEY_PRESSED_QUEUE]
        +int keyPressedQueueCount
        +int charPressedQueue[MAX_CHAR_PRESSED_QUEUE]
        +int charPressedQueueCount
    }
    class "Mouse" {
        +Vector2 offset
        +Vector2 scale
        +Vector2 currentPosition
        +Vector2 previousPosition
        +Vector2 lockedPosition
        +int cursor
        +bool cursorHidden
        +bool cursorLocked
        +bool cursorOnScreen
        +char currentButtonState[MAX_MOUSE_BUTTONS]
        +char previousButtonState[MAX_MOUSE_BUTTONS]
        +Vector2 currentWheelMove
        +Vector2 previousWheelMove
    }
    class "Touch" {
        +int pointCount
        +int pointId[MAX_TOUCH_POINTS]
        +Vector2 position[MAX_TOUCH_POINTS]
        +Vector2 previousPosition[MAX_TOUCH_POINTS]
        +char currentTouchState[MAX_TOUCH_POINTS]
        +char previousTouchState[MAX_TOUCH_POINTS]
    }
    class "Gamepad" {
        +int lastButtonPressed
        +int axisCount[MAX_GAMEPADS]
        +bool ready[MAX_GAMEPADS]
        +char name[MAX_GAMEPADS][MAX_GAMEPAD_NAME_LENGTH]
        +char currentButtonState[MAX_GAMEPADS][MAX_GAMEPAD_BUTTONS]
        +char previousButtonState[MAX_GAMEPADS][MAX_GAMEPAD_BUTTONS]
        +float axisState[MAX_GAMEPADS][MAX_GAMEPAD_AXES]
    }
    "CoreData_Input" --> "Keyboard"
    "CoreData_Input" --> "Mouse"
    "CoreData_Input" --> "Touch"
    "CoreData_Input" --> "Gamepad"
```

Sources: [src/rcore.c:327-381]()

### Capacity Limits

These limits are set in `src/config.h` (or as defaults in `rcore.c`) and mirror the array sizes in the struct:

| Constant | Value | Purpose |
|---|---|---|
| `MAX_KEYBOARD_KEYS` | 512 | Size of key state arrays [src/config.h:135]() |
| `MAX_MOUSE_BUTTONS` | 8 | Size of mouse button state arrays [src/config.h:136]() |
| `MAX_GAMEPADS` | 4 | Maximum simultaneous gamepads [src/config.h:137]() |
| `MAX_GAMEPAD_AXES` | 8 | Axes per gamepad [src/config.h:138]() |
| `MAX_GAMEPAD_BUTTONS` | 32 | Buttons per gamepad [src/config.h:139]() |
| `MAX_GAMEPAD_VIBRATION_TIME` | 2.0f | Max vibration duration (seconds) [src/config.h:140]() |
| `MAX_TOUCH_POINTS` | 10 | Maximum simultaneous touch points [src/config.h:141]() |
| `MAX_KEY_PRESSED_QUEUE` | 16 | Key code queue depth [src/config.h:142]() |
| `MAX_CHAR_PRESSED_QUEUE` | 16 | Unicode character queue depth [src/config.h:143]() |

Sources: [src/config.h:132-145]()

---

## Key and Button State Model

All binary inputs use a two-frame comparison model. The current and previous frame state arrays are both `char` arrays where `1` = active and `0` = inactive [src/rcore.c:331-332]().

**State Transition Logic**

```mermaid
stateDiagram-v2
    [*] --> UP
    UP --> PRESSED : "currentState=1, previousState=0"
    PRESSED --> DOWN : "next frame: currentState=1, previousState=1"
    DOWN --> RELEASED : "currentState=0, previousState=1"
    RELEASED --> UP : "next frame: currentState=0, previousState=0"
```

| API Function Pattern | Condition |
|---|---|
| `IsKeyPressed(key)` | `currentKeyState[key] == 1` AND `previousKeyState[key] == 0` |
| `IsKeyDown(key)` | `currentKeyState[key] == 1` |
| `IsKeyReleased(key)` | `currentKeyState[key] == 0` AND `previousKeyState[key] == 1` |
| `IsKeyUp(key)` | `currentKeyState[key] == 0` |

Sources: [src/rcore.c:327-345]()

---

## Keyboard Input

### Key Codes

Key values are defined in the `KeyboardKey` enum in `src/raylib.h` [src/raylib.h:584-701](). Key codes map to US keyboard layout values; `GetKeyPressed()` should be used to handle alternative layouts.

Key groups in `KeyboardKey`:

| Group | Example Values |
|---|---|
| Alphanumeric | `KEY_A`…`KEY_Z`, `KEY_ZERO`…`KEY_NINE` |
| Function keys | `KEY_F1`…`KEY_F12` |
| Navigation | `KEY_UP`, `KEY_DOWN`, `KEY_LEFT`, `KEY_RIGHT` |
| Modifiers | `KEY_LEFT_SHIFT`, `KEY_LEFT_CONTROL`, `KEY_LEFT_ALT` |
| Keypad | `KEY_KP_0`…`KEY_KP_9` |
| Special | `KEY_ESCAPE`, `KEY_ENTER`, `KEY_BACKSPACE` |

Sources: [src/raylib.h:584-701]()

### Keyboard API Functions

| Function | Return | Description |
|---|---|---|
| `IsKeyPressed(int key)` | `bool` | True on the frame the key was first pressed |
| `IsKeyPressedRepeat(int key)` | `bool` | True on press and on OS key-repeat events |
| `IsKeyDown(int key)` | `bool` | True while the key is held |
| `IsKeyReleased(int key)` | `bool` | True on the frame the key was released |
| `IsKeyUp(int key)` | `bool` | True while the key is not held |
| `GetKeyPressed()` | `int` | Dequeues the next keycode from `keyPressedQueue` |
| `GetCharPressed()` | `int` | Dequeues the next Unicode codepoint from `charPressedQueue` |
| `SetExitKey(int key)` | `void` | Sets the key that triggers window close (default: `KEY_ESCAPE`) |

Sources: [src/raylib.h:1168-1177]()

---

## Mouse Input

### Mouse Button Codes

`MouseButton` enum values [src/raylib.h:703-717]():

| Value | Integer | Description |
|---|---|---|
| `MOUSE_BUTTON_LEFT` | 0 | Left mouse button |
| `MOUSE_BUTTON_RIGHT` | 1 | Right mouse button |
| `MOUSE_BUTTON_MIDDLE` | 2 | Middle button / scroll wheel press |

Sources: [src/raylib.h:703-717]()

### Mouse API Functions

| Function | Return | Description |
|---|---|---|
| `IsMouseButtonPressed(int button)` | `bool` | True on the frame the button was first pressed |
| `IsMouseButtonDown(int button)` | `bool` | True while the button is held |
| `IsMouseButtonReleased(int button)` | `bool` | True on the frame the button was released |
| `GetMousePosition()` | `Vector2` | Current mouse position as `Vector2` |
| `GetMouseDelta()` | `Vector2` | Delta between current and previous position |
| `GetMouseWheelMove()` | `float` | Scroll wheel delta (Y axis) |
| `GetMouseWheelMoveV()` | `Vector2` | Scroll wheel delta (X and Y) |

Sources: [src/raylib.h:1179-1200](), [examples/core/core_input_mouse.c:47-55]()

---

## Gamepad Input

Up to `MAX_GAMEPADS` (4) gamepads are tracked simultaneously [src/config.h:137]().

### Gamepad API Functions

| Function | Return | Description |
|---|---|---|
| `IsGamepadAvailable(int gamepad)` | `bool` | Whether the gamepad is connected |
| `GetGamepadName(int gamepad)` | `const char *` | Platform/driver name string |
| `IsGamepadButtonPressed(int gamepad, int button)` | `bool` | True on the frame the button was first pressed |
| `GetGamepadAxisMovement(int gamepad, int axis)` | `float` | Current value of the specified axis |
| `SetGamepadVibration(int gp, float left, float right, float duration)` | `void` | Trigger haptic feedback |

Sources: [src/raylib.h:1202-1215](), [examples/core/core_input_gamepad.c:72]()

---

## Gesture Detection

Gesture detection is implemented in `src/rgestures.h` and compiled into `rcore.c` when `SUPPORT_GESTURES_SYSTEM` is defined [src/rcore.c:130-133]().

### Gesture Types

Gestures are bit-flag values defined in the `Gesture` enum [src/rgestures.h:82-95]():

| Value | Integer | Description |
|---|---|---|
| `GESTURE_TAP` | 1 | Brief touch and lift |
| `GESTURE_DOUBLETAP` | 2 | Two rapid taps |
| `GESTURE_HOLD` | 4 | Touch held without movement |
| `GESTURE_DRAG` | 8 | Single-finger drag |
| `GESTURE_PINCH_IN` | 256 | Two-finger pinch inward |

Sources: [src/rgestures.h:82-95]()

### Gesture API Functions

| Function | Return | Description |
|---|---|---|
| `SetGesturesEnabled(unsigned int flags)` | `void` | Enable only specified gesture types |
| `IsGestureDetected(int gesture)` | `bool` | True if specified gesture is active |
| `GetGestureDetected()` | `int` | Returns current active gesture |
| `GetGestureHoldDuration()` | `float` | Duration of `GESTURE_HOLD` |

Sources: [src/rgestures.h:125-138]()

---

## Configuration Flags

These flags in `src/config.h` control input system compilation:

| Flag | Default | Effect |
|---|---|---|
| `SUPPORT_GESTURES_SYSTEM` | 1 | Compiles gesture detection [src/config.h:67-70]() |
| `SUPPORT_MOUSE_GESTURES` | 1 | Routes mouse events through gesture system [src/config.h:75-78]() |
| `SUPPORT_AUTOMATION_EVENTS` | 1 | Enables input recording and playback [src/config.h:107-109]() |

Sources: [src/config.h:56-125]()

---

# Page: External Dependencies

# External Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- examples/textures/textures_image_generation.c
- src/external/cgltf.h
- src/external/dr_flac.h
- src/external/dr_mp3.h
- src/external/dr_wav.h
- src/external/miniaudio.h
- src/external/stb_image.h
- src/external/stb_image_write.h
- src/external/stb_perlin.h
- src/external/stb_rect_pack.h
- src/external/stb_truetype.h
- src/external/stb_vorbis.c

</details>



This page documents the third-party libraries that raylib incorporates and their organization within the codebase. Raylib follows a distinctive design philosophy of bundling all required dependencies within the library itself, eliminating the need for users to separately install or manage external libraries.

## Philosophy and Approach

Raylib's approach to dependencies is guided by the following principles:

- **Self-contained**: All dependencies are included within raylib itself.
- **Minimal overhead**: Dependencies are primarily single-header C libraries to maintain raylib's lightweight nature.
- **Transparency**: Users can see exactly which libraries are used and how they're integrated in `src/external/`.
- **Configurability**: Most dependencies can be enabled/disabled through configuration flags in `config.h`.

The library separates dependencies into categories based on functionality: audio, images/textures, models, and utility.

Sources: [src/raylib.h:29-58]()

## Bundled Library Overview

All dependencies are physically located in `src/external/`. The table below lists the primary libraries, their purpose, and their licenses.

| File | Used By | Purpose | License |
|------|---------|---------|---------|
| `miniaudio.h` | `raudio.c` | Audio device backend + high-level engine | Public domain / MIT-0 |
| `dr_wav.h` | `raudio.c` | WAV decoding | Public domain / MIT-0 |
| `dr_flac.h` | `raudio.c` | FLAC decoding | Public domain / MIT-0 |
| `dr_mp3.h` | `raudio.c` | MP3 decoding | Public domain / MIT-0 |
| `stb_vorbis.c` | `raudio.c` | Ogg Vorbis decoding | Public domain |
| `jar_xm.h` | `raudio.c` | XM tracker module playback | WTFPL |
| `jar_mod.h` | `raudio.c` | MOD tracker module playback | WTFPL |
| `qoa.h` | `raudio.c` | QOA lossy audio codec | MIT |
| `stb_image.h` | `rtextures.c` | Image loading (PNG, JPEG, BMP, TGA, …) | Public domain |
| `stb_image_write.h` | `rtextures.c` | Image writing (PNG, BMP, TGA, JPEG) | Public domain |
| `stb_image_resize2.h` | `rtextures.c` | Image resampling | Public domain |
| `stb_perlin.h` | `rtextures.c` | Perlin noise generation | Public domain |
| `rltexgpu.h` | `rtextures.c` | GPU-compressed textures | zlib/libpng |
| `stb_truetype.h` | `rtext.c` | TrueType/OpenType font rasterization | Public domain |
| `stb_rect_pack.h` | `rtext.c` | Rectangle bin-packing for font atlases | Public domain |
| `cgltf.h` | `rmodels.c` | glTF 2.0 parsing | MIT |
| `tinyobj_loader_c.h` | `rmodels.c` | Wavefront OBJ / MTL parsing | MIT |
| `sinfl.h` | `rcore.c` | Deflate (RFC 1951) decompression | MIT / Public domain |
| `sdefl.h` | `rcore.c` | Deflate (RFC 1951) compression | MIT / Public domain |
| `rprand.h` | `rcore.c` | Pseudo-random number generation | MIT |

### Mapping from Libraries to Modules

The diagram below maps each `src/external/` file to its consuming raylib module:

```mermaid
flowchart LR
    subgraph "src/external/ - Audio"
        miniaudio["miniaudio.h"]
        dr_wav["dr_wav.h"]
        dr_flac["dr_flac.h"]
        dr_mp3["dr_mp3.h"]
        stb_vorbis["stb_vorbis.c"]
        jar_xm["jar_xm.h"]
        jar_mod["jar_mod.h"]
        qoa["qoa.h"]
    end

    subgraph "src/external/ - Image/Font"
        stb_image["stb_image.h"]
        stb_image_write["stb_image_write.h"]
        stb_image_resize2["stb_image_resize2.h"]
        stb_perlin["stb_perlin.h"]
        rltexgpu["rltexgpu.h"]
        stb_truetype["stb_truetype.h"]
        stb_rect_pack["stb_rect_pack.h"]
    end

    subgraph "src/external/ - Model"
        cgltf["cgltf.h"]
        tinyobj["tinyobj_loader_c.h"]
    end

    subgraph "src/external/ - Utility"
        sinfl["sinfl.h"]
        sdefl["sdefl.h"]
        rprand["rprand.h"]
    end

    raudio["src/raudio.c"]
    rtextures["src/rtextures.c"]
    rtext["src/rtext.c"]
    rmodels["src/rmodels.c"]
    rcore["src/rcore.c"]

    miniaudio & dr_wav & dr_flac & dr_mp3 & stb_vorbis & jar_xm & jar_mod & qoa --> raudio
    stb_image & stb_image_write & stb_image_resize2 & stb_perlin & rltexgpu --> rtextures
    stb_truetype & stb_rect_pack --> rtext
    cgltf & tinyobj --> rmodels
    sinfl & sdefl & rprand --> rcore
```

Sources: [src/external/miniaudio.h:1-10](), [src/external/dr_wav.h:1-10](), [src/external/dr_flac.h:1-10](), [src/external/dr_mp3.h:1-10](), [src/external/stb_vorbis.c:1-10](), [src/external/jar_xm.h:1-15](), [src/external/jar_mod.h:1-15](), [src/external/qoa.h:1-10](), [src/external/stb_image.h:1-10](), [src/external/stb_image_write.h:1-10](), [src/external/stb_image_resize2.h:1-10](), [src/external/stb_perlin.h:1-10](), [src/external/stb_truetype.h:1-10](), [src/external/stb_rect_pack.h:1-10](), [src/external/cgltf.h:1-10](), [src/external/tinyobj_loader_c.h:1-10]()

## Sub-Topic Detail Pages

Raylib's dependencies are grouped by functional area. For deep technical details on each group, refer to the following child pages:

- **[Audio Libraries](#5.1)** — Detail the bundled audio dependencies: `miniaudio`, `dr_wav`/`dr_flac`/`dr_mp3`, `stb_vorbis`, `jar_xm`, `jar_mod`, `qoa`/`qoaplay`.
- **[Image and Model Libraries](#5.2)** — Detail the bundled image/model dependencies: `stb_image`, `stb_image_write`, `stb_image_resize2`, `stb_truetype`, `stb_rect_pack`, `rltexgpu.h`, `cgltf`, `tinyobj_loader_c`, `vox_loader`, `m3d.h`, `par_shapes`, `qoi.h`.
- **[Windowing Libraries](#5.3)** — Document GLFW (bundled as `rglfw.c` with full source in `src/external/glfw/`) and RGFW, including Wayland/X11/Cocoa/Win32 support and the interface each presents to `rcore`.
- **[Compression and Misc Libraries](#5.4)** — Document `sinfl`/`sdefl`, `rprand`, `stb_perlin`, `glad`/`glad_gles2`, `dirent.h`, `win32_clipboard.h`, and `fix_win32_compatibility.h`.

## Dependency Integration Mechanism

All libraries in `src/external/` follow a standard three-step pattern when consumed by a raylib module:

1. **Feature gate**: The inclusion is wrapped in a `#if defined(SUPPORT_FILEFORMAT_*)` block driven by `config.h`.
2. **Memory redirection**: The library's allocator macros are redefined to raylib's internal macros (e.g., `RL_MALLOC`) before inclusion.
3. **Implementation trigger**: A specific `LIBRARY_IMPLEMENTATION` macro is defined immediately before the `#include` to compile function bodies.

### Memory Redirection Flow

Raylib ensures all third-party libraries use its memory management layer by mapping their specific allocator macros to raylib's internal `RL_MALLOC`, `RL_FREE`, etc.

```mermaid
flowchart LR
    subgraph "Dependency Allocator Macros"
        STBI_MALLOC["STBI_MALLOC"]
        DRWAV_MALLOC["DRWAV_MALLOC"]
        CGLTF_MALLOC["CGLTF_MALLOC"]
        TINYOBJ_MALLOC["TINYOBJ_MALLOC"]
        JARXM_MALLOC["JARXM_MALLOC"]
    end

    subgraph "Raylib Memory Layer"
        RL_MALLOC["RL_MALLOC"]
        RL_FREE["RL_FREE"]
    end

    subgraph "C Standard Library"
        malloc_fn["malloc / free"]
    end

    STBI_MALLOC & DRWAV_MALLOC & CGLTF_MALLOC & TINYOBJ_MALLOC & JARXM_MALLOC --> RL_MALLOC
    RL_MALLOC --> malloc_fn
```

Sources: [src/external/stb_image.h:16-17](), [src/external/tinyobj_loader_c.h:115-130](), [src/external/jar_xm.h:66-71](), [src/external/jar_mod.h:85-90](), [src/external/dr_wav.h:190-220]()

### Single-Header Inclusion Pattern

The standard way a dependency is included in a `.c` file:

```c
// Example: Including stb_image in rtextures.c
#define STBI_MALLOC RL_MALLOC
#define STBI_FREE RL_FREE
#define STB_IMAGE_IMPLEMENTATION
#include "external/stb_image.h"
```

Sources: [src/external/stb_image.h:5-13](), [src/external/dr_wav.h:13-18](), [src/external/jar_xm.h:27-30](), [src/external/cgltf.h:10-15]()

## Runtime Interaction

The diagram below shows the call paths from public API functions down to specific library functions at runtime:

```mermaid
sequenceDiagram
    participant App as "Application"
    participant rtextures as "rtextures.c"
    participant raudio as "raudio.c"
    participant stbi as "stb_image.h"
    participant ma as "miniaudio.h"

    App->>rtextures: "LoadImage(fileName)"
    rtextures->>stbi: "stbi_load(fileName, ...)"
    stbi-->>rtextures: "unsigned char* pixels"
    rtextures-->>App: "Image struct"

    App->>raudio: "InitAudioDevice()"
    raudio->>ma: "ma_device_init(...)"
    ma-->>raudio: "MA_SUCCESS"
    raudio-->>App: "void"
```

Sources: [src/external/stb_image.h:140-147](), [src/external/miniaudio.h:59-88](), [src/external/dr_wav.h:23-34](), [src/external/jar_xm.h:40-50]()

---

# Page: Audio Libraries

# Audio Libraries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- examples/textures/textures_image_generation.c
- src/external/cgltf.h
- src/external/dr_flac.h
- src/external/dr_mp3.h
- src/external/dr_wav.h
- src/external/jar_mod.h
- src/external/jar_xm.h
- src/external/miniaudio.h
- src/external/qoa.h
- src/external/qoaplay.c
- src/external/stb_image.h
- src/external/stb_image_write.h
- src/external/stb_perlin.h
- src/external/stb_rect_pack.h
- src/external/stb_truetype.h
- src/external/stb_vorbis.c
- src/external/tinyobj_loader_c.h

</details>



This page documents the bundled third-party audio libraries located in `src/external/` that underpin raylib's audio system. These libraries are compiled directly into raylib — no system-level audio decoding packages are required. For documentation of the public raylib audio API (`InitAudioDevice`, `LoadSound`, `LoadMusicStream`, etc.), see [4.5](). For the build configuration that controls which formats are compiled in, see [3]().

---

## Overview

Raylib's `raudio` module provides its entire audio capability through a small stack of single-header libraries. The lowest layer is **miniaudio**, which manages the audio hardware device and drives the mixing callback. Above it, a set of format-specific decoders supply miniaudio with decoded PCM data for each file type that raylib supports.

**Audio stack diagram**

```mermaid
graph TD
    raylibAPI["raylib public API\n(InitAudioDevice, LoadSound, PlayMusicStream...)"]
    raudio["src/raudio.c"]
    ma["src/external/miniaudio.h\n(device init, mixing engine, resource manager)"]
    decoders["Format Decoders"]
    dr_wav["src/external/dr_wav.h\n(.wav)"]
    dr_flac["src/external/dr_flac.h\n(.flac)"]
    dr_mp3["src/external/dr_mp3.h\n(.mp3)"]
    stb_vorbis["src/external/stb_vorbis.c\n(.ogg)"]
    jar_xm["src/external/jar_xm.h\n(.xm)"]
    jar_mod["src/external/jar_mod.h\n(.mod)"]
    qoa["src/external/qoa.h\n(.qoa)"]
    platform["OS Audio Backends\n(WASAPI, CoreAudio, ALSA, AAudio, WebAudio...)"]

    raylibAPI --> raudio
    raudio --> ma
    ma --> decoders
    decoders --> dr_wav
    decoders --> dr_flac
    decoders --> dr_mp3
    decoders --> stb_vorbis
    decoders --> jar_xm
    decoders --> jar_mod
    decoders --> qoa
    ma --> platform
```

Sources: [src/external/miniaudio.h:1-50](), [src/external/dr_wav.h:1-10](), [src/external/dr_flac.h:1-10](), [src/external/dr_mp3.h:1-10](), [src/external/stb_vorbis.c:1-10](), [src/external/jar_xm.h:1-60](), [src/external/jar_mod.h:1-80](), [src/external/qoa.h:1-10]()

---

## Library Summary

| Library | File | Format(s) | Role |
|---|---|---|---|
| miniaudio | `src/external/miniaudio.h` | — | Device backend, mixing engine, resource manager |
| dr_wav | `src/external/dr_wav.h` | `.wav` | Decode/encode WAV PCM data |
| dr_flac | `src/external/dr_flac.h` | `.flac` | Decode FLAC lossless audio |
| dr_mp3 | `src/external/dr_mp3.h` | `.mp3` | Decode MPEG Layer 3 audio |
| stb_vorbis | `src/external/stb_vorbis.c` | `.ogg` | Decode Ogg Vorbis audio |
| jar_xm | `src/external/jar_xm.h` | `.xm` | Synthesize XM tracker modules |
| jar_mod | `src/external/jar_mod.h` | `.mod` | Synthesize MOD tracker modules |
| qoa | `src/external/qoa.h` | `.qoa` | Decode/encode Quite OK Audio |

Sources: [src/external/miniaudio.h:1-10](), [src/external/dr_wav.h:1-10](), [src/external/dr_flac.h:1-10](), [src/external/dr_mp3.h:1-10](), [src/external/stb_vorbis.c:1-10](), [src/external/jar_xm.h:1-30](), [src/external/jar_mod.h:1-50](), [src/external/qoa.h:1-10]()

---

## miniaudio

**File:** `src/external/miniaudio.h`  
**Version:** v0.11.25  
**License:** Public domain or MIT-0

miniaudio is the foundation of the entire audio system. It provides two distinct API tiers:

### Low-Level API

The low-level API wraps a physical audio device as a `ma_device`. An application supplies a data callback (`dataCallback`) that miniaudio calls whenever it needs audio frames. Device initialization follows a config/init pattern:

- `ma_device_config_init(ma_device_type_playback)` → populate a `ma_device_config` [src/external/miniaudio.h:69-74]()
- `ma_device_init(NULL, &config, &device)` → open device [src/external/miniaudio.h:76-79]()
- `ma_device_start(&device)` / `ma_device_stop(&device)` → control playback [src/external/miniaudio.h:81]()
- `ma_device_uninit(&device)` → release device [src/external/miniaudio.h:85]()

Sample formats supported by the device layer:

| Symbol | Description | Range |
|---|---|---|
| `ma_format_f32` | 32-bit float | [-1, 1] |
| `ma_format_s16` | 16-bit signed integer | [-32768, 32767] |
| `ma_format_s24` | 24-bit signed integer (tightly packed) | [-8388608, 8388607] |
| `ma_format_s32` | 32-bit signed integer | [-2147483648, 2147483647] |
| `ma_format_u8` | 8-bit unsigned integer | [0, 255] |

[src/external/miniaudio.h:110-127]()

### High-Level API

The high-level API consists of components that raylib uses for `Sound` and `Music` objects:

1. **`ma_resource_manager`** — loads and reference-counts audio files; supports both fully-in-memory and streaming modes.
2. **`ma_node_graph`** — a node-based mixing graph for chaining effects and mixing sound groups.
3. **`ma_engine`** — wraps both into a single interface.

The `ma_sound` object represents a single instance of a playing sound and exposes control functions like `ma_sound_start`, `ma_sound_stop`, `ma_sound_set_volume`, and `ma_sound_set_pitch`.

**miniaudio internal structure diagram**

```mermaid
graph LR
    ma_engine["ma_engine"]
    ma_resource_manager["ma_resource_manager"]
    ma_node_graph["ma_node_graph"]
    ma_device["ma_device"]
    ma_context["ma_context"]
    ma_sound["ma_sound"]
    ma_sound_group["ma_sound_group"]

    ma_engine --> ma_resource_manager
    ma_engine --> ma_node_graph
    ma_engine --> ma_device
    ma_device --> ma_context
    ma_sound --> ma_node_graph
    ma_sound_group --> ma_node_graph
```

Sources: [src/external/miniaudio.h:20-37]()

---

## dr_wav

**File:** `src/external/dr_wav.h`  
**Version:** v0.14.6  
**License:** Public domain or MIT-0

dr_wav decodes and encodes WAV files. The primary type is `drwav`. Key entry points:

- `drwav_init_file(&wav, path, NULL)` — open a WAV file [src/external/dr_wav.h:24]()
- `drwav_read_pcm_frames_f32(&wav, frameCount, pOutput)` — decode to f32 PCM [src/external/dr_wav.h:42]()
- `drwav_uninit(&wav)` — release [src/external/dr_wav.h:33]()

Supported encapsulations: RIFF, RIFX, AIFF, RF64, W64. [src/external/dr_wav.h:103-108]()  
Supported encodings: unsigned 8-bit PCM, signed 12/16/24/32-bit PCM, IEEE 32/64-bit float, A-law, µ-law, Microsoft ADPCM, IMA ADPCM. [src/external/dr_wav.h:114-123]()

---

## dr_flac

**File:** `src/external/dr_flac.h`  
**Version:** v0.13.4  
**License:** Public domain or MIT-0

dr_flac decodes FLAC lossless audio, including Ogg-encapsulated FLAC streams. The decoder object is `drflac`.

- `drflac_open_file(path, NULL)` — open a FLAC file; returns a `drflac*` [src/external/dr_flac.h:23]()
- `drflac_read_pcm_frames_s32(pFlac, frameCount, pOutput)` — primary decode output (interleaved s32) [src/external/dr_flac.h:29]()
- `drflac_seek_to_pcm_frame(pFlac, frameIndex)` — random access [src/external/dr_flac.h:45]()
- `drflac_free(pSampleData, NULL)` — release one-shot allocation [src/external/dr_flac.h:60]()

SIMD acceleration (SSE2, NEON) is enabled by default and disabled with `DR_FLAC_NO_SIMD`. [src/external/dr_flac.h:101-102]()

---

## dr_mp3

**File:** `src/external/dr_mp3.h`  
**Version:** v0.7.4  
**License:** Public domain or MIT-0

dr_mp3 decodes MPEG Layer 3 audio. It is based on the minimp3 implementation. The decoder object is `drmp3`.

- `drmp3_init_file(&mp3, path, NULL)` — open an MP3 file [src/external/dr_mp3.h:26]()
- `drmp3_read_pcm_frames_f32(pMP3, framesToRead, pFrames)` — decode to f32 PCM [src/external/dr_mp3.h:32]()
- `drmp3_open_file_and_read_pcm_frames_f32(...)` — one-shot load [src/external/dr_mp3.h:48-49]()

Sources: [src/external/dr_mp3.h:1-61]()

---

## stb_vorbis

**File:** `src/external/stb_vorbis.c`  
**License:** Public domain

stb_vorbis decodes Ogg Vorbis (`.ogg`) audio. It ships as a `.c` file included directly.

Notable limitations:
- Does not support Vorbis floor 0.
- Sample positions are 32-bit.
- Cannot concatenate multiple Vorbis streams.

---

## jar_xm

**File:** `src/external/jar_xm.h`  
**Version:** v0.3.1  
**License:** WTFPL

jar_xm is an XM (Extended Module) tracker player. It synthesizes audio by running the tracker engine. The main context type is `jar_xm_context_t`.

**Key functions:**

| Function | Purpose |
|---|---|
| `jar_xm_create_context_safe(ctx, data, len, rate)` | Create a context from in-memory module data [src/external/jar_xm.h:112]() |
| `jar_xm_generate_samples(ctx, output, numsamples)` | Render stereo f32 PCM samples [src/external/jar_xm.h:120]() |
| `jar_xm_free_context(ctx)` | Release context [src/external/jar_xm.h:115]() |
| `jar_xm_set_max_loop_count(ctx, n)` | Limit repetitions [src/external/jar_xm.h:150]() |

Sources: [src/external/jar_xm.h:1-160]()

---

## jar_mod

**File:** `src/external/jar_mod.h`  
**Version:** v0.01  
**License:** WTFPL

jar_mod plays classic ProTracker/Amiga MOD files. It is adapted from the HxCMOD engine. The main context is `jar_mod_context_t`.

**Key functions:**

| Function | Purpose |
|---|---|
| `jar_mod_init(ctx)` | Initialize context [src/external/jar_mod.h:245]() |
| `jar_mod_load_file(ctx, path)` | Load a `.mod` file [src/external/jar_mod.h:249]() |
| `jar_mod_fillbuffer(ctx, outbuffer, nbsample, trkbuf)` | Generate stereo PCM samples [src/external/jar_mod.h:247]() |
| `jar_mod_unload(ctx)` | Release context [src/external/jar_mod.h:248]() |

Default output format: signed 48000 Hz 16-bit stereo PCM. [src/external/jar_mod.h:71]()

---

## qoa / qoaplay

**File:** `src/external/qoa.h`  
**License:** MIT

QOA (Quite OK Audio) is a lossy audio codec. It encodes 16-bit PCM into a compact binary format using a linear predictor with LMS state.

**Key entry points:**
- `qoa_decode(data, size, &desc)` — decode a complete QOA file from memory [src/external/qoa.h:150]()
- `qoa_encode(samples, &desc, &outLen)` — encode PCM to a QOA buffer [src/external/qoa.h:145]()
- `qoa_decode_header(data, size, &desc)` — parse metadata (channels, samplerate, samples) [src/external/qoa.h:148]()

The `qoa_desc` struct carries the audio properties. [src/external/qoa.h:128-141]()

Sources: [src/external/qoa.h:1-163]()

---

## Inclusion Pattern in raudio.c

All decoder libraries follow the same standard single-header pattern. Each library's implementation is activated by defining a symbol before the first `#include` of that header in `raudio.c`.

**Format decoder activation diagram**

```mermaid
graph LR
    raudio_c["src/raudio.c\n(single implementation TU)"]
    miniaudio_impl["#define MINIAUDIO_IMPLEMENTATION\n#include miniaudio.h"]
    drwav_impl["#define DR_WAV_IMPLEMENTATION\n#include dr_wav.h"]
    drflac_impl["#define DR_FLAC_IMPLEMENTATION\n#include dr_flac.h"]
    drmp3_impl["#define DR_MP3_IMPLEMENTATION\n#include dr_mp3.h"]
    jarxm_impl["#define JAR_XM_IMPLEMENTATION\n#include jar_xm.h"]
    jarmod_impl["#define JAR_MOD_IMPLEMENTATION\n#include jar_mod.h"]
    qoa_impl["#define QOA_IMPLEMENTATION\n#include qoa.h"]

    raudio_c --> miniaudio_impl
    raudio_c --> drwav_impl
    raudio_c --> drflac_impl
    raudio_c --> drmp3_impl
    raudio_c --> jarxm_impl
    raudio_c --> jarmod_impl
    raudio_c --> qoa_impl
```

Sources: [src/external/miniaudio.h:12-18](), [src/external/dr_wav.h:13-18](), [src/external/dr_flac.h:13-18](), [src/external/dr_mp3.h:15-20](), [src/external/jar_xm.h:27-32](), [src/external/jar_mod.h:10-15]()

---

# Page: Image and Model Libraries

# Image and Model Libraries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- examples/models/resources/models/vox/fez.vox
- examples/models/resources/shaders/glsl330/voxel_lighting.fs
- examples/models/resources/shaders/glsl330/voxel_lighting.vs
- examples/textures/textures_image_generation.c
- src/external/cgltf.h
- src/external/dr_flac.h
- src/external/dr_mp3.h
- src/external/dr_wav.h
- src/external/miniaudio.h
- src/external/par_shapes.h
- src/external/qoi.h
- src/external/stb_image.h
- src/external/stb_image_write.h
- src/external/stb_perlin.h
- src/external/stb_rect_pack.h
- src/external/stb_truetype.h
- src/external/stb_vorbis.c
- src/external/vox_loader.h

</details>



## Purpose and Scope

This page documents the third-party single-header libraries bundled in `src/external/` that implement image decoding and encoding, image resizing, font rasterization, GPU-compressed texture format loading, and 3D model format parsing. These libraries are included and compiled directly into raylib; they are not external system dependencies.

The libraries described here form the implementation layer beneath the public API exposed by `src/rtextures.c`, `src/rtext.c`, and `src/rmodels.c`. For the public API surface those modules expose, see page [4.3]() (Textures and Images) and page [4.4]() (3D Models and Camera). For audio-related bundled libraries (`miniaudio`, `dr_wav`, etc.), see page [5.1](). For `stb_perlin.h`, `sinfl`/`sdefl`, and GIF utilities, see page [5.4]().

---

## Library Overview

| Library | File | Version | Role | Used by |
|---|---|---|---|---|
| stb_image | `src/external/stb_image.h` | 2.30 | Decode common image formats | `rtextures.c` |
| stb_image_write | `src/external/stb_image_write.h` | 1.16 | Encode images to disk | `rtextures.c` |
| stb_image_resize2 | `src/external/stb_image_resize2.h` | 2.12 | CPU image resampling | `rtextures.c` |
| stb_truetype | `src/external/stb_truetype.h` | 1.26 | TrueType/OpenType font rasterization | `rtext.c` |
| stb_rect_pack | `src/external/stb_rect_pack.h` | 1.01 | Glyph atlas rectangle packing | `rtext.c` |
| rltexgpu | `src/external/rltexgpu.h` | 1.1 | Compressed texture loading (DDS/PKM/KTX/PVR/ASTC) | `rtextures.c` |
| cgltf | `src/external/cgltf.h` | 1.15 | glTF 2.0 / GLB parsing and writing | `rmodels.c` |
| tinyobj_loader_c | `src/external/tinyobj_loader_c.h` | — | OBJ/MTL parsing | `rmodels.c` |
| vox_loader | `src/external/vox_loader.h` | 1.04 | MagicaVoxel VOX parsing | `rmodels.c` |
| m3d.h | `src/external/m3d.h` | — | Model 3D format (skeletal animation) | `rmodels.c` |
| par_shapes | `src/external/par_shapes.h` | — | Procedural mesh generation | `rmodels.c` |
| qoi.h | `src/external/qoi.h` | — | Quite OK Image format | `rtextures.c` |

---

## Module-to-Library Dependency Map

The following diagram maps raylib source modules to the external headers they include.

**External header inclusion by raylib module**

```mermaid
graph LR
  rtextures["src/rtextures.c"]
  rtext["src/rtext.c"]
  rmodels["src/rmodels.c"]

  stb_image["src/external/stb_image.h"]
  stb_image_write["src/external/stb_image_write.h"]
  stb_image_resize2["src/external/stb_image_resize2.h"]
  rltexgpu["src/external/rltexgpu.h"]
  stb_truetype["src/external/stb_truetype.h"]
  stb_rect_pack["src/external/stb_rect_pack.h"]
  cgltf["src/external/cgltf.h"]
  tinyobj["src/external/tinyobj_loader_c.h"]
  vox_loader["src/external/vox_loader.h"]
  par_shapes["src/external/par_shapes.h"]
  qoi["src/external/qoi.h"]

  rtextures --> stb_image
  rtextures --> stb_image_write
  rtextures --> stb_image_resize2
  rtextures --> rltexgpu
  rtextures --> qoi
  rtext --> stb_truetype
  rtext --> stb_rect_pack
  rmodels --> cgltf
  rmodels --> tinyobj
  rmodels --> vox_loader
  rmodels --> par_shapes
```

Sources: [src/external/stb_image.h:1-10](), [src/external/stb_image_write.h:1-10](), [src/external/stb_truetype.h:1-10](), [src/external/cgltf.h:1-10](), [src/external/vox_loader.h:25-48](), [src/external/qoi.h:7-15]()

---

## stb_image

**File:** `src/external/stb_image.h` — version 2.30, public domain.

`stb_image` decodes raster image files into raw pixel buffers in CPU memory. It is the primary decoder used by `LoadImage()` in `rtextures.c`.

### Supported Input Formats

| Format | Notes |
|---|---|
| JPEG | Baseline and progressive; no 12-bpc or arithmetic |
| PNG | 1/2/4/8/16-bit per channel |
| BMP | Non-1bpp, non-RLE |
| TGA | Subset |
| PSD | Composited view only, 8/16-bit per channel |
| GIF | Reports as 4-channel always |
| HDR | Radiance rgbE format |
| PIC | Softimage PIC |
| PNM | PPM/PGM binary only |

SIMD acceleration is provided for x86/x64 (SSE2) and ARM (NEON) [src/external/stb_image.h:40-41]().

### Key Functions

```c
unsigned char *stbi_load(char const *filename, int *x, int *y, int *channels_in_file, int desired_channels);
unsigned char *stbi_load_from_memory(unsigned char const *buffer, int len, int *x, int *y, int *channels, int desired_channels);
void           stbi_image_free(void *retval_from_stbi_load);
```

Sources: [src/external/stb_image.h:140-155]()

---

## stb_image_write

**File:** `src/external/stb_image_write.h` — version 1.16, public domain.

Encodes raw pixel data to common file formats. Used by `ExportImage()` in `rtextures.c`.

### Key Functions

```c
int stbi_write_png(char const *filename, int w, int h, int comp, const void *data, int stride_in_bytes);
int stbi_write_bmp(char const *filename, int w, int h, int comp, const void *data);
int stbi_write_tga(char const *filename, int w, int h, int comp, const void *data);
int stbi_write_jpg(char const *filename, int w, int h, int comp, const void *data, int quality);
int stbi_write_hdr(char const *filename, int w, int h, int comp, const float *data);
```

Sources: [src/external/stb_image_write.h:47-51]()

---

## stb_image_resize2

**File:** `src/external/stb_image_resize2.h` — version 2.12.

Provides high-performance CPU-side image resampling and resizing algorithms supporting various filtering options (box, triangle, cubic, mitchell). Used during image scaling operations in `rtextures.c`.

Sources: [src/external/stb_image.h:1-10]()

---

## stb_truetype

**File:** `src/external/stb_truetype.h` — version 1.26, public domain.

Parses TrueType (.ttf) and OpenType font files and rasterizes glyphs into bitmaps. Used by `LoadFontData()` in `rtext.c`.

### Capabilities
- Render glyphs to one-channel bitmaps with antialiasing [src/external/stb_truetype.h:17-17]().
- Render glyphs to one-channel SDF bitmaps [src/external/stb_truetype.h:18-18]().
- Preferred packing API integrates with `stb_rect_pack.h` [src/external/stb_truetype.h:108-113]().

Sources: [src/external/stb_truetype.h:1-120]()

---

## stb_rect_pack

**File:** `src/external/stb_rect_pack.h` — version 1.01.

A rectangle packing library used in conjunction with `stb_truetype` to efficiently pack glyph bounding boxes into a single texture atlas without overlapping.

Sources: [src/external/stb_truetype.h:108-113]()

---

## rltexgpu.h

**File:** `src/external/rltexgpu.h` — version 1.1.

Loads GPU-compressed texture formats (DDS, PKM, KTX, PVR, ASTC) directly from memory buffers. These formats are passed to the GPU without CPU-side decompression.

### Supported Loaders
- `rl_load_dds_from_memory()`: Supports DXT1/3/5.
- `rl_load_pkm_from_memory()`: Supports ETC1/ETC2.
- `rl_load_ktx_from_memory()`: Supports ETC1/ETC2 (KTX v1.1).
- `rl_load_pvr_from_memory()`: Supports PVRTC.
- `rl_load_astc_from_memory()`: Supports ASTC 4x4 and 8x8.

---

## cgltf

**File:** `src/external/cgltf.h` — version 1.15.

A single-file glTF 2.0 parser and writer. It supports both JSON (`.gltf`) and binary (`.glb`) data [src/external/cgltf.h:17-18]().

### Data Flow & Code Entities
1. `cgltf_parse()`: Parses the JSON/Header into a `cgltf_data` structure [src/external/cgltf.h:17-17]().
2. `cgltf_load_buffers()`: Resolves external buffer URIs and reads binary data [src/external/cgltf.h:37-41]().
3. `cgltf_accessor_unpack_floats()`: Utility to extract vertex attributes into a usable array [src/external/cgltf.h:60-64]().

**glTF parsing data flow with code entities**

```mermaid
graph TD
  cgltf_parse["cgltf_parse()"] --> cgltf_data["cgltf_data"]
  cgltf_data --> cgltf_mesh["cgltf_mesh"]
  cgltf_mesh --> cgltf_primitive["cgltf_primitive"]
  cgltf_primitive --> cgltf_accessor["cgltf_accessor"]
  cgltf_accessor --> cgltf_load_buffers["cgltf_load_buffers()"]
  cgltf_load_buffers --> cgltf_accessor_unpack_floats["cgltf_accessor_unpack_floats()"]
```

Sources: [src/external/cgltf.h:17-93]()

---

## tinyobj_loader_c

**File:** `src/external/tinyobj_loader_c.h`.

A lightweight C99 parser for Wavefront OBJ and MTL files, integrated into `rmodels.c` for loading classic 3D model formats.

Sources: [src/external/cgltf.h:1-10]()

---

## vox_loader

**File:** `src/external/vox_loader.h` — version 1.04.

Parses MagicaVoxel `.vox` files. It handles the voxel chunks and converts them into an internal `VoxArray3D` structure [src/external/vox_loader.h:105-133]().

### Key Entities
- `Vox_LoadFromMemory()`: Main entry point for parsing [src/external/vox_loader.h:140-140]().
- `VoxArray3D`: Contains the voxel grid, generated mesh vertices, normals, indices, and the 256-color palette [src/external/vox_loader.h:105-133]().
- `CubeChunk3D`: Internal representation of voxel chunks [src/external/vox_loader.h:98-101]().

Sources: [src/external/vox_loader.h:98-142]()

---

## m3d.h

**File:** `src/external/m3d.h`.

Model 3D format parser capable of handling compressed 3D models with vertex weights, skins, and skeletal animation hierarchies. Used inside `rmodels.c`.

Sources: [src/external/cgltf.h:1-10]()

---

## par_shapes

**File:** `src/external/par_shapes.h`.

A generator library for procedural triangle meshes. It produces `par_shapes_mesh` objects containing points, triangles, normals, and texture coordinates [src/external/par_shapes.h:53-60]().

### Generators
- `par_shapes_create_cylinder()`: Parametric cylinder [src/external/par_shapes.h:70-70]().
- `par_shapes_create_parametric_sphere()`: UV sphere [src/external/par_shapes.h:85-85]().
- `par_shapes_create_icosahedron()`: Platonic solid [src/external/par_shapes.h:107-107]().
- `par_shapes_create_lsystem()`: Vegetation via turtle graphics [src/external/par_shapes.h:134-135]().

Sources: [src/external/par_shapes.h:53-136]()

---

## qoi.h

**File:** `src/external/qoi.h`.

Implements the "Quite OK Image" format for fast, lossless image compression [src/external/qoi.h:7-8]().

### Usage
- `qoi_read()`: Decodes a QOI file into an RGBA buffer [src/external/qoi.h:44-44]().
- `qoi_write()`: Encodes and writes an RGBA buffer to a QOI file [src/external/qoi.h:46-46]().
- `qoi_desc`: Describes image dimensions, channels, and colorspace [src/external/qoi.h:24-31]().

Sources: [src/external/qoi.h:16-50]()

---

# Page: Windowing Libraries

# Windowing Libraries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- cmake/JoinPaths.cmake
- raylib.pc.in
- src/external/glfw/CMakeLists.txt
- src/external/glfw/README.md
- src/external/glfw/include/GLFW/glfw3.h
- src/external/glfw/src/CMakeLists.txt
- src/external/glfw/src/cocoa_init.m
- src/external/glfw/src/cocoa_window.m
- src/external/glfw/src/init.c
- src/external/glfw/src/input.c
- src/external/glfw/src/internal.h
- src/external/glfw/src/mappings.h
- src/external/glfw/src/null_window.c
- src/external/glfw/src/win32_init.c
- src/external/glfw/src/win32_platform.h
- src/external/glfw/src/win32_window.c
- src/external/glfw/src/window.c
- src/external/glfw/src/wl_init.c
- src/external/glfw/src/wl_window.c
- src/external/glfw/src/x11_init.c
- src/external/glfw/src/x11_window.c
- src/rglfw.c

</details>



This page covers the two windowing libraries that raylib uses on desktop platforms: **GLFW** and **RGFW**. It documents how each is bundled, the data structures and callback interfaces they expose to `rcore`, and their Wayland protocol support.

This page covers the _windowing library layer_ only. For the platform abstraction layer that sits above these libraries and implements the full `InitPlatform`/`ClosePlatform` contract, see [Platform Abstraction Layer](#2.2). For the public-facing window management API (`InitWindow`, `SetWindowState`, etc.), see [Window and Core Functions](#4.1).

---

## Overview

raylib supports two independent windowing backends on desktop platforms. The build system selects exactly one at compile time:

| Backend | Platform File | Library Location | Platforms |
|---|---|---|---|
| GLFW | `src/platforms/rcore_desktop_glfw.c` | `src/external/glfw/` (compiled as `rglfw.c`) | Windows, Linux (X11/Wayland), macOS, FreeBSD, OpenBSD, NetBSD |
| RGFW | `src/platforms/rcore_desktop_rgfw.c` | `src/external/RGFW/RGFW.h` | Windows, Linux (X11/Wayland), macOS, Emscripten |

The web platform (`src/platforms/rcore_web.c`) uses GLFW as well — Emscripten provides a browser-side GLFW3 implementation that the web backend compiles against.

### Architecture: Windowing Layer Placement

```mermaid
graph TD
    rcore["rcore.c"] --> glfw_plat["rcore_desktop_glfw.c"]
    rcore --> rgfw_plat["rcore_desktop_rgfw.c"]
    rcore --> web_plat["rcore_web.c"]
    glfw_plat --> rglfw["rglfw.c"]
    rgfw_plat --> RGFW["RGFW.h"]
    web_plat --> emglfw["EmscriptenGLFW"]
    rglfw --> glfw_header["glfw3.h"]
    RGFW --> minigamepad["minigamepad.h"]
```

Sources: [src/rglfw.c:1-27](), [src/external/glfw/README.md:8-19]()

---

## GLFW

### Bundling

GLFW is not required as a system package. The raylib repository ships the GLFW source in `src/external/glfw/` and compiles it into a single translation unit called `rglfw.c` [src/rglfw.c:3-7](). This file includes all necessary platform-specific source files based on preprocessor defines like `_GLFW_WIN32`, `_GLFW_X11`, `_GLFW_WAYLAND`, and `_GLFW_COCOA` [src/rglfw.c:32-67]().

Common modules included in all builds include:
* `external/glfw/src/init.c` [src/rglfw.c:85]()
* `external/glfw/src/platform.c` [src/rglfw.c:86]()
* `external/glfw/src/context.c` [src/rglfw.c:87]()
* `external/glfw/src/window.c` [src/rglfw.c:89]()
* `external/glfw/src/input.c` [src/rglfw.c:90]()

### Platform-Specific Source Inclusion

The `rglfw.c` wrapper uses conditional logic to pull in the correct OS backend code:
* **Windows:** Includes `win32_init.c`, `win32_window.c`, `wgl_context.c`, etc. [src/rglfw.c:102-111]()
* **Linux:** Includes `posix_thread.c`, `linux_joystick.c`, and switches between `x11_window.c` or `wl_window.c` [src/rglfw.c:113-158]()
* **macOS:** Includes `cocoa_init.m`, `cocoa_window.m`, `nsgl_context.m`, etc. [src/rglfw.c:75-79]()

### Wayland Support in GLFW

GLFW supports Wayland as a first-class backend. When `_GLFW_WAYLAND` is defined, the library generates protocol glue code from XML files using `wayland-scanner` [src/external/glfw/src/CMakeLists.txt:75-108]().

The protocols supported include:
* `wayland.xml` (Core protocol)
* `xdg-shell.xml` (Window management)
* `xdg-decoration-unstable-v1.xml` (Server-side decorations)
* `pointer-constraints-unstable-v1.xml` (Cursor locking)
* `fractional-scale-v1.xml` (HiDPI support)

In the bundled `rglfw.c`, Wayland and X11 functions are temporarily renamed during inclusion to avoid symbol collisions in hybrid builds [src/rglfw.c:121-157]().

### Gamepad Mappings

GLFW provides a massive internal database of gamepad mappings in `mappings.h`, derived from `SDL_GameControllerDB` [src/external/glfw/src/mappings.h:30-41](). These mappings allow raylib to provide consistent input across different hardware [src/external/glfw/src/mappings.h:61-82]().

Sources: [src/rglfw.c:109-158](), [src/external/glfw/src/CMakeLists.txt:99-108](), [src/external/glfw/src/mappings.h:1-82]()

---

## RGFW

### Bundling

RGFW is a single-header library located at `src/external/RGFW/RGFW.h`. It is included with `RGFW_IMPLEMENTATION` defined in `rcore_desktop_rgfw.c`.

### Wayland Protocol Support in RGFW

RGFW includes its own set of Wayland protocol XML definitions to handle modern Linux desktop environments:
* `xdg-shell.xml`: Toplevel window surfaces
* `pointer-constraints-unstable-v1.xml`: Pointer lock/confine
* `xdg-decoration-unstable-v1.xml`: Server-side window decorations

Sources: [src/rglfw.c:1-27]()

---

## Implementation Details: X11 and Cocoa

### X11 Windowing (GLFW)
The X11 backend (`x11_window.c`) manages communication with the X Server. Key implementation details include:
* **Event Polling:** Uses `poll()` on the X11 display socket via `waitForX11Event` to avoid blocking threads [src/external/glfw/src/x11_window.c:63-74]().
* **Key Translation:** Converts X11 KeySyms to raylib/GLFW tokens via `translateKey` and a fallback table in `x11_init.c` [src/external/glfw/src/x11_init.c:47-151]().

### Cocoa Windowing (GLFW)
The macOS backend (`cocoa_window.m`) uses Objective-C to interface with the Cocoa frameworks:
* **Cursor Management:** Uses `NSCursor` methods like `hideCursor` and `updateCursorImage` to control visibility and appearance [src/external/glfw/src/cocoa_window.m:49-86]().
* **Monitor Management:** Uses `CGDisplayBounds` and `CGAssociateMouseAndMouseCursorPosition` for fullscreen and cursor locking [src/external/glfw/src/cocoa_window.m:90-129]().
* **Delegates:** Implements `GLFWWindowDelegate` to handle OS notifications and lifecycle events [src/external/glfw/src/cocoa_window.m:206-216]().

### Entity Mapping: GLFW Platform Entities to Code Symbols

```mermaid
graph TD
    subgraph "NativeWindowEntities"
        WIN32_HWND["HWND_Win32"]
        X11_WINDOW["Window_X11"]
        WL_SURFACE["wl_surface_Wayland"]
        NS_WINDOW["NSWindow_Cocoa"]
    end

    subgraph "GLFWCodeEntities"
        W32_SRC["win32_window.c"]
        X11_SRC["x11_window.c"]
        WL_SRC["wl_window.c"]
        COC_SRC["cocoa_window.m"]
    end

    W32_SRC --> WIN32_HWND
    X11_SRC --> X11_WINDOW
    WL_SRC --> WL_SURFACE
    COC_SRC --> NS_WINDOW

    GLFW_STRUCT["_GLFWwindow"] --> W32_SRC
    GLFW_STRUCT --> X11_SRC
    GLFW_STRUCT --> WL_SRC
    GLFW_STRUCT --> COC_SRC
```

Sources: [src/external/glfw/src/x11_window.c:63-74](), [src/external/glfw/src/cocoa_window.m:206-216](), [src/external/glfw/src/win32_window.c:39-75]()

---

## Wayland Buffer Management

In the Wayland backend (`wl_window.c`), window content is managed through Shared Memory (SHM) buffers:
1. **Anonymous File Creation:** `createAnonymousFile` uses `memfd_create` or `shm_open` to create a memory-backed file descriptor [src/external/glfw/src/wl_window.c:97-152]().
2. **Buffer Mapping:** The file is mapped into process memory using `mmap` [src/external/glfw/src/wl_window.c:168]().
3. **Pool Creation:** A `wl_shm_pool` is created from the file descriptor via `wl_shm_create_pool` [src/external/glfw/src/wl_window.c:177]().
4. **Buffer Creation:** `wl_shm_pool_create_buffer` generates the `wl_buffer` used by the compositor [src/external/glfw/src/wl_window.c:193-197]().

Sources: [src/external/glfw/src/wl_window.c:97-202]()

---

## Build System Integration

GLFW is integrated into the raylib CMake build system via `src/external/glfw/CMakeLists.txt`. It detects the operating system and enables the appropriate backends:
* `GLFW_BUILD_WIN32` for Windows [src/external/glfw/CMakeLists.txt:27]()
* `GLFW_BUILD_COCOA` for macOS [src/external/glfw/CMakeLists.txt:28]()
* `GLFW_BUILD_X11` and `GLFW_BUILD_WAYLAND` for Linux [src/external/glfw/CMakeLists.txt:29-30]()

The `raylib.pc.in` template ensures that downstream users link against the necessary system libraries (like `-lgdi32` on Windows or Wayland/X11 libraries on Linux) [raylib.pc.in:10-12]().

Sources: [src/external/glfw/CMakeLists.txt:27-64](), [raylib.pc.in:1-13]()

---

# Page: Compression and Misc Libraries

# Compression and Misc Libraries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- examples/models/rlights.h
- examples/shaders/resources/shaders/glsl330/lighting_instancing.vs
- examples/shaders/rlights.h
- examples/shaders/shaders_mesh_instancing.c
- src/external/fix_win32_compatibility.h
- src/external/glad.h
- src/external/rprand.h
- src/external/sdefl.h
- src/external/sinfl.h
- src/external/win32_clipboard.h

</details>



This page documents the small, bundled single-header libraries in `src/external/` that handle data compression, OpenGL function loading, procedural noise, pseudo-random number generation, and platform-specific compatibility layers (Win32). These are distinct from the image/model loaders (see page [5.2]()) and audio decoders (see page [5.1]()).

---

## Overview

raylib bundles several lightweight utilities to avoid external system dependencies. The following table summarises each library, its file, and the public raylib API or internal subsystem it backs.

| Library | File(s) | Purpose | Backed raylib API / Subsystem |
|---|---|---|---|
| **sdefl / sinfl** | `src/external/sdefl.h`, `sinfl.h` | Deflate RFC 1951 compress / decompress | `CompressData`, `DecompressData` |
| **rprand** | `src/external/rprand.h` | Seedable PRNG (Xoshiro128** / SplitMix64) | `SetRandomSeed`, `GetRandomValue` |
| **stb_perlin** | `src/external/stb_perlin.h` | Perlin / fractal noise | `GenImagePerlinNoise` |
| **glad / glad_gles2** | `src/external/glad.h`, `glad_gles2.h` | OpenGL/GLES2 Function Loader | `rlgl` rendering backend |
| **dirent.h** | `src/external/dirent.h` | POSIX directory browsing for Win32 | `LoadDirectoryFiles`, `GetDirectoryFiles` |
| **win32_clipboard.h** | `src/external/win32_clipboard.h`| Windows clipboard image support | Image loading from clipboard |
| **fix_win32_compatibility.h** | `src/external/fix_win32_compatibility.h`| Win32/raylib symbol collision fix | User application support |

All libraries follow the same single-header pattern used throughout `src/external/`: define a symbol like `SDEFL_IMPLEMENTATION` or `RPRAND_IMPLEMENTATION` in exactly one translation unit before including the header to compile the implementation.

Sources: [src/external/sdefl.h:1-111](), [src/external/sinfl.h:1-31](), [src/external/rprand.h:30-34](), [src/external/fix_win32_compatibility.h:1-30](), [src/external/win32_clipboard.h:10-14](), [src/external/glad.h:1-26]()

---

## sdefl / sinfl — Deflate Compress and Decompress

**sdefl** (Small Deflate) is a two-file pair covering compression (`sdefl.h`) and decompression (`sinfl.h`). Both implement RFC 1951 raw Deflate as well as an optional zlib framing (RFC 1950) that adds a two-byte header and an Adler-32 checksum.

Author: Micha Mettke. License: MIT or Public Domain (dual) [src/external/sdefl.h:74-108](). raylib carries modifications by @raysan5 noted in comments throughout both files.

### Public API Surface

* **sdefl.h** — compression [src/external/sdefl.h:111-175]()
  * `struct sdefl`: State structure holding hash tables, windows, sequence buffers, frequency, and code tables.
  * `sdeflate`: Function for raw Deflate compression.
  * `zsdeflate`: Function for zlib-framed Deflate compression.

* **sinfl.h** — decompression [src/external/sinfl.h:112-139]()
  * `struct sinfl`: State structure holding bit-stream pointers/buffers and Huffman decode tables.
  * `sinflate`: Function for raw Deflate decompression.
  * `zsinflate`: Function for zlib-framed decompression.

### Internal Structure of the Decompressor (`struct sinfl`)

```mermaid
classDiagram
    class sinfl {
        +const unsigned char* bitptr
        +const unsigned char* bitend
        +unsigned long long bitbuf
        +int bitcnt
        +unsigned lits[1334]
        +unsigned dsts[402]
    }
```
*Diagram: sinfl Data Structure Mapping*

`bitend` was added by @raysan5 to support safe decompression when fewer than 8 bytes remain in the input stream, preventing out-of-bounds reads in `sinfl_refill` [src/external/sinfl.h:125]().

Sources: [src/external/sdefl.h:1-175](), [src/external/sinfl.h:1-139]()

---

## rprand — Pseudo-Random Number Generation

`src/external/rprand.h` is a raylib-authored header providing high-quality pseudo-random numbers using modern algorithms.

### Implementation Details
* **Xoshiro128\*\***: The primary generator used for generating 32-bit values [src/external/rprand.h:8]().
* **SplitMix64**: Used to initialize the Xoshiro state from a 64-bit seed, ensuring that even similar seeds result in radically different initial states [src/external/rprand.h:9, 23-27]().

### API Reference
* `rprand_set_seed(seed)`: Sets the global state using a 64-bit seed [src/external/rprand.h:119]().
* `rprand_get_value(min, max)`: Returns a random integer within the inclusive range [src/external/rprand.h:120]().
* `rprand_load_sequence(count, min, max)`: Allocates an array of unique random numbers [src/external/rprand.h:123]().

Sources: [src/external/rprand.h:1-125]()

---

## stb_perlin — Procedural Noise Generation

`src/external/stb_perlin.h` (part of the `stb` single-header library collection) provides Perlin noise and fractal noise generation functions used by raylib to procedurally generate textures such as heightmaps or cloud patterns.

### Key Capabilities
* Computes 2D, 3D, and 4D Perlin noise values.
* Implements fractal sum (turbulent noise) combining multiple octaves of Perlin noise.
* Backs raylib's texture generation routines like `GenImagePerlinNoise`.

Sources: [src/external/stb_perlin.h:1-50]()

---

## glad — OpenGL Function Loader

raylib uses **glad** to locate and load OpenGL function pointers at runtime. This is critical for cross-platform compatibility where OpenGL drivers provide different entry points.

* **glad.h**: Generated for OpenGL 4.3 Core profile [src/external/glad.h:9](). It includes support for 116 extensions, including `GL_ARB_compute_shader` and `GL_ARB_direct_state_access` [src/external/glad.h:21]().
* **glad_gles2.h**: A separate version used for mobile (Android) and web (Emscripten) platforms, targeting the OpenGL ES 2.0 API.

Sources: [src/external/glad.h:1-26]()

---

## Windows Compatibility & Utilities

### fix_win32_compatibility.h
This utility header solves a common conflict where `windows.h` defines macros (like `Rectangle`, `CloseWindow`, `ShowCursor`) that collide with raylib function names [src/external/fix_win32_compatibility.h:36-45]().

It works by:
1. Renaming the Win32 functions to internal aliases (e.g., `#define CloseWindow CloseWindowWin32`) [src/external/fix_win32_compatibility.h:36]().
2. Including `<windows.h>` and related platform headers [src/external/fix_win32_compatibility.h:48-50]().
3. Undefining the macros so the raylib API remains accessible [src/external/fix_win32_compatibility.h:52-64]().

### win32_clipboard.h
Provides functionality to extract image data directly from the Windows clipboard. It implements `Win32GetClipboardImageData` which handles the `CF_DIB` (Device Independent Bitmap) format [src/external/win32_clipboard.h:7, 190]().

### dirent.h
A C89-compatible implementation of the POSIX `dirent` interface for Microsoft Visual Studio. It allows raylib's file system functions to browse directories on Windows using standard `opendir`, `readdir`, and `closedir` calls.

Sources: [src/external/fix_win32_compatibility.h:1-64](), [src/external/win32_clipboard.h:1-190]()

---

## Diagram: System Integration & Code Entity Space

This diagram bridges natural language subsystem descriptions to exact code entities across raylib core modules and external helper libraries.

```mermaid
flowchart TD
    subgraph NaturalLanguageSpace ["Natural Language Subsystems"]
        Compression["Data Compression"]
        RandomGen["Pseudo-Random Numbers"]
        NoiseGen["Procedural Noise"]
        DirectoryAPI["File System Directories"]
        GLFunctionLoader["OpenGL Function Loading"]
    end

    subgraph CodeEntitySpace ["Code Entity Space (src/external/)"]
        sdeflHeader["sdeflate() / sinflate()\n(src/external/sinfl.h)"]
        rprandHeader["rprand_get_value()\n(src/external/rprand.h)"]
        perlinHeader["stb_perlin_noise3()\n(src/external/stb_perlin.h)"]
        direntHeader["opendir() / readdir()\n(src/external/dirent.h)"]
        gladHeader["gladLoadGL()\n(src/external/glad.h)"]
    end

    Compression --> sdeflHeader
    RandomGen --> rprandHeader
    NoiseGen --> perlinHeader
    DirectoryAPI --> direntHeader
    GLFunctionLoader --> gladHeader
```
*Diagram: Subsystem to Code Entity Mapping*

Sources: [src/external/sinfl.h:132](), [src/external/rprand.h:120](), [src/external/stb_perlin.h:1-50](), [src/external/glad.h:1-26]()

---

## Inclusion Pattern

Each of these libraries uses the standard single-header guard pattern. The implementation definition is placed at the top of the relevant module (e.g., `rcore.c` or `rtextures.c`), meaning the compiled code lands in exactly one object file.

```c
// Example in rcore.c
#define RPRAND_IMPLEMENTATION
#include "external/rprand.h"

#define SINFL_IMPLEMENTATION
#include "external/sinfl.h"
```

Sources: [src/external/rprand.h:30-33](), [src/external/sinfl.h:27-30]()

---

# Page: Examples and Usage

# Examples and Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- examples/Makefile
- examples/Makefile.Web
- examples/README.md
- examples/audio/resources/LICENSE.md
- examples/core/core_clipboard_text.c
- examples/core/core_clipboard_text.png
- examples/core/resources/LICENSE.md
- examples/examples_list.txt
- examples/examples_template.c
- examples/models/resources/LICENSE.md
- examples/models/resources/models/gltf/LICENSE
- examples/shapes/shapes_easings_testbed.c
- examples/shapes/shapes_easings_testbed.png
- examples/text/resources/LICENSE.md
- examples/textures/resources/LICENSE.md
- examples/textures/resources/raybunny.png
- examples/textures/textures_bunnymark.png
- projects/VS2022/raylib.sln
- src/Makefile
- tools/rexm/reports/examples_issues.md
- tools/rexm/reports/examples_validation.md

</details>



This document provides an overview of the `examples/` directory structure, naming conventions, and build instructions for the raylib examples collection. These examples serve as the primary learning resource for understanding how to use the library across various functional domains.

## Directory Structure and Naming

Raylib examples are organized into subdirectories based on the primary module they demonstrate. Each example consists of a single `.c` source file and an accompanying `.png` screenshot used for the web gallery and documentation.

### Category Overview
The examples are divided into the following categories:
*   **core**: Window management, input (keyboard, mouse, gamepad, touch), and camera systems [examples/README.md:22-25]().
*   **shapes**: 2D primitive drawing, collision detection, and easing functions [examples/README.md:61-63]().
*   **textures**: Image loading, procedural generation, and texture manipulation [examples/README.md:120-122]().
*   **text**: Font loading (TTF/OTF), Unicode support, and text rendering techniques [examples/README.md:162-164]().
*   **models**: 3D primitives, model loading (OBJ, GLTF, IQM), and skeletal animation [examples/README.md:188-190]().
*   **shaders**: GLSL shader integration, post-processing, and custom uniforms [examples/README.md:238-240]().
*   **audio**: Sound effects, music streaming, and raw audio buffer synthesis [examples/README.md:267-269]().

### Naming Conventions
Files follow the pattern `<category>_<description>.c` (e.g., `core_basic_window.c`). All words are lowercase and separated by underscores [examples/examples_template.c:7-10]().

Sources: [examples/README.md:22-269](), [examples/examples_template.c:7-10]()

## Building Examples

Raylib supports multiple build systems for its examples. It is assumed that the core library has already been built in the `src/` directory [examples/README.md:3-4]().

### Build System Comparison

| System | Command Example | Best For |
| :--- | :--- | :--- |
| **GNU Make** | `make core/core_basic_window` | Standard desktop development [examples/README.md:9]() |
| **Zig** | `zig build core_basic_window` | Easy cross-compilation and "compile-and-run" workflow [examples/README.md:18]() |
| **CMake** | `cmake --build .` | Integration with IDEs and complex project structures |
| **Visual Studio** | Open `raylib.sln` | Windows-native development [projects/VS2022/raylib.sln:2-10]() |

### Build Command Mapping
Below is the mapping between high-level build intentions and the underlying build system code entities.

```mermaid
flowchart TD
    subgraph "Natural Language Space"
        b1["Build all desktop examples via Make"]
        b2["Build module examples via Zig"]
        b3["Web platform compilation script"]
    end

    subgraph "Code Entity Space"
        mk["examples/Makefile"]
        zb["build.zig"]
        mkw["examples/Makefile.Web"]
    end

    b1 --> mk
    b2 --> zb
    b3 --> mkw
```
Sources: [examples/README.md:7-21](), [examples/Makefile:5-34](), [examples/Makefile.Web:5-32]()

### Web Compilation
For the web platform, a specific `Makefile.Web` is provided to handle Emscripten toolchain requirements, including memory heap sizing and resource bundling via `--preload-file` [examples/Makefile.Web:104-108]().

Sources: [examples/README.md:3-21](), [projects/VS2022/raylib.sln:2-10](), [examples/Makefile.Web:104-108]()

## Example Metadata and Template

Every example follows a strict template to ensure consistency. This includes a standardized header with complexity ratings and a specific code structure [examples/examples_template.c:16-18]().

### Standard Code Sections
1.  **[Initialization]**: Setup window, load resources [examples/examples_template.c:82-92]().
2.  **[Update]**: Logic and input processing (no drawing) [examples/examples_template.c:97-100]().
3.  **[Draw]**: All rendering between `BeginDrawing()` and `EndDrawing()` [examples/examples_template.c:102-115]().
4.  **[De-Initialization]**: Unload resources and close window [examples/examples_template.c:118-124]().

### Complexity Rating
Examples are rated from 1 to 4 stars:
*   `★☆☆☆`: Basic windowing and input [examples/examples_list.txt:12]().
*   `★★☆☆`: Intermediate logic (e.g., clipboard handling) [examples/core/core_clipboard_text.c:5]().
*   `★★★☆`: Advanced math or complex modules (e.g., easings testbed) [examples/shapes/shapes_easings_testbed.c:5]().
*   `★★★★`: Expert level systems (e.g., custom frame control) [examples/examples_list.txt:44]().

Sources: [examples/examples_template.c:16-124](), [examples/examples_list.txt:12-44](), [examples/core/core_clipboard_text.c:5](), [examples/shapes/shapes_easings_testbed.c:5]()

## The Example Manager (rexm)

The `rexm` tool is a dedicated utility for managing the collection. It uses `examples_list.txt` as a master manifest to validate that every example has a source file, a screenshot, and entries in all supported build systems [examples/examples_list.txt:10-12]().

### Validation Space Mapping

```mermaid
flowchart TD
    subgraph "Natural Language Space"
        req1["Must have source code"]
        req2["Must have a screenshot"]
        req3["Must be in VS Solution"]
        req4["Must be in Makefile"]
    end

    subgraph "Code Entity Space"
        C[".c file"]
        PNG[".png file"]
        SLN["raylib.sln"]
        MK["Makefile"]
        EX_LIST["examples_list.txt"]
    end

    req1 --> C
    req2 --> PNG
    req3 --> SLN
    req4 --> MK
    EX_LIST -- "References" --> C
    EX_LIST -- "References" --> PNG
    SLN -- "Includes" --> C
    MK -- "Targets" --> C
```
Sources: [tools/rexm/reports/examples_validation.md:6-20](), [examples/examples_list.txt:8-12](), [projects/VS2022/raylib.sln:8-23]()

## Detailed Example Walkthroughs

For in-depth analysis of specific modules, see the following child pages:

*   **[Core and Input Examples](#6.1)**: Windowing, high DPI, and multi-platform input.
*   **[2D Drawing and Text Examples](#6.2)**: Primitive shapes, splines, and font rendering.
*   **[3D and Model Examples](#6.3)**: Meshes, skeletal animation, and 3D collisions.
*   **[Shader Examples](#6.4)**: Post-processing and custom GLSL effects.
*   **[Audio Examples](#6.5)**: Music streaming and positional audio.

### Example Interaction Flow

```mermaid
sequenceDiagram
    participant User
    participant App as "raylib Example main"
    participant Core as "rcore.c"
    participant Drawing as "rshapes.c / rtextures.c"

    User->>App: Launch Executable
    App->>Core: InitWindow()
    loop Main Loop
        App->>Core: WindowShouldClose()
        App->>Core: Input Polling
        App->>Core: BeginDrawing()
        App->>Drawing: Draw primitives
        App->>Core: EndDrawing()
    end
    App->>Core: CloseWindow()
```
Sources: [examples/examples_template.c:80-127](), [examples/core/core_clipboard_text.c:66-156]()

---

# Page: Core and Input Examples

# Core and Input Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- examples/core/core_2d_camera.c
- examples/core/core_2d_camera_mouse_zoom.c
- examples/core/core_2d_camera_platformer.c
- examples/core/core_2d_camera_split_screen.c
- examples/core/core_3d_camera_first_person.c
- examples/core/core_3d_camera_fps.c
- examples/core/core_3d_camera_fps.png
- examples/core/core_3d_camera_free.c
- examples/core/core_3d_camera_free.png
- examples/core/core_3d_picking.c
- examples/core/core_automation_events.c
- examples/core/core_delta_time.c
- examples/core/core_delta_time.png
- examples/core/core_drop_files.c
- examples/core/core_input_actions.c
- examples/core/core_input_actions.png
- examples/core/core_world_screen.c
- examples/models/models_animation_gpu_skinning.c
- examples/shapes/shapes_kaleidoscope.c
- examples/shapes/shapes_kaleidoscope.png
- examples/shapes/shapes_pie_chart.c
- examples/shapes/shapes_pie_chart.png
- examples/textures/textures_magnifying_glass.c
- projects/VS2022/examples/core_3d_camera_fps.vcxproj
- projects/VS2022/examples/core_input_actions.vcxproj
- projects/VS2022/examples/shapes_kaleidoscope.vcxproj
- projects/VS2022/examples/text_unicode_ranges.vcxproj

</details>



This page walks through the fundamental examples in raylib's `core` category. These examples demonstrate the essential building blocks of any raylib application: window initialization, custom frame time control, window flags, input handling (keyboard, mouse, gamepad, and input actions), file dropping, automation events, and 2D/3D camera modes.

Sources: [examples/core/core_basic_window.c:1-72](), [examples/core/core_delta_time.c:1-112]()

---

## Window Management and Custom Frame Control

The foundation of every raylib application is the window lifecycle and consistent frame-rate management. 

### Basic Window & Frame Timing
The `core_basic_window.c` example introduces window creation, drawing loops, and window closure [examples/core/core_basic_window.c:38-65](). To ensure smooth movement independent of fluctuating hardware refresh rates, `core_delta_time.c` demonstrates delta-time scaling versus fixed-step movement.

- `InitWindow(int width, int height, const char *title)`: Initializes the window and OpenGL context [examples/core/core_basic_window.c:38]().
- `WindowShouldClose()`: Detects if the user pressed `ESC` or clicked the window close button [examples/core/core_basic_window.c:47]().
- `GetFrameTime()`: Returns the time elapsed in seconds since the last frame, used to scale movement velocities uniformly [examples/core/core_delta_time.c:59-64]().
- `SetTargetFPS(int fps)`: Caps the update/draw rate to prevent excessive CPU usage [examples/core/core_delta_time.c:42]().

```mermaid
flowchart TD
    subgraph "CoreInitializationAndLoop"
        A["InitWindow"] --> B["SetTargetFPS"]
        B --> C["WindowShouldClose"]
        C -- "false" --> D["BeginDrawing"]
        D --> E["GetFrameTime"]
        E --> F["ClearBackground & Draw primitives"]
        F --> G["EndDrawing"]
        G --> C
        C -- "true" --> H["CloseWindow"]
    end
```

Sources: [examples/core/core_basic_window.c:33-72](), [examples/core/core_delta_time.c:23-110]()

---

## Input Handling and Input Actions

Raylib provides unified polling for keyboard, mouse, gamepad, and abstract input actions (`core_input_actions.c`), alongside OS-level drag-and-drop file support (`core_drop_files.c`).

### Gamepad, Mouse, and Actions
Input polling allows checking current button states or single-frame presses. The input actions example maps raw hardware events to gameplay intents.

```mermaid
flowchart TD
    subgraph "InputPollingFunctions"
        A["IsKeyDown(KEY_LEFT)"] --> B["UpdatePlayerPosition"]
        C["GetMousePosition"] --> D["GetScreenToWorld2D"]
        E["IsGamepadButtonDown"] --> F["TriggerAction"]
        G["IsFileDropped"] --> H["LoadDroppedFiles"]
    end
```

- `IsFileDropped()` / `LoadDroppedFiles()`: Checks for and retrieves file paths dragged into the application window [examples/core/core_drop_files.c:54-56]().
- `FilePathList` structure: Holds the array of dropped file strings which must be uninitialized via `UnloadDroppedFiles()` [examples/core/core_drop_files.c:56-67]().

Sources: [examples/core/core_drop_files.c:28-108](), [examples/core/core_2d_camera_mouse_zoom.c:48-105]()

---

## 2D and 3D Camera Modes

Raylib provides structural camera types (`Camera2D` and `Camera3D`) to transform world coordinates into screen coordinates.

### 2D Camera Modes & Mouse Zoom
The `core_2d_camera.c` and `core_2d_camera_platformer.c` examples demonstrate various tracking behaviors (centered smoothing, boundary clamping, and screen push bounds). The `core_2d_camera_mouse_zoom.c` example implements mouse-centered zooming using screen-to-world projections.

- `BeginMode2D(Camera2D camera)` / `EndMode2D()`: Activates 2D transformation matrix for rendering [examples/core/core_2d_camera.c:105-116]().
- `GetScreenToWorld2D(Vector2 position, Camera2D camera)`: Maps screen cursor coordinates into world-space coordinates under the current zoom/offset [examples/core/core_2d_camera_mouse_zoom.c:66]().

```mermaid
flowchart TD
    subgraph "Camera2DTransformation"
        A["GetMousePosition"] --> B["GetScreenToWorld2D"]
        B --> C["Update camera.target & camera.zoom"]
        C --> D["BeginMode2D"]
        D --> E["DrawWorldPrimitives"]
        E --> F["EndMode2D"]
    end
```

Sources: [examples/core/core_2d_camera.c:55-116](), [examples/core/core_2d_camera_platformer.c:76-158](), [examples/core/core_2d_camera_mouse_zoom.c:35-125]()

### 3D Cameras and Object Picking
The `core_3d_camera_first_person.c`, `core_3d_camera_fps.c`, and `core_3d_picking.c` examples cover 3D navigation and raycasting collision detection against 3D bounding boxes.

- `UpdateCamera(Camera *camera, int mode)`: Handles built-in movement models like `CAMERA_FIRST_PERSON`, `CAMERA_THIRD_PERSON`, `CAMERA_ORBITAL`, and `CAMERA_FREE` [examples/core/core_3d_camera_first_person.c:121]().
- `GetScreenToWorldRay(Vector2 position, Camera camera)`: Generates a 3D ray starting from the camera position through the screen cursor [examples/core/core_3d_picking.c:65]().
- `GetRayCollisionBox(Ray ray, BoundingBox box)`: Computes intersection parameters between a picking ray and an axis-aligned bounding box [examples/core/core_3d_picking.c:68-70]().

Sources: [examples/core/core_3d_camera_first_person.c:34-121](), [examples/core/core_3d_camera_fps.c:86-140](), [examples/core/core_3d_picking.c:31-73]()

---

## Automation Events

The `core_automation_events.c` example demonstrates recording and replaying user inputs and system events across frames.

- `LoadAutomationEventList(const char *fileName)`: Initializes or loads an event list file (`.rae` or text format) [examples/core/core_automation_events.c:77]().
- `SetAutomationEventList(AutomationEventList *list)`: Sets the active event list for recording inputs automatically [examples/core/core_automation_events.c:78]().
- File-drop loading allows dropping `.rae` event scripts directly into the window to trigger playback and reset the game state [examples/core/core_automation_events.c:98-123]().

```mermaid
flowchart TD
    subgraph "AutomationEventPipeline"
        A["LoadAutomationEventList"] --> B["SetAutomationEventList"]
        B --> C{"IsFileDropped?"}
        C -- "Yes .rae file" --> D["Unload & Load New Automation List"]
        D --> E["Set eventPlaying = true & Reset Player State"]
        C -- "No" --> F["Record or Playback Events per Frame"]
    end
```

Sources: [examples/core/core_automation_events.c:76-186]()

---

# Page: 2D Drawing and Text Examples

# 2D Drawing and Text Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- examples/audio/audio_amp_envelope.c
- examples/audio/audio_amp_envelope.png
- examples/audio/raygui.h
- examples/core/core_scissor_test.c
- examples/core/core_scissor_test.png
- examples/core/core_viewport_scaling.c
- examples/core/core_window_letterbox.c
- examples/core/core_window_letterbox.png
- examples/core/raygui.h
- examples/models/raygui.h
- examples/models/resources/models/iqm/guy.blend
- examples/models/resources/models/iqm/guy.iqm
- examples/models/resources/models/iqm/guyanim.iqm
- examples/shaders/raygui.h
- examples/shaders/shaders_rlgl_compute.c
- examples/shapes/raygui.h
- examples/shapes/shapes_ball_physics.c
- examples/shapes/shapes_ball_physics.png
- examples/shapes/shapes_bouncing_ball.png
- examples/shapes/shapes_collision_area.c
- examples/shapes/shapes_collision_area.png
- examples/shapes/shapes_colors_palette.c
- examples/shapes/shapes_drag_puzzle.c
- examples/shapes/shapes_penrose_tile.c
- examples/shapes/shapes_penrose_tile.png
- examples/text/raygui.h
- examples/text/reasings.h
- examples/text/text_animations.c
- examples/text/text_animations.png
- examples/text/text_codepoints_loading.c
- examples/text/text_font_filters.c
- examples/text/text_font_loading.c
- examples/text/text_font_sdf.c
- examples/text/text_font_sdf.png
- examples/text/text_format_text.c
- examples/text/text_inline_styling.c
- examples/text/text_input_box.c
- examples/text/text_input_box.png
- examples/text/text_rectangle_bounds.c
- examples/text/text_strings_management.c
- examples/text/text_strings_management.png
- examples/textures/raygui.h
- examples/textures/textures_bunnymark.c
- examples/textures/textures_image_drawing.c
- examples/textures/textures_image_text.c
- examples/textures/textures_mouse_painting.c
- examples/textures/textures_mouse_painting.png
- examples/textures/textures_screen_buffer.c
- examples/textures/textures_sprite_explosion.c
- examples/textures/textures_sprite_explosion.png
- projects/VS2022/examples/shapes_penrose_tile.vcxproj
- projects/VS2022/examples/shapes_rlgl_color_wheel.vcxproj
- projects/VS2022/examples/text_animations.vcxproj

</details>



## Purpose and Scope
This page details the example programs residing in `examples/shapes/`, `examples/text/`, and `examples/textures/`. It covers 2D primitive rendering, shape generation algorithms, text rasterization pipelines, Unicode codepoint handling, GPU texture filtering, signed distance fields (SDF), render texture manipulation, and the embedded `raygui` immediate-mode UI library.

Sources: `[examples/shapes/raygui.h:1-15]()`, `[examples/text/text_codepoints_loading.c:1-15]()`

---

## Directory Structure and Naming Conventions
Raylib organizes 2D examples by subsystem module prefix within the `examples/` directory.

| Directory | Prefix | Core Focus |
|---|---|---|
| `examples/shapes/` | `shapes_` | Primitive geometry, collision, L-systems, physics simulation |
| `examples/text/` | `text_` | Font atlases, Unicode codepoints, SDF shaders, text animations |
| `examples/textures/` | `textures_` | Render textures, mouse painting, image drawing, manipulation |

Sources: `[examples/shapes/shapes_penrose_tile.c:1-17]()`, `[examples/text/text_animations.c:1-16]()`

---

## Shapes Examples

### Penrose Tile L-System (`shapes_penrose_tile.c`)
Demonstrates generative geometry using an L-system string production engine (`PenroseLSystem`) and turtle graphics interpretation.

- **State Management:** Uses a global turtle stack `turtleStack` to push and pop drawing origins and angles during traversal (`PushTurtleState`, `PopTurtleState`) `[examples/shapes/shapes_penrose_tile.c:50-57]()`.
- **Config Flags:** Enables MSAA 4X hint via `SetConfigFlags(FLAG_MSAA_4X_HINT)` to smooth geometric boundaries `[examples/shapes/shapes_penrose_tile.c:73]()`.

```mermaid
graph TD
    subgraph "L-System Pipeline"
        Load["LoadPenroseLSystem()"] --> Build["BuildProductionStep()"]
        Build --> Interpret["DrawPenroseLSystem()"]
        Interpret --> Push["PushTurtleState()"]
        Interpret --> Pop["PopTurtleState()"]
    end
```
Title: Penrose Tile L-System Data Flow
Sources: `[examples/shapes/shapes_penrose_tile.c:31-62]()`, `[examples/shapes/shapes_penrose_tile.c:73-84]()`

---

## Text Examples

### Codepoints Loading and Deduplication (`text_codepoints_loading.c`)
Handles multi-byte UTF-8 string scanning and glyph reduction for localized or internationalized font generation.

- **Codepoint Extraction:** `LoadCodepoints(text, &codepointCount)` parses UTF-8 strings into raw integer codepoint arrays `[examples/text/text_codepoints_loading.c:47]()`.
- **Deduplication:** `CodepointRemoveDuplicates()` iterates through the array and strips redundant codepoints to minimize font atlas dimensions `[examples/text/text_codepoints_loading.c:139-165]()`.
- **Font Generation:** `LoadFontEx()` builds the atlas texture using the deduplicated codepoint list `[examples/text/text_codepoints_loading.c:56]()`.

```mermaid
graph LR
    subgraph "Codepoint Pipeline"
        Text["static char *text"] -->|"LoadCodepoints()"| Raw["int *codepoints"]
        Raw -->|"CodepointRemoveDuplicates()"| Clean["int *codepointsNoDups"]
        Clean -->|"LoadFontEx()"| Font["Font font"]
    end
```
Title: Codepoint Loading & Deduplication Pipeline
Sources: `[examples/text/text_codepoints_loading.c:21-65]()`, `[examples/text/text_codepoints_loading.c:139-165]()`

### Signed Distance Fields (`text_font_sdf.c`)
Renders scalable vector-like fonts using Signed Distance Field textures paired with a custom GLSL fragment shader.

- **Data Flow:** TTF file data loaded via `LoadFileData()` is processed through `LoadFontData()` with the `FONT_SDF` flag `[examples/text/text_font_sdf.c:44-65]()`.
- **Shader Activation:** `BeginShaderMode(shader)` applies `resources/shaders/glsl330/sdf.fs` during `DrawTextEx()` execution `[examples/text/text_font_sdf.c:74-115]()`.

Sources: `[examples/text/text_font_sdf.c:40-116]()`

### Text Input Box (`text_input_box.c`)
Implements an interactive text input widget capturing character queues and cursor states.

- **Char Polling:** `GetCharPressed()` pulls ASCII/Unicode characters from raylib's input queue inside an active frame loop `[examples/text/text_input_box.c:57-71]()`.
- **Cursor Rendering:** Computes string widths using `MeasureText()` to position a blinking underscore character `_` `[examples/text/text_input_box.c:107]()`.

Sources: `[examples/text/text_input_box.c:44-114]()`

### Text Animations (`text_animations.c`)
Applies easing curves from `reasings.h` to individual string glyphs.

- **Glyph Isolation:** `TextSubtext()` extracts single characters, recalculating their individual `glyphPosition` and `glyphAlpha` per frame `[examples/text/text_animations.c:76-83]()`.
- **Easing Integration:** Uses `EaseSineIn()`, `EaseSineOut()`, and `EaseSineInOut()` to compute waving, flashing, and shaking trajectories `[examples/text/text_animations.c:85-126]()`.

Sources: `[examples/text/text_animations.c:20-34]()`, `[examples/text/text_animations.c:76-146]()`

---

## Textures Examples

### Mouse Painting (`textures_mouse_painting.c`)
Maintains a persistent drawing surface via off-screen render targets.

- **Canvas Operations:** `LoadRenderTexture()` initializes the target canvas `[examples/textures/textures_mouse_painting.c:63]()`. Drawing operations are wrapped between `BeginTextureMode(target)` and `EndTextureMode()` `[examples/textures/textures_mouse_painting.c:122-124]()`.
- **GPU-to-CPU Readback:** `LoadImageFromTexture()` downloads the texture data from VRAM to RAM, allowing `ExportImage()` to save disk files `[examples/textures/textures_mouse_painting.c:156-158]()`.

```mermaid
graph TD
    subgraph "Mouse Painting Pipeline"
        Input["GetMousePosition()"] --> Check["IsMouseButtonDown()"]
        Check -->|"Draw Circle"| TexMode["BeginTextureMode(target)"]
        TexMode --> Draw["DrawCircle()"]
        Draw --> EndTex["EndTextureMode()"]
        EndTex --> Screen["DrawTextureRec(target.texture)"]
    end
```
Title: Mouse Painting Render Flow
Sources: `[examples/textures/textures_mouse_painting.c:63-68]()`, `[examples/textures/textures_mouse_painting.c:117-125]()`, `[examples/textures/textures_mouse_painting.c:156-160]()`

### Image Text (`textures_image_text.c`)
Demonstrates rasterizing custom fonts directly onto CPU-resident image buffers before GPU upload.

- **Image Drawing:** `ImageDrawTextEx(&parrots, font, ...)` renders text directly into the raw pixel buffer of a loaded image `[examples/textures/textures_image_text.c:42]()`.
- **GPU Upload:** `LoadTextureFromImage(parrots)` uploads the modified image to VRAM, after which `UnloadImage()` frees CPU memory `[examples/textures/textures_image_text.c:44-45]()`.

Sources: `[examples/textures/textures_image_text.c:30-46]()`

---

## raygui Immediate-Mode GUI

`raygui.h` is a single-header immediate-mode library included across multiple example directories (`examples/shapes/`, `examples/text/`, `examples/textures/`).

- **Architecture:** Operates without retained widget state. Functions like `GuiButton()` evaluate input collisions and return state flags immediately within the current frame loop.
- **Styling System:** Uses a static `guiStyle` array where base properties configure individual control traits and extended properties handle global metrics (text size, spacing, background colors) `[examples/shapes/raygui.h:71-90]()`.

```mermaid
graph LR
    subgraph "Code Entity Space"
        App["main()"] -->|"GuiButton()"| Raygui["raygui.h"]
        Raygui -->|"CheckCollisionPointRec()"| Core["rcore.c"]
        Raygui -->|"DrawRectangleRec()"| Shapes["rshapes.c"]
        Core -->|"GetMousePosition()"| Raygui
    end
```
Title: raygui Interaction Architecture
Sources: `[examples/shapes/raygui.h:1-15]()`, `[examples/shapes/raygui.h:71-90]()`

---

# Page: 3D and Model Examples

# 3D and Model Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- examples/core/core_vr_simulator.c
- examples/core/core_window_should_close.c
- examples/core/core_window_should_close.png
- examples/models/models_animation_blend_custom.c
- examples/models/models_animation_blending.c
- examples/models/models_animation_timing.c
- examples/models/models_basic_voxel.c
- examples/models/models_basic_voxel.png
- examples/models/models_bone_socket.c
- examples/models/models_box_collisions.c
- examples/models/models_first_person_maze.c
- examples/models/models_first_person_maze.png
- examples/models/models_geometric_shapes.c
- examples/models/models_geometric_shapes.png
- examples/models/models_mesh_generation.c
- examples/models/models_mesh_picking.c
- examples/models/models_orthographic_projection.c
- examples/models/models_rlgl_solar_system.c
- examples/models/models_waving_cubes.c
- examples/models/models_waving_cubes.png
- examples/models/resources/shaders/glsl100/cubemap.fs
- examples/models/resources/shaders/glsl100/cubemap.vs
- examples/models/resources/shaders/glsl100/skybox.fs
- examples/models/resources/shaders/glsl100/skybox.vs
- examples/models/resources/shaders/glsl330/cubemap.fs
- examples/models/resources/shaders/glsl330/cubemap.vs
- examples/models/resources/shaders/glsl330/skybox.fs
- examples/models/resources/shaders/glsl330/skybox.vs
- examples/models/resources/skybox.png
- examples/others/raylib_opengl_interop.c
- examples/others/raylib_opengl_interop.png
- examples/shaders/shaders_basic_lighting.c
- examples/shaders/shaders_basic_lighting.png
- examples/shaders/shaders_custom_uniform.c
- examples/shaders/shaders_game_of_life.c
- examples/shaders/shaders_model_shader.c
- examples/shaders/shaders_postprocessing.c
- examples/shaders/shaders_shapes_textures.c
- examples/shaders/shaders_texture_outline.c
- examples/shaders/shaders_texture_outline.png
- examples/shapes/shapes_basic_shapes.c
- examples/textures/textures_clipboard_image.c
- examples/textures/textures_clipboard_image.png
- examples/textures/textures_framebuffer_rendering.c
- examples/textures/textures_framebuffer_rendering.png
- projects/VS2022/examples/core_window_should_close.vcxproj
- projects/VS2022/examples/shapes_clock_of_clocks.vcxproj

</details>



This page walks through the examples in `examples/models/` and related 3D utilities. These examples cover 3D model file loading (OBJ, GLTF, VOX, M3D, IQM), skeletal animation (including GPU skinning via `SUPPORT_GPU_SKINNING` and runtime blending), procedural mesh generation (`GenMesh*`), cubicmap maze navigation, ray-mesh collision and picking, skyboxes, decals, and low-level matrix manipulation using `rlgl`. For shader-focused examples applied to models, see page 6.4.

---

## Camera Setup in Model Examples

Every model example configures a `Camera3D` (aliased as `Camera`) struct and updates it each frame using `UpdateCamera()` or `UpdateCameraPro()`. The camera mode dictates how mouse, keyboard, or gamepad inputs map to position and orientation updates.

| Mode Constant | Typical Usage in `examples/models/` |
|---|---|
| `CAMERA_ORBITAL` | Static model viewing/generation: auto-orbits around a target vector [examples/models/models_mesh_generation.c:75]() |
| `CAMERA_FIRST_PERSON` | Maze navigation and mesh picking: WASD movement with mouse look [examples/models/models_first_person_maze.c:67](), [examples/models/models_mesh_picking.c:77]() |
| `CAMERA_FREE` | Unconstrained free-flight camera |
| `CAMERA_THIRD_PERSON` | Following a target entity (e.g., `models_decals.c`) |

**Diagram: Camera Data Structure and Update Flow**

```mermaid
flowchart TD
    subgraph "Camera Data"
        pos["position: Vector3"]
        tgt["target: Vector3"]
        up["up: Vector3"]
        fovy["fovy: float"]
        proj["projection: CameraProjection"]
    end
    
    subgraph "raylib Core Functions"
        UpdateCamera["UpdateCamera(Camera *camera, int mode)"]
        BeginMode3D["BeginMode3D(Camera camera)"]
    end
    
    pos & tgt & up & fovy & proj --> UpdateCamera
    UpdateCamera --> BeginMode3D
```
Sources: [examples/models/models_mesh_generation.c:60](), [examples/models/models_mesh_picking.c:37-43]()

---

## Loading and Rendering Models

### Supported File Formats

`LoadModel()` inspects file extensions to dispatch parsing to internal libraries or third-party loaders.

| Extension | Format Name | Backend Parser / Notes |
|---|---|---|
| `.obj` / `.mtl` | Wavefront OBJ | Text parser; loads associated material libraries [examples/models/models_mesh_picking.c:46]() |
| `.gltf` / `.glb` | GL Transmission Format | Uses `cgltf` [examples/models/models_loading_gltf.c:53]() |
| `.iqm` | Inter-Quake Model | Binary skeletal format |
| `.vox` | MagicaVoxel | Uses `vox_loader` for voxel grid extraction |
| `.m3d` | Model 3D | Uses `m3d.h` for advanced skeletal meshes [examples/models/models_loading_m3d.c:47]() |

**Diagram: Model Loading and Rendering Flow**

```mermaid
flowchart LR
    subgraph "File Parsing"
        filePath[""file.obj / .glb / .vox / .m3d""] --> LoadModel["LoadModel()"]
    end
    
    subgraph "Data Structures"
        LoadModel --> ModelStruct["Model struct\n(meshCount, materialCount, meshes[], materials[])"]
        Texture["Texture2D\nLoadTexture()"] --> MaterialMap["materials[0].maps[MATERIAL_MAP_DIFFUSE].texture"]
    end
    
    subgraph "Draw Execution"
        ModelStruct --> DrawModel["DrawModel()"]
        MaterialMap --> DrawModel
        DrawModel --> EndMode3D["EndMode3D()"]
    end
```
Sources: [examples/models/models_mesh_picking.c:46-48](), [examples/models/models_loading_gltf.c:53]()

---

## Skeletal Animation and Blending

Raylib supports both CPU and GPU skinning pathways for skeletal animations loaded via `LoadModelAnimations()`.

### Animation Blending (`models_animation_blending.c`)

Animation blending allows smooth transitions between distinct animation tracks (e.g., walking and running):
1. Two animations are evaluated simultaneously (`animIndex0` and `animIndex1`) [examples/models/models_animation_blending.c:80-83]().
2. The `animBlendFactor` variable interpolates between the two poses over a set `animBlendTime` [examples/models/models_animation_blending.c:87-90]().
3. **GPU Skinning Warning:** When `SUPPORT_GPU_SKINNING` is enabled at compile time, CPU-side vertex transformation buffers are skipped, and skinning computations are offloaded to vertex shaders such as `resources/shaders/glsl330/skinning.vs` [examples/models/models_animation_blending.c:56-68]().

Sources: [examples/models/models_animation_blending.c:56-91]()

---

## Procedural Mesh Generation and Cubicmaps

### Parametric Mesh Generation (`models_mesh_generation.c`)

Raylib provides native procedural mesh generators. `models_mesh_generation.c` wraps these generators in `LoadModelFromMesh()` [examples/models/models_mesh_generation.c:44-52]():
- `GenMeshPlane()`: Flat subdivided grid.
- `GenMeshCube()`: Box geometry.
- `GenMeshSphere()` / `GenMeshHemiSphere()`: UV spheres.
- `GenMeshCylinder()`: Cylinders and cones.
- `GenMeshTorus()` / `GenMeshKnot()`: Complex toroidal structures.
- `GenMeshPoly()`: Regular polygonal prisms.
- `GenMeshCustom()`: Demonstrates manual allocation of `mesh.vertices`, `mesh.normals`, and `mesh.texcoords` [examples/models/models_mesh_generation.c:146-154]().

### First-Person Maze (`models_first_person_maze.c`)

This example uses `GenMeshCubicmap()` to parse an image (`resources/cubicmap.png`) into a 3D wall layout, mapping a texture atlas (`resources/cubicmap_atlas.png`) to the resulting geometry [examples/models/models_first_person_maze.c:40-47](). Collision detection reads image color data (`LoadImageColors()`) around the player's 2D cell coordinates to restrict movement against walls [examples/models/models_first_person_maze.c:50-102]().

Sources: [examples/models/models_mesh_generation.c:44-52](), [examples/models/models_mesh_generation.c:146-154](), [examples/models/models_first_person_maze.c:40-102]()

---

## Mesh Picking and Collision (`models_mesh_picking.c`)

Mesh picking transforms screen space coordinates into world space raycasts to query intersections against geometric primitives and loaded meshes.

1. **Ray Generation:** `GetScreenToWorldRay()` generates a `Ray` originating from the camera through the mouse position [examples/models/models_mesh_picking.c:94]().
2. **Broad-Phase Collision:** Tests against bounding volumes using `GetRayCollisionBox()` or `GetRayCollisionSphere()` [examples/models/models_mesh_picking.c:119](), [examples/models/models_mesh_picking.c:129]().
3. **Narrow-Phase Collision:** If the bounding box is hit, `GetRayCollisionMesh()` iterates over model meshes (`tower.meshes[m]`) utilizing `tower.transform` to find the exact triangle intersection [examples/models/models_mesh_picking.c:139-152]().

Sources: [examples/models/models_mesh_picking.c:94-152]()

---

## Low-Level Rendering and OpenGL Interoperability

### Hierarchical Transforms (`models_rlgl_solar_system.c`)

The `rlgl` module exposes immediate-mode OpenGL 1.1 style state management and matrix stack operations, as seen in `models_rlgl_solar_system.c`:
- `rlPushMatrix()` / `rlPopMatrix()`: Manage the matrix stack for parent-child orbital hierarchies [examples/models/models_rlgl_solar_system.c:83-86]().
- `rlRotatef()`, `rlTranslatef()`, `rlScalef()`: Apply direct transformations to the active matrix [examples/models/models_rlgl_solar_system.c:88-95]().
- `rlBegin()` / `rlVertex3f()` / `rlEnd()`: Submit raw geometry directly to the render batch [examples/models/models_rlgl_solar_system.c:142-151]().

### OpenGL Interoperability (`raylib_opengl_interop.c`)

For applications mixing raylib with custom raw OpenGL code, `rlDrawRenderBatchActive()` must be called to flush pending raylib draw batches before issuing raw graphics commands [examples/others/raylib_opengl_interop.c:132](). Custom shaders query raylib matrices via `rlGetMatrixModelview()` and `rlGetMatrixProjection()` [examples/others/raylib_opengl_interop.c:144]().

Sources: [examples/models/models_rlgl_solar_system.c:83-105](), [examples/models/models_rlgl_solar_system.c:142-155](), [examples/others/raylib_opengl_interop.c:132-150]()

---

# Page: Shader Examples

# Shader Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- examples/audio/audio_sound_positioning.c
- examples/audio/audio_sound_positioning.png
- examples/core/core_compute_hash.c
- examples/core/core_highdpi_testbed.c
- examples/models/models_decals.c
- examples/models/models_loading_iqm.c
- examples/models/models_loading_m3d.c
- examples/others/rlgl_standalone.c
- examples/shaders/resources/shaders/glsl100/ascii.fs
- examples/shaders/resources/shaders/glsl100/cubes_panning.fs
- examples/shaders/resources/shaders/glsl100/eratosthenes.fs
- examples/shaders/resources/shaders/glsl100/hybrid_raster.fs
- examples/shaders/resources/shaders/glsl100/hybrid_raymarch.fs
- examples/shaders/resources/shaders/glsl100/julia_set.fs
- examples/shaders/resources/shaders/glsl100/lights_bloom.fs
- examples/shaders/resources/shaders/glsl100/lights_bloom.vs
- examples/shaders/resources/shaders/glsl100/lights_bloom_post.fs
- examples/shaders/resources/shaders/glsl100/palette_switch.fs
- examples/shaders/resources/shaders/glsl100/pbr.fs
- examples/shaders/resources/shaders/glsl100/pbr.vs
- examples/shaders/resources/shaders/glsl100/raymarching.fs
- examples/shaders/resources/shaders/glsl120/ascii.fs
- examples/shaders/resources/shaders/glsl120/hybrid_raymarch.fs
- examples/shaders/resources/shaders/glsl120/julia_set.fs
- examples/shaders/resources/shaders/glsl120/palette_switch.fs
- examples/shaders/resources/shaders/glsl120/pbr.fs
- examples/shaders/resources/shaders/glsl120/pbr.vs
- examples/shaders/resources/shaders/glsl120/raymarching.fs
- examples/shaders/resources/shaders/glsl120/wave.fs
- examples/shaders/resources/shaders/glsl330/ascii.fs
- examples/shaders/resources/shaders/glsl330/deferred_shading.fs
- examples/shaders/resources/shaders/glsl330/deferred_shading.vs
- examples/shaders/resources/shaders/glsl330/eratosthenes.fs
- examples/shaders/resources/shaders/glsl330/gbuffer.fs
- examples/shaders/resources/shaders/glsl330/gbuffer.vs
- examples/shaders/resources/shaders/glsl330/hybrid_raster.fs
- examples/shaders/resources/shaders/glsl330/hybrid_raymarch.fs
- examples/shaders/resources/shaders/glsl330/julia_set.fs
- examples/shaders/resources/shaders/glsl330/lights_bloom.fs
- examples/shaders/resources/shaders/glsl330/lights_bloom.vs
- examples/shaders/resources/shaders/glsl330/lights_bloom_post.fs
- examples/shaders/resources/shaders/glsl330/palette_switch.fs
- examples/shaders/resources/shaders/glsl330/pbr.fs
- examples/shaders/resources/shaders/glsl330/pbr.vs
- examples/shaders/resources/shaders/glsl330/raymarching.fs
- examples/shaders/resources/shaders/glsl330/reload.fs
- examples/shaders/shaders_ascii_rendering.c
- examples/shaders/shaders_ascii_rendering.png
- examples/shaders/shaders_hot_reloading.c
- examples/shaders/shaders_hot_reloading.png
- examples/shaders/shaders_julia_set.c
- examples/shaders/shaders_julia_set.png
- examples/shaders/shaders_lights_bloom.c
- examples/shaders/shaders_lights_bloom.png
- examples/shaders/shaders_shadowmap_rendering.c
- examples/shapes/shapes_lines_drawing.c
- examples/shapes/shapes_lines_drawing.png
- examples/shapes/shapes_math_sine_cosine.c
- examples/shapes/shapes_starfield_effect.c
- examples/text/text_words_alignment.c
- examples/textures/resources/road.png
- examples/textures/textures_textured_curve.c
- examples/textures/textures_textured_curve.png
- projects/VS2022/examples/textures_textured_curve.vcxproj

</details>



This page walks through the examples in the `examples/shaders/` directory and related low-level OpenGL examples in `examples/others/`, covering how raylib loads and applies GLSL shaders, how uniforms are managed, and how to use `rlgl.h` independently of the full raylib API. For background on the shader and render pipeline that these examples exercise, see the Rendering Pipeline page ([2.3]()). For the shader-related API surface (`LoadShader`, `BeginShaderMode`, `SetShaderValue`), see Window and Core Functions ([4.1]()).

---

## Directory Structure and GLSL Version Conventions

All shader examples follow a consistent layout: a C source file in `examples/shaders/` (or `examples/others/`) and paired GLSL shader files under a versioned resource subdirectory.

| GLSL subdirectory | OpenGL target | `GLSL_VERSION` macro |
|---|---|---|
| `glsl100/` | OpenGL ES 2.0 / WebGL | `100` |
| `glsl120/` | OpenGL 2.1 legacy | `120` |
| `glsl330/` | OpenGL 3.3 Core | `330` |

The C examples select the correct shader file at runtime using `TextFormat` and a platform-conditional define:

```c
// Pattern used in shaders_julia_set.c
#if defined(PLATFORM_DESKTOP)
    #define GLSL_VERSION            330
#else   // PLATFORM_ANDROID, PLATFORM_WEB
    #define GLSL_VERSION            100
#endif
```
[examples/shaders/shaders_julia_set.c:25-29]()

The resource path is then constructed as `"resources/shaders/glsl%i/shader_name.fs"` with `GLSL_VERSION` substituted.

**Diagram: Example file → shader resource mapping**

```mermaid
graph LR
  subgraph "C_Sources"
    A["shaders_julia_set.c"]
    B["shaders_raymarching.c"]
    C["shaders_palette_switch.c"]
    D["shaders_shadowmap_rendering.c"]
    E["shaders_ascii_rendering.c"]
    F["rlgl_standalone.c"]
  end
  subgraph "glsl100/"
    A1["julia_set.fs"]
    B1["raymarching.fs"]
    C1["palette_switch.fs"]
    D1["shadowmap.fs"]
    E1["ascii.fs"]
  end
  subgraph "glsl330/"
    A2["julia_set.fs"]
    B2["raymarching.fs"]
    C2["palette_switch.fs"]
    D2["shadowmap.fs"]
    E2["ascii.fs"]
  end
  A --> A1
  A --> A2
  B --> B1
  B --> B2
  C --> C1
  C --> C2
  D --> D1
  D --> D2
  E --> E1
  E --> E2
  F -. "no_shader_files\n(uses_rlgl_defaults)" .-> F
```

Sources: [examples/shaders/shaders_julia_set.c:25-29](), [examples/shaders/shaders_shadowmap_rendering.c:23-27](), [examples/shaders/shaders_ascii_rendering.c:20-24]()

---

## Core Shader API Pattern

Every shader example in this category follows the same lifecycle:

**Diagram: Shader lifecycle API calls**

```mermaid
sequenceDiagram
  participant App
  participant raylib
  App->>raylib: "LoadShader(vsPath, fsPath)"
  App->>raylib: "GetShaderLocation(shader, uniformName)"
  App->>raylib: "SetShaderValue(shader, loc, value, type)"
  loop "each frame"
    App->>raylib: "BeginDrawing()"
    App->>raylib: "BeginShaderMode(shader)"
    App->>raylib: "DrawTexture / DrawRectangle / ..."
    App->>raylib: "EndShaderMode()"
    App->>raylib: "EndDrawing()"
  end
  App->>raylib: "UnloadShader(shader)"
```

Key notes:
- Passing `0` (NULL) for the vertex shader argument to `LoadShader` uses raylib's built-in default vertex shader [examples/shaders/shaders_julia_set.c:60]().
- `GetShaderLocation` returns `-1` if the uniform name is not found in the compiled shader [examples/shaders/shaders_julia_set.c:73]().
- `SHADER_UNIFORM_VEC2`, `SHADER_UNIFORM_FLOAT`, etc. are the type tags for `SetShaderValue` [examples/shaders/shaders_julia_set.c:79-81]().

Sources: [examples/shaders/shaders_julia_set.c:58-81](), [examples/shaders/shaders_palette_switch.c:94-119]()

---

## Julia Set Example

**File:** `examples/shaders/shaders_julia_set.c`  
**Shaders:** `resources/shaders/glsl{100,120,330}/julia_set.fs`

This example renders an interactive Julia set fractal entirely on the GPU. The C code is responsible only for state management and uniform upload; all per-pixel iteration happens in the fragment shader.

### Technique

The fragment shader receives the complex constant `c`, a `zoom` scalar, and a `vec2 offset`. Each fragment computes the iteration count for `z² + c` (where `z` starts at a screen-space coordinate). The escape count is mapped to an HSV color via the helper `Hsv2rgb`.

| Uniform | Type | Purpose |
|---|---|---|
| `c` | `vec2` | Real and imaginary parts of the Julia constant |
| `zoom` | `float` | Viewport scale factor |
| `offset` | `vec2` | Pan offset in fractal coordinates |

[examples/shaders/shaders_julia_set.c:74-81]()

The render-to-texture pattern is used: a `RenderTexture2D` is drawn into with a plain `DrawRectangle`, then the texture is drawn with `BeginShaderMode(shader)` active so the fragment shader processes every pixel [examples/shaders/shaders_julia_set.c:160-175]().

### GLSL 100 Limitation

The GLSL 100 version cannot use `break` in the iteration loop because the loop bound must be a constant. It uses a workaround that tracks iteration count via a separate `iter` variable:

[examples/shaders/resources/shaders/glsl100/julia_set.fs:59-66]()

### Interaction

| Key / Mouse | Action |
|---|---|
| `1`–`6` | Preset `c` values from `pointsOfInterest` [examples/shaders/shaders_julia_set.c:102-107]() |
| `R` | Reset zoom and offset [examples/shaders/shaders_julia_set.c:113-120]() |
| `SPACE` | Pause `c` animation [examples/shaders/shaders_julia_set.c:122]() |
| Left mouse | Zoom in and pan [examples/shaders/shaders_julia_set.c:132-148]() |
| Right mouse | Zoom out and pan [examples/shaders/shaders_julia_set.c:132-148]() |

Sources: [examples/shaders/shaders_julia_set.c:52-203](), [examples/shaders/resources/shaders/glsl100/julia_set.fs:1-82]()

---

## Shadow Mapping Example

**File:** `examples/shaders/shaders_shadowmap_rendering.c`  
**Shaders:** `resources/shaders/glsl{100,330}/shadowmap.vs`, `shadowmap.fs`

This example implements a basic shadow mapping algorithm using a two-pass rendering technique.

### Implementation Details

1.  **Pass 1 (Depth Pass):** The scene is rendered from the light's point of view into a depth-only `RenderTexture2D` [examples/shaders/shaders_shadowmap_rendering.c:155-165](). The `lightCamera` uses `CAMERA_ORTHOGRAPHIC` for directional lights [examples/shaders/shaders_shadowmap_rendering.c:92]().
2.  **Pass 2 (Lighting Pass):** The scene is rendered from the player's point of view. The shadow map texture is bound to a specific slot [examples/shaders/shaders_shadowmap_rendering.c:174-177](). The fragment shader compares the fragment's depth against the value in the shadow map to determine if it is in shadow.

### Uniforms and Locations

| Uniform | Type | Purpose |
|---|---|---|
| `lightVP` | `mat4` | Light View-Projection matrix |
| `shadowMap` | `sampler2D` | The depth texture from Pass 1 |
| `lightDir` | `vec3` | Direction of the light source |
| `viewPos` | `vec3` | Camera position for specular/lighting [examples/shaders/shaders_shadowmap_rendering.c:61]() |

Sources: [examples/shaders/shaders_shadowmap_rendering.c:38-208]()

---

## PBR (Physically Based Rendering) Example

**Shaders:** `resources/shaders/glsl{100,120,330}/pbr.vs`, `pbr.fs`

Demonstrates high-quality material rendering using the Cook-Torrance BRDF model.

### Key Shader Components

The PBR shader implements standard physically-based functions:
*   `SchlickFresnel`: Calculates reflectivity based on view angle [examples/shaders/resources/shaders/glsl100/pbr.fs:59-62]().
*   `GgxDistribution`: Normal Distribution Function (NDF) [examples/shaders/resources/shaders/glsl100/pbr.fs:64-70]().
*   `GeomSmith`: Geometry shadowing/masking function [examples/shaders/resources/shaders/glsl100/pbr.fs:72-80]().

### Texture Maps (MRA)

The shader supports a packed MRA map (Metallic, Roughness, Ambient Occlusion):
*   **R**: Metallic value [examples/shaders/resources/shaders/glsl100/pbr.fs:94]().
*   **G**: Roughness value [examples/shaders/resources/shaders/glsl100/pbr.fs:95]().
*   **B**: Ambient Occlusion [examples/shaders/resources/shaders/glsl100/pbr.fs:96]().

It also handles Normal Mapping via TBN (Tangent, Bitangent, Normal) matrix transformation in the vertex shader [examples/shaders/resources/shaders/glsl100/pbr.vs:70]() and fragment shader [examples/shaders/resources/shaders/glsl100/pbr.fs:104]().

Sources: [examples/shaders/resources/shaders/glsl100/pbr.vs:1-74](), [examples/shaders/resources/shaders/glsl100/pbr.fs:1-161]()

---

## ASCII Rendering Example

**File:** `examples/shaders/shaders_ascii_rendering.c`  
**Shaders:** `resources/shaders/glsl{100,120,330}/ascii.fs`

A post-processing effect that converts the screen output into ASCII characters.

### Technique

The C code renders the scene to a `RenderTexture2D` [examples/shaders/shaders_ascii_rendering.c:83-89](). This texture is then drawn to the screen using the ASCII shader [examples/shaders/shaders_ascii_rendering.c:94-100](). The shader uses a `fontSize` uniform to determine the grid size for the character replacement [examples/shaders/shaders_ascii_rendering.c:79]().

Sources: [examples/shaders/shaders_ascii_rendering.c:29-121]()

---

## Raymarching Example

**Shaders:** `resources/shaders/glsl{100,120,330}/raymarching.fs`

The raymarching shader builds a full 3D scene using Signed Distance Functions (SDFs).

### SDF Primitives

The shader implements distance functions for various shapes:
*   `sdSphere`: [examples/shaders/resources/shaders/glsl100/raymarching.fs:50-53]()
*   `sdBox`: [examples/shaders/resources/shaders/glsl100/raymarching.fs:55-59]()
*   `sdTorus`: [examples/shaders/resources/shaders/glsl100/raymarching.fs:71-74]()
*   `sdHexPrism`: [examples/shaders/resources/shaders/glsl100/raymarching.fs:76-86]()

It also supports boolean operations like subtraction (`opS`) [examples/shaders/resources/shaders/glsl100/raymarching.fs:193-196]() and union (`opU`) [examples/shaders/resources/shaders/glsl100/raymarching.fs:198-201]().

Sources: [examples/shaders/resources/shaders/glsl100/raymarching.fs:1-236]()

---

## Palette Switching Example

**File:** `examples/shaders/shaders_palette_switch.c`  
**Shaders:** `resources/shaders/glsl{100,330}/palette_switch.fs`

Demonstrates indexed-color rendering by replacing specific pixel values with colors from a predefined palette.

### Uniform Upload

The C code sends an array of RGB triplets using `SetShaderValueV`:
```c
SetShaderValueV(shader, paletteLoc, palettes[currentPalette], SHADER_UNIFORM_IVEC3, COLORS_PER_PALETTE);
```
[examples/shaders/shaders_palette_switch.c:119]()

### Drawing Strategy

The example draws rectangles where the "color" is actually the index in the palette (e.g., `(Color){ i, i, i, 255 }`) [examples/shaders/shaders_palette_switch.c:134](). The shader then uses this index to look up the actual RGB color.

Sources: [examples/shaders/shaders_palette_switch.c:82-157](), [examples/shaders/resources/shaders/glsl100/palette_switch.fs:1-43]()

---

## Additional Shader Techniques (Bloom, Hot Reloading, Custom Uniforms, Normal Mapping, and rlgl Interop)

Beyond the core fractal, shadow mapping, and PBR examples, raylib provides examples demonstrating advanced postprocessing and low-level pipeline integrations:

- **Bloom (`shaders_lights_bloom.c`)**: Combines multiple render passes to extract bright highlights and apply a blur filter, adding glow effects to scene objects.
- **Hot Reloading (`shaders_hot_reloading.c`)**: Monitors shader files on disk for modification timestamps and automatically reloads them via `UnloadShader` and `LoadShader` at runtime without restarting the application.
- **Custom Uniforms & Postprocessing (`shaders_custom_uniforms.c`, `shaders_postprocessing.c`)**: Illustrates passing custom vectors, matrices, and time values into shaders, as well as chaining multiple postprocessing filters across framebuffers.
- **Normal Mapping (`shaders_normal_mapping.c`)**: Encodes surface details using tangent-space normal maps combined with directional lights.
- **rlgl Interop (`examples/others/rlgl_standalone.c`)**: Shows how `rlgl.h` acts as an immediate-mode OpenGL abstraction layer (`rlVertex`, `rlTranslate`, `rlLoadShader`), allowing developers to bypass high-level raylib abstractions and program directly against underlying OpenGL contexts [examples/others/rlgl_standalone.c:1-67]().

Sources: [examples/others/rlgl_standalone.c:1-67]()

---

## Comparison: Usage Tiers

| Tier | API surface | Window management | Shader loading | Example |
|---|---|---|---|---|
| Full raylib | `raylib.h` | `InitWindow` / `CloseWindow` | `LoadShader` | `shaders_julia_set.c` |
| raylib + PBR | `raylib.h` + `rmodels.h` | `InitWindow` | `LoadShader` + `materials[i].shader` | `shaders_shadowmap_rendering.c` |
| Post-processing | `raylib.h` | `InitWindow` | `BeginShaderMode` | `shaders_ascii_rendering.c` |

Sources: [examples/shaders/shaders_julia_set.c:56-60](), [examples/shaders/shaders_shadowmap_rendering.c:50-81](), [examples/shaders/shaders_ascii_rendering.c:36-94]()

---

# Page: Audio Examples

# Audio Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- examples/audio/audio_mixed_processor.c
- examples/audio/audio_mixed_processor.png
- examples/audio/audio_module_playing.c
- examples/audio/audio_module_playing.png
- examples/audio/audio_music_stream.c
- examples/audio/audio_raw_stream.c
- examples/audio/audio_sound_loading.c
- examples/audio/audio_sound_multi.c
- examples/audio/audio_stream_callback.c
- examples/audio/audio_stream_callback.png
- examples/core/core_input_virtual_controls.c
- examples/core/core_input_virtual_controls.png
- examples/core/core_render_texture.c
- examples/core/msf_gif.h
- examples/models/models_skybox_rendering.c
- examples/models/models_skybox_rendering.png
- examples/others/embedded_files_loading.c
- examples/others/resources/audio_data.h
- examples/others/resources/image_data.h
- examples/shaders/shaders_hybrid_rendering.c
- examples/shaders/shaders_vertex_displacement.c
- examples/text/text_3d_drawing.c
- examples/text/text_unicode_ranges.c
- projects/VS2022/examples/audio_sound_multi.vcxproj
- projects/VS2022/examples/models_skybox_rendering.vcxproj

</details>



This page walks through the examples in the `examples/audio/` directory, describing what each demonstrates, which API functions it exercises, and the patterns it establishes. For the underlying API reference (`InitAudioDevice`, `LoadSound`, `LoadMusicStream`, `AudioStream`, etc.) see [Audio System](). For the bundled decoders (miniaudio, dr_wav, dr_mp3, stb_vorbis, jar_xm) that make these formats work, see [Audio Libraries]().

---

## Example Inventory

| File | Complexity | Formats Used | Primary APIs Demonstrated |
|---|---|---|---|
| `examples/audio/audio_sound_loading.c` | ★☆☆☆ | WAV, OGG | `LoadSound`, `PlaySound`, `StopSound`, `UnloadSound` |
| `examples/audio/audio_music_stream.c` | ★☆☆☆ | MP3 | `LoadMusicStream`, `UpdateMusicStream`, `SetMusicPan`, `SetMusicVolume` |
| `examples/audio/audio_module_playing.c` | ★☆☆☆ | XM | `LoadMusicStream`, `SetMusicPitch`, `music.looping` |
| `examples/audio/audio_raw_stream.c` | ★★★☆ | PCM (synthesized) | `LoadAudioStream`, `SetAudioStreamBufferSizeDefault`, `UpdateAudioStream` |
| `examples/audio/audio_stream_callback.c` | ★★★☆ | PCM (callbacks) | `LoadAudioStream`, `SetAudioStreamCallback` |
| `examples/audio/audio_mixed_processor.c` | ★★★★ | WAV, MP3 | `AttachAudioMixedProcessor`, `DetachAudioMixedProcessor` |
| `examples/audio/audio_sound_positioning.c` | ★★☆☆ | WAV | `SetSoundVolume`, `SetSoundPan`, `IsSoundPlaying` |

Sources: [examples/audio/audio_sound_loading.c:1-71](), [examples/audio/audio_music_stream.c:1-144](), [examples/audio/audio_module_playing.c:1-162](), [examples/audio/audio_raw_stream.c:1-146](), [examples/audio/audio_stream_callback.c:1-246](), [examples/audio/audio_mixed_processor.c:1-126]()

---

## Common Initialization and Teardown

All audio examples follow the same device lifecycle:

```c
InitWindow(...);
InitAudioDevice();        // opens the audio device via miniaudio
  ... load and play audio ...
CloseAudioDevice();       // stops all streams, releases device
CloseWindow();
```

`InitAudioDevice` must be called before any audio API [examples/audio/audio_music_stream.c:30-30](). `CloseAudioDevice` automatically stops any active music streams [examples/audio/audio_music_stream.c:138-138](). The audio device is a singleton — one call per application.

### Audio Type Hierarchy

```mermaid
graph TD
    A["InitAudioDevice()"] --> B["Sound\n(fully buffered in RAM)"]
    A --> C["Music\n(streaming, file-backed)"]
    A --> D["AudioStream\n(raw PCM, user-filled)"]
    B --> B1["LoadSound()\nLoadWave()\nLoadSoundFromWave()"]
    C --> C1["LoadMusicStream()\nWAV / MP3 / OGG / FLAC / XM / MOD / QOA"]
    D --> D1["LoadAudioStream(sampleRate, sampleSize, channels)"]
```

Sources: [examples/audio/audio_sound_loading.c:36-41](), [examples/audio/audio_music_stream.c:30-34](), [examples/audio/audio_raw_stream.c:36-43]()

---

## audio_sound_loading — Sound Loading

**File:** `examples/audio/audio_sound_loading.c`

This is the simplest audio example. It loads short sound effects fully into RAM and plays them on key press.

**Key pattern:**

1. Call `LoadSound(path)` — decodes the file and uploads PCM to an internal audio buffer.
2. Call `PlaySound(sound)` on each key press.
3. Call `StopSound(sound)` to halt playback immediately.
4. Call `UnloadSound(sound)` at shutdown.

`Sound` is a value type. Multiple calls to `PlaySound` on the same `Sound` restart from the beginning. For simultaneous playback of the same file, use `LoadSoundAlias` or load multiple `Sound` instances.

Sources: [examples/audio/audio_sound_loading.c:1-71]()

---

## audio_music_stream — Music Streaming

**File:** `examples/audio/audio_music_stream.c`

Demonstrates streaming a large MP3 file without loading it entirely into RAM. The `Music` type maintains a streaming buffer that must be refilled every frame.

**Critical frame-level requirement:**

`UpdateMusicStream(music)` must be called once per frame inside the main loop [examples/audio/audio_music_stream.c:53-53](). Omitting it causes the audio to stutter and stop because the internal buffer is not replenished.

**Controls demonstrated:**

| Key | Action | API |
|---|---|---|
| SPACE | Restart from beginning | `StopMusicStream` + `PlayMusicStream` [examples/audio/audio_music_stream.c:56-60]() |
| P | Pause / Resume | `PauseMusicStream` / `ResumeMusicStream` [examples/audio/audio_music_stream.c:63-69]() |
| LEFT / RIGHT | Pan left / right | `SetMusicPan(music, pan)` where pan ∈ [-1.0, 1.0] [examples/audio/audio_music_stream.c:72-83]() |
| UP / DOWN | Volume up / down | `SetMusicVolume(music, volume)` where volume ∈ [0.0, 1.0] [examples/audio/audio_music_stream.c:86-97]() |

**Progress bar calculation:**
The normalized time played is calculated as `GetMusicTimePlayed(music)/GetMusicTimeLength(music)` [examples/audio/audio_music_stream.c:100-100]().

### Music Stream Lifecycle

```mermaid
stateDiagram-v2
    [*] --> "Loaded": "LoadMusicStream()"
    "Loaded" --> "Playing": "PlayMusicStream()"
    "Playing" --> "Paused": "PauseMusicStream()"
    "Paused" --> "Playing": "ResumeMusicStream()"
    "Playing" --> "Loaded": "StopMusicStream()"
    "Playing" --> "Playing": "UpdateMusicStream() [every frame]"
    "Loaded" --> [*]: "UnloadMusicStream()"
```

Sources: [examples/audio/audio_music_stream.c:30-144]()

---

## audio_module_playing — XM/MOD Module Playback

**File:** `examples/audio/audio_module_playing.c`

Loads an XM tracker module file (`resources/mini1111.xm`) using the `Music` API. The raudio module internally routes `.xm` files through `jar_xm`.

**Key features:**
- `music.looping = false` — the `looping` field on the `Music` struct can be set directly [examples/audio/audio_module_playing.c:61-61]().
- `SetMusicPitch(music, pitch)` — changes the playback speed/pitch of the module [examples/audio/audio_module_playing.c:99-99]().

Sources: [examples/audio/audio_module_playing.c:60-156]()

---

## audio_raw_stream — Raw PCM Synthesis

**File:** `examples/audio/audio_raw_stream.c`

Demonstrates generating audio programmatically by polling stream processing flags.

### Implementation Pattern (Polling)

The example uses a polling pattern to refill the buffer when the audio system is ready:

1. **Initialization**: Set the default buffer size with `SetAudioStreamBufferSizeDefault(BUFFER_SIZE)` [examples/audio/audio_raw_stream.c:39-39]().
2. **Loading**: Create the stream with `LoadAudioStream(SAMPLE_RATE, 32, 1)` (32-bit float, mono) [examples/audio/audio_raw_stream.c:43-43]().
3. **Update Loop**:
    - Check if the stream needs more data: `IsAudioStreamProcessed(stream)` [examples/audio/audio_raw_stream.c:88-88]().
    - Generate a sine wave into a local `float buffer[BUFFER_SIZE]` [examples/audio/audio_raw_stream.c:90-102]().
    - Send data to the audio device: `UpdateAudioStream(stream, buffer, BUFFER_SIZE)` [examples/audio/audio_raw_stream.c:104-104]().

### Data Flow for Polling Stream

```mermaid
graph LR
    subgraph "Main Loop"
        P1["IsAudioStreamProcessed()"] --> P2["Generate Sine Samples"]
        P2 --> P3["UpdateAudioStream()"]
    end
    subgraph "Audio Backend"
        P3 --> B1["Internal Ring Buffer"]
        B1 --> B2["DAC Output"]
    end
```

Sources: [examples/audio/audio_raw_stream.c:21-146]()

---

## audio_stream_callback — Callback-Based Audio Generation

**File:** `examples/audio/audio_stream_callback.c`

Introduces callback-driven audio streaming (`AudioCallback`), a more robust alternative to polling.

### Implementation Details
Instead of manually checking `IsAudioStreamProcessed` each frame, a callback function is registered directly to the stream:
1. Define callback signature functions matching `AudioCallback`: e.g., `SineCallback`, `SquareCallback`, `TriangleCallback`, `SawtoothCallback` [examples/audio/audio_stream_callback.c:42-45]().
2. Register the callback via `SetAudioStreamCallback(stream, waveCallbacks[waveType])` [examples/audio/audio_stream_callback.c:80-80]().
3. The underlying miniaudio backend directly invokes the callback when buffer replenishment is needed, avoiding frame stutter.

Sources: [examples/audio/audio_stream_callback.c:1-246]()

---

## audio_mixed_processor — Global Audio Processing Filters

**File:** `examples/audio/audio_mixed_processor.c`

Demonstrates how to hook into the final mixed audio output using `AttachAudioMixedProcessor` to apply real-time DSP effects (such as amplitude power/distortion scaling) across all active sounds and music streams.

### Key API Usage
- `AttachAudioMixedProcessor(ProcessAudio)` — registers a callback invoked on the final mixed stereo buffer prior to hardware output [examples/audio/audio_mixed_processor.c:62-62]().
- `DetachAudioMixedProcessor(ProcessAudio)` — unregisters the processor at shutdown [examples/audio/audio_mixed_processor.c:118-118]().
- Inside `ProcessAudio(void *buffer, unsigned int frames)`, sample pointers are accessed as interleaved floats (`samples[frame*2 + 0]` for left, `samples[frame*2 + 1]` for right) [examples/audio/audio_mixed_processor.c:26-33]().

Sources: [examples/audio/audio_mixed_processor.c:1-126]()

---

## audio_sound_positioning — 3D Positional Audio

**File:** `examples/audio/audio_sound_positioning.c`

Demonstrates how to implement 3D spatial audio using standard stereo panning and volume attenuation.

### Spatial Logic
Since raylib's core audio API provides `SetSoundPan` and `SetSoundVolume`, 3D positioning is calculated in user-space:

1. **Attenuation**: Based on distance between the `Camera` listener and the sound `position` [examples/audio/audio_sound_positioning.c:109-114]().
2. **Panning**: Calculated by taking the dot product of the normalized sound direction and the listener's "right" vector [examples/audio/audio_sound_positioning.c:119-126]().
3. **Occlusion/Rear attenuation**: Volume is further reduced if the sound source is behind the listener (negative dot product with forward vector) [examples/audio/audio_sound_positioning.c:122-123]().

### Entity Mapping for Spatial Audio

```mermaid
graph TD
    subgraph "Logic Entities"
        Listener["Camera (Listener)"]
        Source["Vector3 (Sound Source)"]
    end
    subgraph "Code Entities"
        L1["camera.position"]
        L2["camera.target"]
        S1["spherePos"]
    end
    subgraph "Audio API"
        A1["SetSoundVolume()"]
        A2["SetSoundPan()"]
    end
    Listener --- L1
    Listener --- L2
    Source --- S1
    L1 & L2 & S1 --> Calc["Vector3DotProduct / Vector3Length"]
    Calc --> A1
    Calc --> A2
```

Sources: [examples/audio/audio_sound_positioning.c:106-131]()

---

## API Summary and Relationships

The diagram below maps each example to the specific raudio API functions it exercises.

```mermaid
graph TD
    subgraph "audio_sound_loading.c"
        SL1["LoadSound()"]
        SL4["PlaySound()"]
    end

    subgraph "audio_music_stream.c"
        MS1["LoadMusicStream()"]
        MS3["UpdateMusicStream()"]
    end

    subgraph "audio_raw_stream.c"
        RS1["LoadAudioStream()"]
        RS7["UpdateAudioStream()"]
    end

    subgraph "audio_stream_callback.c"
        CS1["SetAudioStreamCallback()"]
    end
    
    subgraph "audio_mixed_processor.c"
        MP1["AttachAudioMixedProcessor()"]
    end

    InitAudioDevice["InitAudioDevice()"] --> SL1
    InitAudioDevice --> MS1
    InitAudioDevice --> RS1
    InitAudioDevice --> CS1
    InitAudioDevice --> MP1
```

Sources: [examples/audio/audio_sound_loading.c:36-41](), [examples/audio/audio_music_stream.c:30-34](), [examples/audio/audio_raw_stream.c:36-46](), [examples/audio/audio_stream_callback.c:69-80](), [examples/audio/audio_mixed_processor.c:60-62]()

---

## Audio Format Support by Example

The `LoadMusicStream` function dispatches to different decoders based on file extension:

| Extension | Decoder | Example That Uses It |
|---|---|---|
| `.wav` | `dr_wav` | `audio_sound_loading.c`, `audio_sound_positioning.c` |
| `.mp3` | `dr_mp3` | `audio_music_stream.c`, `audio_mixed_processor.c` (`country.mp3`) |
| `.xm` | `jar_xm` | `audio_module_playing.c` (`mini1111.xm`) |

For decoder internals, see [Audio Libraries]().

Sources: [examples/audio/audio_sound_loading.c](), [examples/audio/audio_music_stream.c:32-32](), [examples/audio/audio_module_playing.c:60-60](), [examples/audio/audio_mixed_processor.c:64-64]()

---

## Patterns for Audio Mixing

| Pattern | Mechanism | Use Case |
|---|---|---|
| **Sound effects** | `Sound` + `PlaySound()` | Short clips, UI sounds, triggered once [examples/audio/audio_sound_loading.c:64-64]() |
| **Streamed music** | `Music` + `UpdateMusicStream()` | Long-form background audio [examples/audio/audio_music_stream.c:53-53]() |
| **Procedural polling** | `AudioStream` + `UpdateAudioStream()` | Frame-synchronized procedural generation [examples/audio/audio_raw_stream.c:104-104]() |
| **Callback streaming** | `AudioStream` + `SetAudioStreamCallback()` | Low-latency synthesizer callbacks [examples/audio/audio_stream_callback.c:80-80]() |
| **Mixed processing** | `AttachAudioMixedProcessor()` | Global master filters and visualizers [examples/audio/audio_mixed_processor.c:62-62]() |
| **3D Positioning** | Logic + `SetSoundPan/Volume` | Spatialized sound in 3D worlds [examples/audio/audio_sound_positioning.c:129-130]() |

Sources: [examples/audio/audio_sound_loading.c:64-64](), [examples/audio/audio_music_stream.c:53-53](), [examples/audio/audio_raw_stream.c:104-104](), [examples/audio/audio_stream_callback.c:80-80](), [examples/audio/audio_mixed_processor.c:62-62]()

---

# Page: Tools and Utilities

# Tools and Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- BINDINGS.md
- tools/rexm/LICENSE
- tools/rexm/Makefile
- tools/rexm/README.md
- tools/rexm/rexm.c
- tools/rexm/rexm.ico
- tools/rexm/rexm.rc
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
- tools/rlparser/rlparser.rc

</details>



This page provides a high-level overview of the developer tools and utilities shipped with the raylib repository. These tools support the ecosystem by automating API parsing for bindings, providing pre-configured IDE environments, and managing the extensive library of examples.

For details, see the child pages:
- [API Parser](#7.1)
- [IDE Integration](#7.2)
- [Example Manager (rexm)](#7.3)

---

## API Parser

The raylib API parser, implemented in `tools/rlparser/rlparser.c`, is a specialized tool designed to scan `raylib.h` and other header files (`rlgl.h`, `raymath.h`, `raygui.h`) to extract structured information about the API [tools/rlparser/rlparser.c:3-15](). It forms the foundation for generating language bindings across the ecosystem.

The parser extracts several token categories into internal data structures:
- **Defines**: Constants, macros, and guards (`DefineInfo`) [tools/rlparser/rlparser.c:102-108]().
- **Structs**: Field types, names, and descriptions (`StructInfo`) [tools/rlparser/rlparser.c:111-118]().
- **Aliases**: Type aliases (`AliasInfo`) [tools/rlparser/rlparser.c:120-125]().
- **Enums**: Enumerated values and associated integers (`EnumInfo`) [tools/rlparser/rlparser.c:127-135]().
- **Callbacks and Functions**: Signatures, return types, and parameter lists (`FunctionInfo`) [tools/rlparser/rlparser.c:137-146]().

The tool supports exporting parsed data into multiple formats via the `OutputFormat` enum: `DEFAULT` (text), `JSON`, `XML`, `LUA`, and `SEXPR` (S-expression) [tools/rlparser/rlparser.c:149-149]().

Natural Language Space to Code Entity Space: API Parser
```mermaid
flowchart TD
    subgraph NaturalLanguage["Natural Language Concepts"]
        A["Header API Scanning"]
        B["Structured Token Extraction"]
        C["Multi-Format Export"]
    end

    subgraph CodeSpace["Code Entities (tools/rlparser/rlparser.c)"]
        D["rlparser.c main()"]
        E["DefineInfo struct"]
        F["StructInfo struct"]
        G["FunctionInfo struct"]
        H["OutputFormat enum"]
    end

    A --> D
    B --> E
    B --> F
    B --> G
    C --> H
```
Sources: [tools/rlparser/rlparser.c:3-15](), [tools/rlparser/rlparser.c:102-146](), [tools/rlparser/rlparser.c:149-149]()

For details on parsing constraints, output schemas, and CI workflows, see [API Parser](#7.1).

---

## IDE Integration

Raylib includes pre-configured setup files and templates for various Integrated Development Environments (IDEs) and text editors to streamline project setup and debugging.

Supported environments include:
- **VS Code**: Configurations for tasks, debugging (`launch.json`), and IntelliSense (`c_cpp_properties.json`).
- **Notepad++**: Integration scripts using `NppExec` for toolchains like MinGW and TCC, supported by utility parsers.
- **Other IDEs**: Geany batch scripts, Code::Blocks project templates, Sublime Text setups, Builder IDE configurations, and Visual Studio `raylib.sln` solution files [projects/VS2022/raylib.sln]().

For detailed configuration instructions per editor, see [IDE Integration](#7.2).

Sources: [BINDINGS.md:1-49](), [tools/rlparser/Makefile:1-38]()

---

## Example Manager (rexm)

`rexm` is a dedicated tool located in `tools/rexm/rexm.c` designed to manage raylib's collection of over 160 examples [tools/rexm/rexm.c:3-10](), [tools/rexm/README.md:4-8](). As the example suite expanded, manual tracking of Makefiles, Visual Studio `.vcxproj` files [projects/VS2022/raylib.sln](), and web deployments became complex, requiring automation.

The tool uses `rlExampleInfo` and `rlExampleTesting` structures to catalog examples and track validation states [tools/rexm/rexm.c:86-107]().

System Architecture Space: Example Manager (rexm)
```mermaid
flowchart TD
    subgraph NaturalLanguage["Natural Language Operations"]
        OP1["Create Example"]
        OP2["Validate Collection"]
        OP3["Build and Test"]
    end

    subgraph CodeSpace["Code Entities (tools/rexm/rexm.c)"]
        TC1["rlExampleInfo struct"]
        TC2["rlExampleTesting struct"]
        TC3["rlExampleValidationStatus enum"]
        TC4["rlExampleTestingStatus enum"]
    end

    OP1 --> TC1
    OP2 --> TC3
    OP3 --> TC2
    OP3 --> TC4
```
Sources: [tools/rexm/rexm.c:86-107](), [tools/rexm/rexm.c:109-137](), [tools/rexm/README.md:47-64]()

For details on supported commands (`create`, `add`, `rename`, `remove`, `build`, `test`, `validate`, `update`), catalog files, and web CI pipelines, see [Example Manager (rexm)](#7.3).

---

# Page: API Parser

# API Parser

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/analyze_codeql.yml
- .github/workflows/build_android.yml
- .github/workflows/build_cmake.yml
- .github/workflows/build_examples_linux.yml
- .github/workflows/build_examples_windows.yml
- .github/workflows/build_linux.yml
- .github/workflows/build_macos.yml
- .github/workflows/build_webassembly.yml
- .github/workflows/build_windows.yml
- .github/workflows/parse_api.yml
- .github/workflows/update_examples.yml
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



## Purpose and Scope

The API Parser, implemented in `tools/rlparser/rlparser.c`, is a specialized utility within the raylib ecosystem that scans raylib header files (primarily `raylib.h`) to extract detailed information about the API [tools/rlparser/rlparser.c:3-12](). It identifies defines, structs, aliases, enums, callbacks, and functions by parsing `RLAPI` declarations and specific C code formatting conventions [tools/rlparser/rlparser.c:3-12]().

The tool outputs this structured metadata in formats including JSON, XML, Lua, S-expression (`.sexpr`), and plain text [tools/rlparser/rlparser.c:149-150](). These output files drive automated language bindings, IDE autocompletion features, and repository consistency checks.

Sources: [tools/rlparser/rlparser.c:3-12](), [tools/rlparser/rlparser.c:149-150]()

## Parser Architecture and Workflow

The parser operates by loading a C header file into a character buffer and scanning it line-by-line without invoking an external C preprocessor [tools/rlparser/rlparser.c:47-48](). It populates fixed-size internal memory arrays before serializing the collected entities into the requested output format via `tools/rlparser/Makefile` [tools/rlparser/Makefile:85-95]().

```mermaid
flowchart TD
    subgraph HeaderFiles["Input Header Space"]
        raylibH["src/raylib.h"]
        raymath["src/raymath.h"]
        rlgl["src/rlgl.h"]
    end

    subgraph ParserEngine["Code Entity Space (rlparser.c)"]
        rlparser["rlparser.c"]
        DefineInfo["struct DefineInfo[]"]
        StructInfo["struct StructInfo[]"]
        AliasInfo["struct AliasInfo[]"]
        EnumInfo["struct EnumInfo[]"]
        FunctionInfo["struct FunctionInfo[]"]
        
        rlparser -- "Parse line-by-line" --> DefineInfo
        rlparser -- "Parse typedef struct" --> StructInfo
        rlparser -- "Parse typedef alias" --> AliasInfo
        rlparser -- "Parse typedef enum" --> EnumInfo
        rlparser -- "Parse RLAPI declarations" --> FunctionInfo
    end

    subgraph OutputFiles["Serialized Output Space"]
        json["raylib_api.json"]
        xml["raylib_api.xml"]
        lua["raylib_api.lua"]
        sexpr["raylib_api.sexpr"]
        txt["raylib_api.txt"]
    end

    DefineInfo & StructInfo & AliasInfo & EnumInfo & FunctionInfo --> json & xml & lua & sexpr & txt
```
Sources: [tools/rlparser/rlparser.c:3-15](), [tools/rlparser/rlparser.c:149-165](), [tools/rlparser/Makefile:85-95]()

## Internal Data Structures

The parser allocates and manages several internal structures to categorize API components during text analysis:

| Structure | Purpose | Key Fields |
|-----------|---------|------------|
| `DefineInfo` | Macros and constants | `name`, `type`, `value`, `desc`, `isHex` [tools/rlparser/rlparser.c:102-108]() |
| `StructInfo` | C Structures | `name`, `desc`, `fieldCount`, `fieldType[][]`, `fieldName[][]` [tools/rlparser/rlparser.c:110-118]() |
| `AliasInfo` | Typedef aliases | `type`, `name`, `desc` [tools/rlparser/rlparser.c:120-125]() |
| `EnumInfo` | Enumerations | `name`, `desc`, `valueCount`, `valueName[][]`, `valueInteger[]` [tools/rlparser/rlparser.c:127-135]() |
| `FunctionInfo` | Functions and Callbacks | `name`, `desc`, `retType`, `paramCount`, `paramType[][]`, `paramName[][]` [tools/rlparser/rlparser.c:137-146]() |

Sources: [tools/rlparser/rlparser.c:102-146]()

## Parser Implementation Details

The parser is specifically tailored to raylib's header formatting style and avoids dependencies on `<string.h>`, processing character buffers directly [tools/rlparser/rlparser.c:13-49]().

### Constraints and Formatting Rules
*   **Functions:** Expected to reside on a single line starting with an API macro qualifier, following the structure: `<retType> <name>(<params>); <desc>` [tools/rlparser/rlparser.c:20-21](). Functions split across multiple lines will cause parsing errors [tools/rlparser/rlparser.c:23]().
*   **Structures:** Processed across multi-line blocks starting with `typedef struct <name>`. Fields are parsed sequentially with their type, name, and inline comment description [tools/rlparser/rlparser.c:25-31]().
*   **Enums:** Processed within `typedef enum` blocks. If explicit integer values are omitted, the parser automatically assigns `(<valueInteger[i - 1]> + 1)` [tools/rlparser/rlparser.c:33-45]().
*   **Define Types:** Macros and defines are categorized into types such as `GUARD`, `MACRO`, `INT`, `FLOAT`, `STRING`, and `COLOR` [tools/rlparser/rlparser.c:84-99]().

### Configuration and Capacities
The parser imposes fixed buffer size limits defined at compile-time:
*   `MAX_DEFINES_TO_PARSE`: `2048` [tools/rlparser/rlparser.c:66]()
*   `MAX_STRUCTS_TO_PARSE`: `64` [tools/rlparser/rlparser.c:67]()
*   `MAX_ALIASES_TO_PARSE`: `64` [tools/rlparser/rlparser.c:68]()
*   `MAX_ENUMS_TO_PARSE`: `64` [tools/rlparser/rlparser.c:69]()
*   `MAX_CALLBACKS_TO_PARSE`: `64` [tools/rlparser/rlparser.c:70]()
*   `MAX_FUNCS_TO_PARSE`: `1024` [tools/rlparser/rlparser.c:71]()
*   `MAX_LINE_LENGTH`: `1024` [tools/rlparser/rlparser.c:73]()
*   `MAX_FUNCTION_PARAMETERS`: `12` [tools/rlparser/rlparser.c:77]()

Sources: [tools/rlparser/rlparser.c:13-77]()

## Output Formats

Through execution targets in `tools/rlparser/Makefile`, the parser generates standardized representations of the API [tools/rlparser/Makefile:85-95]().

### JSON and Lua
Structured hierarchical representations used heavily by binding generators to map C signatures into dynamic languages [tools/rlparser/output/raylib_api.json:1-30](), [tools/rlparser/output/raylib_api.lua:1-30]().

### XML
Hierarchical markup utilized by tooling and IDE integrations such as Notepad++ autocompletion files [tools/rlparser/output/raylib_api.xml:1-10]().
```xml
<raylibAPI>
    <Defines count="56">
        <Define name="RAYLIB_VERSION" type="STRING" value="6.5-dev" desc="" />
    </Defines>
    <Structs count="35">
        <Struct name="Vector2" fieldCount="2" desc="Vector2, 2 components">
            <Field type="float" name="x" desc="Vector x component" />
        </Struct>
    </Structs>
</raylibAPI>
```
Sources: [tools/rlparser/output/raylib_api.xml:1-65]()

### S-Expression (`.sexpr`) and Plain Text (`.txt`)
*   **S-Expression:** Lisp-compatible parenthesized lists representing the AST nodes [tools/rlparser/output/raylib_api.sexpr:1-20]().
*   **Plain Text:** Human-readable itemized summary detailing counts and parameters of all parsed symbols [tools/rlparser/output/raylib_api.txt:1-20]().

Sources: [tools/rlparser/output/raylib_api.sexpr:1-20](), [tools/rlparser/output/raylib_api.txt:1-20](), [tools/rlparser/Makefile:85-95]()

## Automation and CI Integration

The API parser is integrated into the continuous integration pipeline to maintain synchronization between C header changes and generated binding metadata.

### The `parse_api.yml` Workflow
Triggered on pushes modifying `src/raylib.h`, the GitHub Actions workflow executes the parser to validate outputs [ .github/workflows/parse_api.yml:1-7]():
1. Checks out the repository [ .github/workflows/parse_api.yml:14]()
2. Invokes `make raylib_api` inside `tools/rlparser` [ .github/workflows/parse_api.yml:17-20]()
3. Performs a `git diff` against version-controlled output files in `tools/rlparser/output/` [ .github/workflows/parse_api.yml:22-27]()
4. Automatically commits and pushes updated output files if discrepancies are detected [ .github/workflows/parse_api.yml:29-37]()

### Use by Binding Generators
External language bindings rely on `raylib_api.json` and `raylib_api.lua` as the canonical source of truth for generating language-specific wrapper code without manual header tracking.

```mermaid
graph LR
    subgraph CIEnvironment["CI Automation Space (.github/workflows/)"]
        parseWorkflow["parse_api.yml"]
        rlparserBin["rlparser executable"]
        parseWorkflow -- "invokes target" --> rlparserBin
    end

    subgraph RepositoryStorage["Storage Space (tools/rlparser/output/)"]
        jsonOutput["raylib_api.json"]
        luaOutput["raylib_api.lua"]
        rlparserBin -- "writes outputs" --> jsonOutput & luaOutput
    end

    subgraph BindingGenerators["External Binding Generation Space"]
        pythonGen["Python Binding Generator"]
        rustGen["Rust Binding Generator"]
        jsonOutput -- "consumed by" --> pythonGen
        luaOutput -- "consumed by" --> rustGen
    end
```
Sources: [.github/workflows/parse_api.yml:1-37](), [tools/rlparser/rlparser.c:149-150]()

---

# Page: IDE Integration

# IDE Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- examples/core/core_compute_hash.png
- examples/raylib_compile_execute.bat
- examples/raylib_makefile_example.bat
- projects/CodeBlocks/README.md
- projects/CodeBlocks/compiler_settings.png
- projects/CodeBlocks/core_basic_window.c
- projects/CodeBlocks/core_basic_window.cbp
- projects/Geany/raylib.c.tags
- projects/Geany/raylib_compile_execute.bat
- projects/Geany/raylib_compile_sources.bat
- projects/Notepad++/npes_saved_tcc.txt
- projects/Notepad++/npes_saved_w64devkit.txt
- projects/Notepad++/npes_saved_zig.txt
- projects/Notepad++/raylib_npp_parser/raylib_npp.xml
- projects/Notepad++/raylib_npp_parser/raylib_npp_parser.c
- projects/Notepad++/raylib_npp_parser/raylib_to_parse.h
- projects/VS2022/raylib/raylib.vcxproj
- projects/VS2022/raylib/raylib.vcxproj.filters
- projects/VSCode/.vscode/c_cpp_properties.json
- projects/VSCode/.vscode/launch.json
- projects/VSCode/.vscode/tasks.json
- projects/VSCode/Makefile
- projects/scripts/README.md
- projects/scripts/build-linux.sh
- projects/scripts/build-osx.sh
- projects/scripts/build-rpi.sh
- projects/scripts/build-windows.bat
- projects/scripts/core_basic_window.c

</details>



The purpose of this page is to document the editor and IDE setup configurations provided in the `projects/` directory of the codebase. This includes configuration files for Visual Studio Code (`tasks.json`, `launch.json`, `c_cpp_properties.json`, `Makefile.Android`), Notepad++ NppExec scripts and `raylib_npp_parser`, Visual Studio 2022 project files (`raylib.vcxproj`), Geany batch scripts, Code::Blocks templates, and script-based toolchains like `build-windows.bat`.

---

## Repository Layout

The `projects/` directory groups editor integrations, templates, and compilation utilities by environment:

```
projects/
├── VSCode/
│   ├── .vscode/
│   │   ├── tasks.json
│   │   ├── launch.json
│   │   └── c_cpp_properties.json
│   ├── Makefile
│   ├── Makefile.Android
│   ├── main.c
│   └── main.code-workspace
├── Notepad++/
│   ├── npes_saved_tcc.txt
│   ├── npes_saved_mingw.txt
│   ├── npes_saved_w64devkit.txt
│   ├── npes_saved_zig.txt
│   └── raylib_npp_parser/
│       ├── raylib_npp_parser.c
│       ├── raylib_to_parse.h
│       └── raylib_npp.xml
├── VS2022/
│   └── raylib/
│       ├── raylib.vcxproj
│       └── raylib.vcxproj.filters
├── Geany/
│   ├── raylib.c.tags
│   ├── raylib_compile_execute.bat
│   └── raylib_compile_sources.bat
├── CodeBlocks/
│   ├── core_basic_window.cbp
│   └── core_basic_window.c
└── scripts/
    ├── build-windows.bat
    ├── build-linux.sh
    └── build-osx.sh
```

Sources: [projects/VSCode/Makefile:1-32](), [projects/VSCode/.vscode/tasks.json:1-5](), [projects/Notepad++/raylib_npp_parser/raylib_npp_parser.c:1-30](), [projects/CodeBlocks/README.md:1-18](), [projects/VS2022/raylib/raylib.vcxproj:1-58]()

---

## Visual Studio Code

The VSCode setup under `projects/VSCode/` provides a complete project template for desktop and mobile targets.

### File Roles

| File | Purpose |
|------|---------|
| `.vscode/tasks.json` | Defines build tasks (`build debug`, `build release`) [projects/VSCode/.vscode/tasks.json:7-69]() |
| `.vscode/launch.json` | Defines run and debug launch configurations using `cppdbg` [projects/VSCode/.vscode/launch.json:6-59]() |
| `.vscode/c_cpp_properties.json` | Configures IntelliSense include paths and preprocessor macros [projects/VSCode/.vscode/c_cpp_properties.json:1-63]() |
| `Makefile` | Invoked by build tasks; handles platform detection and linking [projects/VSCode/Makefile:1-32]() |
| `Makefile.Android` | Specialized makefile workflow for compiling APK packages |

### Configuration and Build Flow

```mermaid
flowchart LR
    subgraph NaturalLanguage["User Action Space"]
        Editor["VSCode Workspace"]
        TaskLabel["Task: build debug / build release"]
        LaunchCfg["Launch: Debug / Run"]
    end

    subgraph CodeEntitySpace["Code & Config Entity Space"]
        CppProps["c_cpp_properties.json"]
        TasksJson["tasks.json"]
        LaunchJson["launch.json"]
        MakeFile["Makefile"]
        Compiler["gcc / gdb / mingw32-make.exe"]
        Binary["game.exe / game"]
    end

    Editor --> CppProps
    LaunchCfg --> LaunchJson
    LaunchJson --> TasksJson
    TasksJson --> TasksArgs["args: PLATFORM=PLATFORM_DESKTOP"]
    TasksArgs --> MakeFile
    MakeFile --> Compiler
    Compiler --> Binary
```

Sources: [projects/VSCode/.vscode/tasks.json:1-70](), [projects/VSCode/.vscode/launch.json:1-60](), [projects/VSCode/.vscode/c_cpp_properties.json:1-63](), [projects/VSCode/Makefile:1-74]()

### tasks.json, launch.json, and c_cpp_properties.json

- **`tasks.json`**: Configures `make` or `mingw32-make.exe` execution depending on the host OS, passing `${fileBasenameNoExtension}` as `PROJECT_NAME` and source file [projects/VSCode/.vscode/tasks.json:7-40]().
- **`launch.json`**: Sets up `cppdbg` configurations (`Debug` and `Run`) with `preLaunchTask` hooks pointing to `build debug` and `build release` respectively [projects/VSCode/.vscode/launch.json:6-59]().
- **`c_cpp_properties.json`**: Defines configuration blocks for `Win32`, `Mac`, and `Linux`, specifying `GRAPHICS_API_OPENGL_33`, `PLATFORM_DESKTOP`, and `RAYLIB_PATH/src/**` include paths [projects/VSCode/.vscode/c_cpp_properties.json:1-63]().

Sources: [projects/VSCode/.vscode/tasks.json:1-70](), [projects/VSCode/.vscode/launch.json:1-60](), [projects/VSCode/.vscode/c_cpp_properties.json:1-63]()

---

## Notepad++

Notepad++ integration relies on NppExec macros and API completion definitions.

### NppExec Build Scripts

Script configuration files such as `npes_saved_tcc.txt` and `npes_saved_w64devkit.txt` define execution scripts that set environment variables (`RAYLIB_PATH`, `COMPILER_PATH`) and invoke the compiler with specific flags and link libraries (`-lraylib -lopengl32 -lgdi32 -lwinmm`) [projects/Notepad++/npes_saved_tcc.txt:4-47](), [projects/Notepad++/npes_saved_w64devkit.txt:4-50]().

### Autocompletion XML: raylib_npp_parser

The tool in `projects/Notepad++/raylib_npp_parser/` parses raylib headers to generate Notepad++ autocomplete metadata.

```mermaid
flowchart TD
    subgraph InputFiles["Header Source Space"]
        Header["raylib_to_parse.h\n(RLAPI declarations)"]
    end

    subgraph ParserEngine["Parser Code Space"]
        Parser["raylib_npp_parser.c\n(main)"]
    end

    subgraph OutputFiles["Editor XML Space"]
        XmlOutput["raylib_npp.xml\n(KeyWord / Overload / Param)"]
    end

    Header -->|"argv[1]"| Parser
    Parser -->|"fwrite / fprintf"| XmlOutput
```

Sources: [projects/Notepad++/raylib_npp_parser/raylib_npp_parser.c:1-70](), [projects/Notepad++/raylib_npp_parser/raylib_to_parse.h:1-73](), [projects/Notepad++/raylib_npp_parser/raylib_npp.xml:1-137]()

---

## Visual Studio 2022 Integration

The `projects/VS2022/` directory contains MSBuild solutions and project files for building raylib as a static or dynamic library.

### File Roles

| File | Purpose |
|------|---------|
| `raylib/raylib.vcxproj` | MSBuild project file defining configurations for Win32, x64, and ARM64 (`StaticLibrary` or `DynamicLibrary`) [projects/VS2022/raylib/raylib.vcxproj:1-139]() |
| `raylib/raylib.vcxproj.filters` | Maps source files (`rcore.c`, `raudio.c`, platform backends) to virtual IDE filters [projects/VS2022/raylib/raylib.vcxproj.filters:1-129]() |

```mermaid
flowchart LR
    subgraph MSBuildSpace["MSBuild System Space"]
        Vcxproj["raylib.vcxproj\n(ProjectConfigurations)"]
        Filters["raylib.vcxproj.filters\n(Source / Platform Files)"]
    end

    subgraph CompilerSpace["MSVC Toolchain Space"]
        Cl["cl.exe"]
        Lib["lib.exe / link.exe"]
        OutLib["raylib.lib / raylib.dll"]
    end

    Vcxproj -->|"ConfigurationType: StaticLibrary"| Cl
    Filters -->|"ClCompile Include"| Cl
    Cl --> Lib
    Lib --> OutLib
```

Sources: [projects/VS2022/raylib/raylib.vcxproj:1-139](), [projects/VS2022/raylib/raylib.vcxproj.filters:1-52]()

---

## Geany

The Geany integration provides completion tags and batch wrappers:
- **`raylib.c.tags`**: Pipe-delimited symbol definitions for code completion `InitWindow|void|(int width, int height, const char *title);|` [projects/Geany/raylib.c.tags:1-30]()
- **Batch Scripts**: `raylib_compile_execute.bat` and `raylib_compile_sources.bat` automate command-line compilation under Geany [projects/Geany/raylib_compile_execute.bat:1-21](), [projects/Geany/raylib_compile_sources.bat:1-39]().

Sources: [projects/Geany/raylib.c.tags:1-30]()

---

## Code::Blocks

The `projects/CodeBlocks/` directory contains the template project `core_basic_window.cbp` [projects/CodeBlocks/README.md:1-22](). Users must configure the MinGW toolchain path under `Settings` -> `Compiler` -> `Toolchain executables` to match their raylib SDK installation directory [projects/CodeBlocks/README.md:14-16]().

Sources: [projects/CodeBlocks/README.md:1-22]()

---

## Script-Based Compilation (`build-windows.bat`)

The script `projects/scripts/build-windows.bat` provides a standalone MSVC build pipeline without requiring heavy IDE project structures.

- **Environment Initialization**: Locates Visual Studio installation paths using `vswhere.exe` and executes `vcvarsall.bat` [projects/scripts/build-windows.bat:31-46]().
- **Caching Mechanism**: Compiles core raylib modules (`rcore.c`, `rshapes.c`, `rtextures.c`, `rtext.c`, `rmodels.c`, `raudio.c`, `rglfw.c`) into temporary object directories (`temp\release` or `temp\debug`) to accelerate subsequent builds [projects/scripts/build-windows.bat:150-182]().
- **Linking**: Links object files with system libraries (`kernel32.lib`, `user32.lib`, `shell32.lib`, `winmm.lib`, `gdi32.lib`, `opengl32.lib`) [projects/scripts/build-windows.bat:128]().

Sources: [projects/scripts/build-windows.bat:1-191]()

---

# Page: Example Manager (rexm)

# Example Manager (rexm)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- BINDINGS.md
- examples/Makefile
- examples/Makefile.Web
- examples/README.md
- examples/core/core_clipboard_text.c
- examples/core/core_clipboard_text.png
- examples/examples_list.txt
- examples/shapes/shapes_easings_testbed.c
- examples/shapes/shapes_easings_testbed.png
- projects/VS2022/raylib.sln
- src/Makefile
- tools/rexm/LICENSE
- tools/rexm/Makefile
- tools/rexm/README.md
- tools/rexm/reports/examples_issues.md
- tools/rexm/reports/examples_testing_web.md
- tools/rexm/reports/examples_testing_windows.md
- tools/rexm/reports/examples_validation.md
- tools/rexm/rexm.c
- tools/rexm/rexm.ico
- tools/rexm/rexm.rc
- tools/rlparser/rlparser.rc

</details>



## Purpose and Scope

`rexm` (**r**aylib **ex**amples **m**anager) is a command-line utility implemented at [tools/rexm/rexm.c:1-3]() that manages the raylib examples collection end-to-end. It automates creating, adding, renaming, removing, building, testing, and validating examples while maintaining strict synchronization across source files, screenshots, Makefiles, Visual Studio project files, web catalogs, and compiled web deployment artifacts.

This page documents the internal architecture of `rexm`. For details on the managed examples themselves, see [Examples and Usage (6)](). For information on the build systems invoked by `rexm`, see [Makefile Build System (3.1)]() and [CMake Build System (3.2)]().

Sources: [tools/rexm/rexm.c:1-3](), [tools/rexm/README.md:1-10]()

---

## Catalog: examples_list.txt

The primary catalog file is [examples/examples_list.txt:1-10](). `rexm` parses this file as the authoritative source of truth for all collection management tasks. Lines starting with `#` are treated as comments.

Each record uses a semicolon-delimited layout [examples/examples_list.txt:8]():

```
<category>;<name>;<stars>;<ver_created>;<ver_updated>;<year_created>;<year_reviewed>;"<author>";<author_github>
```

Example record from [examples/examples_list.txt:12]():

```
core;core_basic_window;★☆☆☆;1.0;1.0;2013;2025;"Ramon Santamaria";@raysan5
```

| Field | Description | Example Value |
|---|---|---|
| `category` | Target category identifier | `core` |
| `name` | Fully qualified example name | `core_basic_window` |
| `stars` | Difficulty rating (1–4 stars) | `★☆☆☆` |
| `ver_created` | raylib version at creation | `1.0` |
| `ver_updated` | raylib version at last update | `5.5` |
| `year_created` | Four-digit creation year | `2013` |
| `year_reviewed` | Four-digit review year | `2025` |
| `author` | Quoted author display name | `"Ramon Santamaria"` |
| `author_github` | GitHub username with `@` prefix | `@raysan5` |

The ordering of entries inside `examples_list.txt` dictates the display sequence on the raylib web portal. New entries are appended at the end of their respective category blocks. The seven recognized categories are defined via `exCategories` [tools/rexm/rexm.c:154](): `core`, `shapes`, `textures`, `text`, `models`, `shaders`, and `audio`.

Sources: [examples/examples_list.txt:1-11](), [tools/rexm/rexm.c:154]()

---

## Path Configuration

`rexm` reads file system paths from environment variables during initialization [tools/rexm/rexm.c:221-226](). If an environment variable is omitted, fallback defaults are assigned depending on the host operating system.

| Environment Variable | Default (Windows) | Default (Non-Windows) |
|---|---|---|
| `REXM_EXAMPLES_BASE_PATH` | `C:/GitHub/raylib/examples` | `../../examples` |
| `REXM_EXAMPLES_WEB_PATH` | `C:/GitHub/raylib.com/examples` | `../../raylib.com/examples` |
| `REXM_EXAMPLES_TEMPLATE_FILE_PATH` | `...examples/examples_template.c` | `../../examples/examples_template.c` |
| `REXM_EXAMPLES_TEMPLATE_SCREENSHOT_PATH` | `...examples/examples_template.png` | `../../examples/examples_template.png` |
| `REXM_EXAMPLES_COLLECTION_FILE_PATH` | `...examples/examples_list.txt` | `../../examples/examples_list.txt` |
| `REXM_EXAMPLES_VS2022_SLN_FILE` | `...projects/VS2022/raylib.sln` | `../../projects/VS2022/raylib.sln` |

Sources: [tools/rexm/rexm.c:157-163](), [tools/rexm/rexm.c:228-243]()

---

## Commands and Operation Dispatch

The first command-line argument passed to `main()` is parsed into the `rlExampleOperation` enumeration [tools/rexm/rexm.c:141-152]().

| Command | Syntax | Enum Value | Description |
|---|---|---|---|
| `create` | `rexm create <name>` | `OP_CREATE` | Initialize a new example from template |
| `add` | `rexm add <file.c>` | `OP_ADD` | Register an existing source file |
| `rename` | `rexm rename <old> <new>` | `OP_RENAME` | Rename an existing example across the tree |
| `remove` | `rexm remove <name>` | `OP_REMOVE` | Purge an example and unregister it |
| `build` | `rexm build <target>` | `OP_BUILD` | Compile for Desktop and Web targets |
| `test` | `rexm test <target>` | `OP_TEST` | Execute binaries and parse runtime stdout logs |
| `testlog` | `rexm testlog <target>` | `OP_TESTLOG` | Process saved logs into testing reports |
| `validate` | `rexm validate` | `OP_VALIDATE` | Verify collection integrity and output report |
| `update` | `rexm update` | `OP_UPDATE` | Validate collection and auto-fix inconsistencies |

### Command Dispatch Flow Diagram

```mermaid
flowchart TD
    Start["main() arg[1]"] --> Match{"strcmp() operation"}
    Match -->|"create"| OpCreate["OP_CREATE"]
    Match -->|"add"| OpAdd["OP_ADD"]
    Match -->|"rename"| OpRename["OP_RENAME"]
    Match -->|"remove"| OpRemove["OP_REMOVE"]
    Match -->|"build"| OpBuild["OP_BUILD"]
    Match -->|"test"| OpTest["OP_TEST"]
    Match -->|"validate"| OpVal["OP_VALIDATE"]
    Match -->|"update"| OpUpd["OP_UPDATE"]
    
    OpCreate -->|"fall through"| OpAdd
    OpAdd --> CodeAdd["Copy .c, .png, parse resources,\nupdate examples_list.txt"]
    OpRename --> CodeRename["FileRename() for .c, .png, .vcxproj\nUpdate Makefiles & raylib.sln"]
    OpRemove --> CodeRemove["FileRemove() artifacts\nStrip from catalog files"]
    OpBuild --> CodeBuild["LoadExampleData()\nExecute make Desktop & Makefile.Web"]
    OpTest --> CodeTest["Run executable binary\nParse stdout against TESTING flags"]
    OpVal --> CodeVal["LoadExampleData ALL\nEvaluate rlExampleValidationStatus\nWrite examples_validation.md"]
    OpUpd --> CodeUpd["LoadExampleData ALL\nRepair structural anomalies"]
```

Sources: [tools/rexm/rexm.c:259-448](), [tools/rexm/rexm.c:459-520]()

---

## Data Structures

`rexm` organizes tracking data via two primary structures defined at [tools/rexm/rexm.c:86-107](): `rlExampleInfo` for metadata and `rlExampleTesting` for test metrics.

### Type Relationship Diagram

```mermaid
classDiagram
    class rlExampleInfo {
        +char category[16]
        +char name[128]
        +int stars
        +char verCreated[12]
        +char verUpdated[12]
        +int yearCreated
        +int yearReviewed
        +char author[64]
        +char authorGitHub[64]
        +int status
        +int resCount
        +char** resPaths
    }
    class rlExampleTesting {
        +int buildwarns
        +int warnings
        +int status
    }
    class rlExampleValidationStatus {
        <<enumeration>>
        VALID_OK
        VALID_MISSING_C
        VALID_MISSING_PNG
        VALID_INVALID_PNG
        VALID_MISSING_RESOURCES
        VALID_MISSING_VCXPROJ
        VALID_NOT_IN_VCXSOL
        VALID_NOT_IN_MAKEFILE
        VALID_NOT_IN_MAKEFILE_WEB
        VALID_NOT_IN_README
        VALID_NOT_IN_JS
        VALID_INCONSISTENT_INFO
        VALID_MISSING_WEB_OUTPUT
        VALID_MISSING_WEB_METADATA
        VALID_INVALID_CATEGORY
    }
    class rlExampleTestingStatus {
        <<enumeration>>
        TESTING_OK
        TESTING_FAIL_INIT
        TESTING_FAIL_CLOSE
        TESTING_FAIL_ASSETS
        TESTING_FAIL_RLGL
        TESTING_FAIL_PLATFORM
        TESTING_FAIL_FONT
        TESTING_FAIL_TIMER
    }
    rlExampleInfo --> rlExampleValidationStatus : "status bitmask"
    rlExampleTesting --> rlExampleTestingStatus : "status bitmask"
```

Sources: [tools/rexm/rexm.c:86-139]()

---

## Managed File Artifacts

Each example spans multiple repositories and build scripts [tools/rexm/rexm.c:15-29]().

### File Association Map

```mermaid
graph LR
    EX["Example: category_name"] --> SRC["examples/category/category_name.c"]
    EX --> PNG["examples/category/category_name.png"]
    EX --> RES["examples/category/resources/..."]
    EX --> LST["examples/examples_list.txt"]
    EX --> MK["examples/Makefile"]
    EX --> MKWEB["examples/Makefile.Web"]
    EX --> README["examples/README.md"]
    EX --> VCX["projects/VS2022/examples/category_name.vcxproj"]
    EX --> SLN["projects/VS2022/raylib.sln"]
    EX --> EXJS["raylib.com/common/examples.js"]
    EX --> HTML["raylib.com/examples/category/category_name.html"]
    EX --> WASM["raylib.com/examples/category/category_name.wasm"]
    EX --> JSF["raylib.com/examples/category/category_name.js"]
    EX --> DATA["raylib.com/examples/category/category_name.data"]
```

Sources: [tools/rexm/rexm.c:15-29](), [projects/VS2022/raylib.sln:8-23]()

---

## Validation and Testing Reports

The `validate` and `test` operations generate markdown reports stored in `tools/rexm/reports/`.

### Validation Status Flags
Validation flags correspond to bitmasks defined in `rlExampleValidationStatus` [tools/rexm/rexm.c:110-127]():

| Report Code | Enum Constant | Description |
|---|---|---|
| `[C]` | `VALID_MISSING_C` | Missing `.c` source file |
| `[CAT]` | `VALID_INVALID_CATEGORY` | Unrecognized category |
| `[INFO]` | `VALID_INCONSISTENT_INFO` | Metadata header mismatch against `examples_list.txt` |
| `[PNG]` | `VALID_MISSING_PNG` | Missing thumbnail `.png` |
| `[WPNG]` | `VALID_INVALID_PNG` | Placeholder template screenshot used |
| `[RES]` | `VALID_MISSING_RESOURCES` | Missing resource assets |
| `[MK]` | `VALID_NOT_IN_MAKEFILE` | Omitted from `examples/Makefile` |
| `[MKWEB]` | `VALID_NOT_IN_MAKEFILE_WEB` | Omitted from `examples/Makefile.Web` |
| `[VCX]` | `VALID_MISSING_VCXPROJ` | Missing Visual Studio `.vcxproj` file |
| `[SOL]` | `VALID_NOT_IN_VCXSOL` | Missing entry in `projects/VS2022/raylib.sln` |
| `[RDME]` | `VALID_NOT_IN_README` | Omitted from `examples/README.md` |
| `[JS]` | `VALID_NOT_IN_JS` | Omitted from `raylib.com/common/examples.js` |
| `[WOUT]` | `VALID_MISSING_WEB_OUTPUT` | Missing compiled web artifact (`.html`, `.wasm`, `.js`, `.data`) |
| `[WMETA]` | `VALID_MISSING_WEB_METADATA` | Missing web HTML metadata |

Sources: [tools/rexm/rexm.c:110-127](), [tools/rexm/reports/examples_validation.md:1-20]()

### Testing Status Flags
The `test` command parses runtime output streams for success signatures [tools/rexm/rexm.c:130-139]():

| Enum Constant | Expected Log Signature |
|---|---|
| `TESTING_FAIL_INIT` | `INFO: DISPLAY: Device initialized successfully` |
| `TESTING_FAIL_CLOSE` | `INFO: Window closed successfully` |
| `TESTING_FAIL_RLGL` | `INFO: RLGL: Default OpenGL state initialized successfully` |
| `TESTING_FAIL_PLATFORM` | `INFO: PLATFORM: DESKTOP (GLFW - Win32): Initialized successfully` |
| `TESTING_FAIL_FONT` | `INFO: FONT: Default font loaded successfully (224 glyphs)` |
| `TESTING_FAIL_TIMER` | `INFO: TIMER: Target time per frame: 16.667 milliseconds` |

Sources: [tools/rexm/rexm.c:130-139](), [tools/rexm/reports/examples_testing_windows.md:5-16]()

---

## CI Automation

Example validation, building, and web deployment are managed via GitHub Actions workflows.

The update pipeline executes validation checks and synchronization routines [ .github/workflows/update_examples.yml:13-52]():
1. **Emscripten Setup**: Configures the Emscripten SDK (`emsdk`) for WebAssembly compilation.
2. **Repository Sync**: Clones the `raylib.com` repository to staging paths.
3. **Tool Compilation**: Builds `rexm` from source [tools/rexm/Makefile:1-381]().
4. **Validation**: Executes `./rexm validate` to verify collection consistency.
5. **Publishing**: Copies updated web assets to the website repository workspace for deployment.

Sources: [.github/workflows/update_examples.yml:1-52](), [tools/rexm/Makefile:1-381]()

---

# Page: Project, Bindings and Contributing

# Project, Bindings and Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/ISSUE_TEMPLATE/new-issue-template.md
- BINDINGS.md
- CHANGELOG
- CONTRIBUTING.md
- CONVENTIONS.md
- FAQ.md
- HISTORY.md
- README.md
- ROADMAP.md
- examples/core/core_custom_frame_control.c
- examples/core/core_custom_frame_control.png
- tools/rexm/LICENSE
- tools/rexm/Makefile
- tools/rexm/README.md
- tools/rexm/rexm.c
- tools/rexm/rexm.ico
- tools/rexm/rexm.rc
- tools/rlparser/rlparser.rc

</details>



This section provides an overview of the broader raylib project ecosystem. It covers the landscape of community-driven language bindings, contribution conventions and code guidelines, and the continuous integration and deployment pipelines that ensure cross-platform stability. 

As a parent page, this section introduces each sub-topic at a high level. For exhaustive technical details, refer to the child pages linked below.

---

## 8.1 Language Bindings

While raylib is implemented natively in C99 `[README.md:39]`, its simple API structure and clean header declarations have inspired a vast ecosystem of community-maintained wrappers and bindings spanning over 70 programming languages `[README.md:53]`. Bindings are cataloged in `BINDINGS.md`, which defines expectations for binding authors—such as maintaining parity with the latest raylib release and exposing the underlying C-style API alongside any high-level language idioms `[BINDINGS.md:5-20]`.

To assist binding authors in automatically generating and keeping wrappers up to date, raylib's API parser (`tools/rlparser.c`) reads public headers like `src/raylib.h` and emits structured data formats (JSON and XML). These outputs allow foreign function interfaces (FFIs) to programmatically generate structs, functions, and enums without manual synchronization.

```mermaid
graph TD
    sub5["Code Entity Space"]
    sub5 --> A["src/raylib.h"]
    A --> B["tools/rlparser.c"]
    B --> C["Parsed JSON/XML Output"]
    C --> D["Community Bindings (BINDINGS.md)"]
    
    style sub5 fill:none,stroke:none
```
*Figure 8.1: API parsing pipeline connecting raylib headers to language bindings.*

For details, see [Language Bindings](#8.1).

Sources: `BINDINGS.md`, `README.md`

---

## 8.2 Contributing Guide

raylib relies heavily on community contributions, ranging from bug fixes and C implementations to documentation and platform ports `[CONTRIBUTING.md:5-12]`. Contribution guidelines are defined in `CONTRIBUTING.md` and code formatting rules are detailed in `CONVENTIONS.md`. The project adheres to PascalCase/camelCase naming conventions for functions and types rather than traditional C Hungarian notation, emphasizing readability for students and prototyping `[CONTRIBUTING.md:34-39]`, `[CONVENTIONS.md:5-26]`.

Project direction, feature wishlists, and milestone tracking are maintained in `ROADMAP.md` (e.g., plans for upcoming releases and software rendering targets) `[ROADMAP.md:1-31]`. Historical changes and bug fixes are logged in `CHANGELOG` `[CHANGELOG:1-49]`. Contributors are encouraged to open small, focused pull requests and verify changes across available platforms before submission `[CONTRIBUTING.md:59-64]`.

For details, see [Contributing Guide](#8.2).

Sources: `CONTRIBUTING.md`, `CONVENTIONS.md`, `ROADMAP.md`, `CHANGELOG`

---

## 8.3 Continuous Integration

To maintain cross-platform integrity across desktop, mobile, and web targets, raylib utilizes an extensive suite of automated GitHub Actions pipelines located in `.github/workflows/` `[README.md:26-34]`. These workflows automatically build the core library and example collections on Windows (`build_windows.yml`), Linux (`build_linux.yml`), macOS (`build_macos.yml`), WebAssembly (`build_webassembly.yml`), and CMake configurations (`build_cmake.yml`) `[README.md:26-31]`.

```mermaid
graph TD
    sub6["Code Entity Space"]
    sub6 --> E[".github/workflows/build_windows.yml"]
    sub6 --> F[".github/workflows/build_linux.yml"]
    sub6 --> G[".github/workflows/build_webassembly.yml"]
    sub6 --> H["tools/rexm/rexm.c"]
    
    E --> I["Artifact Validation"]
    F --> I
    G --> I
    H --> J["Automated Example Testing & Web Deployment"]
    
    style sub6 fill:none,stroke:none
```
*Figure 8.2: CI workflows and the rexm examples manager automation pipeline.*

Additionally, developer tools like the examples manager (`tools/rexm/rexm.c`) automate collection validation (`rlExampleValidationStatus`), example building, and web deployment staging for `raylib.com` `[tools/rexm/rexm.c:110-127]`, `[tools/rexm/README.md:47-64]`.

For details, see [Continuous Integration](#8.3).

Sources: `README.md`, `tools/rexm/rexm.c`, `tools/rexm/README.md`

---

# Page: Language Bindings

# Language Bindings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- BINDINGS.md
- tools/rexm/LICENSE
- tools/rexm/Makefile
- tools/rexm/README.md
- tools/rexm/rexm.c
- tools/rexm/rexm.ico
- tools/rexm/rexm.rc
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
- tools/rlparser/rlparser.rc

</details>



This page documents the language binding ecosystem for raylib, cataloguing official and community-maintained ports listed in `BINDINGS.md`, detailing their implementation approaches, and explaining how machine-readable API metadata generated by `tools/rlparser/rlparser.c` (`raylib_api.json`, `raylib_api.xml`) facilitates binding creation and maintenance.

## 1. Ecosystem Overview and Catalog

raylib is implemented in plain C99, exposing its public interface through `src/raylib.h` under the `RLAPI` macro definition [tools/rlparser/output/raylib_api.xml:10](). To make raylib accessible across diverse host languages, developers maintain over 70 bindings and wrappers cataloged in `BINDINGS.md` [BINDINGS.md:1-189]().

Binding authors follow strict ecosystem guidelines:
* Bindings must be reasonably up to date with the latest raylib release [BINDINGS.md:8]().
* Bindings must expose the complete C API (`raylib.h`, `raymath.h`, `rcamera.h`, `rlgl.h`, `rgestures.h`) [BINDINGS.md:9-14]().
* Host-language native wrappers should also expose the base C-style API to maintain parity with C examples [BINDINGS.md:15-16]().

Sources: [BINDINGS.md:1-20](), [tools/rlparser/output/raylib_api.xml:10]()

## 2. Binding Architectures and Approaches

Language bindings integrate with raylib using distinct architectural patterns depending on the target language's runtime characteristics.

### Natural Language Space to Code Entity Space: FFI Call Flow
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        App["ApplicationScript"]
        UserCode["GameLogicLoop"]
    end

    subgraph "CodeEntitySpace"
        BindAPI["raylib-cs / raylib-go binding layer"]
        DllImport["DllImport / extern / cgo interface"]
        RLAPI["RLAPI functions in src/raylib.h"]
        Core["rcore.c rshapes.c rtextures.c"]
    end

    App --> BindAPI
    UserCode --> BindAPI
    BindAPI --> DllImport
    DllImport --> RLAPI
    RLAPI --> Core
```
Sources: [BINDINGS.md:9-16](), [tools/rlparser/output/raylib_api.xml:10]()

| Approach | Description | Key Mechanism | Examples |
|----------|-------------|---------------+----------|
| **Direct FFI** | Calls exported C symbols directly without intermediate wrappers | Dynamic linking (`dlopen`), `cgo`, `extern "C"` | `raylib-go`, `raylib-rs`, `raylib-python-cffi` [BINDINGS.md:23-49]() |
| **Object-Oriented / Wrapper** | Encapsulates C structs and functions into host-language classes | OOP wrappers over FFI handles | `raylib-cpp`, `raylib-cs` [BINDINGS.md:32-35]() |
| **Code Generation** | Parses header files automatically to emit binding stubs | `tools/rlparser/rlparser.c` driving AST generation | Community generators [tools/rlparser/rlparser.c:1-57]() |

Sources: [BINDINGS.md:23-118](), [tools/rlparser/rlparser.c:1-57]()

## 3. The API Parser (`rlparser`) and Data Flow

To eliminate manual maintenance of bindings when `src/raylib.h` changes, raylib provides `tools/rlparser/rlparser.c`. This utility parses header files line-by-line into structured tokens (`DefineInfo`, `StructInfo`, `AliasInfo`, `EnumInfo`, `FunctionInfo`) [tools/rlparser/rlparser.c:1-146]().

### Natural Language Space to Code Entity Space: Parser Pipeline
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        HeaderFile["raylib.h Header Collection"]
    end

    subgraph "CodeEntitySpace"
        Parser["tools/rlparser/rlparser.c"]
        Structs["struct StructInfo"]
        Funcs["struct FunctionInfo"]
        JSONOut["raylib_api.json"]
        XMLOut["raylib_api.xml"]
    end

    HeaderFile --> Parser
    Parser --> Structs
    Parser --> Funcs
    Structs --> JSONOut
    Funcs --> XMLOut
```
Sources: [tools/rlparser/rlparser.c:1-146](), [tools/rlparser/output/raylib_api.json:1-15](), [tools/rlparser/output/raylib_api.xml:1-15]()

### Parser Output Formats and Roles

The `tools/rlparser/Makefile` automates multi-format output generation [tools/rlparser/Makefile:85-91]():
- `raylib_api.json` [`tools/rlparser/output/raylib_api.json:1-15`]() — Used by script-based and web-based generators.
- `raylib_api.xml` [`tools/rlparser/output/raylib_api.xml:1-15`]() — Used by XML processing toolchains.
- `raylib_api.lua` [`tools/rlparser/output/raylib_api.lua:1-15`]() — Evaluated inside Lua scripts.
- `raylib_api.sexpr` [`tools/rlparser/output/raylib_api.sexpr:1-15`]() — Lisp structured syntax.
- `raylib_api.txt` [`tools/rlparser/output/raylib_api.txt:1-15`]() — Human-readable token log.

Sources: [tools/rlparser/Makefile:85-91](), [tools/rlparser/output/raylib_api.json:1-15](), [tools/rlparser/output/raylib_api.xml:1-15](), [tools/rlparser/output/raylib_api.lua:1-15](), [tools/rlparser/output/raylib_api.sexpr:1-15]()

## 4. Maintenance and Validation

Binding authors verify API compliance and correctness against raylib's examples collection. The examples manager tool `tools/rexm/rexm.c` (`rexm`) provides validation and building pipelines (`build`, `test`, `validate`, `update`) to ensure that wrapper projects stay synchronized with upstream examples and API evolution [tools/rexm/rexm.c:1-137](), [tools/rexm/README.md:46-64]().

Sources: [tools/rexm/rexm.c:1-137](), [tools/rexm/README.md:46-64]()

---

# Page: Contributing Guide

# Contributing Guide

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
- examples/examples_template.c

</details>



This page documents raylib's contribution conventions, coding standards, naming rules, commit/changelog format, and how to understand project direction via `ROADMAP.md`. It is the reference for anyone submitting code, documentation, or examples to the main repository.

For information about the build system, see [Build System](#3). For the public API reference, see [API Reference](#4). For language binding development, see [Project, Bindings and Contributing](#8).

---

## Project Philosophy

Before contributing, it helps to understand the guiding principles of raylib, documented in [CONTRIBUTING.md]():

| Principle | Description |
|-----------|-------------|
| **ENJOY** | Every function is designed as a mini-tutorial on itself. |
| **SIMPLE** | Keep the API compact. If a function is too complex, it probably should not be included. |
| **TEACH** | Intended for educators and students; free for all use including commercial. |
| **COLLABORATE** | Tutorials, examples, bug fixes, and code comments are all valued contributions. |

The library is written in plain C (C99) using a specific notation style — not the standard Hungarian notation common in C code, but PascalCase/camelCase, borrowed from C# and XNA conventions [src/raylib.h:1]().

Sources: [CONTRIBUTING.md](), [README.md:1-55](), [src/raylib.h:1-10]()

---

## Ways to Contribute

[CONTRIBUTING.md]() lists five primary contribution categories:

| Category | Description |
|----------|-------------|
| `C programming` | Write, review, test, or improve library source code |
| `Documentation/Tutorials/Examples` | Add or improve examples in `examples/` |
| `Platform porting` | Port or compile raylib on additional platforms |
| `Web Development` | Contribute to the raylib.com website |
| `Testing` | Find and report bugs |

Sources: [CONTRIBUTING.md]()

---

## C Coding Style Conventions

All conventions are documented in [CONVENTIONS.md](). Consistency with these rules is required for code to be accepted.

### Naming Rules

The following table summarizes the required conventions per code element:

| Code Element | Convention | Example |
|---|:---:|---|
| Defines | `ALL_CAPS` | `#define PLATFORM_DESKTOP` |
| Macros | `ALL_CAPS` | `#define MIN(a,b) (((a)<(b))?(a):(b))` |
| Variables | `lowerCase` | `int screenWidth = 0;` |
| Local variables | `lowerCase` | `Vector2 playerPosition = { 0 };` |
| Global variables | `lowerCase` | `bool windowReady = false;` |
| Constants | `lowerCase` | `const int maxValue = 8;` |
| Pointers | `MyType *pointer` | `Texture2D *array = NULL;` |
| Float values | `x.xf` form | `float gravity = 10.0f` (not `10.f`) |
| Enum types | `TitleCase` | `enum TextureFormat` |
| Enum members | `ALL_CAPS` | `PIXELFORMAT_UNCOMPRESSED_R8G8B8` |
| Struct types | `TitleCase` | `struct Texture2D`, `struct Material` |
| Struct members | `lowerCase` | `texture.width`, `color.r` |
| Functions | `TitleCase` | `InitWindow()`, `LoadImageFromMemory()` |
| Function params | `lowerCase` | `width`, `height` |

Sources: [CONVENTIONS.md](), [src/raylib.h:1-30]()

---

**Convention → Code Entity Mapping**

```mermaid
graph LR
    subgraph "Naming Conventions"
        TitleCase["TitleCase"]
        lowerCase["lowerCase"]
        ALL_CAPS["ALL_CAPS"]
    end

    subgraph "Code Entities in src/raylib.h"
        Structs["struct Texture2D\nstruct Material\nstruct Camera3D"]
        Functions["InitWindow()\nLoadImage()\nDrawText()"]
        Members["texture.width\ncolor.r\nfont.baseSize"]
        Defines["PLATFORM_DESKTOP\nSUPPORT_MODULE_RTEXT"]
        EnumMembers["PIXELFORMAT_UNCOMPRESSED_R8G8B8\nLOG_WARNING\nKEY_SPACE"]
    end

    TitleCase --> Structs
    TitleCase --> Functions
    lowerCase --> Members
    ALL_CAPS --> Defines
    ALL_CAPS --> EnumMembers
```

Sources: [src/raylib.h:1-100](), [CONVENTIONS.md]()

---

### Formatting Rules

The following rules from [CONVENTIONS.md]() are mandatory:

- **Always initialize** all defined variables.
- **No TABs** — use 4 spaces for indentation.
- **No trailing spaces**.
- Comments start with a space and a capital letter; they never end with a period `.`; they go **before** the line they refer to:

  ```c
  // This is a correct comment in raylib
  int screenWidth = 800;
  ```

- Control flow statements are followed by a space:

  ```c
  if (condition) value = 0;

  while (!WindowShouldClose()) { }

  for (int i = 0; i < NUM_VALUES; i++) { }

  switch (value)
  {
      case 0:
      {
      } break;
      default: break;
  }
  ```

- Conditions are always wrapped in parentheses; boolean values are used directly:

  ```c
  if ((value > 1) && (value < 50) && valueActive) { }
  ```

- Braces open and close aligned (Allman style):

  ```c
  void SomeFunction()
  {
      // body
  }
  ```

- Use post-increment `x++` in for-loop accumulators, not `++x`.
- Operators: no spaces around `*` and `/`; spaces around `+` and `-`:

  ```c
  int product = value*6;
  int sum = value + 10;
  ```

Sources: [CONVENTIONS.md]()

---

### Proposing New Functions

From [CONVENTIONS.md]():

- Use a **clear and self-explanatory function name**.
- Functions should operate on **one thing at a time** — avoid multi-purpose functions.
- If adding overloaded variants, use the pattern: `FunctionName()` / `FunctionNameEx()` for the extended version.
- Prefer `Load`/`Unload` pairs for resource management.

**Function Naming Pattern in raylib**

```mermaid
graph TD
    subgraph "Load/Unload pairs in src/raylib.h"
        LoadImage["LoadImage()"]
        UnloadImage["UnloadImage()"]
        LoadTexture["LoadTexture()"]
        UnloadTexture["UnloadTexture()"]
        LoadFont["LoadFont()"]
        UnloadFont["UnloadFont()"]
    end

    subgraph "Base/Extended variants"
        DrawText["DrawText()"]
        DrawTextEx["DrawTextEx()"]
        DrawTextPro["DrawTextPro()"]
        LoadMusicStream["LoadMusicStream()"]
        LoadMusicStreamFromMemory["LoadMusicStreamFromMemory()"]
    end
```

Sources: [src/raylib.h:1-100](), [CONVENTIONS.md]()

---

## CHANGELOG Format

The `CHANGELOG` file uses a structured entry format. Each line corresponds to a change in a specific module and platform:

```
[module][platform] ACTION: Description (#issue_number) by @contributor
```

**Examples from CHANGELOG:**

```
[rcore] ADDED: `IsPathDirectory()`, for convenience and more readability (#NNNN) by @raysan5
[rcore][GLFW] REVIEWED: `GetClipboardImage()`, fix creating new connection (#5871) by @steampuker
[rlsw] ADDED: Double buffering support and compiler requirements Pico 2 (#5994) by @NighthowlerStudios
[rtextures] RENAMED: `ImageDrawTriangleEx()` to `ImageDrawTriangleGradient()` by @raysan5
```

| Field | Values |
|-------|--------|
| `module` | `rcore`, `rlgl`, `rtextures`, `rtext`, `rshapes`, `rmodels`, `raudio`, `rlsw` |
| `platform` (optional) | `GLFW`, `SDL`, `Web`, `DRM`, `Android`, `RGFW`, `Win32` |
| `ACTION` | `ADDED`, `REVIEWED`, `RENAMED`, `REMOVED`, `REDESIGNED` |
| `#issue_number` | GitHub issue or PR number |
| `@contributor` | GitHub handle |

**Module Tag → Source File Mapping**

```mermaid
graph LR
    subgraph "CHANGELOG module tags"
        rcore_tag["[rcore]"]
        rlgl_tag["[rlgl]"]
        rtextures_tag["[rtextures]"]
        rtext_tag["[rtext]"]
        rshapes_tag["[rshapes]"]
        rmodels_tag["[rmodels]"]
        raudio_tag["[raudio]"]
        rlsw_tag["[rlsw]"]
    end

    subgraph "Source Files"
        rcore_file["src/rcore.c\nsrc/platforms/rcore_*.c"]
        rlgl_file["src/rlgl.h"]
        rtextures_file["src/rtextures.c"]
        rtext_file["src/rtext.c"]
        rshapes_file["src/rshapes.c"]
        rmodels_file["src/rmodels.c"]
        raudio_file["src/raudio.c"]
        rlsw_file["src/external/rlsw.h"]
    end

    rcore_tag --> rcore_file
    rlgl_tag --> rlgl_file
    rtextures_tag --> rtextures_file
    rtext_tag --> rtext_file
    rshapes_tag --> rshapes_file
    rmodels_tag --> rmodels_file
    raudio_tag --> raudio_file
    rlsw_tag --> rlsw_file
```

Sources: [CHANGELOG:1-100](), [src/rcore.c:1-35](), [src/rlgl.h:1-20]()

---

## Using ROADMAP.md

[ROADMAP.md]() documents planned and completed features. It is the correct place to look before starting a large contribution, to avoid duplicating planned work or working against the intended direction.

The roadmap is organized by release milestone. Completed items are marked with `[x]`; pending items use `[ ]`.

In addition to `ROADMAP.md`, there are active GitHub Discussions ("wishlist" threads) for upcoming versions — links to these are listed at the top of [ROADMAP.md]().

For in-progress or bug-related items, the source files themselves contain `// TODO:` comments inline [src/rtextures.c:1-50](). These are worth scanning before working on a module.

Sources: [ROADMAP.md](), [src/rtextures.c:1-50]()

---

## Pull Request Process

The contribution workflow follows a standard GitHub fork-and-PR model. Based on the evidence in `CHANGELOG` and `CONTRIBUTING.md`:

**Contribution Workflow**

```mermaid
flowchart TD
    A["Fork repository on GitHub"] --> B["Create a feature branch"]
    B --> C["Write code following CONVENTIONS.md"]
    C --> D["Test on at least one platform"]
    D --> E["Submit Pull Request"]
    E --> F["Code review by maintainers"]
    F --> G{"Accepted?"}
    G -- "Yes" --> H["Merged into master"]
    G -- "No" --> I["Revisions requested"]
    I --> C
    H --> J["Logged in CHANGELOG with @contributor credit"]
```

Key points for PRs:
- Reference the relevant GitHub Issue number in the PR description (used in CHANGELOG entries as `(#NNNN)`).
- Keep changes focused — one feature or fix per PR.
- Add or update examples in `examples/` if the change affects public API behavior.
- All new public API functions must be documented with a comment in `src/raylib.h`.
- For platform-specific changes, tag the correct platform in the PR description so it maps correctly to the CHANGELOG format.

Sources: [CONTRIBUTING.md](), [CHANGELOG:1-50]()

---

## Reference Documents Summary

| File | Purpose |
|------|---------|
| [CONTRIBUTING.md]() | Entry point: philosophy, contribution areas, links to conventions |
| [CONVENTIONS.md]() | Exhaustive C coding style and naming rules |
| [ROADMAP.md]() | Planned and completed features per release milestone |
| [CHANGELOG]() | Chronological record of changes with module tags and contributor credits |
| [HISTORY.md]() | Narrative history of raylib versions and design decisions |

Sources: [CONTRIBUTING.md](), [CONVENTIONS.md](), [ROADMAP.md](), [CHANGELOG:1-10](), [HISTORY.md:1-20]()

---

# Page: Continuous Integration

# Continuous Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/analyze_codeql.yml
- .github/workflows/build_android.yml
- .github/workflows/build_cmake.yml
- .github/workflows/build_examples_linux.yml
- .github/workflows/build_examples_windows.yml
- .github/workflows/build_linux.yml
- .github/workflows/build_macos.yml
- .github/workflows/build_webassembly.yml
- .github/workflows/build_windows.yml
- .github/workflows/parse_api.yml
- .github/workflows/update_examples.yml
- tools/rexm/reports/examples_testing_windows.md

</details>



The continuous integration (CI) architecture of raylib relies on GitHub Actions workflows stored in `.github/workflows/`. These pipelines automate compilation across multiple operating systems and architectures, execute example build tests, perform static code security analysis, parse public API headers, and synchronize web-based example demonstrations.

Sources: `[.github/workflows/build_windows.yml:1-157]`, `[.github/workflows/update_examples.yml:1-73]()`

---

## 1. Per-Platform Build Pipelines

The repository maintains isolated build pipelines for desktop, mobile, and web targets. These workflows compile static and shared libraries, pack header assets, and generate release artifacts.

### Windows Workflow (`build_windows.yml`)
The Windows pipeline uses a matrix strategy covering `mingw-w64` and `msvc16` compilers across architectures (`win32`, `win64`, `winarm64`) `[.github/workflows/build_windows.yml:26-55]()`. It builds static libraries and DLLs via `make` or `msbuild.exe`, bundling resource scripts (`windres.exe`) for Windows executable metadata `[.github/workflows/build_windows.yml:87-128]()`.

### Linux Workflow (`build_linux.yml`)
The Linux pipeline uses a build matrix supporting 32-bit (`i386`), 64-bit x86 (`x86_64`), and 64-bit ARM (`aarch64`) architectures across `ubuntu-latest` and `ubuntu-24.04-arm` runners `[.github/workflows/build_linux.yml:25-45]()`. It installs X11 and Wayland development headers, then compiles both static and shared variants using `gcc` `[.github/workflows/build_linux.yml:60-102]()`.

### macOS Workflow (`build_macos.yml`)
The macOS pipeline configures universal binaries by compiling separate `x86_64` and `arm64` object targets with `clang` and merging them via `lipo -create` `[.github/workflows/build_macos.yml:52-88]()`. It defines `-DGL_SILENCE_DEPRECATION` to suppress macOS OpenGL warnings `[.github/workflows/build_macos.yml:51-51]()`.

### Android Workflow (`build_android.yml`)
The Android workflow provisions Android NDK `r25` via `nttld/setup-ndk@v1` `[.github/workflows/build_android.yml:45-53]()` and targets API level 29 (`ANDROID_API_VERSION=29`) for `arm64` and `x86_64` architectures using the platform makefile rule `PLATFORM=PLATFORM_ANDROID` `[.github/workflows/build_android.yml:26-70]()`.

### WebAssembly Workflow (`build_webassembly.yml`)
The WebAssembly workflow utilizes `emscripten-core/setup-emsdk@v15` to provision the Emscripten toolchain `[.github/workflows/build_webassembly.yml:29-34]()`. It invokes `emcc` via `make PLATFORM=PLATFORM_WEB` to generate WASM compilation artifacts `[.github/workflows/build_webassembly.yml:51-56]()`.

### CMake Workflow (`build_cmake.yml`)
The CMake CI workflow validates multi-platform configure, build, and test cycles on Windows and Linux using `cmake` and `ctest` against the top-level `CMakeLists.txt` `[.github/workflows/build_cmake.yml:30-111]()`.

```mermaid
title "CI Platform Build Architecture"
graph TD
    Trigger["Push / PR / Release"] --> Win[.github/workflows/build_windows.yml]
    Trigger --> Lin[.github/workflows/build_linux.yml]
    Trigger --> Mac[.github/workflows/build_macos.yml]
    Trigger --> And[.github/workflows/build_android.yml]
    Trigger --> Web[.github/workflows/build_webassembly.yml]
    Trigger --> Ck[.github/workflows/build_cmake.yml]

    Win --> M["MinGW / MSVC MSBuild"]
    Lin --> G["GCC Make (32/64/ARM)"]
    Mac --> L["Clang Lipo Universal"]
    And --> N["Android NDK r25 Make"]
    Web --> E["Emscripten Emcc"]
    Ck --> C["CMake CTest Engine"]
```

Sources: `[.github/workflows/build_windows.yml:1-157]`, `[.github/workflows/build_linux.yml:1-129]`, `[.github/workflows/build_macos.yml:1-116]`, `[.github/workflows/build_android.yml:1-99]`, `[.github/workflows/build_webassembly.yml:1-86]`, `[.github/workflows/build_cmake.yml:1-111]()`

---

## 2. Example Build and Validation Pipelines

To prevent regressions in client-facing code, separate workflows compile the entire suite of examples across platforms.

### Example Compilation Workflows
- **`build_examples_windows.yml`**: Compiles example solutions using MSBuild against `projects/VS2019` or `projects/VS2022` `[.github/workflows/build_examples_windows.yml:27-35]()`.
- **`build_examples_linux.yml`**: Sets up display server libraries (`libglfw3`, Wayland, X11) and builds all examples via `make PLATFORM=PLATFORM_DESKTOP` inside the `examples/` directory `[.github/workflows/build_examples_linux.yml:27-42]()`.

### Web Deployment & Example Management (`update_examples.yml`)
The `update_examples.yml` workflow triggers on changes to `examples/` paths `[.github/workflows/update_examples.yml:5-10]()`. It coordinates the `rexm` example management tool (`tools/rexm/`) to validate code compliance and synchronize web examples with the `raysan5/raylib.com` repository `[.github/workflows/update_examples.yml:26-52]()`. 

The validation report format (`tools/rexm/reports/examples_testing_windows.md`) tracks compilation warnings (`[CWARN]`), log warnings (`[LWARN]`), initialization (`[INIT]`), asset loading (`[ASSETS]`), and OpenGL wrappers (`[RLGL]`) `[tools/rexm/reports/examples_testing_windows.md:6-16]()`.

```mermaid
title "Example Validation Data Flow"
graph TD
    Trigger["Path: examples/**"] --> UE[.github/workflows/update_examples.yml]
    UE --> Setup["Setup emsdk & Desktop OpenGL libs"]
    Setup --> Clone["Clone raylib.com repo"]
    Clone --> Rexm["Run tools/rexm/ Make & ./rexm validate"]
    Rexm --> Report["Generate examples_testing_windows.md"]
```

Sources: `[.github/workflows/update_examples.yml:1-74]`, `[.github/workflows/build_examples_windows.yml:1-36]`, `[.github/workflows/build_examples_linux.yml:1-43]`, `[tools/rexm/reports/examples_testing_windows.md:1-23]()`

---

## 3. Code Analysis and API Parsing Pipelines

Automated code scanning and header parsing workflows maintain code health and binding metadata integrity.

### CodeQL Security Analysis (`analyze_codeql.yml`)
The CodeQL pipeline runs weekly and on pull requests for the `cpp` language matrix `[.github/workflows/analyze_codeql.yml:13-39]()`. It provisions compiler dependencies, configures CMake releases `[.github/workflows/analyze_codeql.yml:51-70]`, initializes GitHub CodeQL security queries (`security-and-quality`) `[.github/workflows/analyze_codeql.yml:73-83]`, builds the project `[.github/workflows/analyze_codeql.yml:85-90]`, and utilizes `advanced-security/filter-sarif` to exclude third-party warnings under `src/external/` from analysis output `[.github/workflows/analyze_codeql.yml:101-122]()`.

### API Parsing Pipeline (`parse_api.yml`)
Whenever `src/raylib.h` is modified, the `parse_api.yml` workflow executes `make raylib_api` inside `tools/rlparser/` `[.github/workflows/parse_api.yml:5-19]()`. This scanner extracts function declarations, structs, enums, and callbacks into structured output files (`raylib_api.*`) in `tools/rlparser/output/`, committing any discrepancies back to the repository automatically `[.github/workflows/parse_api.yml:16-37]()`.

```mermaid
title "Code Analysis and API Parsing Architecture"
graph TD
    PR["Pull Request / Schedule"] --> CodeQL[.github/workflows/analyze_codeql.yml]
    CodeQL --> CMakeBuild["Configure CMake & Build"]
    CMakeBuild --> SARIF["Filter SARIF via advanced-security/filter-sarif"]
    SARIF --> Upload["Upload SARIF to GitHub Security"]

    RaylibHeader["Push src/raylib.h"] --> Parser[.github/workflows/parse_api.yml]
    Parser --> RLParser["tools/rlparser/ Make raylib_api"]
    RLParser --> Diff["Git Diff check on tools/rlparser/output"]
    Diff --> Commit["Auto-commit updated API definitions"]
```

Sources: `[.github/workflows/analyze_codeql.yml:1-136]`, `[.github/workflows/parse_api.yml:1-37]()`

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- BINDINGS.md
- examples/Makefile
- examples/Makefile.Web
- examples/README.md
- examples/core/core_clipboard_text.c
- examples/core/core_clipboard_text.png
- examples/examples_list.txt
- examples/shapes/shapes_easings_testbed.c
- examples/shapes/shapes_easings_testbed.png
- projects/VS2022/raylib.sln
- src/Makefile
- src/config.h
- src/platforms/rcore_android.c
- src/platforms/rcore_desktop_glfw.c
- src/platforms/rcore_desktop_rgfw.c
- src/platforms/rcore_desktop_sdl.c
- src/platforms/rcore_desktop_win32.c
- src/platforms/rcore_drm.c
- src/platforms/rcore_memory.c
- src/platforms/rcore_template.c
- src/platforms/rcore_web.c
- src/platforms/rcore_web_emscripten.c
- src/raudio.c
- src/raylib.h
- src/raymath.h
- src/rcore.c
- src/rlgl.h
- src/rmodels.c
- src/rshapes.c
- src/rtext.c
- src/rtextures.c
- tools/rexm/LICENSE
- tools/rexm/Makefile
- tools/rexm/README.md
- tools/rexm/reports/examples_issues.md
- tools/rexm/reports/examples_validation.md
- tools/rexm/rexm.c
- tools/rexm/rexm.ico
- tools/rexm/rexm.rc
- tools/rlparser/rlparser.rc

</details>



## Purpose and Scope
This wiki page provides definitions for codebase-specific terms, abbreviations, jargon, and domain concepts used throughout the raylib library (`https://github.com/raysan5/raylib`). It serves as an authoritative technical reference for onboarding engineers to understand internal nomenclature, architectural modules, build flags, and data structures.

---

## Core Concepts

### RLAPI
A function specifier macro used to manage symbol visibility across compilation units and shared library boundaries. On Windows, it expands to `__declspec(dllexport)` or `__declspec(dllimport)` depending on build configurations; on Unix-like systems, it expands to `__attribute__((visibility("default")))` [src/raylib.h:97-115]().

### Render Batch
The core performance mechanism in `rlgl` designed to minimize GPU draw calls. The `RenderBatch` structure aggregates immediate-mode vertex data (positions, texcoords, colors, normals) into CPU-side buffers until a state change occurs (such as a bound texture or shader change) or the batch capacity is exceeded, triggering an automatic flush via `rlDrawRenderBatchActive()` [src/rlgl.h:13-17](), [src/rlgl.h:512-531]().

### rlgl
The **raylib graphic library**. A multi-backend abstraction layer that exposes a pseudo-OpenGL 1.1 immediate-mode style API (`rlVertex*`, `rlTranslate*`, `rlRotate*`) and translates those calls down to modern graphics APIs including OpenGL 1.1, 2.1, 3.3 Core, 4.3 Core, OpenGL ES 2.0, and OpenGL ES 3.0 [src/rlgl.h:3-8](). It initializes global resources like the default shader, default white texture, and default render batch [src/rlgl.h:16-21]().

### rlsw
The **raylib software renderer**. A GPU-less fallback rendering implementation defined in `src/external/rlsw.h` that rasterizes primitives directly into a CPU memory framebuffer [src/raylib.h:10](). It is specifically invoked when operating under headless configurations like `PLATFORM_MEMORY` [src/rcore.c:34-35]().

### Automation Events
A telemetry and playback system managed by `rcore` that records user interactions (keyboard inputs, mouse events, gamepad states) into an `AutomationEventList` [src/rcore.c:62-64](). These recorded sequences can be serialized and replayed for automated test suites or scripted demonstrations [src/raylib.h:473-481]().

Sources: [src/raylib.h:97-115](), [src/rlgl.h:3-21](), [src/rcore.c:34-64]()

---

## Data Structures and Jargon

### Image vs. Texture
*   **Image**: Uncompressed or compressed pixel data stored entirely in CPU system RAM, defined by the `Image` struct [src/raylib.h:232-238](). Images are manipulated via software routines in `rtextures` (cropping, scaling, filtering) [src/rtextures.c:31-33]().
*   **Texture2D**: Pixel data uploaded to GPU video memory (VRAM), defined by the `Texture2D` struct [src/raylib.h:241-247](). Textures are consumed directly by hardware rendering pipelines [src/rtextures.c:3-4]().

### Wave vs. Sound
*   **Wave**: Raw PCM audio sample buffers residing in CPU memory, defined by the `Wave` struct [src/raylib.h:425-431](). Used for decoding audio file formats prior to playback.
*   **Sound**: An active audio reference loaded into the `miniaudio` mixing engine, defined by the `Sound` struct [src/raylib.h:434-438](). It wraps an internal `AudioStream` managed by `raudio` [src/raudio.c:32-35]().

### Mesh vs. Model
*   **Mesh**: Raw vertex attribute arrays (vertices, normals, texture coordinates, index buffers) stored in GPU VRAM buffers, defined by the `Mesh` struct [src/raylib.h:283-305]().
*   **Model**: A high-level logical container linking one or more `Mesh` objects, material mappings (`Material`), and skeletal animation bone hierarchies (`ModelAnimation`), defined by the `Model` struct [src/raylib.h:323-333]().

### Code Entity Mapping: Audio and Models
The following diagram links architectural subsystem concepts directly to their underlying code structures and functions.

"AudioAndModelEntityMapping"
```mermaid
graph TD
    subgraph AudioSubsystem ["Audio Subsystem"]
        WaveCPU["Wave (CPU PCM Buffer)"] -->|LoadSoundFromWave| SoundPlayback["Sound (miniaudio Context)"]
        SoundPlayback -->|PlaySound| Mixer["miniaudio Backend"]
        MusicStream["Music (Streaming Stream)"] -->|UpdateMusicStream| Mixer
    end

    subgraph ModelSubsystem ["3D Model Subsystem"]
        MeshGPU["Mesh (Vertex Buffer Objects)"] -->|LoadModelFromMesh| ModelContainer["Model (Container Struct)"]
        MaterialDef["Material (Shader and Maps)"] -->|Assigned to| ModelContainer
        AnimationData["ModelAnimation (Bones)"] -->|UpdateModelAnimation| ModelContainer
    end

    style WaveCPU stroke-dasharray: 5 5
    style MeshGPU stroke-dasharray: 5 5
```
Sources: [src/raylib.h:283-438](), [src/rtextures.c:31-33](), [src/raudio.c:32-35]()

---

## Platform and Build Variables

### PLATFORM_DESKTOP
A generic build target category in Makefiles and configuration scripts that defaults to `PLATFORM_DESKTOP_GLFW` [src/Makefile:7-8](). It bifurcates into multiple windowing backends:
*   `PLATFORM_DESKTOP_GLFW`: Uses GLFW for window creation and input polling [src/rcore.c:6-10]().
*   `PLATFORM_DESKTOP_SDL`: Uses SDL2 for window management [src/rcore.c:11-14]().
*   `PLATFORM_DESKTOP_RGFW`: Uses RGFW as a lightweight single-header alternative [src/rcore.c:15-19]().

### PLATFORM_DRM
A target platform configuration enabling direct display rendering on embedded Linux systems or Raspberry Pi devices (v0-5) using the Direct Rendering Manager (DRM) and Kernel Mode Setting (KMS) subsystems without an X11 or Wayland window server [src/rcore.c:28-31](), [src/Makefile:31-34]().

### GRAPHICS_API_OPENGL_33
A conditional compilation preprocessor flag defined in `rlgl.h` that targets the OpenGL 3.3 Core Profile graphics context [src/rlgl.h:27](). Similar flags exist for legacy contexts (`GRAPHICS_API_OPENGL_11`, `GRAPHICS_API_OPENGL_21`) and embedded variants (`GRAPHICS_API_OPENGL_ES2`, `GRAPHICS_API_OPENGL_ES3`) [src/rlgl.h:24-30]().

Sources: [src/rcore.c:6-31](), [src/rlgl.h:24-30](), [src/Makefile:7-34]()

---

## Tool-Specific Terminology

### rexm
The **raylib examples manager** located in `tools/rexm/` [tools/rexm/rexm.c:3-13](). A utility tool responsible for batch validating metadata, synchronizing project files, building test targets, and verifying resource dependencies across all examples in the repository [tools/rexm/rexm.c:110-140]().

### API Parser
The header inspection tool (`rlparser`) that reads `raylib.h` declarations line-by-line to extract function signatures, structs, enums, and callback definitions [src/raylib.h:1-115](). It outputs standardized intermediate representations (JSON and XML) consumed by external language binding generators.

### System Data Flow: API Parsing to Bindings
This diagram illustrates how API source definitions are transformed into binding metadata structures.

"ApiParsingAndBindingFlow"
```mermaid
graph LR
    subgraph SourceCode ["Source Code Space"]
        HeaderFile["raylib.h (RLAPI Definitions)"]
    end

    subgraph ParserEngine ["Parser Tooling Space"]
        ParserTool["rlparser.c"] -->|Scans Declarations| HeaderFile
        ParserTool -->|Emits JSON| JsonOutput["raylib_api.json"]
        ParserTool -->|Emits XML| XmlOutput["raylib_api.xml"]
    end

    subgraph BindingEcosystem ["External Bindings Space"]
        JsonOutput -->|Generates Wrappers| CSharpBinding["raylib-cs (C#)"]
        XmlOutput -->|Generates Wrappers| PythonBinding["raylib-py (Python)"]
    end

    style HeaderFile stroke-dasharray: 5 5
```
Sources: [src/raylib.h:1-115](), [BINDINGS.md:1-20](), [tools/rexm/rexm.c:3-13]()

---

## OpenGL and Rendering Jargon

### MVP Matrix
The **Model-View-Projection** transformation matrix. It transforms vertex coordinates from local object space directly into normalized device coordinates. Managed via `rlgl` matrix stacks [src/rlgl.h:54](), and exposed in default shaders under the uniform name `mvp` [src/rlgl.h:72]().

### VBO (Vertex Buffer Object)
Buffer objects allocated in GPU memory managed via `rlgl`. Each `Mesh` structure can bind up to `MAX_MESH_VERTEX_BUFFERS` (typically 7, or 9 when GPU skinning is enabled) to feed vertex attributes into shaders [src/rmodels.c:134-142]().

### PascalCase / camelCase Naming Conventions
The strict stylistic convention enforced throughout raylib codebase: user-facing data structures and enums use `PascalCase`, while functions, internal helpers, and method parameters adhere to `camelCase` [src/raylib.h:8]().

Sources: [src/raylib.h:8](), [src/rlgl.h:54-72](), [src/rmodels.c:134-142]()