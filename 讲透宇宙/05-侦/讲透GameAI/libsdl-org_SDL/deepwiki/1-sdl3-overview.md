<!-- source: DeepWiki mcp.deepwiki.com · repo libsdl-org/SDL · page 1 SDL3 Overview · fetched 2026-11-12 -->

# SDL3 Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CMakeLists.txt
- CREDITS.md
- INSTALL.md
- README.md
- WhatsNew.txt
- Xcode/SDL/Info-Framework.plist
- Xcode/SDL/SDL.xcodeproj/project.pbxproj
- Xcode/SDL/pkg-support/SDL.info
- Xcode/SDL/pkg-support/resources/INSTALL.md
- Xcode/SDL/pkg-support/resources/SDL_DS_Store
- android-project/app/src/main/java/org/libsdl/app/SDLActivity.java
- build-scripts/SDL_migration.cocci
- build-scripts/pkg-support/android/aar/__main__.py.in
- build-scripts/pkg-support/android/aar/cmake/SDL3Config.cmake
- build-scripts/pkg-support/android/aar/cmake/SDL3ConfigVersion.cmake.in
- build-scripts/pkg-support/android/aar/description.json.in
- cmake/sdlchecks.cmake
- docs/INTRO-androidstudio.md
- docs/README-migration.md
- docs/README-windows.md
- include/SDL3/SDL.h
- include/SDL3/SDL_init.h
- include/SDL3/SDL_main.h
- include/SDL3/SDL_main_impl.h
- include/SDL3/SDL_mutex.h
- include/SDL3/SDL_oldnames.h
- include/SDL3/SDL_render.h
- include/SDL3/SDL_thread.h
- include/SDL3/SDL_version.h
- include/SDL3/SDL_video.h
- include/build_config/SDL_build_config.h.cmake
- src/core/windows/version.rc
- src/dynapi/SDL_dynapi.c
- src/dynapi/SDL_dynapi.sym
- src/dynapi/SDL_dynapi_overrides.h
- src/dynapi/SDL_dynapi_procs.h
- src/events/SDL_windowevents.c
- src/render/SDL_render.c
- src/render/SDL_sysrender.h
- src/thread/SDL_thread.c
- src/thread/SDL_thread_c.h
- src/thread/n3ds/SDL_systhread.c
- src/thread/ps2/SDL_systhread.c
- src/thread/psp/SDL_systhread.c
- src/thread/pthread/SDL_systhread.c
- src/thread/vita/SDL_systhread.c
- src/thread/windows/SDL_systhread.c
- src/video/SDL_sysvideo.h
- src/video/SDL_video.c

</details>



## Purpose and Scope

This page introduces SDL3's architecture, core design principles, and organizational structure. It covers the subsystem model, driver abstraction patterns, and how platform-specific implementations integrate with the cross-platform API. For detailed information about specific subsystems, see [Core Architecture and Subsystems](#1.1). For initialization specifics, see [Initialization and Configuration](#1.2). For runtime configuration, see [Hints and Configuration System](#1.3).

## What is SDL3?

SDL (Simple DirectMedia Layer) version 3 is a cross-platform development library providing low-level access to audio, keyboard, mouse, joystick, GPU, and window systems. The library abstracts platform differences behind a unified API, allowing applications to run on Windows, Linux, macOS, iOS, Android, and other platforms without platform-specific code.

SDL3 is implemented in C and provides bindings for various languages. The core philosophy centers on:
- **Platform abstraction through driver interfaces**
- **Subsystem independence with explicit initialization**
- **Minimal dependencies and optional features**
- **Hardware acceleration where available, software fallbacks where not**

**Sources:** [docs/README-migration.md:1-80](), [include/SDL3/SDL.h:1-100]()

## Subsystem Architecture

SDL3 organizes functionality into distinct subsystems that can be initialized independently. Each subsystem manages a specific domain of functionality and may depend on other subsystems.

### Core Subsystems

| Subsystem | Header | Implementation | Role |
|-----------|---------|----------------|------|
| Video | `SDL_video.h` | `src/video/SDL_video.c` | Window management, displays, and GL/Vulkan/Metal context abstraction [include/SDL3/SDL_video.h:23-47]() |
| GPU | `SDL_gpu.h` | `src/gpu/` | Modern graphics API (Vulkan/D3D12/Metal-style) [include/SDL3/SDL_gpu.h:1-50]() |
| Audio | `SDL_audio.h` | `src/audio/` | Device management and stream-based playback/recording [docs/README-migration.md:100-110]() |
| Input | Multiple | `src/events/`, `src/joystick/` | Joystick, gamepad, keyboard, mouse, touch, and pen processing [src/video/SDL_video.c:33-37]() |
| Render | `SDL_render.h` | `src/render/SDL_render.c` | Accelerated 2D rendering API [include/SDL3/SDL_render.h:23-48]() |
| Events | `SDL_events.h` | `src/events/` | Central event queue and dispatching [include/SDL3/SDL_events.h:1-50]() |

