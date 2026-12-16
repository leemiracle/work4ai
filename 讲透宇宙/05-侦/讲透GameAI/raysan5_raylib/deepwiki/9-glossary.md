<!-- source: DeepWiki mcp.deepwiki.com · repo raysan5/raylib · page 9 Glossary · fetched 2026-11-12 -->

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