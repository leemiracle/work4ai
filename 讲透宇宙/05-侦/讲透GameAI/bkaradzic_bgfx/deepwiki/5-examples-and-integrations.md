<!-- source: DeepWiki mcp.deepwiki.com · repo bkaradzic/bgfx · page 5 Examples and Integrations · fetched 2026-11-12 -->

# Examples and Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- examples/00-helloworld/helloworld.cpp
- examples/01-cubes/cubes.cpp
- examples/02-metaballs/metaballs.cpp
- examples/03-raymarch/raymarch.cpp
- examples/04-mesh/mesh.cpp
- examples/05-instancing/instancing.cpp
- examples/06-bump/bump.cpp
- examples/08-update/update.cpp
- examples/common/entry/entry.cpp
- examples/common/entry/entry.h
- examples/common/entry/entry_android.cpp
- examples/common/entry/entry_glfw.cpp
- examples/common/entry/entry_html5.cpp
- examples/common/entry/entry_ios.mm
- examples/common/entry/entry_osx.mm
- examples/common/entry/entry_p.h
- examples/common/entry/entry_sdl.cpp
- examples/common/entry/entry_windows.cpp
- examples/common/entry/entry_x11.cpp
- examples/common/example-glue.cpp
- src/glcontext_html5.cpp
- src/glcontext_html5.h

</details>



The bgfx library provides a rich suite of example applications illustrating diverse rendering features, integration strategies, and performance optimization techniques. These examples act both as practical demonstrations of bgfx's capabilities and as useful starting points for developers to build upon. This page presents a high-level overview of the example infrastructure, including the `entry` application framework, common utilities, and integration points.

## Entry System Architecture

The entry system forms the backbone of example applications by abstracting platform-specific details of window creation, input handling, and application lifecycle. It enables the same example code to run seamlessly on multiple desktop and mobile platforms.

- Examples are implemented as classes inheriting from the interface `entry::AppI` ([examples/common/entry/entry.h:378]()).  
- The platform-specific entry points are unified via a common `_main_` function that delegates to the entry system (example: [examples/common/entry/entry.cpp:22-30]()).  
- Each example implements:
  - `init()` — initializes the bgfx renderer, creates GPU resources, and defines clear states ([examples/01-cubes/cubes.cpp:138-215]()).
  - `update()` — called once per frame to handle input, update scene logic, and submit draw calls ([examples/01-cubes/cubes.cpp:236-300]()).
  - `shutdown()` — cleans up GPU resources and bgfx itself ([examples/01-cubes/cubes.cpp:217-234]()).

**Application Framework Flow**

```mermaid
sequenceDiagram
    participant Platform as "Platform Entry (entry_*.cpp)"
    participant EntrySys as "Entry System (entry.cpp)"
    participant App as "App Instance (AppI subclass)"
    participant bgfxAPI as "bgfx API"
    
    Platform->>EntrySys: _main_()
    EntrySys->>App: init(argc, argv, width, height)
    App->>bgfxAPI: bgfx::init(init)

    loop Per Frame
        EntrySys->>EntrySys: processEvents()
        EntrySys->>App: update()
        App->>bgfxAPI: bgfx::setViewTransform()
        App->>bgfxAPI: bgfx::submit()
        App->>bgfxAPI: bgfx::frame()
    end

    EntrySys->>App: shutdown()
    App->>bgfxAPI: bgfx::shutdown()
```

Sources: [examples/common/entry/entry.cpp:22-30](), [examples/01-cubes/cubes.cpp:125-234](), [examples/common/entry/entry.h:378]()

## Platform Abstraction

The entry system abstracts the operating system and windowing details via multiple platform backends implemented in separate files.

| Platform Backend | File Path | Description / Key Entities |
|------------------|-----------|----------------------------|
| **Windows** | [examples/common/entry/entry_windows.cpp]() | Native Windows API integration with XInput gamepad support, message loop, and UTF-16 conversion. Key types like `XInput` and `MsgWM_CREATE` handle input and window events. |
| **SDL2** | [examples/common/entry/entry_sdl.cpp]() | SDL-based window, input, and controller event handling, including key and gamepad mappings (`translateKey`, `GamepadSDL`). |
| **X11 (Linux / Raspberry Pi)** | [examples/common/entry/entry_x11.cpp]() | X11 windowing, keyboard and joystick input translation, with deadzone filtering and event queue posting. Key entities include `Joystick`, keycode translation arrays, and `EventQueue`. |
| **macOS / iOS / visionOS** | [examples/common/entry/entry_osx.mm](), [examples/common/entry/entry_ios.mm]() | Cocoa-based app lifecycle, NSWindow management, mouse locking, and Metal/OpenGL context integration through Objective-C classes (`AppDelegate`, `Window`) and the event queue. |

**Platform Event to Entry System Mapping**