The subsystems are defined in the build system through detection macros and configuration toggles:

```cmake
# Example from CMakeLists.txt
set(SDL_VIDEO ON)
set(SDL_AUDIO ON)
set(SDL_RENDER ON)
set(SDL_GPU ON)
```

**Sources:** [CMakeLists.txt:220-240](), [src/video/SDL_video.c:24-40](), [src/render/SDL_render.c:23-31]()

## Subsystem Organization and Dependencies

```mermaid
graph TB
    SDL_Init["SDL_Init()<br/>(SDL initialization)"]
    
    subgraph "Independent Subsystems"
        Audio["Audio Subsystem<br/>SDL_INIT_AUDIO"]
        Events["Events Subsystem<br/>SDL_INIT_EVENTS"]
        Joystick["Joystick Subsystem<br/>SDL_INIT_JOYSTICK"]
    end
    
    subgraph "Video-Dependent Subsystems"
        Video["Video Subsystem<br/>SDL_INIT_VIDEO"]
        GPU["GPU Subsystem<br/>SDL_INIT_GPU"]
        Render["Render Subsystem<br/>SDL_INIT_RENDER"]
        Camera["Camera Subsystem<br/>SDL_INIT_CAMERA"]
    end
    
    subgraph "Core Services"
        Hints["Hints System<br/>SDL_hints.h"]
        StdInc["Core Utilities<br/>SDL_stdinc.h"]
        Timer["Timer System"]
    end
    
    SDL_Init --> Events
    SDL_Init --> Audio
    SDL_Init --> Video
    SDL_Init --> Joystick
    
    Video --> GPU
    Video --> Render
    Video --> Camera
    
    Events --> Video
    StdInc --> Video
    StdInc --> Audio
    Hints --> Video
    Hints --> Audio
    Timer --> SDL_Init
```

**Sources:** [src/video/SDL_video.c:616-757](), [include/SDL3/SDL_init.h:1-100]()

## Driver Abstraction Pattern

SDL3 uses a consistent driver abstraction pattern across subsystems. Drivers are platform-specific implementations registered through bootstrap structures that provide factory methods for creating device instances.

### Video Driver Pattern

The video subsystem exemplifies the driver pattern. All video drivers are registered in a `bootstrap` array:

```c
static VideoBootStrap *bootstrap[] = {
#ifdef SDL_VIDEO_DRIVER_COCOA
    &COCOA_bootstrap,
#endif
#ifdef SDL_VIDEO_DRIVER_X11
    &X11_bootstrap,
#endif
#ifdef SDL_VIDEO_DRIVER_WAYLAND
    &Wayland_bootstrap,
#endif
#ifdef SDL_VIDEO_DRIVER_WINDOWS
    &WINDOWS_bootstrap,
#endif
    NULL
};
```

Each `VideoBootStrap` provides:
- `name` - Driver identifier string (e.g., "windows", "wayland")
- `create()` - Factory function returning `SDL_VideoDevice*`

The `SDL_VideoDevice` structure (defined in `SDL_sysvideo.h`) contains function pointers for all platform-specific operations, such as `VideoInit`, `CreateSDLWindow`, and `GetDisplayModes`.

**Sources:** [src/video/SDL_video.c:82-159](), [src/video/SDL_sysvideo.h:100-350]()

### Driver Selection Process

```mermaid
graph TD
    Start["SDL_VideoInit(driver_name)"]
    CheckHint{"driver_name<br/>specified?"}
    GetHint["Read SDL_HINT_VIDEO_DRIVER"]
    
    IterateBootstrap["Iterate bootstrap[] array"]
    TryDriver["Call bootstrap->create()"]
    DriverSuccess{"Driver created<br/>successfully?"}
    
    CallVideoInit["Call driver->VideoInit()"]
    InitSuccess{"Initialization<br/>successful?"}
    
    AddDisplays{"num_displays > 0?"}
    Done["Video subsystem ready"]
    Fail["Return false"]
    
    Start --> CheckHint
    CheckHint -- "Yes" --> IterateBootstrap
    CheckHint -- "No" --> GetHint
    GetHint --> IterateBootstrap
    
    IterateBootstrap --> TryDriver
    TryDriver --> DriverSuccess
    DriverSuccess -- "No" --> IterateBootstrap
    DriverSuccess -- "Yes" --> CallVideoInit
    
    CallVideoInit --> InitSuccess
    InitSuccess -- "No" --> Fail
    InitSuccess -- "Yes" --> AddDisplays
    
    AddDisplays -- "No" --> Fail
    AddDisplays -- "Yes" --> Done
```