```mermaid
flowchart LR
  subgraph "Native Event Space"
    WinEvent["WM_KEYDOWN / WM_MOUSEMOVE"]
    SDLEvent["SDL_CONTROLLERAXISMOTION"]
    X11Event["X11 KeyPress / JoystickEvent"]
    OSXEvent["NSEvent (macOS/iOS)"]
  end

  subgraph "Entry Mapping"
    KeyMap["s_translateKey / s_translateGamepad arrays"]
    GamepadMap["GamepadSDL / XInput / Joystick"]
    EventQueue["entry::EventQueue"]
  end

  subgraph "Example Code"
    MouseInput["entry::MouseState"]
    KeyCodes["entry::Key::Enum"]
    ProcessEvents["entry::processEvents()"]
  end

  WinEvent --> KeyMap
  SDLEvent --> GamepadMap
  X11Event --> GamepadMap
  OSXEvent --> KeyMap
  KeyMap --> EventQueue
  GamepadMap --> EventQueue
  EventQueue --> ProcessEvents
  ProcessEvents --> MouseInput
  ProcessEvents --> KeyCodes
```

Sources: [examples/common/entry/entry_windows.cpp:35-233](), [examples/common/entry/entry_sdl.cpp:36-211](), [examples/common/entry/entry_x11.cpp:27-188](), [examples/common/entry/entry_osx.mm:45-147](), [examples/common/entry/entry_ios.mm:24-170]()

## Integration and Tooling

### ImGui Integration

The majority of examples utilize Dear ImGui for on-screen UI to configure settings, display statistics, and manage debugging overlays. A specialized integration bridges ImGui and bgfx rendering, efficiently mapping ImGui draw data to bgfx transient buffers and textures.

- The `OcornutImguiContext` manages the ImGui context and transient buffers.
- Texture handles and samplers are managed and mapped in accordance with bgfx handle semantics.
- The example overlay supports switching demos, renderer debugging info, and profiling displays.

For detailed coverage, see [ImGui Integration](#5.1).

### Common Utilities

Bgfx examples share many utility systems to handle font rendering, vector graphics via NanoVG, particle effects, camera controls, and debug visualizations. These utilities provide reusable capabilities to avoid duplication across samples.

- Debug font and overlay systems enable text and stats display.
- NanoVG integration supports scalable 2D vector graphics.
- Particle system utilities demonstrate GPU-driven effects.
- Camera controllers encapsulate common orbit and flying behaviors.

Detailed documentation resides in the [Common Utilities](#5.2) child page.

### Rendering Techniques

The examples showcase a wide range of advanced rendering techniques, illustrating how to leverage bgfx features:

- Shadow mapping with cascaded shadow maps.
- High Dynamic Range (HDR) rendering and tone mapping.
- Image-Based Lighting (IBL) with environment cubemaps.
- Deferred shading approaches.
- GPU-driven rendering paradigms.
- Various post-processing effects: bloom, denoise, bokeh, FidelityFX Super Resolution (FSR).
- Virtual texturing.
- Tessellation and geometry shaders for complex surfaces.

For in-depth discussions and code references, consult the [Rendering Techniques](#5.3) page.

### Entry Framework and Input Handling

The `entry` framework itself provides a flexible interface for application startup and input processing.

- Platform backends support Windows, X11/Linux, SDL2, GLFW, macOS, iOS, Android, and HTML5.
- Input handling covers keyboard, mouse, touch, and gamepad devices, normalized through `entry::EventQueue`.
- Command console and command line argument parsing enable runtime reconfiguration and debugging (e.g., toggling vsync or debug flags).

The [Entry Framework and Input](#5.4) page covers details, including event queue internals and command parsing.

## Resource Loading and Example Glue

Examples utilize utility functions to streamline loading and updating GPU resources:

- Texture loaders parse image files via `bimg` to create `bgfx::TextureHandle` with flexible formats and mip levels ([examples/08-update/update.cpp:144-232]()).
- Shader programs are loaded from embedded or compiled binaries (`loadProgram()`, `bgfx::EmbeddedShader`) ([examples/02-metaballs/metaballs.cpp:19-25]()).
- Static vertex and index buffers are created with `bgfx::makeRef` to avoid copies ([examples/01-cubes/cubes.cpp:173-177]()).

Additionally, a unified dialog and UI system presents example metadata, controls, and renderer info through ImGui ([examples/common/example-glue.cpp:180-280]()).

## Sub-Topic Overview

This page is a gateway to more detailed documentation organized into child pages, each dedicated to a major category:

- **[ImGui Integration](#5.1)**: How bgfx integrates with Dear ImGui, focusing on the render pipeline, resource management, and example overlays.
- **[Common Utilities](#5.2)**: Cross-cutting utilities shared by examples including debug fonts, cameras, NanoVG, and particles.
- **[Rendering Techniques](#5.3)**: Advanced rendering methods demonstrated by the examples, with code explanations.
- **[Entry Framework and Input](#5.4)**: The platform abstraction layer for windowing and input, covering supported platforms and the event system.

Sources: Aggregated from all cited files above.

---

This architecture allows bgfx to provide portable, reusable, and extensible examples showcasing the graphics library's power across platforms and use cases.

Sources:  
[examples/common/entry/entry.cpp:1-304](),  
[examples/common/entry/entry_windows.cpp:1-233](),  
[examples/common/entry/entry_sdl.cpp:1-256](),  
[examples/common/entry/entry_x11.cpp:1-259](),  
[examples/common/entry/entry_osx.mm:1-230](),  
[examples/common/entry/entry_ios.mm:1-279](),  
[examples/01-cubes/cubes.cpp:125-282](),  
[examples/08-update/update.cpp:144-232](),  
[examples/common/example-glue.cpp:1-264](),  
[examples/02-metaballs/metaballs.cpp:19-25]()

---