**Sources:** [src/video/SDL_video.c:616-757](), [src/video/SDL_video.c:655-697]()

## Key Subsystem Interfaces

### Video Subsystem Core Entities

| Entity | Type | Purpose | Location |
|--------|------|---------|----------|
| `SDL_VideoDevice` | Structure | Platform driver instance with function pointers | [src/video/SDL_sysvideo.h:100-350]() |
| `VideoBootStrap` | Structure | Driver registration and creation metadata | [src/video/SDL_sysvideo.h:450-460]() |
| `SDL_VideoDisplay` | Structure | Logical display representation | [src/video/SDL_sysvideo.h:50-90]() |
| `SDL_Window` | Structure | Window instance and state | [include/SDL3/SDL_video.h:175-185]() |
| `_this` | Global variable | Current active `SDL_VideoDevice` instance | [src/video/SDL_video.c:540]() |

### Rendering Architecture

SDL3 provides two distinct rendering paths:

```mermaid
graph TB
    App["Application"]
    
    subgraph "Modern Path"
        GPUAPI["SDL_GPU API<br/>SDL_gpu.h"]
        GPUDevice["SDL_GPUDevice"]
        GPUBackends["GPU Backends<br/>Vulkan/D3D12/Metal"]
    end
    
    subgraph "Legacy Path"
        RenderAPI["SDL_Renderer API<br/>SDL_render.h"]
        RenderBackends["Render Backends<br/>D3D11/Vulkan/Metal/GL"]
        CommandQueue["SDL_RenderCommand Queue"]
    end
    
    VideoWindow["SDL_Window<br/>(Video Subsystem)"]
    
    App --> VideoWindow
    App --> GPUAPI
    App --> RenderAPI
    
    VideoWindow --> GPUAPI
    VideoWindow --> RenderAPI
    
    GPUAPI --> GPUDevice
    GPUDevice --> GPUBackends
    
    RenderAPI --> CommandQueue
    CommandQueue --> RenderBackends
```

**Sources:** [src/render/SDL_render.c:110-151](), [include/SDL3/SDL_render.h:23-48](), [include/SDL3/SDL_gpu.h:1-100]()

## Initialization Lifecycle

SDL3 uses explicit subsystem initialization. Applications call `SDL_Init()` with flags to start specific components.

### Initialization Sequence

1. **Timer system** initializes first (ticks/timing).
2. **Events subsystem** initializes early (required for windowing/input).
3. **Video subsystem** selects a driver from `bootstrap[]` and calls `device->VideoInit()`.
4. **Platform initialization** enumerates displays via `SDL_AddVideoDisplay()`.

**Sources:** [src/video/SDL_video.c:616-757](), [src/video/SDL_video.c:633-654]()

## Platform Driver Implementations

SDL3 abstracts platform differences through runtime driver selection. Each platform provides a implementation of the `SDL_VideoDevice` interface.

| Platform | Driver Name | Source Directory |
|----------|-------------|-----------------|
| Windows | "windows" | `src/video/windows/` |
| Wayland | "wayland" | `src/video/wayland/` |
| X11 | "x11" | `src/video/x11/` |
| macOS/iOS | "cocoa"/"uikit" | `src/video/cocoa/`, `src/video/uikit/` |
| Android | "android" | `src/video/android/` |

**Sources:** [src/video/SDL_video.c:82-156](), [CMakeLists.txt:128-143]()

## Build System and Configuration

SDL3 uses CMake with extensive configuration options. The build system handles platform detection, compiler flags (e.g., `/utf-8` for MSVC), and library versioning.

- **Dynamic API System**: SDL3 routes public symbols through a jump table (see `SDL_dynapi_procs.h`) to maintain ABI stability.
- **Symbol Overrides**: Public functions are defined as macros (e.g., `SDL_CreateWindow` -> `SDL_CreateWindow_REAL`) in `SDL_dynapi_overrides.h`.

**Sources:** [CMakeLists.txt:1-100](), [src/dynapi/SDL_dynapi_procs.h:1-50](), [src/dynapi/SDL_dynapi_overrides.h:30-138]()

---

