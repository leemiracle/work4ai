# Page: SDL3 Overview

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

# Page: Core Architecture and Subsystems

# Core Architecture and Subsystems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- build-scripts/SDL_migration.cocci
- docs/README-migration.md
- docs/README-ubuntu-touch.md
- include/SDL3/SDL_begin_code.h
- include/SDL3/SDL_events.h
- include/SDL3/SDL_init.h
- include/SDL3/SDL_main.h
- include/SDL3/SDL_main_impl.h
- include/SDL3/SDL_mutex.h
- include/SDL3/SDL_oldnames.h
- include/SDL3/SDL_render.h
- include/SDL3/SDL_system.h
- include/SDL3/SDL_test_common.h
- include/SDL3/SDL_thread.h
- include/SDL3/SDL_video.h
- src/SDL.c
- src/core/SDL_core_unsupported.c
- src/core/SDL_core_unsupported.h
- src/core/linux/SDL_system_theme.c
- src/core/linux/SDL_ubuntu_touch.c
- src/core/linux/SDL_ubuntu_touch.h
- src/dynapi/SDL_dynapi.c
- src/dynapi/SDL_dynapi.sym
- src/dynapi/SDL_dynapi_overrides.h
- src/dynapi/SDL_dynapi_procs.h
- src/dynapi/SDL_dynapi_unsupported.h
- src/dynapi/gendynapi.py
- src/events/SDL_events.c
- src/events/SDL_windowevents.c
- src/render/SDL_render.c
- src/render/SDL_sysrender.h
- src/test/SDL_test_common.c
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
- src/video/SDL_video_unsupported.c
- test/testsymbols.c

</details>



This document explains SDL3's subsystem organization and how the major components (video, audio, input, events) interact through a unified driver model. It covers the architectural patterns used throughout SDL, including the bootstrap driver pattern, subsystem initialization, and cross-subsystem communication.

## Subsystem Organization

SDL3 organizes functionality into discrete subsystems that can be independently initialized and shut down. Each subsystem follows a consistent architectural pattern centered around driver abstraction.

### Subsystem Hierarchy

```mermaid
graph TB
    subgraph "Application Layer"
        App["Application Code"]
    end
    
    subgraph "Core Foundation"
        StdInc["SDL_stdinc.h<br/>Types, Memory, Strings"]
        Hints["SDL_hints.h<br/>Configuration System"]
        Props["SDL_properties.h<br/>Property System"]
    end
    
    subgraph "Major Subsystems"
        Video["SDL_VideoDevice<br/>Video Subsystem<br/>SDL_video.c"]
        Audio["SDL_AudioDriver<br/>Audio Subsystem<br/>SDL_audio.c"]
        Events["SDL_EventQ<br/>Event System<br/>SDL_events.c"]
        Input["Input Subsystem<br/>Joystick/Gamepad"]
    end
    
    subgraph "Rendering Subsystems"
        Render["SDL_Renderer<br/>2D Rendering<br/>SDL_render.c"]
        GPU["SDL_GPUDevice<br/>GPU API<br/>SDL_gpu.h"]
    end
    
    App --> Video
    App --> Audio
    App --> Input
    App --> Events
    App --> Render
    App --> GPU
    
    Video --> StdInc
    Audio --> StdInc
    Input --> StdInc
    Events --> StdInc
    Render --> StdInc
    GPU --> StdInc
    
    Video --> Hints
    Audio --> Hints
    Input --> Hints
    Render --> Hints
    GPU --> Hints
    
    Video --> Props
    Audio --> Props
    Render --> Props
    
    Render --> Video
    GPU --> Video
    
    Input --> Events
    Video --> Events
    Audio --> Events
```

**Sources:** [src/video/SDL_video.c:82-159](), [src/render/SDL_render.c:110-154](), [include/SDL3/SDL_video.h:25-47]()

### Subsystem Initialization Model

Each subsystem follows a common initialization pattern defined by flags passed to `SDL_Init()`. The video subsystem serves as a central hub, often auto-initializing several dependent subsystems during its own setup.

| Subsystem Flag | Primary Implementation | Global State Variable | Bootstrap Array |
|---------------|------------------------|----------------------|-----------------|
| `SDL_INIT_VIDEO` | [src/video/SDL_video.c:616-757]() | `_this` (SDL_VideoDevice*) | `bootstrap[]` |
| `SDL_INIT_AUDIO` | [src/audio/SDL_audio.c]() | `current_audio` (SDL_AudioDriver) | `bootstrap[]` |
| `SDL_INIT_EVENTS` | [src/events/SDL_events.c]() | `SDL_EventQ` | N/A (core system) |
| `SDL_INIT_JOYSTICK` | [src/joystick/SDL_joystick.c]() | Driver in `SDL_joystick_drivers[]` | Driver array |

The video subsystem additionally auto-initializes several dependent subsystems to ensure input and windowing functionality are synchronized:

```c
// From SDL_VideoInit (src/video/SDL_video.c)
if (!SDL_InitSubSystem(SDL_INIT_EVENTS)) {
    goto pre_driver_error;
}
if (!SDL_InitKeyboard()) {
    goto pre_driver_error;
}
if (!SDL_PreInitMouse()) {
    goto pre_driver_error;
}
if (!SDL_InitTouch()) {
    goto pre_driver_error;
}
if (!SDL_InitPen()) {
    goto pre_driver_error;
}
```

**Sources:** [src/video/SDL_video.c:633-653](), [docs/README-migration.md:100-108]()

## Driver Bootstrap Pattern

SDL uses a **bootstrap pattern** for platform-specific driver selection. Each subsystem maintains an array of `Bootstrap` structures that describe available drivers for the current platform.

### Video Driver Bootstrap

```mermaid
graph LR
    subgraph "Bootstrap Array Definition"
        BootstrapArray["bootstrap[]<br/>VideoBootStrap*"]
    end
    
    subgraph "Platform Drivers"
        Cocoa["COCOA_bootstrap"]
        X11["X11_bootstrap"]
        Wayland["Wayland_bootstrap"]
        Windows["WINDOWS_bootstrap"]
        Android["Android_bootstrap"]
        Dummy["DUMMY_bootstrap"]
    end
    
    subgraph "Bootstrap Structure"
        BS["VideoBootStrap {<br/>  name: const char*<br/>  create: SDL_VideoDevice*(void)<br/>  is_preferred: bool<br/>}"]
    end
    
    BootstrapArray --> Cocoa
    BootstrapArray --> X11
    BootstrapArray --> Wayland
    BootstrapArray --> Windows
    BootstrapArray --> Android
    BootstrapArray --> Dummy
    
    Cocoa --> BS
    X11 --> BS
```

The bootstrap array is defined at compile time based on enabled platform defines. In SDL3, Wayland is often preferred over X11 when both are available.

```c
static VideoBootStrap *bootstrap[] = {
#ifdef SDL_VIDEO_DRIVER_COCOA
    &COCOA_bootstrap,
#endif
#ifdef SDL_VIDEO_DRIVER_X11
#ifdef SDL_VIDEO_DRIVER_WAYLAND
    &Wayland_preferred_bootstrap,
#endif
    &X11_bootstrap,
#endif
#ifdef SDL_VIDEO_DRIVER_WAYLAND
    &Wayland_bootstrap,
#endif
#ifdef SDL_VIDEO_DRIVER_WINDOWS
    &WINDOWS_bootstrap,
#endif
    // ... more drivers
    NULL
};
```

**Sources:** [src/video/SDL_video.c:82-159]()

### Driver Selection Process

The driver selection logic in `SDL_VideoInit` iterates through the bootstrap array. If a specific driver is requested via hints (e.g., `SDL_VIDEO_DRIVER`) or parameters, SDL attempts to load it; otherwise, it tries each available driver in order until one successfully initializes.

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Init as "SDL_VideoInit()"
    participant BS as "bootstrap[]"
    participant Driver as "VideoBootStrap"
    participant Device as "SDL_VideoDevice"
    
    App->>Init: SDL_VideoInit(driver_name)
    
    alt driver_name specified
        Init->>BS: Iterate bootstrap[]
        loop For each bootstrap entry
            BS->>Driver: Compare name
            alt Name matches
                Driver->>Device: create()
                Device-->>Init: SDL_VideoDevice*
            end
        end
    else driver_name is NULL
        Init->>BS: Iterate bootstrap[]
        loop For each bootstrap entry
            BS->>Driver: Attempt create()
            Driver->>Device: create()
            alt Success
                Device-->>Init: SDL_VideoDevice*
            end
        end
    end
    
    Init->>Device: VideoInit(_this)
    Device-->>Init: Success/Failure
```

**Sources:** [src/video/SDL_video.c:656-687]()

## Core Subsystems

### Video Subsystem

The video subsystem abstracts window management and platform-specific display details. It is the primary owner of the application's visual context.

#### SDL_VideoDevice Structure

The `SDL_VideoDevice` structure (often referred to as `_this` internally) is the heart of the video subsystem, containing all driver-specific function pointers and global video state.

```mermaid
graph TB
    subgraph "SDL_VideoDevice"
        Device["SDL_VideoDevice<br/>Core device state"]
        
        Displays["displays[]<br/>SDL_VideoDisplay**<br/>Array of displays"]
        Windows["windows<br/>SDL_Window*<br/>Linked list"]
        
        Thread["thread<br/>SDL_ThreadID<br/>Main thread ID"]
        Name["name<br/>const char*<br/>Driver name"]
        
        DeviceCaps["device_caps<br/>Uint32<br/>Capability flags"]
        
        subgraph "Function Pointers"
            VideoInit["VideoInit()"]
            VideoQuit["VideoQuit()"]
            CreateWindow["CreateSDLWindow()"]
            DestroyWindow["DestroyWindow()"]
            ShowWindow["ShowWindow()"]
        end
    end
    
    Device --> Displays
    Device --> Windows
    Device --> Thread
    Device --> Name
    Device --> DeviceCaps
    Device --> VideoInit
```

**Sources:** [src/video/SDL_sysvideo.h:38-44](), [src/video/SDL_video.c:540-757]()

#### Display and Mode Management

Each `SDL_VideoDisplay` represents a physical or virtual display. Drivers are responsible for detecting displays and adding them to the global device state using unique `SDL_DisplayID` values.

```c
typedef struct SDL_DisplayMode
{
    SDL_DisplayID displayID;        /**< the display this mode is associated with */
    SDL_PixelFormat format;         /**< pixel format */
    int w;                          /**< width */
    int h;                          /**< height */
    float pixel_density;            /**< scale converting size to pixels */
    float refresh_rate;             /**< refresh rate */
    // ...
    SDL_DisplayModeData *internal;  /**< Private driver data */
} SDL_DisplayMode;
```

**Sources:** [include/SDL3/SDL_video.h:174-187](), [include/SDL3/SDL_video.h:75-84]()

### Event System

The event system provides a unified queue for all interactions, from window resizing to gamepad input.

#### Event Queue Architecture

SDL maintains a global event queue (`SDL_EventQ`) protected by a mutex. Events are pushed to the tail and polled from the head. In SDL3, the queue size is capped at 65535 to prevent unbounded growth.

```mermaid
graph LR
    subgraph "Event Sources"
        Keyboard["Keyboard Events"]
        Mouse["Mouse Events"]
        Window["Window Events"]
    end
    
    subgraph "Event Processing"
        Pump["SDL_PumpEvents()<br/>Poll platform events"]
        Filters["Event Filters<br/>SDL_EventFilter"]
    end
    
    subgraph "Event Queue"
        Queue["SDL_EventQ<br/>Circular buffer"]
        Entries["SDL_EventEntry[]<br/>Event storage"]
    end
    
    subgraph "Application"
        Poll["SDL_PollEvent()"]
        Push["SDL_PushEvent()"]
    end
    
    Keyboard --> Pump
    Mouse --> Pump
    Window --> Pump
    
    Pump --> Filters
    Filters --> Queue
    Queue --> Entries
    
    Entries --> Poll
    Push --> Entries
```

**Sources:** [src/events/SDL_events.c:54](), [src/events/SDL_events.c:152-161](), [src/events/SDL_events.c:249-280]()

#### Temporary Memory in Events

SDL3 introduces a temporary memory system for events that carry data (like strings or file paths). This memory is associated with an `SDL_EventEntry` via the `SDL_TemporaryMemory` structure and is automatically freed when the event is removed from the queue.

**Sources:** [src/events/SDL_events.c:129-143](), [src/events/SDL_events.c:249-280]()

### 2D Rendering Subsystem

The `SDL_Renderer` API provides an accelerated 2D drawing interface. It sits atop the video subsystem and uses platform-specific backends.

```mermaid
graph TB
    subgraph "SDL_Renderer"
        Renderer["SDL_Renderer instance"]
        Backend["SDL_RenderDriver<br/>(D3D12, Vulkan, Metal)"]
        Queue["Command Queue<br/>Deferred execution"]
    end
    
    Renderer --> Backend
    Renderer --> Queue
    Backend --> Window["SDL_Window"]
```

**Sources:** [src/render/SDL_render.c:110-154](), [src/render/SDL_render.c:157-166]()

## Subsystem Interaction Patterns

### Video-Rendering Integration

Renderers and GPU devices attach to `SDL_Window` objects. A window's internal properties system is used to track the associated renderer, ensuring that destroying a window correctly cleans up its rendering context.

```c
// Internal property used to link renderer to window
#define SDL_PROP_WINDOW_RENDERER_POINTER "SDL.internal.window.renderer"
```

**Sources:** [src/render/SDL_render.c:49](), [src/render/SDL_render.c:161-166]()

### Global State Management

SDL uses carefully managed global state for each subsystem. Access to this state is often gated by uninitialized checks (macros like `CHECK_WINDOW_MAGIC`).

| Subsystem | Global Variable | Location |
|-----------|----------------|----------|
| Video | `_this` | [src/video/SDL_video.c:540]() |
| Render | `SDL_renderers` | [src/render/SDL_render.c:157]() |
| Events | `SDL_EventQ` | [src/events/SDL_events.c:152]() |

**Sources:** [src/video/SDL_video.c:161-169](), [src/render/SDL_render.c:52-63]()

---

# Page: Initialization and Configuration

# Initialization and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CMakeLists.txt
- Xcode/SDL/Info-Framework.plist
- Xcode/SDL/SDL.xcodeproj/project.pbxproj
- Xcode/SDL/pkg-support/SDL.info
- android-project/app/src/main/java/org/libsdl/app/SDLActivity.java
- build-scripts/SDL_migration.cocci
- cmake/sdlchecks.cmake
- docs/README-main-functions.md
- docs/README-migration.md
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



This page covers the SDL3 library initialization and shutdown lifecycle: the `SDL_Init`/`SDL_Quit` family of functions, the subsystem reference-counting model, thread tracking, and both supported application entry-point models (traditional `main()` and the main-callback model). For the hints and runtime configuration system, see [1.3](). For the overall subsystem architecture and how subsystems interrelate at a higher level, see [1.1]().

---

## Subsystem Flags

SDL groups its functionality into independently-initializable subsystems, each identified by a bit flag of type `SDL_InitFlags` (a `Uint32`). Only the subsystems a program actually uses need to be initialized.

| Flag | Hex Value | Auto-initializes |
|---|---|---|
| `SDL_INIT_AUDIO` | `0x00000010` | `SDL_INIT_EVENTS` |
| `SDL_INIT_VIDEO` | `0x00000020` | `SDL_INIT_EVENTS` |
| `SDL_INIT_JOYSTICK` | `0x00000200` | `SDL_INIT_EVENTS` |
| `SDL_INIT_HAPTIC` | `0x00001000` | — |
| `SDL_INIT_GAMEPAD` | `0x00002000` | `SDL_INIT_JOYSTICK` |
| `SDL_INIT_EVENTS` | `0x00004000` | — |
| `SDL_INIT_SENSOR` | `0x00008000` | `SDL_INIT_EVENTS` |
| `SDL_INIT_CAMERA` | `0x00010000` | `SDL_INIT_EVENTS` |

File I/O (`SDL_IOStream`), threading (`SDL_CreateThread`), and logging (`SDL_Log`) are foundational and do not require an initialization flag. Note that SDL3 no longer implicitly initializes the audio subsystem; `SDL_Init(SDL_INIT_AUDIO)` must be called explicitly.

Sources: [include/SDL3/SDL_init.h:80-92](), [docs/README-migration.md:106-107]()

---

## SDL_Init and SDL_InitSubSystem

`SDL_Init` is a direct alias for `SDL_InitSubSystem`; they are interchangeable.

[src/SDL.c:581-584]()

`SDL_InitSubSystem(SDL_InitFlags flags)` processes each flag bit independently:

1. Calls `SDL_InitMainThread()` unconditionally, which performs core SDL initialization (see below).
2. Checks `SDL_MainIsReady`; if false, returns an error directing the developer to include `SDL_main.h` in the file containing `main()`.
3. For each requested flag, checks `SDL_ShouldInitSubsystem`: if the ref count is already > 0, just increments it. If ref count is 0, initializes any declared dependency subsystem first (via `SDL_InitOrIncrementSubsystem`), increments the ref count, then calls the actual subsystem initializer.
4. On any failure, all subsystems successfully initialized during this call are torn down by calling `SDL_QuitSubSystem` on the accumulated `flags_initialized` mask before returning `false`.

Sources: [src/SDL.c:289-316](), [src/SDL.c:326-579]()

### SDL_InitMainThread: Core Initialization

`SDL_InitMainThread()` is called on every `SDL_InitSubSystem` call and performs one-time setup via internal guards:

| Operation | Function Called | Guard Flag |
|---|---|---|
| Thread-local storage setup | `SDL_InitTLSData()` | `tls_inited` |
| Environment variable access | `SDL_InitEnvironment()` | `environment_inited` |
| Tick counter initialization | `SDL_InitTicks()` | `ticks_inited` |
| Filesystem paths | `SDL_InitFS()` | N/A (no guard) |

After these operations, `SDL_MainThreadID` is recorded. On the first call, app metadata is logged if available.

[src/SDL.c:289-316]()

Platform-specific setup occurs within these initialization functions:

- **Windows**: `SDL_InitTicks()` calls `timeBeginPeriod(1)` to set 1ms timer resolution and initializes COM via `WIN_CoInitialize`.
- **macOS/iOS**: `SDL_InitTicks()` retrieves `mach_timebase_info` for high-precision timing.
- **Android**: `SDL_InitFS()` caches the Android internal/external storage paths via JNI.

Sources: [src/SDL.c:289-316](), [docs/README-main-functions.md:11-20]()

### SDL_InitSubSystem Flow

**SDL_InitSubSystem internal flow**

```mermaid
flowchart TD
    A["SDL_Init(flags) / SDL_InitSubSystem(flags)"] --> B["SDL_InitMainThread()"]
    B --> B1["SDL_InitTLSData()"]
    B1 --> B2["SDL_InitEnvironment()"]
    B2 --> B3["SDL_InitTicks()"]
    B3 --> B4["SDL_InitFS()"]
    B4 --> C{"SDL_MainIsReady?"}
    C -- "false" --> ERR["Return false"]
    C -- "true" --> D["For each requested flag"]
    D --> E{"SDL_ShouldInitSubsystem?\nref count == 0?"}
    E -- "No: count > 0" --> F["SDL_IncrementSubsystemRefCount"]
    F --> NEXT["Next flag"]
    E -- "Yes: count == 0" --> G["SDL_InitOrIncrementSubsystem\nfor dependency"]
    G --> H["SDL_IncrementSubsystemRefCount"]
    H --> I["Call subsystem init\ne.g. SDL_VideoInit, SDL_InitAudio"]
    I -- "Failure" --> J["SDL_DecrementSubsystemRefCount"]
    J --> K["SDL_QuitSubSystem(flags_initialized)"]
    K --> ERR
    I -- "Success" --> NEXT
    NEXT --> D
    D -- "All flags done" --> OK["Return true"]
```

Sources: [src/SDL.c:289-316](), [src/SDL.c:326-579]()

---

## Reference Counting

SDL maintains an 8-bit reference count per subsystem in `SDL_SubsystemRefCount[32]`, indexed by the most-significant-bit position of the subsystem flag.

[src/SDL.c:195-240]()

| Internal helper | Behavior |
|---|---|
| `SDL_ShouldInitSubsystem(flag)` | Returns `true` when ref count is 0 |
| `SDL_ShouldQuitSubsystem(flag)` | Returns `true` when ref count is 1, or always during `SDL_Quit` |
| `SDL_IncrementSubsystemRefCount(flag)` | Increments count (max 255) |
| `SDL_DecrementSubsystemRefCount(flag)` | Decrements count; forces to 0 when `SDL_bInMainQuit` is set |
| `SDL_InitOrIncrementSubsystem(flag)` | Increments count if already initialized; otherwise calls `SDL_InitSubSystem` |

This reference counting allows multiple library components to call `SDL_InitSubSystem` for the same subsystem without causing redundant initialization or premature shutdown.

---

## Subsystem Dependency and Initialization Order

**Automatic subsystem dependency graph (SDL_INIT_* flags)**

```mermaid
graph TD
    SDL_INIT_GAMEPAD["SDL_INIT_GAMEPAD\n0x00002000"] --> SDL_INIT_JOYSTICK["SDL_INIT_JOYSTICK\n0x00000200"]
    SDL_INIT_JOYSTICK --> SDL_INIT_EVENTS["SDL_INIT_EVENTS\n0x00004000"]
    SDL_INIT_VIDEO["SDL_INIT_VIDEO\n0x00000020"] --> SDL_INIT_EVENTS
    SDL_INIT_AUDIO["SDL_INIT_AUDIO\n0x00000010"] --> SDL_INIT_EVENTS
    SDL_INIT_SENSOR["SDL_INIT_SENSOR\n0x00008000"] --> SDL_INIT_EVENTS
    SDL_INIT_CAMERA["SDL_INIT_CAMERA\n0x00010000"] --> SDL_INIT_EVENTS
    SDL_INIT_HAPTIC["SDL_INIT_HAPTIC\n0x00001000"]
```

Sources: [include/SDL3/SDL_init.h:80-92](), [src/SDL.c:387-566]()

### Video Subsystem Initialization Sequence

When `SDL_INIT_VIDEO` is requested, `SDL_VideoInit` handles the complex setup of drivers and input devices. It iterates through the `bootstrap` array of `VideoBootStrap` structures to find a compatible platform driver.

**SDL_VideoInit initialization sequence**

```mermaid
sequenceDiagram
    participant App as Application
    participant SDL_Init as SDL_InitSubSystem
    participant Video as SDL_VideoInit
    participant Events as SDL_InitSubSystem(EVENTS)
    participant Keyboard as SDL_InitKeyboard
    participant Mouse as SDL_PreInitMouse
    participant Driver as VideoBootStrap->create

    App->>SDL_Init: SDL_Init(SDL_INIT_VIDEO)
    SDL_Init->>Events: Auto-init dependency
    Events-->>SDL_Init: Events ready
    SDL_Init->>Video: SDL_VideoInit(driver_name)
    Video->>Video: Check if already initialized
    Video->>Events: SDL_InitSubSystem(SDL_INIT_EVENTS)
    Video->>Keyboard: SDL_InitKeyboard()
    Video->>Mouse: SDL_PreInitMouse()
    Video->>Mouse: SDL_InitTouch()
    Video->>Mouse: SDL_InitPen()
    Video->>Video: Select video driver from bootstrap array
    Video->>Driver: bootstrap[i]->create()
    Driver-->>Video: SDL_VideoDevice*
    Video->>Driver: _this->VideoInit(_this)
    Driver-->>Video: Platform-specific setup complete
    Video->>Video: SDL_AddHintCallback(SDL_HINT_VIDEO_SYNC_WINDOW_OPERATIONS)
    Video->>Video: SDL_DisableScreenSaver() (if not hinted)
    Video-->>SDL_Init: Video subsystem ready
```

Sources: [src/video/SDL_video.c:82-159](), [src/video/SDL_video.c:616-757]()

---

## SDL_Quit and SDL_QuitSubSystem

`SDL_QuitSubSystem(SDL_InitFlags flags)` shuts down each requested subsystem if its ref count has reached 1, then decrements the count.

[src/SDL.c:586-700]()

`SDL_Quit()` sets the internal flag `SDL_bInMainQuit = true` before calling shutdown. When this flag is set, `SDL_DecrementSubsystemRefCount` forces every ref count to zero, ensuring complete teardown.

`SDL_WasInit(SDL_InitFlags flags)` returns the bitmask of currently initialized subsystems. Passing `0` returns all initialized subsystems.

[include/SDL3/SDL_init.h:276-310]()

---

## Thread Tracking and Main Thread Requirements

SDL records thread IDs to enforce threading requirements, particularly for video and event processing. The `SDL_Renderer` API, for instance, requires all calls to originate from the main thread.

| Variable | Set when | Used by |
|---|---|---|
| `SDL_MainThreadID` | First `SDL_SetMainReady` or `SDL_InitMainThread` call | `SDL_IsMainThread()` fallback |
| `SDL_EventsThreadID` | `SDL_INIT_EVENTS` first initialized | Identifies event-pumping thread |
| `SDL_VideoThreadID` | `SDL_INIT_VIDEO` first initialized | `SDL_IsMainThread()` primary check |

Sources: [src/SDL.c:191-286](), [include/SDL3/SDL_render.h:46-47]()

---

## Application Entry Points

SDL supports two application structures via `SDL_main.h`. The `SDLmain` library from SDL2 has been removed and replaced by the header-only implementation in `SDL_main.h`.

### Traditional main()

The application provides a standard C `main(int argc, char *argv[])`. `SDL_main.h` uses macro magic to rename this to `SDL_main` on platforms that require a custom entry point (like `WinMain` on Windows or `SDLActivity` on Android).

| Macro | Meaning | Platforms |
|---|---|---|
| `SDL_MAIN_AVAILABLE` | SDL entry point available | Win32, Emscripten, PSP, PS2, N3DS |
| `SDL_MAIN_NEEDED` | SDL entry point required | GDK, iOS, tvOS, Android |
| `SDL_MAIN_HANDLED` | App provides its own entry point | App-defined |

Sources: [include/SDL3/SDL_main.h:147-232](), [docs/README-migration.md:77-78]()

### Main Callback Model

Defining `SDL_MAIN_USE_CALLBACKS` switches to a callback-driven model. This is required for Emscripten and recommended for mobile platforms.

| Function | Signature | Called when |
|---|---|---|
| `SDL_AppInit` | `(void **appstate, int argc, char *argv[]) -> SDL_AppResult` | Once at startup |
| `SDL_AppIterate` | `(void *appstate) -> SDL_AppResult` | Once per frame iteration |
| `SDL_AppEvent` | `(void *appstate, SDL_Event *event) -> SDL_AppResult` | Once per incoming event |
| `SDL_AppQuit` | `(void *appstate, SDL_AppResult result) -> void` | Once at shutdown |

Sources: [include/SDL3/SDL_main.h:296-483](), [docs/README-main-functions.md:73-131]()

**SDL_MAIN_USE_CALLBACKS application state machine**

```mermaid
stateDiagram-v2
    [*] --> AppInit : "startup"
    AppInit --> Running : "SDL_APP_CONTINUE"
    AppInit --> Terminating : "SDL_APP_SUCCESS or SDL_APP_FAILURE"
    Running --> AppIterate : "per frame"
    Running --> AppEvent : "per event"
    AppIterate --> Running : "SDL_APP_CONTINUE"
    AppIterate --> Terminating : "SDL_APP_SUCCESS or SDL_APP_FAILURE"
    AppEvent --> Running : "SDL_APP_CONTINUE"
    AppEvent --> Terminating : "SDL_APP_SUCCESS or SDL_APP_FAILURE"
    Terminating --> AppQuit : "SDL calls SDL_AppQuit"
    AppQuit --> [*] : "SDL calls SDL_Quit"
```

Sources: [include/SDL3/SDL_main.h:296-483](), [include/SDL3/SDL_init.h:109-114]()

---

## App Metadata

`SDL_SetAppMetadata` provides identity details used by the OS (e.g., for the macOS menu or Windows audio mixer).

```c
SDL_SetAppMetadata("My App", "1.0.0", "com.example.myapp");
```

[src/SDL.c:123-129]()

Metadata properties can be set individually using `SDL_SetAppMetadataProperty` with keys like `SDL_PROP_APP_METADATA_NAME_STRING` or `SDL_PROP_APP_METADATA_URL_STRING`.

Sources: [include/SDL3/SDL_init.h:40-47](), [src/SDL.c:131-156]()

---

# Page: Hints and Configuration System

# Hints and Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- VisualC-GDK/SDL/SDL.vcxproj
- VisualC-GDK/SDL/SDL.vcxproj.filters
- VisualC/SDL/SDL.vcxproj
- VisualC/SDL/SDL.vcxproj.filters
- include/SDL3/SDL_hints.h
- include/SDL3/SDL_properties.h
- src/SDL_hashtable.c
- src/SDL_hashtable.h
- src/SDL_properties.c
- src/SDL_properties_c.h
- src/dynapi/SDL_dynapi.exports
- src/stdlib/SDL_getenv.c
- src/stdlib/SDL_getenv_c.h
- test/testautomation_properties.c

</details>



The hints system is a runtime key-value configuration mechanism that lets applications and users adjust SDL behavior without recompiling. Hints sit between compile-time build configuration (see [7.1]()) and the subsystem initialization model (see [1.2]()). They are distinct from `SDL_Properties`, which are object-scoped typed values attached to specific SDL objects.

All hint definitions live in [include/SDL3/SDL_hints.h](), the implementation in `src/SDL_hints.c`, and the internal declarations in `src/SDL_hints_c.h`.

---

## How Hints Work

A hint is a named string variable. Each hint is defined by a `#define` macro whose value is a string matching the corresponding environment variable name:

```c
#define SDL_HINT_AUDIO_DRIVER "SDL_AUDIO_DRIVER"
```

This means `SDL_SetHint(SDL_HINT_AUDIO_DRIVER, "pipewire")` and setting the environment variable `SDL_AUDIO_DRIVER=pipewire` both configure the same parameter. The naming convention `SDL_HINT_X` → `"SDL_X"` is consistent across the entire system. [include/SDL3/SDL_hints.h:28-29]()

Hints are non-binding: SDL will attempt to honor them, but there is no guarantee that any particular hint is respected on every platform. Subsystem code reads hints at relevant initialization points and applies them if the platform supports the requested behavior. [include/SDL3/SDL_hints.h:31-35]()

---

## Priority Resolution

Each hint value carries a priority level, defined by `SDL_HintPriority`:

| Priority | Enum Value | Typical Source |
|---|---|---|
| `SDL_HINT_DEFAULT` | 0 | SDL internal defaults |
| `SDL_HINT_NORMAL` | 1 | Application via `SDL_SetHint()` |
| `SDL_HINT_OVERRIDE` | 2 | Environment variables; explicit override |

When a hint is queried, the value with the **highest** priority wins. A value set with `SDL_HINT_NORMAL` by the application cannot override a value set via environment variable (which uses `SDL_HINT_OVERRIDE`), unless the application explicitly uses `SDL_SetHintWithPriority` with `SDL_HINT_OVERRIDE`.

**Priority resolution flow**

```mermaid
flowchart TD
    ENV["Environment Variable\n(e.g. SDL_AUDIO_DRIVER=pipewire)\nPriority: SDL_HINT_OVERRIDE"]
    APP_OVERRIDE["SDL_SetHintWithPriority(SDL_HINT_OVERRIDE)\nPriority: SDL_HINT_OVERRIDE"]
    APP_NORMAL["SDL_SetHint()\nPriority: SDL_HINT_NORMAL"]
    DEFAULT["Internal SDL default\nPriority: SDL_HINT_DEFAULT"]
    STORE["src/SDL_hints.c\ninternal hint store\n(name -> {value, priority})"]
    QUERY["SDL_GetHint()\nSDL_GetHintBoolean()"]
    RESULT["Highest-priority value returned"]

    ENV --> STORE
    APP_OVERRIDE --> STORE
    APP_NORMAL --> STORE
    DEFAULT --> STORE
    STORE --> QUERY
    QUERY --> RESULT
```

Sources: [include/SDL3/SDL_hints.h:28-35]()

---

## Core API

**Hint name/value relationship and internal storage**

```mermaid
flowchart LR
    MACRO["SDL_HINT_AUDIO_DRIVER\n#define = \"SDL_AUDIO_DRIVER\""]
    ENVVAR["env var: SDL_AUDIO_DRIVER"]
    SET["SDL_SetHint(name, value)\nSDL_SetHintWithPriority(name, value, priority)"]
    GET["SDL_GetHint(name)\nSDL_GetHintBoolean(name, default)"]
    RESET["SDL_ResetHint(name)\nSDL_ResetHints()"]
    STORE["src/SDL_hints.c\nhint table"]
    CB["SDL_HintCallback\n(userdata, name, oldValue, newValue)"]
    ADDCB["SDL_AddHintCallback(name, cb, userdata)"]
    REMCB["SDL_RemoveHintCallback(name, cb, userdata)"]

    MACRO --> SET
    MACRO --> GET
    ENVVAR --> STORE
    SET --> STORE
    GET --> STORE
    RESET --> STORE
    ADDCB --> STORE
    REMCB --> STORE
    STORE --> CB
```

Sources: [include/SDL3/SDL_hints.h:22-35](), [src/dynapi/SDL_dynapi.exports:12-12]()

### Setting Hints

| Function | Description |
|---|---|
| `SDL_SetHint(name, value)` | Sets a hint at `SDL_HINT_NORMAL` priority. Returns `true` if the hint was set. |
| `SDL_SetHintWithPriority(name, value, priority)` | Sets a hint at an explicit priority. Returns `true` if the hint was set. |
| `SDL_ResetHint(name)` | Removes the application-set value; falls back to environment variable or default. |
| `SDL_ResetHints()` | Resets all hints to their defaults. |

### Reading Hints

| Function | Description |
|---|---|
| `SDL_GetHint(name)` | Returns the current string value, or `NULL` if not set. |
| `SDL_GetHintBoolean(name, default_value)` | Parses the hint as a boolean. Accepts `"1"`, `"true"`, `"yes"` as true; `"0"`, `"false"`, `"no"` as false. Returns `default_value` if unset. |

---

## Hint Callbacks

SDL allows watching a specific hint for changes at runtime using `SDL_AddHintCallback`. The callback fires immediately when registered (with the current value), and then again whenever the hint changes. [src/dynapi/SDL_dynapi.exports:12-12]()

```mermaid
sequenceDiagram
    participant App
    participant "src/SDL_hints.c" as HintStore
    participant Callback

    App->>HintStore: SDL_AddHintCallback(name, cb, userdata)
    HintStore->>Callback: cb(userdata, name, NULL, currentValue)

    App->>HintStore: SDL_SetHint(name, newValue)
    HintStore->>Callback: cb(userdata, name, oldValue, newValue)

    App->>HintStore: SDL_RemoveHintCallback(name, cb, userdata)
```

The callback signature is:

```c
typedef void (SDLCALL *SDL_HintCallback)(void *userdata, const char *name,
                                         const char *oldValue, const char *newValue);
```

When `newValue` is `NULL`, the hint has been reset or cleared. When `oldValue` is `NULL`, the hint had no previous value.

Sources: [include/SDL3/SDL_hints.h:22-35]()

---

## Timing Requirements

Each hint documents when it must be set to have effect. Setting a hint after the relevant initialization point may have no effect. The common timing classes are:

| Timing | Meaning | Examples |
|---|---|---|
| Before `SDL_Init()` | Must be set before any SDL initialization | `SDL_HINT_APP_ID`, `SDL_HINT_APP_NAME` |
| Before device/subsystem open | Must be set before the relevant subsystem resource is created | `SDL_HINT_ANDROID_LOW_LATENCY_AUDIO` |
| Before window creation | Must be set before `SDL_CreateWindow()` | `SDL_HINT_APP_ID` (for grouping) |
| Anytime | Can be set or changed at any point during execution | `SDL_HINT_ALLOW_ALT_TAB_WHILE_GRABBED`, `SDL_HINT_ANDROID_TRAP_BACK_BUTTON` |

Sources: [include/SDL3/SDL_hints.h:97-98](), [include/SDL3/SDL_hints.h:114-115](), [include/SDL3/SDL_hints.h:173-174]()

---

## Hint Catalog

The full hint list is defined in [include/SDL3/SDL_hints.h](). The following tables catalog key hints, grouped by subsystem.

### Application Identity

| Hint | Default | Description |
|---|---|---|
| `SDL_HINT_APP_ID` | — | App ID string for desktop compositors. Overrides `SDL_PROP_APP_METADATA_IDENTIFIER_STRING`. [include/SDL3/SDL_hints.h:178]() |
| `SDL_HINT_APP_NAME` | — | Human-readable app name. Overrides `SDL_PROP_APP_METADATA_NAME_STRING`. [include/SDL3/SDL_hints.h:196]() |

### Audio

| Hint | Default | Description |
|---|---|---|
| `SDL_HINT_ANDROID_LOW_LATENCY_AUDIO` | `"1"` | Enable low latency audio on Android. [include/SDL3/SDL_hints.h:118]() |

### Platform — Android

| Hint | Default | Description |
|---|---|---|
| `SDL_HINT_ANDROID_ALLOW_RECREATE_ACTIVITY` | `"0"` | Allow the OS to recreate the SDL activity. [include/SDL3/SDL_hints.h:86]() |
| `SDL_HINT_ANDROID_BLOCK_ON_PAUSE` | `"1"` | Blocking event loop when app is paused. [include/SDL3/SDL_hints.h:101]() |
| `SDL_HINT_ANDROID_TRAP_BACK_BUTTON` | `"0"` | Trap back button for manual handling. [include/SDL3/SDL_hints.h:141]() |

Sources: [include/SDL3/SDL_hints.h:66-196]()

---

## SDL Properties System

While hints are global string configurations, **SDL Properties** provide a structured, object-scoped, and typed key-value system. 

### Implementation and Data Structures
Properties are managed via `SDL_PropertiesID` [include/SDL3/SDL_properties.h:66](). Internally, a property set is a hash table containing `SDL_Property` structures.

```c
typedef struct
{
    SDL_PropertyType type;

    union {
        void *pointer_value;
        char *string_value;
        Sint64 number_value;
        float float_value;
        bool boolean_value;
    } value;

    char *string_storage;

    SDL_CleanupPropertyCallback cleanup;
    void *userdata;
} SDL_Property;
```
Sources: [src/SDL_properties.c:28-44]()

### Lifecycle and Thread Safety
* **Initialization**: `SDL_InitProperties` creates the global properties hash table using `SDL_CreateHashTable` [src/SDL_properties.c:94-104]().
* **Thread Safety**: Each property set (`SDL_Properties`) contains its own `SDL_Mutex` [src/SDL_properties.c:49, 179](). Users can explicitly lock a property set using `SDL_LockProperties` [include/SDL3/SDL_properties.h:179]().
* **Cleanup**: Properties can have custom cleanup callbacks (`SDL_CleanupPropertyCallback`) that fire when the property is cleared or the group is destroyed [include/SDL3/SDL_properties.h:195-204]().

### Global vs. Local Properties
SDL provides a global property set via `SDL_GetGlobalProperties()` [include/SDL3/SDL_properties.h:118](). However, most properties are local to objects like `SDL_Window`, `SDL_Renderer`, or `SDL_Texture`.

---

## System Integration Diagram

The following diagram bridges the "Natural Language Space" (Concepts) to "Code Entity Space" (Functions and Structs).

```mermaid
flowchart TD
    subgraph "Natural Language Space"
        HINT_CONCEPT["Global Configuration (Hints)"]
        PROP_CONCEPT["Object Metadata (Properties)"]
        ENV_VAR["Environment Overrides"]
    end

    subgraph "Code Entity Space"
        HINT_FN["SDL_SetHint() / SDL_GetHint()"]
        HINT_CB["SDL_AddHintCallback()"]
        PROP_ID["SDL_PropertiesID (Uint32)"]
        PROP_SET["SDL_SetPointerProperty() / SDL_SetNumberProperty()"]
        PROP_STRUCT["SDL_Property (struct)"]
        HT_STRUCT["SDL_HashTable (Internal)"]
        PROP_HT["SDL_Properties (struct)"]
    end

    HINT_CONCEPT --> HINT_FN
    ENV_VAR --> HINT_FN
    HINT_FN --> HT_STRUCT
    HINT_CB --> HT_STRUCT
    
    PROP_CONCEPT --> PROP_ID
    PROP_ID --> PROP_SET
    PROP_SET --> PROP_STRUCT
    PROP_STRUCT --> PROP_HT
    PROP_HT --> HT_STRUCT
end
```

Sources: [include/SDL3/SDL_hints.h:22-35](), [include/SDL3/SDL_properties.h:22-46](), [src/SDL_properties.c:28-50](), [src/SDL_hashtable.h:40-51]()

### Code Interaction for Properties
Example of typed property access as seen in the test suite:
```c
SDL_PropertiesID props = SDL_CreateProperties();
SDL_SetStringProperty(props, "foo", "bar");
const char *val = SDL_GetStringProperty(props, "foo", NULL);
SDL_DestroyProperties(props);
```
Sources: [test/testautomation_properties.c:38-128](), [src/SDL_properties.c:168-210]()

---

## Relationship Summary

| Feature | Hints (`SDL_hints.h`) | Properties (`SDL_properties.h`) |
|---|---|---|
| **Scope** | Global (Library-wide) | Local (Attached to IDs/Objects) |
| **Data Type** | Strings (parsed as bool/int) | Explicit types (Pointer, String, Int, Float, Bool) |
| **Overridable** | Yes (via Environment Variables) | No (API-driven) |
| **Callbacks** | Yes (`SDL_HintCallback`) | No (Manual locking required) |
| **Cleanup** | N/A | Yes (`SDL_CleanupPropertyCallback`) |

Sources: [include/SDL3/SDL_hints.h:22-35](), [include/SDL3/SDL_properties.h:22-46](), [src/SDL_properties.c:28-44]()

---

# Page: Cross-Platform Driver Model

# Cross-Platform Driver Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- VisualC-GDK/SDL/SDL.vcxproj
- VisualC-GDK/SDL/SDL.vcxproj.filters
- VisualC/SDL/SDL.vcxproj
- VisualC/SDL/SDL.vcxproj.filters
- build-scripts/SDL_migration.cocci
- docs/README-migration.md
- include/SDL3/SDL_hints.h
- include/SDL3/SDL_oldnames.h
- include/SDL3/SDL_render.h
- include/SDL3/SDL_video.h
- include/build_config/SDL_build_config_android.h
- include/build_config/SDL_build_config_ios.h
- include/build_config/SDL_build_config_macos.h
- include/build_config/SDL_build_config_minimal.h
- include/build_config/SDL_build_config_windows.h
- include/build_config/SDL_build_config_wingdk.h
- include/build_config/SDL_build_config_xbox.h
- src/dynapi/SDL_dynapi.c
- src/dynapi/SDL_dynapi.sym
- src/dynapi/SDL_dynapi_overrides.h
- src/dynapi/SDL_dynapi_procs.h
- src/events/SDL_windowevents.c
- src/render/SDL_render.c
- src/render/SDL_sysrender.h
- src/video/SDL_sysvideo.h
- src/video/SDL_video.c

</details>



This document explains SDL3's driver abstraction pattern, which enables cross-platform compatibility across Windows, Linux, macOS, iOS, Android, consoles, and embedded platforms. It covers bootstrap arrays for driver selection, function pointer interfaces for platform abstraction, and how SDL selects backends at runtime.

For information about specific platform implementations, see section 6. For build system configuration details, see section 7.1.

## Overview of the Driver Model

SDL3's cross-platform architecture is built on a **driver model** with three core components:

1.  **Bootstrap Arrays**: Priority-ordered lists of available drivers (`bootstrap[]` in each subsystem) [src/video/SDL_video.c:82-159]().
2.  **Function Pointer Interfaces**: Virtual function tables (`SDL_VideoDevice`, `SDL_AudioDriverImpl`) that drivers implement [src/video/SDL_sysvideo.h:213-450]().
3.  **Runtime Selection**: Automatic driver initialization at subsystem startup based on priority or user hints [src/video/SDL_video.c:651-683]().

Each subsystem (video, audio, joystick) defines a bootstrap array containing platform-specific drivers. At initialization, SDL iterates through the array attempting to create each driver until one succeeds. The selected driver populates a function pointer structure that the subsystem uses for all subsequent operations.

**Driver Model Architecture**

```mermaid
graph TB
    subgraph "Application"
        App["Application Code<br/>SDL_CreateWindow()<br/>SDL_OpenAudioDeviceStream()"]
    end
    
    subgraph "Core Subsystem - src/video/SDL_video.c"
        VideoInit["SDL_VideoInit()"]
        VideoGlobal["static SDL_VideoDevice *_this"]
        VideoBootstrap["static VideoBootStrap *bootstrap[]"]
    end
    
    subgraph "Core Subsystem - src/audio/SDL_audio.c"
        AudioInit["SDL_InitSubSystem(SDL_INIT_AUDIO)"]
        AudioGlobal["static AudioDriver current_audio_driver"]
    end
    
    subgraph "Bootstrap Arrays (Priority Order)"
        VB1["bootstrap[0] = &COCOA_bootstrap"]
        VB2["bootstrap[1] = &Wayland_preferred_bootstrap"]
        VB3["bootstrap[2] = &X11_bootstrap"]
        VB4["bootstrap[3] = &WINDOWS_bootstrap"]
        
        AB1["AudioBootStrap[0] = &PIPEWIRE_PREFERRED_bootstrap"]
        AB2["AudioBootStrap[1] = &PULSEAUDIO_bootstrap"]
        AB3["AudioBootStrap[2] = &WASAPI_bootstrap"]
    end
    
    subgraph "Driver Implementations"
        WaylandDriver["Wayland_CreateDevice()<br/>src/video/wayland/SDL_waylandvideo.c"]
        WindowsDriver["WINDOWS_CreateDevice()<br/>src/video/windows/SDL_windowsvideo.c"]
        WASAPIDriver["WASAPI_Init()<br/>src/audio/wasapi/SDL_wasapi.c"]
    end
    
    App --> VideoInit
    App --> AudioInit
    
    VideoInit --> VideoBootstrap
    
    VideoBootstrap --> VB1
    VideoBootstrap --> VB2
    VideoBootstrap --> VB3
    VideoBootstrap --> VB4
    
    VB2 -.->|"bootstrap[i]->create()"| WaylandDriver
    VB4 -.->|"bootstrap[i]->create()"| WindowsDriver
    
    WaylandDriver --> VideoGlobal
```

**Sources:** [src/video/SDL_video.c:82-159](), [src/video/SDL_video.c:651-683](), [src/video/SDL_sysvideo.h:213-450](), [docs/README-migration.md:100-155]()

## Driver Bootstrap System

SDL3 uses a **bootstrap array pattern** for each subsystem. These arrays contain pointers to `Bootstrap` structures in priority order. At initialization, SDL iterates through the array, attempting to create each driver until one succeeds.

### Video Driver Bootstrap

The video subsystem defines `bootstrap[]` in [src/video/SDL_video.c:82-159]():

**Video Bootstrap Array Structure**

```mermaid
graph TB
    subgraph "bootstrap[] Definition"
        Array["static VideoBootStrap *bootstrap[] = {"]
        B0["#ifdef SDL_VIDEO_DRIVER_PRIVATE<br/>&PRIVATE_bootstrap,"]
        B1["#ifdef SDL_VIDEO_DRIVER_COCOA<br/>&COCOA_bootstrap,"]
        B2["#ifdef SDL_VIDEO_DRIVER_WAYLAND<br/>&Wayland_preferred_bootstrap,"]
        B3["&X11_bootstrap,"]
        B4["&Wayland_bootstrap,"]
        B5["#ifdef SDL_VIDEO_DRIVER_WINDOWS<br/>&WINDOWS_bootstrap,"]
        BNULL["NULL"]
        ArrayEnd["};"]
    end
    
    subgraph "VideoBootStrap Structure"
        VBS["typedef struct VideoBootStrap {<br/>const char *name;<br/>const char *desc;<br/>SDL_VideoDevice* (*create)(void);<br/>}"]
    end
    
    subgraph "Driver Selection in SDL_VideoInit()"
        Init["for (i = 0; bootstrap[i]; ++i)"]
        CheckHint["Check SDL_HINT_VIDEO_DRIVER"]
        Create["video = bootstrap[i]->create()"]
        Success["_this = video"]
    end
    
    Array --> B0
    B0 --> B1
    B1 --> B2
    B2 --> B3
    B3 --> B4
    B4 --> B5
    B5 --> BNULL
    BNULL --> ArrayEnd
    
    Init --> CheckHint
    CheckHint --> Create
    Create --> Success
```

Key bootstrap entries:

*   **Line 84**: `&PRIVATE_bootstrap` - Custom driver for testing (conditional).
*   **Line 87**: `&COCOA_bootstrap` - macOS driver.
*   **Line 90-94**: `&Wayland_preferred_bootstrap`, `&X11_bootstrap` - Linux display servers with preference ordering.
*   **Line 102**: `&WINDOWS_bootstrap` - Windows Win32 driver.

**Sources:** [src/video/SDL_video.c:82-159](), [src/video/SDL_video.c:651-683]()

## Function Pointer Interfaces

SDL3 uses **function pointer structures** to abstract platform-specific implementations. Each subsystem defines an interface that drivers populate with their implementations.

### Video Driver Interface (SDL_VideoDevice)

The `SDL_VideoDevice` structure is defined in `src/video/SDL_sysvideo.h` and contains function pointers for all video operations:

**SDL_VideoDevice Structure and Usage**

```mermaid
graph TB
    subgraph "SDL_VideoDevice Structure Definition"
        DeviceStruct["struct SDL_VideoDevice {<br/>const char *name;<br/>bool (*VideoInit)(_THIS);<br/>void (*VideoQuit)(_THIS);<br/>bool (*CreateSDLWindow)(_THIS, SDL_Window*);<br/>void (*DestroyWindow)(_THIS, SDL_Window*);<br/>bool (*SetWindowTitle)(_THIS, SDL_Window*, const char*);<br/>void (*PumpEvents)(_THIS);<br/>SDL_GLContext (*GL_CreateContext)(_THIS, SDL_Window*);<br/>Uint32 device_caps;<br/>...<br/>}"]
    end
    
    subgraph "Platform Implementation - Windows"
        WindowsCreate["WINDOWS_CreateDevice() {<br/>device = SDL_calloc(SDL_VideoDevice);<br/>device->VideoInit = WIN_VideoInit;<br/>device->CreateSDLWindow = WIN_CreateWindow;<br/>device->PumpEvents = WIN_PumpEvents;<br/>...<br/>return device;<br/>}"]
    end
    
    subgraph "Core Subsystem Usage"
        CoreCall["SDL_CreateWindow() {<br/>...<br/>_this->CreateSDLWindow(_this, window);<br/>}"]
        PumpCall["SDL_PumpEvents() {<br/>...<br/>_this->PumpEvents(_this);<br/>}"]
    end
    
    DeviceStruct -.implemented by.-> WindowsCreate
    WindowsCreate --> CoreCall
    CoreCall --> PumpCall
```

**Key Function Pointer Categories:**

| Category | Function Pointers | Purpose |
| :--- | :--- | :--- |
| Initialization | `VideoInit`, `VideoQuit` | Driver lifecycle management [src/video/SDL_sysvideo.h:226-232]() |
| Window Management | `CreateSDLWindow`, `DestroyWindow`, `SetWindowTitle` | Window operations [src/video/SDL_sysvideo.h:286-302]() |
| Event Processing | `PumpEvents` | Poll and translate platform events [src/video/SDL_sysvideo.h:436]() |
| Graphics Context | `GL_CreateContext`, `GL_LoadLibrary`, `Vulkan_CreateSurface` | Graphics API integration [src/video/SDL_sysvideo.h:380-410]() |

**Capability Flags:**

The `device_caps` field indicates driver capabilities [src/video/SDL_video.c:199-220]():

*   `VIDEO_DEVICE_CAPS_MODE_SWITCHING_EMULATED`: No true fullscreen mode switching.
*   `VIDEO_DEVICE_CAPS_SENDS_FULLSCREEN_DIMENSIONS`: Fullscreen events include window size.
*   `VIDEO_DEVICE_CAPS_FULLSCREEN_ONLY`: Only fullscreen windows supported.

**Sources:** [src/video/SDL_sysvideo.h:213-450](), [src/video/SDL_video.c:199-220]()

## Build-Time Driver Selection

The build system controls which drivers are compiled into the binary using conditional compilation directives.

### Conditional Compilation Pattern

In [src/video/SDL_video.c:82-159](), each bootstrap entry is wrapped in preprocessor guards:

```c
static VideoBootStrap *bootstrap[] = {
#ifdef SDL_VIDEO_DRIVER_COCOA
    &COCOA_bootstrap,
#endif
#ifdef SDL_VIDEO_DRIVER_X11
    &X11_bootstrap,
#endif
#ifdef SDL_VIDEO_DRIVER_WINDOWS
    &WINDOWS_bootstrap,
#endif
    NULL
};
```

These `SDL_VIDEO_DRIVER_*` defines are set by the build system (CMake or Visual Studio) based on platform detection. For example, `SDL_VIDEO_DRIVER_WINDOWS` is defined in Windows build configurations [include/build_config/SDL_build_config_windows.h:1-100]().

**Sources:** [src/video/SDL_video.c:82-159](), [include/build_config/SDL_build_config_windows.h:1-100]()

## Runtime Driver Selection

SDL3 provides runtime driver selection through the **hint system**, allowing users to override the default bootstrap order.

### Driver Selection with SDL_HINT_VIDEO_DRIVER

The video subsystem checks `SDL_HINT_VIDEO_DRIVER` during `SDL_VideoInit()` [src/video/SDL_video.c:651-683]():

**Driver Selection Flow**

```mermaid
graph TD
    Start["SDL_VideoInit(const char *driver_name)"]
    CheckHint["driver_name = SDL_GetHint(SDL_HINT_VIDEO_DRIVER)"]
    ParseList["Parse comma-separated list"]
    FindInBootstrap["for (i = 0; bootstrap[i]; ++i) {<br/>if (name matches bootstrap[i]->name)<br/>video = bootstrap[i]->create();<br/>}"]
    DefaultOrder["No hint - use bootstrap order"]
    CheckSuccess{video<br/>created?}
    SetGlobal["_this = video"]
    Success["return true"]
    Failed["return false"]
    
    Start --> CheckHint
    CheckHint --> ParseList
    ParseList --> FindInBootstrap
    FindInBootstrap --> CheckSuccess
    CheckSuccess -->|Yes| SetGlobal
    SetGlobal --> Success
    CheckSuccess -->|No| Failed
```

**Example:** Setting `SDL_HINT_VIDEO_DRIVER` to `"wayland,x11"` tries Wayland first, then X11 if Wayland fails [include/SDL3/SDL_hints.h:2345]().

**Sources:** [src/video/SDL_video.c:651-683](), [include/SDL3/SDL_hints.h:2345]()

## Migration and Compatibility Layer

SDL3 provides mechanisms to ease migration from SDL2 and maintain API compatibility.

### SDL2 Compatibility Symbols

The `SDL_oldnames.h` header defines compatibility macros when `SDL_ENABLE_OLD_NAMES` is defined [include/SDL3/SDL_oldnames.h:40-150]():

```c
#define SDL_AtomicAdd SDL_AddAtomicInt
#define SDL_AudioStreamAvailable SDL_GetAudioStreamAvailable
```

### Migration Tools

SDL provides migration scripts and documentation [docs/README-migration.md:1-100]():

*   `rename_symbols.py`: Python script to rename symbols in source code.
*   `SDL_migration.cocci`: Coccinelle semantic patch for automated code transformation [build-scripts/SDL_migration.cocci:1-100]().

### API Return Value Changes

SDL3 changed error return conventions [docs/README-migration.md:9-36]():

*   **SDL2**: Negative error codes (e.g., `< 0`).
*   **SDL3**: Functions now return `bool` (`true` for success, `false` for failure).

**Sources:** [include/SDL3/SDL_oldnames.h:1-150](), [build-scripts/SDL_migration.cocci:1-100](), [docs/README-migration.md:1-100]()

---

# Page: Video Subsystem

# Video Subsystem

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- build-scripts/SDL_migration.cocci
- docs/README-migration.md
- include/SDL3/SDL_oldnames.h
- include/SDL3/SDL_render.h
- include/SDL3/SDL_video.h
- src/dynapi/SDL_dynapi.c
- src/dynapi/SDL_dynapi.sym
- src/dynapi/SDL_dynapi_overrides.h
- src/dynapi/SDL_dynapi_procs.h
- src/events/SDL_windowevents.c
- src/render/SDL_render.c
- src/render/SDL_sysrender.h
- src/video/SDL_egl.c
- src/video/SDL_sysvideo.h
- src/video/SDL_video.c
- src/video/uikit/SDL_uikitopengles.m
- src/video/windows/SDL_windowsopengl.c
- src/video/windows/SDL_windowsopengl.h
- src/video/x11/SDL_x11framebuffer.c
- src/video/x11/SDL_x11opengl.c
- src/video/x11/SDL_x11opengl.h

</details>



## Purpose and Scope

The video subsystem is SDL's core abstraction layer for window management, display enumeration, and graphics context integration. It manages the lifecycle of windows, tracks connected displays and their capabilities, and provides the foundation for both legacy 2D rendering and modern GPU-based graphics.

This page covers the video subsystem's architecture, initialization, window and display management, and platform driver abstraction. For details, see the following child pages:
- [Window and Display Management](#2.1) — Detail SDL_Window lifecycle, SDL_VideoDisplay management, display mode enumeration, and window properties system.
- [Event Processing and Window Messages](#2.2) — Explain how platform window events are translated to SDL events, including SDL_windowevents.c dispatcher.
- [Graphics Context Integration](#2.3) — Cover OpenGL/Vulkan/Metal context creation, EGL/GLX/WGL integration, and surface attachment to windows.
- [Display Modes and Fullscreen](#2.4) — Document fullscreen state machine, display mode switching, exclusive vs borderless fullscreen, and SDL_FullscreenOp.
- [Framebuffer Emulation](#2.5) — Explain SDL_Surface-based framebuffer emulation for legacy code and software rendering integration.

Sources: [src/video/SDL_video.c:1-757](), [include/SDL3/SDL_video.h:22-47]()

---

## Core Architecture

### SDL_VideoDevice Structure

The `SDL_VideoDevice` is the central abstraction representing the active video driver. It maintains state for all displays, windows, OpenGL/Vulkan context management, and provides function pointers for platform-specific operations.

**Key Components:**

| Component | Type | Purpose |
|-----------|------|---------|
| `name` | `const char*` | Driver name (e.g., "cocoa", "wayland", "windows") |
| `displays` | `SDL_VideoDisplay**` | Array of connected displays |
| `windows` | `SDL_Window*` | Linked list of all windows |
| `thread` | `SDL_ThreadID` | Main thread ID for validation |
| `gl_config` | `SDL_GLDriverData` | OpenGL context configuration |
| `device_caps` | `DeviceCaps` | Capability flags |
| `VideoInit` | Function pointer | Driver initialization |
| `CreateWindow` | Function pointer | Platform window creation |
| `SetWindowFullscreen` | Function pointer | Fullscreen mode changes |

The global singleton `_this` in [src/video/SDL_video.c:540]() holds the current video device instance.

Sources: [src/video/SDL_sysvideo.h:213-347](), [src/video/SDL_video.c:540-541]()

### Video Subsystem Initialization Flow

```mermaid
graph TB
    App["Application calls<br/>SDL_VideoInit()"]
    CheckExists["Check _this == NULL<br/>[SDL_video.c:627-629]"]
    InitSubsystems["Initialize subsystems:<br/>- Events (SDL_INIT_EVENTS)<br/>- Keyboard<br/>- Mouse<br/>- Touch<br/>- Pen<br/>[SDL_video.c:634-653]"]
    SelectDriver["Select video driver<br/>from bootstrap array<br/>[SDL_video.c:656-697]"]
    CreateDevice["bootstrap[i]->create()<br/>returns SDL_VideoDevice*"]
    SetGlobal["Set _this global<br/>[SDL_video.c:701-703]"]
    CallVideoInit["Call _this->VideoInit()<br/>[SDL_video.c:711]"]
    CheckDisplays["Verify num_displays > 0<br/>[SDL_video.c:717-720]"]
    AddHintCallback["Register hint watchers<br/>[SDL_video.c:722]"]
    DisableScreensaver["Disable screensaver by default<br/>[SDL_video.c:730-732]"]
    Ready["Video subsystem ready"]
    
    App --> CheckExists
    CheckExists --> InitSubsystems
    InitSubsystems --> SelectDriver
    SelectDriver --> CreateDevice
    CreateDevice --> SetGlobal
    SetGlobal --> CallVideoInit
    CallVideoInit --> CheckDisplays
    CheckDisplays --> AddHintCallback
    AddHintCallback --> DisableScreensaver
    DisableScreensaver --> Ready
```

Sources: [src/video/SDL_video.c:616-757]()

### VideoBootStrap Driver Selection

The `bootstrap` array at [src/video/SDL_video.c:82-156]() defines available video drivers in priority order:

```mermaid
graph LR
    Bootstrap["bootstrap[] array<br/>[SDL_video.c:82-156]"]
    Cocoa["COCOA_bootstrap<br/>(macOS/iOS)"]
    Wayland["Wayland_bootstrap<br/>(Linux preferred)"]
    WaylandPreferred["Wayland_preferred_bootstrap"]
    X11["X11_bootstrap<br/>(Linux fallback)"]
    Windows["WINDOWS_bootstrap"]
    Android["Android_bootstrap"]
    Dummy["DUMMY_bootstrap<br/>(fallback)"]
    
    Bootstrap --> Cocoa
    Bootstrap --> WaylandPreferred
    Bootstrap --> X11
    Bootstrap --> Wayland
    Bootstrap --> Windows
    Bootstrap --> Android
    Bootstrap --> Dummy
    
    WaylandPreferred -.is_preferred flag.-> Wayland
```

The driver selection logic at [src/video/SDL_video.c:656-697]() first checks `SDL_HINT_VIDEO_DRIVER`, then iterates through the bootstrap array calling each driver's `create()` function until one succeeds. Drivers with `is_preferred` flag are skipped unless explicitly requested.

Sources: [src/video/SDL_video.c:82-156](), [src/video/SDL_video.c:656-697]()

---

## Display Management

### SDL_VideoDisplay Structure

Each connected display is represented by an `SDL_VideoDisplay` structure:

| Field | Type | Description |
|-------|------|-------------|
| `id` | `SDL_DisplayID` | Unique identifier for display lifetime |
| `name` | `char*` | Display name (e.g., monitor model) |
| `fullscreen_modes` | `SDL_DisplayMode*` | Array of supported modes |
| `desktop_mode` | `SDL_DisplayMode` | Native desktop mode |
| `current_mode` | `const SDL_DisplayMode*` | Active mode pointer |
| `content_scale` | `float` | DPI scaling factor |
| `HDR` | `SDL_HDROutputProperties` | HDR capabilities |
| `fullscreen_window` | `SDL_Window*` | Current fullscreen window if any |
| `device` | `SDL_VideoDevice*` | Back-reference to video device |

Sources: [src/video/SDL_sysvideo.h:161-184]()

### Display Enumeration and Lifecycle

Applications access displays through `SDL_GetDisplays()` [src/video/SDL_video.c:951-981]() and `SDL_GetPrimaryDisplay()` [src/video/SDL_video.c:999-1006](). For details on display mode enumeration and safe area handling, see [Window and Display Management](#2.1).

Sources: [src/video/SDL_video.c:835-949](), [src/video/SDL_video.c:951-1006]()

---

## Window Management

### SDL_Window Structure

The `SDL_Window` structure [src/video/SDL_sysvideo.h:45-148]() represents a single window. It tracks current position, size, and flags such as `SDL_WINDOW_FULLSCREEN` or `SDL_WINDOW_HIDDEN`. For the full lifecycle of window creation and destruction, see [Window and Display Management](#2.1).

### Window Events

Window state changes (e.g., moving, resizing, focus) are dispatched through the SDL event system. For information on how platform messages are translated into `SDL_WindowEvent` structures, see [Event Processing and Window Messages](#2.2).

Sources: [src/video/SDL_sysvideo.h:45-148](), [src/events/SDL_windowevents.c:1-150]()

---

## Graphics Context Integration

SDL provides abstraction for multiple graphics APIs. The video subsystem manages the underlying platform handles required for:
- **OpenGL**: Context creation via `SDL_GL_CreateContext` [src/video/SDL_video.c:4607]().
- **Vulkan**: Surface creation via `SDL_Vulkan_CreateSurface` [src/video/SDL_video.c:4873]().
- **Metal**: View creation via `SDL_Metal_CreateView` [src/video/SDL_video.c:5085]().

For detailed documentation on EGL/GLX integration and surface management, see [Graphics Context Integration](#2.3).

Sources: [src/video/SDL_video.c:4607-4638](), [src/video/SDL_video.c:4873-4935](), [src/video/SDL_video.c:5085-5104]()

---

## Fullscreen and Display Modes

SDL supports both exclusive fullscreen (physical mode switch) and borderless fullscreen (desktop-sized window). The state machine is managed through `SDL_SetWindowFullscreen()` [src/video/SDL_video.c:3635-3968]().

For details on the `SDL_FullscreenOp` operations and the logic for matching requested modes to display capabilities, see [Display Modes and Fullscreen](#2.4).

Sources: [src/video/SDL_video.c:3635-3968](), [src/video/SDL_sysvideo.h:198-211]()

---

## Framebuffer Emulation

For legacy applications using `SDL_GetWindowSurface()` [src/video/SDL_video.c:4308](), SDL implements an accelerated framebuffer emulation system. This system uses a streaming texture and an internal `SDL_Renderer` to blit software pixels to the window.

For details on `SDL_WindowTextureData` and the performance implications of `VIDEO_DEVICE_CAPS_SLOW_FRAMEBUFFER`, see [Framebuffer Emulation](#2.5).

Sources: [src/video/SDL_video.c:273-538](), [src/video/SDL_video.c:4308-4407]()

---

# Page: Window and Display Management

# Window and Display Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- build-scripts/SDL_migration.cocci
- docs/README-migration.md
- include/SDL3/SDL_oldnames.h
- include/SDL3/SDL_properties.h
- include/SDL3/SDL_render.h
- include/SDL3/SDL_video.h
- src/SDL_hashtable.c
- src/SDL_hashtable.h
- src/SDL_properties.c
- src/SDL_properties_c.h
- src/dynapi/SDL_dynapi.c
- src/dynapi/SDL_dynapi.exports
- src/dynapi/SDL_dynapi.sym
- src/dynapi/SDL_dynapi_overrides.h
- src/dynapi/SDL_dynapi_procs.h
- src/events/SDL_windowevents.c
- src/render/SDL_render.c
- src/render/SDL_sysrender.h
- src/stdlib/SDL_getenv.c
- src/stdlib/SDL_getenv_c.h
- src/video/SDL_sysvideo.h
- src/video/SDL_video.c
- test/testautomation_properties.c

</details>



This page documents SDL's window and display management systems, which form the core of the video subsystem's platform abstraction layer. It covers the lifecycle of `SDL_Window` objects, management of `SDL_VideoDisplay` instances, display mode enumeration, and the properties system for runtime configuration.

For information about the overall video subsystem architecture and driver model, see [Video Subsystem](#2). For graphics context integration (OpenGL/Vulkan/Metal), see [Graphics Context Integration](#2.3). For fullscreen state management, see [Display Modes and Fullscreen](#2.4).

## Display Management Architecture

SDL tracks physical displays through `SDL_VideoDisplay` structures, which are managed by the `SDL_VideoDevice` and represent monitors attached to the system. Each display is assigned a unique `SDL_DisplayID` that persists only for the lifetime of the connection.

### Display Structure and Lifecycle

The internal `SDL_VideoDisplay` structure maintains display state:

```mermaid
graph TB
    subgraph "SDL_VideoDevice"
        VideoDevice["SDL_VideoDevice<br/>displays**<br/>num_displays"]
    end
    
    subgraph "Display Array"
        Display0["SDL_VideoDisplay[0]<br/>Primary Display"]
        Display1["SDL_VideoDisplay[1]"]
        DisplayN["SDL_VideoDisplay[n]"]
    end
    
    subgraph "SDL_VideoDisplay Fields"
        DisplayID["SDL_DisplayID id"]
        Name["char* name"]
        Modes["SDL_DisplayMode* fullscreen_modes"]
        Desktop["SDL_DisplayMode desktop_mode"]
        Current["const SDL_DisplayMode* current_mode"]
        Orientation["SDL_DisplayOrientation"]
        ContentScale["float content_scale"]
        HDR["SDL_HDROutputProperties HDR"]
        Fullscreen["SDL_Window* fullscreen_window"]
        Props["SDL_PropertiesID props"]
        Internal["SDL_DisplayData* internal"]
    end
    
    VideoDevice --> Display0
    VideoDevice --> Display1
    VideoDevice --> DisplayN
    Display0 --> DisplayID
    Display0 --> Name
    Display0 --> Modes
    Display0 --> Desktop
    Display0 --> Current
```

**Sources:** [src/video/SDL_sysvideo.h:161-184](), [src/video/SDL_video.c:846-903]()

### Display Addition and Removal

Displays are dynamically managed through the video driver:

| Function | Purpose | Event Generated |
|----------|---------|-----------------|
| `SDL_AddVideoDisplay()` | Registers a new display with the video device | `SDL_EVENT_DISPLAY_ADDED` |
| `SDL_DelVideoDisplay()` | Removes a display from the system | `SDL_EVENT_DISPLAY_REMOVED` |
| `SDL_OnDisplayAdded()` | Callback after display added; checks window migration | None |
| `SDL_OnDisplayMoved()` | Updates desktop bounds when display moves | None |

When a display is added, the system:
1. Allocates a new `SDL_VideoDisplay` structure [src/video/SDL_video.c:846-855]()
2. Assigns a unique `SDL_DisplayID` via `SDL_GetNextObjectID()` [src/video/SDL_video.c:862-862]()
3. Copies display mode information and finalizes modes [src/video/SDL_video.c:881-889]()
4. Updates the global desktop bounds rectangle [src/video/SDL_video.c:890-900]()
5. Sends `SDL_EVENT_DISPLAY_ADDED` if requested [src/video/SDL_video.c:901-903]()

**Sources:** [src/video/SDL_video.c:846-949]()

### Display Enumeration and Query

Applications query displays using these functions:

```mermaid
graph LR
    App["Application"]
    GetDisplays["SDL_GetDisplays()"]
    DisplayArray["SDL_DisplayID* array"]
    
    GetName["SDL_GetDisplayName()"]
    GetBounds["SDL_GetDisplayBounds()"]
    GetUsable["SDL_GetDisplayUsableBounds()"]
    GetScale["SDL_GetDisplayContentScale()"]
    GetOrientation["SDL_GetCurrentDisplayOrientation()"]
    GetModes["SDL_GetFullscreenDisplayModes()"]
    
    App --> GetDisplays
    GetDisplays --> DisplayArray
    DisplayArray --> GetName
    DisplayArray --> GetBounds
    DisplayArray --> GetUsable
    DisplayArray --> GetScale
    DisplayArray --> GetOrientation
    DisplayArray --> GetModes
```

**Sources:** [src/video/SDL_video.c:951-1174](), [include/SDL3/SDL_video.h:891-1052]()

The `SDL_GetDisplayBounds()` function returns the total desktop area occupied by a display [src/video/SDL_video.c:1062-1080](), while `SDL_GetDisplayUsableBounds()` returns the area excluding OS UI elements like taskbars [src/video/SDL_video.c:1082-1100](). The primary display can override usable bounds via the `SDL_HINT_DISPLAY_USABLE_BOUNDS` hint.

## Display Modes

Display modes define the resolution, pixel format, refresh rate, and pixel density for a display. Each display maintains an array of supported fullscreen modes plus its desktop mode.

### SDL_DisplayMode Structure

```mermaid
graph TB
    subgraph "SDL_DisplayMode"
        DisplayID["SDL_DisplayID displayID"]
        Format["SDL_PixelFormat format"]
        Width["int w"]
        Height["int h"]
        Density["float pixel_density"]
        RefreshRate["float refresh_rate"]
        RateNum["int refresh_rate_numerator"]
        RateDenom["int refresh_rate_denominator"]
        Internal["SDL_DisplayModeData* internal"]
    end
    
    DisplayID -.-> Display["Associated Display"]
    Format -.-> PixelFormat["Pixel format (RGB, etc.)"]
    Width -.-> Resolution["Physical width in pixels"]
    Height -.-> Resolution
    Density -.-> Scale["Scale factor for HiDPI"]
    RefreshRate -.-> Hz["e.g., 60.0, 144.0"]
```

**Sources:** [include/SDL3/SDL_video.h:139-152]()

The `pixel_density` field handles high-DPI displays where logical size differs from physical pixel count [include/SDL3/SDL_video.h:145-145](). A 1920x1080 mode with 2.0 pixel density represents a 3840x2160 physical resolution.

### Mode Finalization and Sorting

Display modes are finalized by `SDL_FinalizeDisplayMode()` which ensures:
- Default pixel density of 1.0 if unspecified [src/video/SDL_video.c:817-819]()
- Refresh rate numerator/denominator consistency [src/video/SDL_video.c:820-825]()
- Rounded refresh rates to 2 decimal places [src/video/SDL_video.c:826-833]()

Modes are sorted by `cmpmodes()` in this priority order:
1. Width (descending)
2. Height (descending)
3. Bits per pixel (descending)
4. Pixel layout (descending)
5. Refresh rate (descending)
6. Pixel density (ascending)

**Sources:** [src/video/SDL_video.c:817-833](), [src/video/SDL_video.c:543-566]()

### Display Mode Enumeration Functions

| Function | Returns | Notes |
|----------|---------|-------|
| `SDL_GetFullscreenDisplayModes()` | All supported fullscreen modes | Caller must free returned array [include/SDL3/SDL_video.h:963-979]() |
| `SDL_GetCurrentDisplayMode()` | Active mode for the display | Returns `current_mode` pointer [include/SDL3/SDL_video.h:1016-1026]() |
| `SDL_GetDesktopDisplayMode()` | Desktop/native mode | Returns `desktop_mode` from structure [include/SDL3/SDL_video.h:1001-1011]() |
| `SDL_GetClosestFullscreenDisplayMode()` | Best match for requested parameters | Searches fullscreen modes array [include/SDL3/SDL_video.h:981-996]() |

**Sources:** [include/SDL3/SDL_video.h:963-1052]()

## Window Lifecycle

Windows are represented by the `SDL_Window` structure and progress through creation, state changes, and destruction phases.

### Window Creation

```mermaid
graph TD
    App["Application Call"]
    CreateWindow["SDL_CreateWindow()"]
    CreateWithProps["SDL_CreateWindowWithProperties()"]
    CreatePopup["SDL_CreatePopupWindow()"]
    
    AllocWindow["Allocate SDL_Window"]
    InitFields["Initialize fields<br/>position, size, flags"]
    AssignID["SDL_GetNextObjectID()"]
    SetDefaults["Apply default values"]
    
    SelectDisplay["Select/validate display"]
    CreateDriver["driver->CreateSDLWindow()"]
    PostCreate["Post-creation setup<br/>properties, events"]
    
    App --> CreateWindow
    App --> CreateWithProps
    App --> CreatePopup
    
    CreateWindow --> AllocWindow
    CreateWithProps --> AllocWindow
    CreatePopup --> AllocWindow
    
    AllocWindow --> InitFields
    InitFields --> AssignID
    AssignID --> SetDefaults
    SetDefaults --> SelectDisplay
    SelectDisplay --> CreateDriver
    CreateDriver --> PostCreate
```

**Sources:** [src/video/SDL_video.c:1763-2160]()

The window creation process:

1. **Allocation**: `SDL_calloc()` allocates and zeros the `SDL_Window` structure [src/video/SDL_video.c:1775-1780]()
2. **ID Assignment**: A unique `SDL_WindowID` is generated [src/video/SDL_video.c:1783-1783]()
3. **Flag Processing**: Window flags are validated and defaults applied [src/video/SDL_video.c:1810-1840]()
4. **Display Selection**: 
   - Explicit display via position macros (`SDL_WINDOWPOS_CENTERED_DISPLAY`) [src/video/SDL_video.c:1850-1870]()
   - Primary display if unspecified
   - Validates display exists
5. **Position Calculation**: Resolves `SDL_WINDOWPOS_UNDEFINED` and `SDL_WINDOWPOS_CENTERED` macros [src/video/SDL_video.c:1880-1920]()
6. **Driver Creation**: Platform-specific `CreateSDLWindow()` creates native window [src/video/SDL_video.c:2080-2100]()
7. **Post-Processing**: Properties initialized, window added to global list [src/video/SDL_video.c:2110-2150]()

### Window Positioning Macros

SDL provides special macros for window positioning:

| Macro | Value | Meaning |
|-------|-------|---------|
| `SDL_WINDOWPOS_UNDEFINED` | `SDL_WINDOWPOS_UNDEFINED_DISPLAY(0)` | Don't care about position, use primary display |
| `SDL_WINDOWPOS_UNDEFINED_DISPLAY(X)` | `0x1FFF0000 \| X` | Don't care, use display X |
| `SDL_WINDOWPOS_CENTERED` | `SDL_WINDOWPOS_CENTERED_DISPLAY(0)` | Center on primary display |
| `SDL_WINDOWPOS_CENTERED_DISPLAY(X)` | `0x2FFF0000 \| X` | Center on display X |

Test macros:
- `SDL_WINDOWPOS_ISUNDEFINED(X)` - checks upper bits for `0x1FFF` [include/SDL3/SDL_video.h:261-261]()
- `SDL_WINDOWPOS_ISCENTERED(X)` - checks upper bits for `0x2FFF` [include/SDL3/SDL_video.h:298-298]()

**Sources:** [include/SDL3/SDL_video.h:235-320]()

### Window State Management

Windows maintain multiple state rectangles to handle different display modes:

```mermaid
graph TB
    subgraph "SDL_Window State Rectangles"
        Windowed["SDL_Rect windowed<br/>Non-fullscreen position/size<br/>Includes maximized state"]
        Floating["SDL_Rect floating<br/>Base floating state<br/>Not maximized, not tiled"]
        Pending["SDL_Rect pending<br/>Last client request"]
        Current["int x, y, w, h<br/>Current actual state"]
    end
    
    subgraph "State Transitions"
        Normal["Normal Window"]
        Maximized["Maximized Window"]
        Fullscreen["Fullscreen Window"]
        Tiled["Tiled Window"]
    end
    
    Normal --> Maximized
    Normal --> Fullscreen
    Normal --> Tiled
    Maximized --> Normal
    Fullscreen --> Normal
    
    Maximized -.-> Windowed
    Tiled -.-> Windowed
    Normal -.-> Floating
    Fullscreen -.stores.-> Windowed
```

**Sources:** [src/video/SDL_sysvideo.h:66-83]()

When window state changes:
- **Entering Fullscreen**: Current windowed state saved to `windowed` rectangle [src/video/SDL_sysvideo.h:72-72]()
- **Maximizing**: Current floating state saved to `floating`, updates `windowed` [src/video/SDL_sysvideo.h:80-80]()
- **Restoring**: Retrieves position from `floating` (if was maximized) or `windowed` (if was fullscreen)
- **Tiling**: Sets `tiled` flag, position changes don't update `floating` [src/video/SDL_sysvideo.h:88-88]()

### Window Flags

`SDL_WindowFlags` is a 64-bit bitfield controlling window behavior:

| Flag | Value | Description |
|------|-------|-------------|
| `SDL_WINDOW_FULLSCREEN` | `0x0000000000000001` | Window in fullscreen mode [include/SDL3/SDL_video.h:195-195]() |
| `SDL_WINDOW_OPENGL` | `0x0000000000000002` | Usable with OpenGL context [include/SDL3/SDL_video.h:196-196]() |
| `SDL_WINDOW_HIDDEN` | `0x0000000000000008` | Window not visible [include/SDL3/SDL_video.h:198-198]() |
| `SDL_WINDOW_BORDERLESS` | `0x0000000000000010` | No window decoration [include/SDL3/SDL_video.h:199-199]() |
| `SDL_WINDOW_RESIZABLE` | `0x0000000000000020` | Window can be resized [include/SDL3/SDL_video.h:200-200]() |
| `SDL_WINDOW_MINIMIZED` | `0x0000000000000040` | Window is minimized [include/SDL3/SDL_video.h:201-201]() |
| `SDL_WINDOW_MAXIMIZED` | `0x0000000000000080` | Window is maximized [include/SDL3/SDL_video.h:202-202]() |
| `SDL_WINDOW_MOUSE_GRABBED` | `0x0000000000000100` | Mouse grabbed [include/SDL3/SDL_video.h:203-203]() |
| `SDL_WINDOW_INPUT_FOCUS` | `0x0000000000000200` | Window has input focus [include/SDL3/SDL_video.h:204-204]() |
| `SDL_WINDOW_MOUSE_FOCUS` | `0x0000000000000400` | Window has mouse focus [include/SDL3/SDL_video.h:205-205]() |
| `SDL_WINDOW_HIGH_PIXEL_DENSITY` | `0x0000000000002000` | High DPI back buffer [include/SDL3/SDL_video.h:208-208]() |
| `SDL_WINDOW_ALWAYS_ON_TOP` | `0x0000000000010000` | Above other windows [include/SDL3/SDL_video.h:211-211]() |
| `SDL_WINDOW_UTILITY` | `0x0000000000020000` | Utility window [include/SDL3/SDL_video.h:212-212]() |
| `SDL_WINDOW_TOOLTIP` | `0x0000000000040000` | Tooltip window [include/SDL3/SDL_video.h:213-213]() |
| `SDL_WINDOW_POPUP_MENU` | `0x0000000000080000` | Popup menu window [include/SDL3/SDL_video.h:214-214]() |
| `SDL_WINDOW_TRANSPARENT` | `0x0000000040000000` | Transparent buffer [include/SDL3/SDL_video.h:222-222]() |

**Sources:** [include/SDL3/SDL_video.h:195-223]()

State flags like `SDL_WINDOW_MINIMIZED`, `SDL_WINDOW_MAXIMIZED`, `SDL_WINDOW_INPUT_FOCUS` are managed internally by the video driver and event system.

### Window Destruction

```mermaid
graph TD
    DestroyWindow["SDL_DestroyWindow()"]
    CheckValid["Validate window object"]
    SetFlag["Set is_destroying flag"]
    
    DestroyChildren["Recursively destroy children"]
    DestroyRenderers["Destroy associated renderers"]
    ClearGrab["Clear grab state"]
    
    DriverDestroy["driver->DestroyWindow()"]
    FreeResources["Free icon, title, surface"]
    DestroyProps["SDL_DestroyProperties()"]
    Unlink["Unlink from window list"]
    FreeWindow["SDL_free(window)"]
    
    DestroyWindow --> CheckValid
    CheckValid --> SetFlag
    SetFlag --> DestroyChildren
    DestroyChildren --> DestroyRenderers
    DestroyRenderers --> ClearGrab
    ClearGrab --> DriverDestroy
    DriverDestroy --> FreeResources
    FreeResources --> DestroyProps
    DestroyProps --> Unlink
    Unlink --> FreeWindow
```

**Sources:** [src/video/SDL_video.c:2256-2368]()

The destruction sequence ensures:
1. Recursive destruction of child windows (popups, tooltips) [src/video/SDL_video.c:2276-2285]()
2. Cleanup of associated renderers [src/video/SDL_video.c:2310-2315]()
3. Release of mouse/keyboard grabs [src/video/SDL_video.c:2318-2325]()
4. Platform-specific cleanup via driver [src/video/SDL_video.c:2334-2336]()
5. Memory deallocation in correct order [src/video/SDL_video.c:2355-2368]()

## Window-Display Association

Windows are associated with displays and can migrate between them.

### Display Association Tracking

```mermaid
graph TB
    Window["SDL_Window"]
    
    subgraph "Display Association"
        DisplayID["SDL_DisplayID displayID<br/>Current display"]
        PendingDisplay["SDL_DisplayID pending_displayID<br/>Requested display change"]
        LastFullscreen["SDL_DisplayID last_fullscreen_exclusive_display<br/>Last exclusive fullscreen display"]
    end
    
    subgraph "Position Tracking"
        XY["int x, y<br/>Current position"]
        UndefinedX["bool undefined_x"]
        UndefinedY["bool undefined_y"]
        PendingPos["bool last_position_pending"]
    end
    
    Window --> DisplayID
    Window --> PendingDisplay
    Window --> LastFullscreen
    Window --> XY
    Window --> UndefinedX
    Window --> UndefinedY
    Window --> PendingPos
```

**Sources:** [src/video/SDL_sysvideo.h:62-92]()

### Display Change Detection

The function `SDL_CheckWindowDisplayChanged()` is called when window position changes to detect display migration [src/video/SDL_video.c:3144-3144](). The process:

1. **Calculate Overlap**: Iterate through all displays, compute overlap area with window bounds [src/video/SDL_video.c:3155-3170]()
2. **Find Best Match**: Display with largest overlap becomes new display [src/video/SDL_video.c:3171-3175]()
3. **Generate Event**: If display changed, send `SDL_EVENT_WINDOW_DISPLAY_CHANGED` [src/video/SDL_video.c:3185-3190]()
4. **Update State**: Set `window->displayID`, trigger callbacks [src/video/SDL_video.c:3180-3184]()

When `SDL_EVENT_DISPLAY_ADDED` occurs, `SDL_OnDisplayAdded()` checks all windows to see if they should migrate to the new display [src/video/SDL_video.c:905-913]().

**Sources:** [src/video/SDL_video.c:905-913](), [src/video/SDL_video.c:3144-3193]()

### Display Content Scaling

Each display has a `content_scale` factor that represents the ratio between logical coordinates and physical pixels [src/video/SDL_sysvideo.h:172-172]():

| Function | Purpose |
|----------|---------|
| `SDL_GetDisplayContentScale()` | Returns display's content scale [src/video/SDL_video.c:1150-1160]() |
| `SDL_SetDisplayContentScale()` | Updates scale (driver use only) [src/video/SDL_video.c:3195-3195]() |
| `SDL_GetWindowDisplayScale()` | Returns effective scale for window [src/video/SDL_video.c:2528-2538]() |

When content scale changes, `SDL_SetDisplayContentScale()`:
1. Updates `display->content_scale` [src/video/SDL_video.c:3202-3202]()
2. Sends `SDL_EVENT_DISPLAY_CONTENT_SCALE_CHANGED` [src/video/SDL_video.c:3208-3208]()
3. Calls `SDL_CheckWindowDisplayScaleChanged()` for all windows on that display [src/video/SDL_video.c:3210-3215]()

**Sources:** [src/video/SDL_video.c:1150-1174](), [src/video/SDL_video.c:3195-3216]()

## Window Properties System

SDL3 uses a properties system (`SDL_PropertiesID`) for extensible window and display configuration.

### Properties Architecture

```mermaid
graph LR
    Window["SDL_Window<br/>props field"]
    Display["SDL_VideoDisplay<br/>props field"]
    
    GetWindowProps["SDL_GetWindowProperties()"]
    GetDisplayProps["SDL_GetDisplayProperties()"]
    
    PropsID["SDL_PropertiesID<br/>Opaque handle"]
    
    SetProp["SDL_SetPointerProperty()<br/>SDL_SetNumberProperty()<br/>SDL_SetStringProperty()"]
    GetProp["SDL_GetPointerProperty()<br/>SDL_GetNumberProperty()<br/>SDL_GetStringProperty()"]
    
    Window --> GetWindowProps
    Display --> GetDisplayProps
    GetWindowProps --> PropsID
    GetDisplayProps --> PropsID
    PropsID --> SetProp
    PropsID --> GetProp
```

**Sources:** [src/video/SDL_video.c:2452-2468](), [src/video/SDL_video.c:1040-1050]()

### Common Window Properties

Window properties are defined as string macros in `SDL_video.h`. Key properties include:

| Property | Type | Description |
|----------|------|-------------|
| `SDL_PROP_WINDOW_SHAPE_POINTER` | Pointer | Shape surface for shaped windows [include/SDL3/SDL_video.h:1359-1359]() |
| `SDL_PROP_WINDOW_HDR_ENABLED_BOOLEAN` | Boolean | HDR output enabled [include/SDL3/SDL_video.h:1360-1360]() |
| `SDL_PROP_WINDOW_SDR_WHITE_LEVEL_FLOAT` | Float | SDR white level in nits [include/SDL3/SDL_video.h:1361-1361]() |
| `SDL_PROP_WINDOW_HDR_HEADROOM_FLOAT` | Float | HDR headroom above SDR white [include/SDL3/SDL_video.h:1362-1362]() |
| `SDL_PROP_WINDOW_COCOA_WINDOW_POINTER` | Pointer | NSWindow* on macOS [include/SDL3/SDL_video.h:1385-1385]() |
| `SDL_PROP_WINDOW_WAYLAND_SURFACE_POINTER` | Pointer | wl_surface* on Wayland [include/SDL3/SDL_video.h:1451-1451]() |
| `SDL_PROP_WINDOW_WIN32_HWND_POINTER` | Pointer | HWND on Windows [include/SDL3/SDL_video.h:1498-1498]() |
| `SDL_PROP_WINDOW_X11_WINDOW_NUMBER` | Number | X11 Window ID [include/SDL3/SDL_video.h:1551-1551]() |

**Sources:** [include/SDL3/SDL_video.h:1359-1601]()

Internal properties used by the video subsystem:

- `SDL_PROP_WINDOW_TEXTUREDATA_POINTER`: Stores `SDL_WindowTextureData` for framebuffer emulation [src/video/SDL_video.c:273-273]()
- `SDL_PROP_WINDOW_RENDERER_POINTER`: Associates renderer with window [src/render/SDL_render.c:49-49]()

**Sources:** [src/video/SDL_video.c:273](), [src/render/SDL_render.c:49]()

### Display Properties

Display properties provide HDR and platform-specific information:

| Property | Type | Description |
|----------|------|-------------|
| `SDL_PROP_DISPLAY_HDR_ENABLED_BOOLEAN` | Boolean | Display supports HDR [include/SDL3/SDL_video.h:1614-1614]() |
| `SDL_PROP_DISPLAY_KMSDRM_PANEL_ORIENTATION_NUMBER` | Number | Panel orientation (KMSDRM) [include/SDL3/SDL_video.h:1628-1628]() |

**Sources:** [include/SDL3/SDL_video.h:1614-1628](), [src/video/SDL_video.c:890-894]()

## Window Hierarchy and Popups

SDL3 supports parent-child window relationships for implementing popups, tooltips, and utility windows.

### Window Hierarchy Structure

```mermaid
graph TD
    subgraph "Toplevel Window"
        Parent["SDL_Window parent=NULL<br/>Toplevel window"]
        
        subgraph "Parent Fields"
            FirstChild["first_child"]
            KeyboardFocus["keyboard_focus<br/>Popup focus tracking"]
        end
    end
    
    subgraph "Child Windows"
        Child1["SDL_Window<br/>POPUP_MENU flag"]
        Child2["SDL_Window<br/>TOOLTIP flag"]
        
        subgraph "Child Fields"
            ParentPtr["parent"]
            PrevSib["prev_sibling"]
            NextSib["next_sibling"]
        end
    end
    
    Parent --> FirstChild
    FirstChild --> Child1
    Child1 --> NextSib
    NextSib --> Child2
    Child1 --> ParentPtr
    Child2 --> ParentPtr
    ParentPtr --> Parent
```

**Sources:** [src/video/SDL_sysvideo.h:144-148](), [src/video/SDL_video.c:244-269]()

The hierarchy is maintained by `SDL_UpdateWindowHierarchy()` [src/video/SDL_video.c:244-244]():
- Unlinks window from current parent's child list [src/video/SDL_video.c:250-260]()
- Links window into new parent's child list at head [src/video/SDL_video.c:262-268]()
- Uses doubly-linked sibling list for efficient traversal

### Popup Window Creation

`SDL_CreatePopupWindow()` creates child windows with specific constraints [src/video/SDL_video.c:2161-2161]():

```c
SDL_Window *SDL_CreatePopupWindow(SDL_Window *parent, 
                                   int offset_x, int offset_y,
                                   int w, int h, 
                                   SDL_WindowFlags flags)
```

Requirements:
- Parent window must exist and be valid [src/video/SDL_video.c:2168-2171]()
- Flags must include `SDL_WINDOW_TOOLTIP` or `SDL_WINDOW_POPUP_MENU` [src/video/SDL_video.c:2173-2176]()
- Position is relative to parent window [src/video/SDL_video.c:2184-2185]()
- Created on same display as parent [src/video/SDL_video.c:2190-2195]()

**Sources:** [src/video/SDL_video.c:2161-2254]()

### Focus Management for Popups

Toplevel windows track keyboard focus via the `keyboard_focus` field [src/video/SDL_sysvideo.h:139-139](). When a popup is shown:
1. Parent's `keyboard_focus` set to the popup
2. Input events routed to the focused popup
3. When popup destroyed, focus returns to parent

**Sources:** [src/video/SDL_sysvideo.h:139]()

## HDR and Display Color Management

SDL manages HDR (High Dynamic Range) output through display and window properties.

### HDR Output Properties Structure

```mermaid
graph TB
    subgraph "SDL_HDROutputProperties"
        SDRWhite["float SDR_white_level<br/>White level in nits"]
        HDRHeadroom["float HDR_headroom<br/>Multiplier above SDR white"]
    end
    
    subgraph "Window HDR"
        WindowHDR["SDL_Window->HDR<br/>Per-window HDR state"]
    end
    
    subgraph "Display HDR"
        DisplayHDR["SDL_VideoDisplay->HDR<br/>Display capabilities"]
    end
    
    WindowHDR --> SDRWhite
    WindowHDR --> HDRHeadroom
    DisplayHDR --> SDRWhite
    DisplayHDR --> HDRHeadroom
```

**Sources:** [src/video/SDL_sysvideo.h:38-42](), [src/video/SDL_video.c:1176-1199]()

### HDR Property Management

The function `SDL_SetWindowHDRProperties()` updates window HDR state [src/video/SDL_video.c:1176-1176]():

1. **Clamping**: Values clamped to minimum 1.0 (SDR equivalent) [src/video/SDL_video.c:1183-1188]()
2. **Property Updates**: Sets window properties [src/video/SDL_video.c:1193-1199]():
   - `SDL_PROP_WINDOW_HDR_HEADROOM_FLOAT`
   - `SDL_PROP_WINDOW_SDR_WHITE_LEVEL_FLOAT`
   - `SDL_PROP_WINDOW_HDR_ENABLED_BOOLEAN` (true if headroom > 1.0)
3. **Event Generation**: Sends `SDL_EVENT_WINDOW_HDR_STATE_CHANGED` if values changed [src/video/SDL_video.c:1202-1204]()

Display HDR properties are set during display creation and updated when the driver detects capability changes (if `VIDEO_DEVICE_CAPS_SENDS_HDR_CHANGES` is set) [src/video/SDL_sysvideo.h:194-194]().

**Sources:** [src/video/SDL_video.c:1176-1204]()

## Framebuffer Emulation

SDL provides framebuffer emulation for legacy code using an accelerated renderer backend.

### Framebuffer Architecture

```mermaid
graph LR
    subgraph "Window Surface API"
        GetSurface["SDL_GetWindowSurface()"]
        UpdateSurface["SDL_UpdateWindowSurface()"]
        DestroySurface["SDL_DestroyWindowSurface()"]
    end
    
    subgraph "SDL_WindowTextureData"
        Renderer["SDL_Renderer* renderer"]
        Texture["SDL_Texture* texture"]
        Pixels["void* pixels"]
        Pitch["int pitch"]
        BPP["int bytes_per_pixel"]
    end
    
    subgraph "Backend"
        CreateTexture["SDL_CreateWindowTexture()"]
        UpdateTexture["SDL_UpdateWindowTexture()"]
        DestroyTexture["SDL_DestroyWindowTexture()"]
    end
    
    GetSurface --> CreateTexture
    CreateTexture --> Renderer
    CreateTexture --> Texture
    CreateTexture --> Pixels
    
    UpdateSurface --> UpdateTexture
    UpdateTexture --> Texture
    
    DestroySurface --> DestroyTexture
```

**Sources:** [src/video/SDL_video.c:271-282](), [src/video/SDL_video.c:304-459]()

### Framebuffer Creation Process

When `SDL_GetWindowSurface()` is called [src/video/SDL_video.c:5052-5052]():

1. **Check Existing**: Returns existing surface if valid [src/video/SDL_video.c:5059-5062]()
2. **Renderer Selection**:
   - Checks `SDL_HINT_FRAMEBUFFER_ACCELERATION` for specific driver [src/video/SDL_video.c:321-325]()
   - Falls back to `SDL_HINT_RENDER_DRIVER`
   - Iterates through available renderers, skipping software renderer [src/video/SDL_video.c:330-350]()
   - Creates `SDL_WindowTextureData` to store state [src/video/SDL_video.c:271-282]()
3. **Format Selection**:
   - Queries renderer's supported texture formats [src/video/SDL_video.c:370-385]()
   - Selects first format matching window transparency requirements
4. **Texture Creation**:
   - Creates streaming texture at window pixel size [src/video/SDL_video.c:400-410]()
   - Allocates CPU-side pixel buffer [src/video/SDL_video.c:415-420]()
   - Creates `SDL_Surface` wrapper pointing to pixel buffer [src/video/SDL_video.c:430-440]()

**Sources:** [src/video/SDL_video.c:5052-5149]()

The framebuffer approach allows legacy code to use `SDL_Surface` APIs while benefiting from hardware acceleration. The renderer backend handles conversion and presentation.

---

# Page: Event Processing and Window Messages

# Event Processing and Window Messages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- build-scripts/SDL_migration.cocci
- docs/README-migration.md
- include/SDL3/SDL_events.h
- include/SDL3/SDL_oldnames.h
- include/SDL3/SDL_render.h
- include/SDL3/SDL_test_common.h
- include/SDL3/SDL_video.h
- src/SDL.c
- src/dynapi/SDL_dynapi.c
- src/dynapi/SDL_dynapi.sym
- src/dynapi/SDL_dynapi_overrides.h
- src/dynapi/SDL_dynapi_procs.h
- src/events/SDL_events.c
- src/events/SDL_windowevents.c
- src/render/SDL_render.c
- src/render/SDL_sysrender.h
- src/test/SDL_test_common.c
- src/video/SDL_sysvideo.h
- src/video/SDL_video.c

</details>



This page documents how SDL's video subsystem processes platform-specific window messages and translates them into SDL events. It covers the event pump mechanism, platform message translation, event watchers, and the window event lifecycle.

For information about the event queue and general event handling, see [Event System](#8). For window creation and management, see [Window and Display Management](#2.1).

## Event Processing Architecture

SDL's event processing system bridges platform-specific window messages to a unified cross-platform event queue. Each platform video driver implements message processing that runs in response to `SDL_PumpEvents()`, translating native messages into `SDL_Event` structures.

**Event Flow from Platform Messages to Application:**

```mermaid
graph TB
    subgraph Application
        APP["SDL_PollEvent()"]
    end
    
    subgraph EventCore["Event Core (SDL_events.c)"]
        PUMP["SDL_PumpEvents()"]
        QUEUE["SDL_EventQ.head/tail"]
    end
    
    subgraph VideoDriver["Video Driver (SDL_VideoDevice)"]
        DRIVER_PUMP["_this->PumpEvents()"]
    end
    
    subgraph PlatformMessages["Platform Message Handlers"]
        WIN_PROC["WIN_WindowProc()"]
        WAY_DISP["wl_display_dispatch()"]
    end
    
    subgraph EventGen["Event Generation Functions"]
        SEND_WIN["SDL_SendWindowEvent()"]
        SEND_KEY["SDL_SendKeyboardKey()"]
        SEND_MOUSE["SDL_SendMouseMotion()"]
    end
    
    APP --> PUMP
    PUMP --> DRIVER_PUMP
    
    DRIVER_PUMP --> WIN_PROC
    DRIVER_PUMP --> WAY_DISP
    
    WIN_PROC --> SEND_WIN
    WIN_PROC --> SEND_KEY
    WIN_PROC --> SEND_MOUSE
    WAY_DISP --> SEND_MOUSE
    WAY_DISP --> SEND_KEY
    WAY_DISP --> SEND_WIN
    
    SEND_WIN --> QUEUE
    SEND_KEY --> QUEUE
    SEND_MOUSE --> QUEUE
    
    QUEUE --> APP
```

Sources: [src/events/SDL_events.c:21-43](), [src/video/SDL_video.c:82-159]()

## Platform Message Translation

### Windows Message Processing

The Windows video driver processes messages through `WIN_WindowProc()`, the main window procedure registered for all SDL windows. This function receives Win32 messages and translates them to SDL events. In SDL3, legacy compatibility for `SDL_SYSWMEVENT` (0x201) is reserved for `sdl2-compat` layers [src/events/SDL_events.c:71-71]().

**Message Processing Flow:**

```mermaid
graph LR
    subgraph "Windows OS"
        MSGS["WM_MOUSEMOVE<br/>WM_KEYDOWN<br/>WM_SIZE"]
    end
    
    subgraph "WIN_WindowProc()"
        DISPATCH["Message Dispatch"]
        PROCESS["Process Message"]
    end
    
    subgraph "SDL Events"
        SDL_EVENTS["SDL_SendMouseMotion()<br/>SDL_SendKeyboardKey()<br/>SDL_SendWindowEvent()"]
    end
    
    MSGS --> DISPATCH
    DISPATCH --> PROCESS
    PROCESS --> SDL_EVENTS
```

**Key Translation Tools:**

The conversion of platform-specific data to SDL types often involves lookup tables and internal state tracking within the video driver.

| Function/Macro | Purpose | Source |
|----------|---------|--------|
| `CHECK_WINDOW_MAGIC` | Validates window objects before event dispatch | [src/video/SDL_video.c:161-170]() |
| `SDL_SendWindowEvent` | High-level dispatcher for window-specific events | [src/render/SDL_render.c:28-28]() |
| `SDL_SendKeyboardKey` | High-level dispatcher for keyboard input | [src/events/SDL_events.h:61-61]() |

Sources: [src/video/SDL_video.c:161-170](), [src/events/SDL_events.c:69-75]()

## SDL Event Pump

The event pump processes platform messages and populates the SDL event queue. Applications call `SDL_PumpEvents()` (or `SDL_PollEvent()` which calls it internally).

**Event Pump Call Chain:**

```mermaid
graph TB
    subgraph Application
        POLL["SDL_PollEvent(SDL_Event *event)"]
        PUMP_API["SDL_PumpEvents()"]
    end
    
    subgraph EventCore["SDL_events.c"]
        PUMP_IMPL["SDL_PumpEvents() implementation"]
        VIDEO_CHECK{"_this != NULL?"}
        CALL_PUMP["_this->PumpEvents(_this)"]
    end
    
    subgraph VideoDriver["SDL_VideoDevice"]
        DRIVER_PUMP["Platform Specific PumpEvents"]
    end
    
    POLL --> PUMP_API
    PUMP_API --> PUMP_IMPL
    PUMP_IMPL --> VIDEO_CHECK
    VIDEO_CHECK -->|Yes| CALL_PUMP
    CALL_PUMP --> DRIVER_PUMP
```

**Key Data Structures:**

- `SDL_EventQ` - Global event queue structure with `head`, `tail`, and `lock` fields [src/events/SDL_events.c:152-161]().
- `SDL_EventEntry` - Wraps an `SDL_Event` with linked list pointers and `SDL_TemporaryMemory` tracking [src/events/SDL_events.c:144-150]().
- `SDL_MAX_QUEUED_EVENTS` - Limit to prevent unbounded memory growth (65535) [src/events/SDL_events.c:53-54]().

Sources: [src/events/SDL_events.c:53-161](), [src/video/SDL_video.c:82-159]()

## Event Watchers and Filters

SDL provides mechanisms for intercepting events before they reach the main event queue.

### Event Watchers

Event watchers are callbacks that receive every event as it's added to the queue. These are managed in the internal `SDL_event_watchers` list [src/events/SDL_events.c:117-117]().

| Symbol | Purpose | Source |
|--------|---------|--------|
| `SDL_AddEventWatch` | Registers a new event watcher | [src/dynapi/SDL_dynapi_procs.h:55-55]() |
| `SDL_FilterEvents` | Runs the event queue through a filter | [src/dynapi/SDL_dynapi_procs.h:168-168]() |
| `SDL_EventEnabled` | Checks if specific event types are enabled | [src/dynapi/SDL_dynapi_procs.h:165-165]() |

Sources: [src/dynapi/SDL_dynapi_procs.h:55-168](), [src/events/SDL_events.c:117-128]()

## Window Event Lifecycle

Window events track the lifecycle and state changes of SDL windows. The video subsystem generates these events in response to platform window messages.

**Window Event Types:**

| Event Type | When Generated | Source |
|------------|----------------|--------|
| `SDL_EVENT_WINDOW_SHOWN` | Window becomes visible | [include/SDL3/SDL_events.h:138-138]() |
| `SDL_EVENT_WINDOW_HIDDEN` | Window becomes hidden | [include/SDL3/SDL_events.h:139-139]() |
| `SDL_EVENT_WINDOW_EXPOSED` | Window needs redraw (data1=1 for live-resize) | [include/SDL3/SDL_events.h:140-141]() |
| `SDL_EVENT_WINDOW_MOVED` | Window position changes | [include/SDL3/SDL_events.h:142-142]() |
| `SDL_EVENT_WINDOW_RESIZED` | Window size changes | [include/SDL3/SDL_events.h:143-143]() |
| `SDL_EVENT_WINDOW_PIXEL_SIZE_CHANGED` | Backbuffer size changes | [include/SDL3/SDL_events.h:144-144]() |
| `SDL_EVENT_WINDOW_MINIMIZED` | Window minimized | [include/SDL3/SDL_events.h:146-146]() |
| `SDL_EVENT_WINDOW_MAXIMIZED` | Window maximized | [include/SDL3/SDL_events.h:147-147]() |
| `SDL_EVENT_WINDOW_RESTORED` | Window restored | [include/SDL3/SDL_events.h:148-148]() |

Sources: [include/SDL3/SDL_events.h:135-150]()

## Internal Dispatchers

The video subsystem contains logic for dispatching window-specific events and updating internal window state flags. Functions like `SDL_CheckWindowDisplayChanged` are used to propagate state changes through the subsystem [src/video/SDL_video.c:194-197]().

**Window State Update Pipeline:**

```mermaid
graph TB
    subgraph "SDL_windowevents.c"
        DISPATCH["SDL_SendWindowEvent()"]
    end
    
    subgraph "SDL_video.c"
        CHECK_DISP["SDL_CheckWindowDisplayChanged()"]
        CHECK_SCALE["SDL_CheckWindowDisplayScaleChanged()"]
        CHECK_SAFE["SDL_CheckWindowSafeAreaChanged()"]
    end
    
    DISPATCH --> CHECK_DISP
    DISPATCH --> CHECK_SCALE
    DISPATCH --> CHECK_SAFE
```

Sources: [src/video/SDL_video.c:194-197](), [src/render/SDL_render.c:28-31]()

## Timestamp and Memory Management

SDL manages the lifecycle of event data and timestamps to ensure thread safety and efficiency.

- **Temporary Memory:** SDL uses a TLS-based `SDL_TemporaryMemory` system to track memory associated with events (e.g., strings) until they are processed [src/events/SDL_events.c:129-142]().
- **Event IDs:** The global event ID is tracked via `SDL_last_event_id` to ensure unique identification within the system [src/events/SDL_events.c:119-119]().
- **Sentinels:** `SDL_sentinel_pending` is used to track pending sentinel events in the queue [src/events/SDL_events.c:118-118]().

Sources: [src/events/SDL_events.c:117-150](), [src/events/SDL_events.c:181-210]()

---

# Page: Graphics Context Integration

# Graphics Context Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- include/SDL3/SDL_vulkan.h
- src/video/SDL_egl.c
- src/video/android/SDL_androidvulkan.c
- src/video/android/SDL_androidvulkan.h
- src/video/cocoa/SDL_cocoavulkan.h
- src/video/cocoa/SDL_cocoavulkan.m
- src/video/kmsdrm/SDL_kmsdrmvulkan.c
- src/video/offscreen/SDL_offscreenvulkan.c
- src/video/uikit/SDL_uikitopengles.m
- src/video/uikit/SDL_uikitvulkan.h
- src/video/uikit/SDL_uikitvulkan.m
- src/video/vivante/SDL_vivantevulkan.c
- src/video/wayland/SDL_waylandvulkan.c
- src/video/wayland/SDL_waylandvulkan.h
- src/video/windows/SDL_windowsopengl.c
- src/video/windows/SDL_windowsopengl.h
- src/video/windows/SDL_windowsvulkan.c
- src/video/windows/SDL_windowsvulkan.h
- src/video/x11/SDL_x11framebuffer.c
- src/video/x11/SDL_x11opengl.c
- src/video/x11/SDL_x11opengl.h
- src/video/x11/SDL_x11vulkan.c
- src/video/x11/SDL_x11vulkan.h

</details>



## Purpose and Scope

This page documents how SDL integrates with native graphics APIs including OpenGL, OpenGL ES, Vulkan, and Metal. It covers context creation, attribute configuration, and platform-specific integration mechanisms like EGL, GLX, and WGL.

Graphics context integration allows applications to:
- Create and manage OpenGL/OpenGL ES contexts for rendering.
- Configure graphics API attributes (e.g., bit depths, versions) before window creation.
- Integrate Vulkan rendering with SDL windows by creating platform-specific surfaces.
- Use Metal views on Apple platforms.
- Query and load graphics API extensions dynamically.

## Graphics API Window Flags

SDL windows must declare their graphics API requirements at creation time using window flags. These flags ensure the underlying windowing system creates a surface compatible with the requested API.

| Flag | Purpose | Platforms |
|------|---------|-----------|
| `SDL_WINDOW_OPENGL` | Window usable with OpenGL/GLES context | All platforms with OpenGL support |
| `SDL_WINDOW_VULKAN` | Window usable for Vulkan surface | Platforms with Vulkan support |
| `SDL_WINDOW_METAL` | Window usable for Metal view | macOS, iOS |

**Sources:** [include/SDL3/SDL_vulkan.h:36-38](), [src/video/SDL_egl.c:23-25]()

## OpenGL and OpenGL ES Integration

### Context Creation Flow

The typical OpenGL integration flow involves configuring attributes, creating the window, and then instantiating the context.

Title: OpenGL Context Lifecycle and Driver Interaction
```mermaid
graph TB
    App["Application"]
    SetAttr["SDL_GL_SetAttribute()"]
    CreateWin["SDL_CreateWindow(SDL_WINDOW_OPENGL)"]
    CreateCtx["SDL_GL_CreateContext()"]
    MakeCurrent["SDL_GL_MakeCurrent()"]
    Render["Render with OpenGL"]
    SwapWin["SDL_GL_SwapWindow()"]
    DestroyCtx["SDL_GL_DestroyContext()"]
    
    App --> SetAttr
    SetAttr --> CreateWin
    CreateWin --> CreateCtx
    CreateCtx --> MakeCurrent
    MakeCurrent --> Render
    Render --> SwapWin
    SwapWin --> Render
    Render --> DestroyCtx
    
    subgraph "SDL Video Subsystem"
        GLConfig["SDL_VideoDevice->gl_config"]
        DriverCall["SDL_VideoDevice->GL_CreateContext"]
    end

    SetAttr -.updates.-> GLConfig
    CreateCtx -.invokes.-> DriverCall
```

**Sources:** [src/video/windows/SDL_windowsopengl.c:113-121](), [src/video/x11/SDL_x11opengl.c:173-179]()

### Platform-Specific Implementations

SDL abstracts several platform-specific OpenGL interfaces:

#### WGL (Windows)
On Windows, `src/video/windows/SDL_windowsopengl.c` implements the WGL interface.
- **Library Loading**: `WIN_GL_LoadLibrary` loads `OPENGL32.DLL` or a path from `SDL_HINT_OPENGL_LIBRARY` [src/video/windows/SDL_windowsopengl.c:129-144]().
- **Context Creation**: Uses `wglCreateContext` or `wglCreateContextAttribsARB` if extensions are available [src/video/windows/SDL_windowsopengl.c:162-164]().
- **Fallback**: Can fallback to EGL (via ANGLE) if `SDL_HINT_OPENGL_ES_DRIVER` is set [src/video/windows/SDL_windowsopengl.c:109-127]().

#### GLX (X11)
On X11, `src/video/x11/SDL_x11opengl.c` implements the GLX interface.
- **Library Loading**: Loads `libGL.so.1` by default [src/video/x11/SDL_x11opengl.c:45-45]().
- **Fallback**: Similar to Windows, it can fallback to EGL using `X11_GL_LoadLibrary_EGLFallback` [src/video/x11/SDL_x11opengl.c:166-184]().

### OpenGL Attribute Configuration

Attributes are stored in the `gl_config` structure within the `SDL_VideoDevice`.

| Attribute Category | SDL_GLAttr Values | Description |
|-------------------|-------------------|-------------|
| Profile | `SDL_GL_CONTEXT_PROFILE_MASK` | Core, Compatibility, or ES [src/video/windows/SDL_windowsopengl.c:133-134]() |
| Version | `WGL_CONTEXT_MAJOR_VERSION_ARB` | Requested GL version (Windows) [src/video/windows/SDL_windowsopengl.c:38-39]() |
| Version | `GLX_CONTEXT_MAJOR_VERSION_ARB` | Requested GL version (X11) [src/video/x11/SDL_x11opengl.c:74-75]() |

**Sources:** [src/video/windows/SDL_windowsopengl.c:36-64](), [src/video/x11/SDL_x11opengl.c:72-103]()

## EGL Integration

EGL is the common interface between Khronos graphics APIs and the underlying native platform window system. It is used on Android, Wayland, and as an alternative on Windows/X11.

### EGL Implementation Details
The core EGL logic resides in `src/video/SDL_egl.c`.
- **Dynamic Loading**: SDL loads EGL functions via `SDL_LoadFunction` and `eglGetProcAddress` [src/video/SDL_egl.c:166-175]().
- **Error Handling**: `SDL_EGL_GetErrorName` translates EGL error codes (e.g., `EGL_BAD_ALLOC`, `EGL_BAD_CONTEXT`) into human-readable strings [src/video/SDL_egl.c:177-200]().
- **Platform Defaults**: SDL defines platform-specific library names:
    - **Android**: `libEGL.so` [src/video/SDL_egl.c:80-80]().
    - **Windows**: `libEGL.dll` [src/video/SDL_egl.c:87-87]().
    - **Linux**: `libEGL.so.1` [src/video/SDL_egl.c:116-116]().

**Sources:** [src/video/SDL_egl.c:67-152](), [src/video/SDL_egl.c:166-201]()

## Vulkan Integration

Vulkan integration in SDL is focused on library loading and surface creation. Unlike OpenGL, Vulkan manages its own contexts (Instances/Devices).

### Vulkan Surface Creation Flow

Title: Vulkan Surface Integration and Code Entities
```mermaid
graph LR
    App["Application"] -- "1. Load" --> SDL_Load["SDL_Vulkan_LoadLibrary()"]
    App -- "2. Extensions" --> SDL_Ext["SDL_Vulkan_GetInstanceExtensions()"]
    App -- "3. Surface" --> SDL_Surf["SDL_Vulkan_CreateSurface()"]
    
    subgraph "Code Entity Space"
        SDL_Load -.calls.-> DrvLoad["VideoDevice->Vulkan_LoadLibrary"]
        SDL_Ext -.calls.-> DrvExt["VideoDevice->Vulkan_GetInstanceExtensions"]
        SDL_Surf -.calls.-> DrvSurf["VideoDevice->Vulkan_CreateSurface"]
    end
    
    subgraph "Platform Implementations"
        DrvSurf -- "Wayland" --> WL_Surf["Wayland_Vulkan_CreateSurface()"]
        DrvSurf -- "X11" --> X11_Surf["X11_Vulkan_CreateSurface()"]
        DrvSurf -- "Win32" --> Win_Surf["WIN_Vulkan_CreateSurface()"]
        DrvSurf -- "Offscreen" --> Off_Surf["OFFSCREEN_Vulkan_CreateSurface()"]
    end
```

### Platform Implementations

- **Wayland**: `Wayland_Vulkan_CreateSurface` uses `vkCreateWaylandSurfaceKHR` and requires the `VK_KHR_WAYLAND_SURFACE_EXTENSION_NAME` extension [src/video/wayland/SDL_waylandvulkan.c:135-170]().
- **X11**: `X11_Vulkan_CreateSurface` can use either `vkCreateXlibSurfaceKHR` or `vkCreateXcbSurfaceKHR` depending on extension availability [src/video/x11/SDL_x11vulkan.c:181-210]().
- **Windows**: `WIN_Vulkan_CreateSurface` uses `vkCreateWin32SurfaceKHR` and requires the `VK_KHR_WIN32_SURFACE_EXTENSION_NAME` extension [src/video/windows/SDL_windowsvulkan.c:122-156]().
- **Cocoa**: `Cocoa_Vulkan_CreateSurface` uses `vkCreateMetalSurfaceEXT` or `vkCreateMacOSSurfaceMVK` [src/video/cocoa/SDL_cocoavulkan.m:175-181]().
- **KMS/DRM**: `KMSDRM_Vulkan_CreateSurface` uses the `VK_KHR_DISPLAY_EXTENSION_NAME` extension to create a surface directly on a physical display [src/video/kmsdrm/SDL_kmsdrmvulkan.c:180-210]().
- **Android**: `Android_Vulkan_CreateSurface` uses `vkCreateAndroidSurfaceKHR` and the native window from `windowData->native_window` [src/video/android/SDL_androidvulkan.c:122-166]().

### Function Loading
Applications should use `SDL_Vulkan_GetVkGetInstanceProcAddr` to retrieve the entry point for Vulkan function loading [include/SDL3/SDL_vulkan.h:154-154](). SDL internally uses this to resolve platform-specific surface creation functions [src/video/windows/SDL_windowsvulkan.c:131-134]().

**Sources:** [include/SDL3/SDL_vulkan.h:133-154](), [src/video/wayland/SDL_waylandvulkan.c:51-109](), [src/video/x11/SDL_x11vulkan.c:61-141](), [src/video/offscreen/SDL_offscreenvulkan.c:66-169]()

## Metal Integration

On Apple platforms, Metal integration is handled via the `SDL_WINDOW_METAL` flag and platform-specific view creation.
- **Cocoa**: `Cocoa_Vulkan_CreateSurfaceViaMetalView` creates an `SDL_MetalView` using `Cocoa_Metal_CreateView` to bridge Vulkan to the Metal layer [src/video/cocoa/SDL_cocoavulkan.m:175-185]().
- **Library Loading**: On macOS, SDL searches multiple paths for `libMoltenVK.dylib` or `vulkan.framework` [src/video/cocoa/SDL_cocoavulkan.m:38-46]().

**Sources:** [src/video/cocoa/SDL_cocoavulkan.m:38-46](), [src/video/cocoa/SDL_cocoavulkan.m:175-185]()

## Driver Integration Architecture

The `SDL_VideoDevice` structure (aliased as `_this` in drivers) serves as the primary interface for graphics integration.

| Field/Function Pointer | Source | Purpose |
|-----------------------|--------|---------|
| `gl_config` | [src/video/windows/SDL_windowsopengl.c:133]() | Stores requested GL profile and attributes |
| `gl_data` | [src/video/windows/SDL_windowsopengl.h:60]() | Driver-specific GL function pointers (WGL/GLX) |
| `vulkan_config` | [src/video/windows/SDL_windowsvulkan.c:57]() | Stores Vulkan loader handles and function pointers |
| `GL_LoadLibrary` | [src/video/windows/SDL_windowsopengl.c:113]() | Driver-specific library loader |
| `Vulkan_CreateSurface`| [src/video/windows/SDL_windowsvulkan.c:122]() | Platform-specific Vulkan surface creation |

**Sources:** [src/video/windows/SDL_windowsopengl.h:60-105](), [src/video/windows/SDL_windowsopengl.c:129-160](), [src/video/windows/SDL_windowsvulkan.c:38-97]()

---

# Page: Display Modes and Fullscreen

# Display Modes and Fullscreen

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- build-scripts/SDL_migration.cocci
- docs/README-migration.md
- include/SDL3/SDL_oldnames.h
- include/SDL3/SDL_render.h
- include/SDL3/SDL_video.h
- src/core/unix/SDL_libthai.c
- src/core/unix/SDL_libthai.h
- src/dynapi/SDL_dynapi.c
- src/dynapi/SDL_dynapi.sym
- src/dynapi/SDL_dynapi_overrides.h
- src/dynapi/SDL_dynapi_procs.h
- src/events/SDL_windowevents.c
- src/render/SDL_render.c
- src/render/SDL_sysrender.h
- src/video/SDL_sysvideo.h
- src/video/SDL_video.c
- src/video/cocoa/SDL_cocoametalview.m
- src/video/cocoa/SDL_cocoamodes.m
- src/video/uikit/SDL_uikitevents.m
- src/video/uikit/SDL_uikitmetalview.m
- src/video/uikit/SDL_uikitmodes.m
- src/video/uikit/SDL_uikitvideo.m
- src/video/uikit/SDL_uikitviewcontroller.h
- src/video/uikit/SDL_uikitviewcontroller.m
- src/video/uikit/SDL_uikitwindow.h
- src/video/uikit/SDL_uikitwindow.m
- src/video/windows/SDL_windowsmodes.c
- src/video/x11/SDL_x11dyn.h
- src/video/x11/SDL_x11messagebox.c
- src/video/x11/SDL_x11modes.c
- src/video/x11/SDL_x11modes.h
- src/video/x11/SDL_x11settings.c
- src/video/x11/SDL_x11settings.h
- src/video/x11/SDL_x11sym.h
- src/video/x11/SDL_x11toolkit.c
- src/video/x11/SDL_x11toolkit.h
- test/testmessage.c

</details>



This page covers `SDL_DisplayMode`, display mode enumeration and selection, and the two fullscreen models (desktop and exclusive) in SDL3. It focuses on the public API surface and the internal mechanisms by which SDL transitions windows in and out of fullscreen states.

For the broader window and display management API (window creation, positioning, multi-monitor queries), see Window and Display Management. For window events generated during fullscreen transitions, see Event Processing and Window Messages. For the platform-specific Wayland fullscreen implementation, see Wayland Window Management and Protocols.

---

## SDL_DisplayMode

`SDL_DisplayMode` is the central structure for describing a hardware display configuration. It is defined in [include/SDL3/SDL_video.h:174-187]().

| Field | Type | Description |
|---|---|---|
| `displayID` | `SDL_DisplayID` | The display this mode is associated with |
| `format` | `SDL_PixelFormat` | Pixel format (e.g. `SDL_PIXELFORMAT_XRGB8888`) |
| `w`, `h` | `int` | Logical size in screen coordinates |
| `pixel_density` | `float` | Scale converting size to pixels (e.g. 2.0 for HiDPI) |
| `refresh_rate` | `float` | Refresh rate (or 0.0f for unspecified) |
| `refresh_rate_numerator` | `int` | Precise refresh rate numerator |
| `refresh_rate_denominator` | `int` | Precise refresh rate denominator |
| `internal` | `SDL_DisplayModeData *` | Opaque driver-specific data |

The float `refresh_rate` field is a convenience; it can lose precision for rates like 59.94 Hz (60000/1001). The numerator/denominator pair carries the exact rational representation. `SDL_FinalizeDisplayMode` in [src/video/SDL_video.c:817-833]() normalizes both representations and ensures they are consistent with each other.

**Mode finalization rules:**
- `pixel_density` defaults to `1.0f` if zero or negative [src/video/SDL_video.c:821-823]().
- If `refresh_rate_numerator > 0`, `refresh_rate` is computed from the fraction [src/video/SDL_video.c:825-827]().
- Otherwise, `SDL_CalculateFraction` derives the numerator/denominator from the float value [src/video/SDL_video.c:829-830]().
- The final `refresh_rate` is rounded to 2 decimal places: `SDL_roundf(rate * 100) / 100.0f` [src/video/SDL_video.c:832]().

**Sources:** [include/SDL3/SDL_video.h:174-187](), [src/video/SDL_video.c:817-833]()

---

## Display Mode Enumeration API

**Diagram: Display Mode Query API**

```mermaid
flowchart TD
    A["Application"] --> B["SDL_GetDisplays(count)"]
    B --> C["SDL_DisplayID[]"]
    C --> D["SDL_GetFullscreenDisplayModes(displayID, count)"]
    C --> E["SDL_GetDesktopDisplayMode(displayID)"]
    C --> F["SDL_GetCurrentDisplayMode(displayID)"]
    D --> G["SDL_DisplayMode** (sorted list)"]
    E --> H["const SDL_DisplayMode* (desktop_mode)"]
    F --> I["const SDL_DisplayMode* (current_mode)"]
    C --> J["SDL_GetClosestFullscreenDisplayMode(displayID, w, h, rate, hd, closest)"]
    J --> K["bool + fills SDL_DisplayMode closest"]
```

**Sources:** [include/SDL3/SDL_video.h:615-900](), [src/video/SDL_video.c:983-1090]()

### Functions

| Function | Returns | Description |
|---|---|---|
| `SDL_GetFullscreenDisplayModes(displayID, count)` | `SDL_DisplayMode**` | All fullscreen modes for a display, caller frees [src/video/SDL_video.c:983-1011]() |
| `SDL_GetDesktopDisplayMode(displayID)` | `const SDL_DisplayMode*` | The mode active when SDL initialized [src/video/SDL_video.c:1013-1022]() |
| `SDL_GetCurrentDisplayMode(displayID)` | `const SDL_DisplayMode*` | The currently active mode [src/video/SDL_video.c:1024-1033]() |
| `SDL_GetClosestFullscreenDisplayMode(displayID, w, h, refresh_rate, include_high_density_modes, closest)` | `bool` | Finds the best match for the requested parameters [src/video/SDL_video.c:1035-1059]() |

`SDL_GetDesktopDisplayMode` returns a pointer to `SDL_VideoDisplay.desktop_mode`, which is set once at initialization and never changed [src/video/SDL_sysvideo.h:168](). `SDL_GetCurrentDisplayMode` returns `SDL_VideoDisplay.current_mode`, which is a pointer that may be updated when an exclusive fullscreen mode switch occurs [src/video/SDL_sysvideo.h:169]().

The `include_high_density_modes` parameter in `SDL_GetClosestFullscreenDisplayMode` controls whether modes with `pixel_density > 1.0` are considered as candidates [src/video/SDL_video.c:1035-1059]().

**Sources:** [include/SDL3/SDL_video.h:615-900](), [src/video/SDL_video.c:983-1090](), [src/video/SDL_sysvideo.h:168-169]()

---

## Mode Sorting

Display modes returned by `SDL_GetFullscreenDisplayModes` are sorted by `cmpmodes` in [src/video/SDL_video.c:543-566](). The sort order is:

| Priority | Field | Order |
|---|---|---|
| 1 | Width (`w`) | Descending (largest first) |
| 2 | Height (`h`) | Descending |
| 3 | Bit depth (`SDL_BITSPERPIXEL(format)`) | Descending |
| 4 | Pixel layout (`SDL_PIXELLAYOUT(format)`) | Descending |
| 5 | Refresh rate | Descending (fastest first) |
| 6 | Pixel density | Ascending (lower density first) |

The last rule means that when two modes have the same logical resolution and refresh rate, the non-HiDPI (lower `pixel_density`) variant appears first [src/video/SDL_video.c:564-565]().

**Sources:** [src/video/SDL_video.c:543-566]()

---

## Desktop Fullscreen vs. Exclusive Fullscreen

SDL3 distinguishes two fullscreen strategies, both entered with `SDL_WINDOW_FULLSCREEN` but with different underlying behavior.

**Diagram: Fullscreen Mode Variants**

```mermaid
flowchart LR
    subgraph "Desktop Fullscreen"
        A1["SDL_SetWindowFullscreen(window, true)"]
        A2["No mode set via SDL_SetWindowFullscreenMode"]
        A3["Window expands to cover screen\nat current desktop resolution"]
        A4["fullscreen_exclusive = false"]
        A1 --> A3
        A2 --> A3
        A3 --> A4
    end

    subgraph "Exclusive Fullscreen"
        B1["SDL_SetWindowFullscreenMode(window, mode)"]
        B2["SDL_SetWindowFullscreen(window, true)"]
        B3["Driver changes display resolution\nvia SetWindowFullscreen callback"]
        B4["fullscreen_exclusive = true"]
        B5["current_mode updated\nto new SDL_DisplayMode"]
        B1 --> B2
        B2 --> B3
        B3 --> B4
        B3 --> B5
    end
```

**Sources:** [src/video/SDL_sysvideo.h:61-62](), [src/video/SDL_sysvideo.h:94-96](), [src/video/SDL_video.c:196-227]()

### Desktop Fullscreen

The window is resized to cover the entire display at its current resolution without requesting a hardware mode change. No `requested_fullscreen_mode` is set (or it is zeroed). The `SDL_Window.fullscreen_exclusive` field remains `false` [src/video/SDL_sysvideo.h:61](). This is equivalent to what was called "fullscreen desktop" in SDL2.

### Exclusive Fullscreen

Call `SDL_SetWindowFullscreenMode(window, mode)` before or after `SDL_SetWindowFullscreen(window, true)`. This sets `SDL_Window.requested_fullscreen_mode` [src/video/SDL_sysvideo.h:94](). SDL then asks the platform driver to perform a hardware mode change. When committed, `SDL_Window.fullscreen_exclusive` is set to `true` [src/video/SDL_sysvideo.h:61]() and `SDL_Window.current_fullscreen_mode` tracks the active hardware mode [src/video/SDL_sysvideo.h:95]().

`SDL_Window.last_fullscreen_exclusive_display` stores which display was used for exclusive fullscreen, to correctly restore the mode when leaving fullscreen [src/video/SDL_sysvideo.h:62]().

**Sources:** [src/video/SDL_sysvideo.h:61-96]()

---

## Window Fullscreen API

```mermaid
sequenceDiagram
    participant App as "Application"
    participant SDL as "SDL_video.c"
    participant Driver as "Platform Driver"
    participant OS as "OS / Compositor"

    App->>SDL: "SDL_SetWindowFullscreenMode(window, mode)"
    SDL->>SDL: "stores mode in window->requested_fullscreen_mode"

    App->>SDL: "SDL_SetWindowFullscreen(window, true)"
    SDL->>Driver: "SetWindowFullscreen(window, mode)"
    Driver->>OS: "mode switch request"
    OS-->>Driver: "mode changed"
    Driver-->>SDL: "SDL_SendWindowEvent ENTER_FULLSCREEN"
    SDL-->>App: "SDL_EVENT_WINDOW_ENTER_FULLSCREEN"

    App->>SDL: "SDL_SyncWindow(window)"
    SDL->>SDL: "wait for pending window ops to complete"
    SDL-->>App: "returns when stable"
```

**Sources:** [include/SDL3/SDL_video.h](), [src/video/SDL_video.c:229-242]()

| Function | Purpose |
|---|---|
| `SDL_SetWindowFullscreenMode(window, mode)` | Sets the desired exclusive fullscreen mode; `NULL` selects desktop fullscreen |
| `SDL_GetWindowFullscreenMode(window)` | Returns `window->requested_fullscreen_mode` or `NULL` for desktop fullscreen |
| `SDL_SetWindowFullscreen(window, fullscreen)` | Triggers the transition; calls the driver's `SetWindowFullscreen` |
| `SDL_SyncWindow(window)` | Blocks until pending asynchronous window operations (including mode switches) are complete [src/video/SDL_video.c:229-242]() |

`SDL_SyncWindow` is a critical tool for ensuring the window is in the expected state before continuing graphics initialization.

**Sources:** [include/SDL3/SDL_video.h](), [src/video/SDL_video.c:229-242]()

---

## Internal Data Structures

**Diagram: Internal fullscreen state on SDL_Window and SDL_VideoDisplay**

```mermaid
classDiagram
    class SDL_Window {
        +SDL_DisplayMode requested_fullscreen_mode
        +SDL_DisplayMode current_fullscreen_mode
        +bool fullscreen_exclusive
        +SDL_DisplayID last_fullscreen_exclusive_display
        +SDL_DisplayID displayID
        +SDL_DisplayID pending_displayID
        +SDL_Rect windowed
        +SDL_Rect floating
        +bool update_fullscreen_on_display_changed
        +SDL_WindowFlags flags
    }

    class SDL_VideoDisplay {
        +SDL_DisplayID id
        +char* name
        +SDL_DisplayMode desktop_mode
        +SDL_DisplayMode* current_mode
        +SDL_DisplayMode* fullscreen_modes
        +int num_fullscreen_modes
        +float content_scale
        +SDL_DisplayData* internal
    }

    class SDL_VideoDevice {
        +Uint32 device_caps
        +SetWindowFullscreen()
        +GetFullscreenDisplayModes()
        +GetDisplayBounds()
        +GetDisplayUsableBounds()
        +SDL_VideoDisplay** displays
        +int num_displays
    }

    SDL_Window --> SDL_VideoDisplay : "displayID references"
    SDL_VideoDisplay --> SDL_VideoDevice : "device pointer"
```

**Sources:** [src/video/SDL_sysvideo.h:44-184](), [src/video/SDL_video.c:846-903]()

### Key `SDL_Window` Fields

| Field | Role |
|---|---|
| `requested_fullscreen_mode` | Mode the app requested via `SDL_SetWindowFullscreenMode` [src/video/SDL_sysvideo.h:94]() |
| `current_fullscreen_mode` | Mode currently active on the hardware [src/video/SDL_sysvideo.h:95]() |
| `fullscreen_exclusive` | `true` when an actual hardware mode switch has occurred [src/video/SDL_sysvideo.h:61]() |
| `windowed` | Saved non-fullscreen position and size; restored on leaving fullscreen [src/video/SDL_sysvideo.h:72]() |
| `floating` | Saved floating (non-maximized) position and size [src/video/SDL_sysvideo.h:80]() |
| `update_fullscreen_on_display_changed` | If `true`, re-applies fullscreen when `displayID` changes [src/video/SDL_sysvideo.h:107]() |

### Key `SDL_VideoDisplay` Fields

`SDL_VideoDisplay.current_mode` starts as a pointer to `desktop_mode` (set in `SDL_AddVideoDisplay` at [src/video/SDL_video.c:883]()). During an exclusive fullscreen mode change, the driver updates `current_mode` to point to the matching entry in `fullscreen_modes` [src/video/SDL_sysvideo.h:169](). On leaving exclusive fullscreen, it is reset back to `desktop_mode`.

`SDL_GetDisplayBounds` derives display geometry from `current_mode->w` and `current_mode->h` when no driver-specific `GetDisplayBounds` is available, falling back to a left-to-right layout assumption ([src/video/SDL_video.c:1061-1089]()).

**Sources:** [src/video/SDL_sysvideo.h:44-184](), [src/video/SDL_video.c:882-884](), [src/video/SDL_video.c:1061-1089]()

---

## Driver Capability Flags

`SDL_VideoDevice.device_caps` controls which fullscreen behaviors SDL uses. The relevant flags and their helper predicates, defined in [src/video/SDL_video.c:196-227]():

| Flag | Helper Function | Meaning |
|---|---|---|
| `VIDEO_DEVICE_CAPS_MODE_SWITCHING_EMULATED` | `SDL_ModeSwitchingEmulated()` | The driver emulates mode switching (no real hardware mode change) [src/video/SDL_sysvideo.h:189]() |
| `VIDEO_DEVICE_CAPS_SENDS_FULLSCREEN_DIMENSIONS` | `SDL_SendsFullscreenDimensions()` | Driver sends the actual fullscreen size via events, SDL should not infer it [src/video/SDL_sysvideo.h:191]() |
| `VIDEO_DEVICE_CAPS_FULLSCREEN_ONLY` | `IsFullscreenOnly()` | All windows are always fullscreen (e.g., mobile platforms) [src/video/SDL_sysvideo.h:192]() |
| `VIDEO_DEVICE_CAPS_SENDS_DISPLAY_CHANGES` | `SDL_SendsDisplayChanges()` | Driver proactively sends `SDL_EVENT_DISPLAY_*` events [src/video/SDL_sysvideo.h:193]() |

**Sources:** [src/video/SDL_video.c:196-227](), [src/video/SDL_sysvideo.h:187-196]()

---

## Platform-Specific Implementations

**Diagram: Per-platform mode implementation files**

```mermaid
flowchart TD
    subgraph "SDL_VideoDevice interface"
        GFM["GetFullscreenDisplayModes()"]
        SWF["SetWindowFullscreen()"]
    end

    GFM --> WIN["src/video/windows/SDL_windowsmodes.c\nEnumDisplaySettingsW\nChangeDisplaySettingsExW\nSDL_DisplayModeData stores DEVMODEW"]
    GFM --> X11["src/video/x11/SDL_x11modes.c\nXRandR mode enumeration\nMODE_SWITCH_TIMEOUT_NS = 5s"]
    GFM --> COCOA["src/video/cocoa/SDL_cocoamodes.m\nCGDisplayCopyAllDisplayModes\nCGDisplayMode"]
    GFM --> UIK["src/video/uikit/SDL_uikitmodes.m\nUIScreen native mode\nFullscreen-only platform"]

    SWF --> WIN
    SWF --> X11
    SWF --> COCOA
    SWF --> UIK
```

**Sources:** [src/video/windows/SDL_windowsmodes.c](), [src/video/x11/SDL_x11modes.c](), [src/video/cocoa/SDL_cocoamodes.m](), [src/video/uikit/SDL_uikitmodes.m]()

### Windows

[src/video/windows/SDL_windowsmodes.c]() uses `EnumDisplaySettingsW` to enumerate modes and `ChangeDisplaySettingsExW` to apply them. `WIN_UpdateDisplayMode` ([src/video/windows/SDL_windowsmodes.c:44-75]()) reads the actual pixel format by creating an HDC with `CreateDCW` and calling `GetDIBits`. The platform-specific `SDL_DisplayModeData` stores the `DEVMODEW` struct for each mode.

### X11

[src/video/x11/SDL_x11modes.c]() uses XRandR for both mode enumeration and mode switching. Mode switches are subject to a 5-second timeout (`MODE_SWITCH_TIMEOUT_NS`) to handle cases where the compositor does not confirm the switch [src/video/x11/SDL_x11modes.c:37-49]().

### macOS (Cocoa)

[src/video/cocoa/SDL_cocoamodes.m]() uses `CGDisplayCopyAllDisplayModes` to enumerate hardware modes and `CGDisplayMode` to describe them. Cocoa fullscreen spaces (macOS-native fullscreen) are handled separately by `Cocoa_SetWindowFullscreenSpace` and related functions declared in [src/video/SDL_video.c:183-186]().

### iOS/tvOS (UIKit)

[src/video/uikit/SDL_uikitmodes.m]() reads the native resolution from `UIScreen`. The UIKit backend sets `VIDEO_DEVICE_CAPS_FULLSCREEN_ONLY`, meaning all SDL windows on iOS/tvOS are always fullscreen [src/video/SDL_video.c:214](). Mode switching is emulated.

**Sources:** [src/video/windows/SDL_windowsmodes.c:44-75](), [src/video/x11/SDL_x11modes.c:37-49](), [src/video/cocoa/SDL_cocoamodes.m](), [src/video/uikit/SDL_uikitmodes.m](), [src/video/SDL_video.c:183-186]()

---

## Display and Fullscreen Events

SDL3 emits top-level events for display and fullscreen state changes. Display events were promoted from sub-events of `SDL_DISPLAYEVENT` (SDL2) to independent event types.

| Event | When Emitted |
|---|---|
| `SDL_EVENT_DISPLAY_ADDED` | A new display is connected [src/video/SDL_video.c:905-913]() |
| `SDL_EVENT_DISPLAY_REMOVED` | A display is disconnected [src/video/SDL_video.c:915-924]() |
| `SDL_EVENT_DISPLAY_MOVED` | A display's position changes |
| `SDL_EVENT_DISPLAY_ORIENTATION` | Display orientation changes |
| `SDL_EVENT_DISPLAY_CONTENT_SCALE_CHANGED` | Content scale (DPI) changes [src/video/SDL_video.c:1150-1165]() |
| `SDL_EVENT_WINDOW_ENTER_FULLSCREEN` | Window successfully entered fullscreen |
| `SDL_EVENT_WINDOW_LEAVE_FULLSCREEN` | Window left fullscreen |

`SDL_SetDisplayContentScale` in [src/video/SDL_video.c:1150-1165]() dispatches `SDL_EVENT_DISPLAY_CONTENT_SCALE_CHANGED` and then triggers `SDL_CheckWindowDisplayScaleChanged` for all windows on that display.

When a new display is added, `SDL_OnDisplayAdded` in [src/video/SDL_video.c:905-913]() iterates all existing windows and calls `SDL_CheckWindowDisplayChanged` to detect if any window has moved to the new display.

**Sources:** [src/video/SDL_video.c:895-924](), [src/video/SDL_video.c:1150-1165](), [include/SDL3/SDL_video.h]()

---

# Page: Framebuffer Emulation

# Framebuffer Emulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- build-scripts/check_stdlib_usage.py
- include/SDL3/SDL_pixels.h
- include/SDL3/SDL_surface.h
- src/SDL_internal.h
- src/video/SDL_RLEaccel.c
- src/video/SDL_blit.c
- src/video/SDL_blit.h
- src/video/SDL_blit_0.c
- src/video/SDL_blit_1.c
- src/video/SDL_blit_A.c
- src/video/SDL_blit_N.c
- src/video/SDL_blit_auto.c
- src/video/SDL_blit_auto.h
- src/video/SDL_blit_slow.c
- src/video/SDL_bmp.c
- src/video/SDL_pixels.c
- src/video/SDL_pixels_c.h
- src/video/SDL_stb.c
- src/video/SDL_stb_c.h
- src/video/SDL_surface.c
- src/video/sdlgenblit.pl
- src/video/stb_image.h
- test/testautomation_pixels.c
- test/testautomation_render.c
- test/testautomation_surface.c

</details>



## Purpose and Scope

Framebuffer emulation provides hardware-accelerated backing for SDL's legacy surface-based window rendering API. When applications call `SDL_GetWindowSurface()` to obtain a pixel buffer for direct CPU manipulation, SDL internally creates an `SDL_Renderer` and streaming `SDL_Texture` to accelerate the presentation of that surface's contents. This system bridges the gap between the simple `SDL_Surface` API and modern hardware-accelerated rendering backends.

The `SDL_Surface` structure itself remains a system-RAM pixel buffer, but the emulation layer ensures that "flipping" this surface to a window utilizes the GPU for texture uploads and presentation.

Sources: [include/SDL3/SDL_surface.h:22-42](), [src/video/SDL_surface.c:195-234]()

## Architecture Overview

The system translates high-level surface updates into a pipeline involving a streaming texture and a 2D renderer.

```mermaid
graph TB
    subgraph "Application Layer"
        APP["Application"]
    end
    
    subgraph "Legacy Surface API"
        GetWindowSurface["SDL_GetWindowSurface()"]
        UpdateWindowSurface["SDL_UpdateWindowSurface()"]
    end
    
    subgraph "Framebuffer Emulation Layer"
        CreateWindowTexture["SDL_CreateWindowTexture()"]
        UpdateWindowTexture["SDL_UpdateWindowTexture()"]
        WindowTextureData["SDL_WindowTextureData<br/>{renderer, texture, pixels, pitch}"]
    end
    
    subgraph "Rendering Infrastructure"
        Renderer["SDL_Renderer"]
        Texture["SDL_Texture<br/>(SDL_TEXTUREACCESS_STREAMING)"]
        Surface["SDL_Surface<br/>(Window Surface)"]
    end
    
    APP --> GetWindowSurface
    APP --> UpdateWindowSurface
    
    GetWindowSurface --> CreateWindowTexture
    CreateWindowTexture --> Renderer
    CreateWindowTexture --> Texture
    CreateWindowTexture --> Surface
    
    UpdateWindowSurface --> UpdateWindowTexture
    UpdateWindowTexture --> Texture
    UpdateWindowTexture --> Renderer
```

Sources: [src/video/SDL_surface.c:195-240](), [src/video/SDL_video.c:271-538]()

## Internal Data Structures

### SDL_WindowTextureData

The state of the emulation is managed via the `SDL_WindowTextureData` structure. It acts as the glue between the CPU-side `SDL_Surface` and the GPU-side `SDL_Texture`.

| Field | Type | Purpose |
|-------|------|---------|
| `renderer` | `SDL_Renderer*` | The hardware-accelerated renderer assigned to the window. |
| `texture` | `SDL_Texture*` | A streaming texture used to upload the surface pixels to the GPU. |
| `pixels` | `void*` | The raw memory buffer that the `SDL_Surface` points to. |
| `pitch` | `int` | Stride of the pixel buffer in bytes. |

Sources: [src/video/SDL_video.c:273-282]()

### SDL_Surface Configuration

The surface created for the window is initialized using `SDL_InitializeSurface`. This sets up the internal pixel format details and mapping information.

```mermaid
classDiagram
    class SDL_Surface {
        +SDL_SurfaceFlags flags
        +SDL_PixelFormat format
        +int w
        +int h
        +int pitch
        +void* pixels
        +SDL_PixelFormatDetails* fmt
        +SDL_Colorspace colorspace
    }
    class SDL_PixelFormatDetails {
        +SDL_PixelFormat format
        +Uint8 bits_per_pixel
        +Uint8 bytes_per_pixel
        +Uint32 Rmask
        +Uint32 Gmask
        +Uint32 Bmask
        +Uint32 Amask
    }
    SDL_Surface --> SDL_PixelFormatDetails : fmt
```

Sources: [include/SDL3/SDL_surface.h:138-150](), [src/video/SDL_surface.c:137-190]()

## Renderer and Format Selection

### Automatic Selection Logic

When `SDL_CreateWindowTexture` is called, SDL selects a renderer backend. It specifically avoids the software renderer to prevent infinite recursion, as the software renderer itself relies on `SDL_Surface`.

1. **Hint Check**: It queries `SDL_HINT_FRAMEBUFFER_ACCELERATION`.
2. **Driver Iteration**: It iterates through available render drivers, skipping any named "software".
3. **Texture Creation**: It creates a texture with `SDL_TEXTUREACCESS_STREAMING`.

Sources: [src/video/SDL_video.c:304-459](), [src/video/SDL_video.c:319-333]()

### Pixel Format Calculation

The size and pitch of the emulation buffer are calculated via `SDL_CalculateSurfaceSize`. This ensures proper 4-byte alignment for performance unless minimal pitch is requested.

```mermaid
graph TD
    Start["SDL_CalculateSurfaceSize"] --> IsYUV{"Is YUV?"}
    IsYUV -->|Yes| CalcYUV["SDL_CalculateYUVSize"]
    IsYUV -->|No| CalcRGB["SDL_CalculateRGBSize"]
    CalcRGB --> Align["4-byte Align Pitch"]
    Align --> OverflowCheck["Check size_t Overflow"]
    OverflowCheck --> End["Return Size/Pitch"]
```

Sources: [src/video/SDL_surface.c:67-95](), [src/video/SDL_surface.c:97-135]()

## The Blitting Pipeline

While framebuffer emulation handles window presentation, the content of the surface is often populated using `SDL_BlitSurface`. This triggers a complex software blitting pipeline.

### Blit Selection Logic

SDL selects an optimized blitter based on the source and destination formats:
- **SDL_blit_0.c**: Handles 1-8 bit indexed sources.
- **SDL_blit_1.c**: Handles 8-bit sources with palettes.
- **SDL_blit_A.c**: Handles alpha blending (SSE2/NEON/SVE2 optimized).
- **SDL_blit_N.c**: Handles color keying and general RGB conversions.
- **SDL_blit_slow.c**: The "One True Blitter" used as a fallback for unoptimized cases.

Sources: [src/SDL_internal.h:143-179](), [src/video/SDL_blit_slow.c:54-205]()

### SSE2 Optimization Example

For common formats like ARGB8888, the emulation layer benefits from SIMD-accelerated blits in `SDL_blit_A.c`.

```mermaid
sequenceDiagram
    participant B as SDL_BlitSurface
    participant S as SDL_CalculateBlit
    participant A as SDL_blit_A.c (SSE2)
    
    B->>S: Determine blit function
    S-->>B: Return Blit888to888SurfaceAlphaSSE2
    B->>A: Execute SIMD Blend
    Note right of A: _mm_loadu_si128 (4 pixels)<br/>_mm_unpacklo_epi8 (Expand to 16-bit)<br/>_mm_mullo_epi16 (Alpha Multiply)
```

Sources: [src/video/SDL_blit_A.c:176-210](), [src/video/SDL_blit.h:108-114]()

## Presentation and Updates

When the application calls `SDL_UpdateWindowSurface`, the following sequence occurs:

1. **Dirty Rect**: The system identifies the modified region of the surface.
2. **Texture Upload**: `SDL_UpdateTexture` is called to transfer the `SDL_Surface->pixels` buffer to the GPU.
3. **Render Copy**: The internal renderer performs a `SDL_RenderTexture` to draw the texture to the window backbuffer.
4. **Present**: `SDL_RenderPresent` is called to swap the buffers.

Sources: [src/video/SDL_video.c:489-519]()

## Summary of Key Functions

| Function | File | Description |
|----------|------|-------------|
| `SDL_CreateSurface` | [src/video/SDL_surface.c:195]() | Allocates a new CPU-side pixel buffer. |
| `SDL_CalculateSurfaceSize` | [src/video/SDL_surface.c:97]() | Computes memory requirements and alignment for pixels. |
| `SDL_CreateWindowTexture` | [src/video/SDL_video.c:304]() | Internal: Sets up the renderer and streaming texture for a window. |
| `SDL_UpdateWindowTexture` | [src/video/SDL_video.c:489]() | Internal: Uploads surface data to the GPU and presents it. |
| `SDL_Blit_Slow` | [src/video/SDL_blit_slow.c:54]() | Fallback software blitter for all format combinations. |

Sources: [src/video/SDL_surface.c](), [src/video/SDL_video.c](), [src/video/SDL_blit_slow.c]()

---

# Page: Graphics and Rendering

# Graphics and Rendering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- build-scripts/SDL_migration.cocci
- docs/README-migration.md
- include/SDL3/SDL_gpu.h
- include/SDL3/SDL_oldnames.h
- include/SDL3/SDL_render.h
- include/SDL3/SDL_video.h
- src/dynapi/SDL_dynapi.c
- src/dynapi/SDL_dynapi.sym
- src/dynapi/SDL_dynapi_overrides.h
- src/dynapi/SDL_dynapi_procs.h
- src/events/SDL_windowevents.c
- src/gpu/SDL_gpu.c
- src/gpu/SDL_sysgpu.h
- src/gpu/d3d12/SDL_gpu_d3d12.c
- src/gpu/metal/SDL_gpu_metal.m
- src/gpu/vulkan/SDL_gpu_vulkan.c
- src/render/SDL_render.c
- src/render/SDL_sysrender.h
- src/render/direct3d/SDL_render_d3d.c
- src/render/direct3d11/SDL_render_d3d11.c
- src/render/direct3d12/SDL_render_d3d12.c
- src/render/gpu/SDL_render_gpu.c
- src/render/metal/SDL_render_metal.m
- src/render/opengl/SDL_render_gl.c
- src/render/opengles2/SDL_render_gles2.c
- src/render/ps2/SDL_render_ps2.c
- src/render/psp/SDL_render_psp.c
- src/render/software/SDL_render_sw.c
- src/render/vitagxm/SDL_render_vita_gxm.c
- src/render/vulkan/SDL_render_vulkan.c
- src/video/SDL_sysvideo.h
- src/video/SDL_video.c
- test/testgpu_simple_clear.c
- test/testgpu_spinning_cube.c

</details>



SDL3 provides three complementary rendering systems for different use cases:

- **SDL_Renderer** ([include/SDL3/SDL_render.h:23-48]()): High-level 2D rendering with automatic batching and multi-backend support.
- **SDL_GPU** ([include/SDL3/SDL_gpu.h:27-153]()): Modern cross-platform graphics API for 3D rendering and compute workloads, styled after Metal, Vulkan, and Direct3D 12.
- **SDL_Surface** ([include/SDL3/SDL_surface.h:22-42]()): CPU-side pixel buffers for image manipulation and software rendering.

This page provides an overview of the three systems and how they relate. Detailed implementation documentation is available in sub-pages:
- [2D Rendering System (SDL_Renderer)](#3.1) — Document the SDL_Renderer API, its design philosophy, and command queue architecture for 2D drawing.
- [Modern GPU API (SDL_GPU)](#3.2) — Comprehensive guide to SDL_GPU: command buffers, render passes, pipelines, and explicit GPU control.
- [Surface and Pixel Manipulation](#3.3) — Cover SDL_Surface API, software image manipulation, and CPU-side pixel operations.
- [HDR and Colorspace Management](#3.4) — Cover HDR output properties, colorspace conversion, SDR white level, and HDR headroom.

## Rendering System Architecture

SDL's three rendering systems form a layered architecture. All rendering ultimately presents to an `SDL_Window` managed by the Video subsystem ([include/SDL3/SDL_video.h:25-47]()).

Diagram: SDL3 Rendering System Overview

```mermaid
graph TB
    subgraph Application["Application Layer"]
        App2D["2D Games / UI"]
        App3D["3D Engines / Advanced Graphics"]
        AppImage["Image Processing / Loading"]
    end
    
    subgraph PublicAPIs["SDL Public APIs"]
        RenderAPI["SDL_render.h<br/>SDL_CreateRenderer()<br/>SDL_RenderTexture()<br/>SDL_RenderPresent()"]
        GPUAPI["SDL_gpu.h<br/>SDL_CreateGPUDevice()<br/>SDL_BeginGPURenderPass()<br/>SDL_SubmitGPUCommandBuffer()"]
        SurfaceAPI["SDL_surface.h<br/>SDL_CreateSurface()<br/>SDL_BlitSurface()<br/>SDL_ConvertSurface()"]
    end
    
    subgraph Core["Core Implementation"]
        RenderCore["src/render/SDL_render.c<br/>Command queue system<br/>SDL_renderers list"]
        GPUCore["src/gpu/SDL_gpu.c<br/>Command buffer system"]
        SurfaceCore["src/video/SDL_surface.c<br/>Pixel manipulation<br/>Optimized blitters"]
    end
    
    subgraph VideoSystem["Video Subsystem"]
        Window["SDL_Window<br/>Display target"]
    end
    
    App2D --> RenderAPI
    App3D --> GPUAPI
    AppImage --> SurfaceAPI
    
    RenderAPI --> RenderCore
    GPUAPI --> GPUCore
    SurfaceAPI --> SurfaceCore
    
    RenderCore --> Window
    GPUCore --> Window
    SurfaceCore -.Upload to GPU.-> RenderCore
```

**Sources:**
- [include/SDL3/SDL_render.h:23-48]()
- [include/SDL3/SDL_gpu.h:27-153]()
- [include/SDL3/SDL_video.h:25-47]()
- [src/render/SDL_render.c:110-154]()

## SDL_Renderer Overview

`SDL_Renderer` provides simplified 2D rendering. It is designed to accelerate simple 2D operations like points, lines, rectangles, and textures ([include/SDL3/SDL_render.h:27-35]()). It uses a deferred command queue where draw calls are recorded and then flushed to the GPU backends ([src/render/SDL_render.c:23-30]()).

Diagram: SDL_Renderer Code Entities

```mermaid
graph LR
    subgraph "Public API"
        "SDL_CreateRenderer()"
        "SDL_RenderTexture()"
        "SDL_RenderGeometry()"
        "SDL_RenderPresent()"
    end
    
    subgraph "Internal Logic (src/render/SDL_render.c)"
        "SDL_Renderer"["struct SDL_Renderer"]
        "render_drivers"["static const SDL_RenderDriver* render_drivers[]"]
    end
    
    subgraph "Backends"
        "D3D12_RenderDriver"
        "VULKAN_RenderDriver"
        "METAL_RenderDriver"
        "SW_RenderDriver"
    end
    
    "SDL_CreateRenderer()" --> "SDL_Renderer"
    "SDL_Renderer" --> "render_drivers"
    "render_drivers" --> "D3D12_RenderDriver"
    "render_drivers" --> "VULKAN_RenderDriver"
    "render_drivers" --> "METAL_RenderDriver"
    "render_drivers" --> "SW_RenderDriver"
```

**Renderer Backends:**

| Backend | Driver Symbol | File |
|---------|---------------|------|
| Direct3D 12 | `D3D12_RenderDriver` | [src/render/direct3d12/SDL_render_d3d12.c]() |
| Direct3D 11 | `D3D11_RenderDriver` | [src/render/direct3d11/SDL_render_d3d11.c]() |
| Metal | `METAL_RenderDriver` | [src/render/metal/SDL_render_metal.m]() |
| Vulkan | `VULKAN_RenderDriver` | [src/render/vulkan/SDL_render_vulkan.c]() |
| GPU (API Wrapper) | `GPU_RenderDriver` | [src/render/gpu/SDL_render_gpu.c]() |
| Software | `SW_RenderDriver` | [src/render/software/SDL_render_sw.c]() |

For details, see [2D Rendering System (SDL_Renderer)](#3.1).

**Sources:**
- [include/SDL3/SDL_render.h:27-48]()
- [src/render/SDL_render.c:110-154]()

## SDL_GPU Overview

The `SDL_GPU` API offers a cross-platform way for apps to talk to modern graphics hardware with 3D graphics and compute support ([include/SDL3/SDL_gpu.h:27-29]()). It uses command buffers to collect instructions that are submitted to the GPU in batch ([include/SDL3/SDL_gpu.h:50-55]()).

Diagram: SDL_GPU Code Entities

```mermaid
graph TD
    subgraph "Resource Management"
        "SDL_CreateGPUDevice()"
        "SDL_CreateGPUBuffer()"
        "SDL_CreateGPUTexture()"
        "SDL_CreateGPUGraphicsPipeline()"
    end
    
    subgraph "Execution Flow"
        "SDL_AcquireGPUCommandBuffer()"
        "SDL_BeginGPURenderPass()"
        "SDL_SubmitGPUCommandBuffer()"
    end
    
    subgraph "Backends (src/gpu/)"
        "Vulkan_GPUBootstrap"["src/gpu/vulkan/SDL_gpu_vulkan.c"]
        "D3D12_GPUBootstrap"["src/gpu/d3d12/SDL_gpu_d3d12.c"]
        "Metal_GPUBootstrap"["src/gpu/metal/SDL_gpu_metal.m"]
    end
    
    "SDL_CreateGPUDevice()" --> "Vulkan_GPUBootstrap"
    "SDL_CreateGPUDevice()" --> "D3D12_GPUBootstrap"
    "SDL_CreateGPUDevice()" --> "Metal_GPUBootstrap"
```

**Key Concepts:**
- **Command Buffers**: Acquired via `SDL_AcquireGPUCommandBuffer()` ([include/SDL3/SDL_gpu.h:50]()).
- **Render Passes**: Begun with `SDL_BeginGPURenderPass()` to encode draw commands ([include/SDL3/SDL_gpu.h:62-65]()).
- **Pipelines**: Precalculated state objects created with `SDL_CreateGPUGraphicsPipeline()` ([include/SDL3/SDL_gpu.h:47-49]()).

For details, see [Modern GPU API (SDL_GPU)](#3.2).

**Sources:**
- [include/SDL3/SDL_gpu.h:27-153]()
- [src/gpu/vulkan/SDL_gpu_vulkan.c:1-50]()
- [src/gpu/d3d12/SDL_gpu_d3d12.c:1-123]()

## SDL_Surface Overview

`SDL_Surface` represents pixel data in system RAM ([include/SDL3/SDL_surface.h:138-150]()). It is primarily used for CPU-side manipulation and as a source for GPU textures via `SDL_CreateTextureFromSurface()` ([include/SDL3/SDL_render.h:112]()).

**Common Operations:**
- **Blitting**: Copying pixels between surfaces with `SDL_BlitSurface()` ([src/dynapi/SDL_dynapi_procs.h:85]()).
- **Scaling**: `SDL_BlitSurfaceScaled()` ([src/dynapi/SDL_dynapi_procs.h:87]()).
- **Conversion**: Changing pixel formats with `SDL_ConvertSurface()` ([src/dynapi/SDL_dynapi_procs.h:97]()).

For details, see [Surface and Pixel Manipulation](#3.3).

**Sources:**
- [include/SDL3/SDL_surface.h:138-150]()
- [src/dynapi/SDL_dynapi_procs.h:85-88]()

## System Comparison

| Feature | SDL_Renderer | SDL_GPU | SDL_Surface |
|---------|--------------|---------|-------------|
| **Location** | GPU | GPU | CPU RAM |
| **Complexity** | Low (2D simplified) | High (Explicit control) | Low (Direct access) |
| **3D Support** | No | Yes | No |
| **Compute** | No | Yes | No |
| **Threading** | Main thread only ([include/SDL3/SDL_render.h:46]()) | Parallel recording supported | Thread-safe |

**Sources:**
- [include/SDL3/SDL_render.h:46-47]()
- [include/SDL3/SDL_gpu.h:52-55]()
- [include/SDL3/SDL_surface.h:22-42]()

---

# Page: 2D Rendering System (SDL_Renderer)

# 2D Rendering System (SDL_Renderer)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- build-scripts/SDL_migration.cocci
- docs/README-migration.md
- include/SDL3/SDL_oldnames.h
- include/SDL3/SDL_render.h
- include/SDL3/SDL_video.h
- src/dynapi/SDL_dynapi.c
- src/dynapi/SDL_dynapi.sym
- src/dynapi/SDL_dynapi_overrides.h
- src/dynapi/SDL_dynapi_procs.h
- src/events/SDL_windowevents.c
- src/render/SDL_render.c
- src/render/SDL_sysrender.h
- src/render/direct3d/SDL_render_d3d.c
- src/render/direct3d11/SDL_render_d3d11.c
- src/render/direct3d12/SDL_render_d3d12.c
- src/render/gpu/SDL_render_gpu.c
- src/render/metal/SDL_render_metal.m
- src/render/opengl/SDL_render_gl.c
- src/render/opengles2/SDL_render_gles2.c
- src/render/ps2/SDL_render_ps2.c
- src/render/psp/SDL_render_psp.c
- src/render/software/SDL_render_sw.c
- src/render/vitagxm/SDL_render_vita_gxm.c
- src/render/vulkan/SDL_render_vulkan.c
- src/video/SDL_sysvideo.h
- src/video/SDL_video.c

</details>



## Purpose and Scope

The `SDL_Renderer` API provides a high-level 2D graphics abstraction layer designed for hardware-accelerated rendering. It supports drawing primitives (points, lines, rectangles), texture rendering, and 2D polygon rendering through a unified interface that works across multiple graphics backends [include/SDL3/SDL_render.h:25-44]().

`SDL_Renderer` uses a **command queue architecture** where drawing operations are recorded and batched for deferred execution, optimizing performance by minimizing state changes and driver overhead [src/render/SDL_render.c:23-25](). This is the standard rendering path in SDL3 for 2D games and applications.

For modern 3D graphics or explicit GPU control, see [Modern GPU API (SDL_GPU)](#3.2). For window and display management, see [Window and Display Management](#2.1).

**Sources:** [src/render/SDL_render.c:23-48](), [include/SDL3/SDL_render.h:22-48]()

---

## Core Architecture

The renderer system is organized into three primary layers: the public API layer, the command queue layer, and the backend driver layer. The public API accepts drawing commands which are recorded into a command queue, then later flushed to a platform-specific backend for execution [src/render/SDL_sysrender.h:200-350]().

### System Components

```mermaid
graph TB
    subgraph "Application Layer"
        App["Application Code"]
    end
    
    subgraph "Public API Layer"
        CreateRenderer["SDL_CreateRenderer()"]
        DrawAPI["Drawing Functions<br/>SDL_RenderClear()<br/>SDL_RenderTexture()<br/>SDL_RenderGeometry()"]
        PresentAPI["SDL_RenderPresent()"]
    end
    
    subgraph "Core Renderer (SDL_Renderer)"
        RendererStruct["SDL_Renderer struct"]
        CommandQueue["Command Queue<br/>SDL_RenderCommand list"]
        VertexAlloc["Vertex Data Allocator<br/>SDL_AllocateRenderVertices()"]
        TextureMgmt["Texture Management"]
    end
    
    subgraph "Backend Driver Interface"
        DriverTable["SDL_RenderDriver vtable<br/>RunCommandQueue()<br/>CreateTexture()<br/>etc."]
    end
    
    subgraph "Backend Implementations"
        D3D11["D3D11_RenderDriver"]
        D3D12["D3D12_RenderDriver"]
        Vulkan["VULKAN_RenderDriver"]
        Metal["METAL_RenderDriver"]
        OpenGL["GL_RenderDriver"]
        GLES2["GLES2_RenderDriver"]
        Software["SW_RenderDriver"]
        GPU["GPU_RenderDriver"]
    end
    
    subgraph "Video Subsystem"
        Window["SDL_Window"]
        VideoDevice["SDL_VideoDevice"]
    end
    
    App --> CreateRenderer
    App --> DrawAPI
    App --> PresentAPI
    
    CreateRenderer --> RendererStruct
    DrawAPI --> CommandQueue
    PresentAPI --> CommandQueue
    
    RendererStruct --> CommandQueue
    RendererStruct --> VertexAlloc
    RendererStruct --> TextureMgmt
    RendererStruct --> DriverTable
    
    DriverTable --> D3D11
    DriverTable --> D3D12
    DriverTable --> Vulkan
    DriverTable --> Metal
    DriverTable --> OpenGL
    DriverTable --> GLES2
    DriverTable --> Software
    DriverTable --> GPU
    
    RendererStruct --> Window
    Window --> VideoDevice
```

**Sources:** [src/render/SDL_render.c:110-154](), [src/render/SDL_sysrender.h:1-400]()

### SDL_Renderer Structure

The `SDL_Renderer` is the primary object that maintains renderer state, the command queue, and driver interface. It is defined internally in `SDL_sysrender.h` [src/render/SDL_sysrender.h:200-350]().

```mermaid
graph LR
    subgraph "SDL_Renderer_Object"
        Window["window: SDL_Window*"]
        Driver["RunCommandQueue: function ptr"]
        CmdQueue["render_commands: SDL_RenderCommand*"]
        CmdTail["render_commands_tail"]
        CmdPool["render_commands_pool"]
        VertexData["vertex_data: void*"]
        VertexUsed["vertex_data_used"]
        VertexAlloc["vertex_data_allocation"]
        Target["target: SDL_Texture*"]
        Viewport["viewport"]
        ClipRect["clip_rect"]
        Scale["scale"]
        ColorSpace["output_colorspace"]
        TextureFormats["texture_formats[]"]
    end
    
    CmdQueue --> CmdPool
    CmdTail --> CmdPool
```

**Sources:** [src/render/SDL_sysrender.h:200-350]()

---

## Renderer Creation and Backend Selection

Renderers are created with `SDL_CreateRenderer()` [src/render/SDL_render.c:920]() or `SDL_CreateRendererWithProperties()` [src/render/SDL_render.c:1050](), which selects an appropriate backend driver based on availability and user preference.

### Renderer Driver Selection

The `render_drivers[]` array contains all compiled-in backends, which are checked in priority order unless a specific driver name is requested [src/render/SDL_render.c:110-154]().

```mermaid
graph TB
    Create["SDL_CreateRenderer(window, name)"]
    Props["SDL_CreateRendererWithProperties(props)"]
    
    CheckName["Check driver name<br/>from parameter or<br/>SDL_HINT_RENDER_DRIVER"]
    
    DriverArray["render_drivers[] array<br/>(compile-time list)"]
    
    TryD3D11["Try D3D11_RenderDriver"]
    TryD3D12["Try D3D12_RenderDriver"]
    TryMetal["Try METAL_RenderDriver"]
    TryVulkan["Try VULKAN_RenderDriver"]
    TryGL["Try GL_RenderDriver"]
    TryGLES2["Try GLES2_RenderDriver"]
    TryGPU["Try GPU_RenderDriver"]
    TrySW["Try SW_RenderDriver"]
    
    DriverCreate["driver->CreateRenderer()"]
    InitRenderer["Initialize SDL_Renderer"]
    
    Create --> CheckName
    Props --> CheckName
    
    CheckName --> DriverArray
    
    DriverArray --> TryD3D11
    DriverArray --> TryD3D12
    DriverArray --> TryMetal
    DriverArray --> TryVulkan
    DriverArray --> TryGL
    DriverArray --> TryGLES2
    DriverArray --> TryGPU
    DriverArray --> TrySW
    
    TryD3D11 --> DriverCreate
    TryD3D12 --> DriverCreate
    TryMetal --> DriverCreate
    TryVulkan --> DriverCreate
    TryGL --> DriverCreate
    TryGLES2 --> DriverCreate
    TryGPU --> DriverCreate
    TrySW --> DriverCreate
    
    DriverCreate --> InitRenderer
```

**Sources:** [src/render/SDL_render.c:110-154](), [src/render/SDL_render.c:920-1050]()

### Renderer Properties

When creating a renderer with properties, the following keys are supported [include/SDL3/SDL_render.h:277-337]():

| Property | Type | Description |
|----------|------|-------------|
| `SDL_PROP_RENDERER_CREATE_NAME_STRING` | string | Driver name to use (e.g., "vulkan", "opengl") |
| `SDL_PROP_RENDERER_CREATE_WINDOW_POINTER` | `SDL_Window*` | Window to render to |
| `SDL_PROP_RENDERER_CREATE_SURFACE_POINTER` | `SDL_Surface*` | Surface for software renderer |
| `SDL_PROP_RENDERER_CREATE_OUTPUT_COLORSPACE_NUMBER` | `SDL_Colorspace` | Output colorspace |
| `SDL_PROP_RENDERER_CREATE_PRESENT_VSYNC_NUMBER` | int | VSync mode |

**Sources:** [include/SDL3/SDL_render.h:277-337]()

---

## Command Queue and Batching

`SDL_Renderer` uses a **deferred rendering model** where drawing operations are recorded as `SDL_RenderCommand` structures in a queue, then executed as a batch when `SDL_RenderPresent()` or `SDL_FlushRenderer()` is called [src/render/SDL_render.c:310-377]().

For details, see [Render Command Queue and Batching](#3.1.1).

**Sources:** [src/render/SDL_render.c:310-377](), [src/render/SDL_sysrender.h:66-79]()

---

## Render Backend Implementations

SDL supports a wide variety of backends to ensure hardware acceleration across all supported platforms [src/render/SDL_render.c:110-154]().

| Driver | API | Primary Platforms |
|--------|-----|-------------------|
| `D3D11_RenderDriver` | Direct3D 11 | Windows [src/render/direct3d11/SDL_render_d3d11.c:156]() |
| `D3D12_RenderDriver` | Direct3D 12 | Windows, Xbox [src/render/direct3d12/SDL_render_d3d12.c:179]() |
| `METAL_RenderDriver` | Metal | macOS, iOS |
| `VULKAN_RenderDriver` | Vulkan | Windows, Linux, Android [src/render/vulkan/SDL_render_vulkan.c:23]() |
| `GL_RenderDriver` | OpenGL | Desktop Platforms |
| `GLES2_RenderDriver` | OpenGL ES 2 | Mobile, Web (Emscripten) |
| `GPU_RenderDriver` | `SDL_GPU` | Modern Multi-platform [src/render/gpu/SDL_render_gpu.c:1]() |
| `SW_RenderDriver` | Software | Fallback (All) [src/render/software/SDL_render_sw.c:1]() |

For details, see [Render Backend Implementations](#3.1.2).

**Sources:** [src/render/SDL_render.c:110-154](), [src/render/vulkan/SDL_render_vulkan.c:1-120](), [src/render/direct3d12/SDL_render_d3d12.c:178-230]()

---

## Drawing Operations

`SDL_Renderer` supports several types of 2D drawing primitives, all of which are queued as commands.

### Drawing Primitives

```mermaid
graph TB
    subgraph "Point_Drawing"
        RenderPoint["SDL_RenderPoint()"]
        RenderPoints["SDL_RenderPoints()"]
        PointCmd["SDL_RENDERCMD_DRAW_POINTS"]
    end
    
    subgraph "Line_Drawing"
        RenderLine["SDL_RenderLine()"]
        RenderLines["SDL_RenderLines()"]
        LineCmd["SDL_RENDERCMD_DRAW_LINES"]
    end
    
    subgraph "Rectangle_Drawing"
        RenderRect["SDL_RenderRect()"]
        RenderFillRect["SDL_RenderFillRect()"]
        RectCmd["SDL_RENDERCMD_FILL_RECTS"]
    end
    
    subgraph "Texture_Drawing"
        RenderTexture["SDL_RenderTexture()"]
        RenderTextureRotated["SDL_RenderTextureRotated()"]
        CopyCmd["SDL_RENDERCMD_COPY"]
    end
    
    subgraph "Geometry_Drawing"
        RenderGeometry["SDL_RenderGeometry()"]
        GeomCmd["SDL_RENDERCMD_GEOMETRY"]
    end
    
    RenderPoint --> PointCmd
    RenderLine --> LineCmd
    RenderFillRect --> RectCmd
    RenderTexture --> CopyCmd
    RenderGeometry --> GeomCmd
```

**Sources:** [include/SDL3/SDL_render.h:1100-1400](), [src/render/SDL_render.c:3000-3500]()

---

## Texture Management

Textures are GPU-resident images that can be drawn or used as render targets. `SDL_Renderer` abstracts texture creation and management across backends [include/SDL3/SDL_render.h:155-167]().

### Texture Access Modes

- `SDL_TEXTUREACCESS_STATIC`: Changes rarely, not lockable [include/SDL3/SDL_render.h:103]().
- `SDL_TEXTUREACCESS_STREAMING`: Changes frequently, lockable for CPU access [include/SDL3/SDL_render.h:104]().
- `SDL_TEXTUREACCESS_TARGET`: Texture can be used as a render target via `SDL_SetRenderTarget()` [include/SDL3/SDL_render.h:105]().

**Sources:** [include/SDL3/SDL_render.h:101-106](), [src/render/SDL_render.c:2100-2300]()

---

## Logical Presentation and Scaling

`SDL_Renderer` supports logical presentation, allowing applications to render at a fixed resolution that is automatically scaled to the window size [include/SDL3/SDL_render.h:132-139]().

### Presentation Modes

- `SDL_LOGICAL_PRESENTATION_STRETCH`: Stretch to fill the window.
- `SDL_LOGICAL_PRESENTATION_LETTERBOX`: Fit content with black bars (maintaining aspect ratio).
- `SDL_LOGICAL_PRESENTATION_OVERSCAN`: Fill window by cropping content.
- `SDL_LOGICAL_PRESENTATION_INTEGER_SCALE`: Scale by integer multiples.

**Sources:** [include/SDL3/SDL_render.h:132-139](), [src/render/SDL_render.c:1600-1800]()

---

## Thread Safety

`SDL_Renderer` operations **must be called from the main thread** [include/SDL3/SDL_render.h:46-47](). The renderer is not thread-safe.

The typical pattern is:
- Initialize video and create renderer on the main thread.
- Process events and queue all drawing commands on the main thread.
- Call `SDL_RenderPresent()` to finish the frame on the main thread.

For multi-threaded rendering scenarios, use the [Modern GPU API (SDL_GPU)](#3.2).

**Sources:** [include/SDL3/SDL_render.h:46-47](), [src/render/SDL_render.c:52-69]()

---

# Page: Render Command Queue and Batching

# Render Command Queue and Batching

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- build-scripts/SDL_migration.cocci
- docs/README-migration.md
- include/SDL3/SDL_oldnames.h
- include/SDL3/SDL_render.h
- include/SDL3/SDL_video.h
- src/dynapi/SDL_dynapi.c
- src/dynapi/SDL_dynapi.sym
- src/dynapi/SDL_dynapi_overrides.h
- src/dynapi/SDL_dynapi_procs.h
- src/events/SDL_windowevents.c
- src/render/SDL_render.c
- src/render/SDL_sysrender.h
- src/video/SDL_sysvideo.h
- src/video/SDL_video.c

</details>



## Purpose and Scope

This document describes SDL's command queue and batching system for the 2D Renderer (`SDL_Renderer`). The command queue is a performance optimization that defers rendering operations by recording them into a command buffer, allowing multiple draw calls to be batched together before being submitted to the graphics backend. This reduces the number of state changes and improves rendering throughput.

This page covers the internal mechanisms of command allocation, vertex buffer management, queue flushing, and how backends process batched commands.

---

## Command Queue Architecture

The command queue is the central mechanism by which SDL's 2D renderer records and batches drawing operations. Instead of immediately executing each draw call, SDL builds a linked list of `SDL_RenderCommand` structures that are later processed by the backend's `RunCommandQueue` function.

### Command Queue Data Structures

```mermaid
graph TB
    subgraph "SDL_Renderer [src/render/SDL_sysrender.h]"
        RCQ["render_commands<br/>(SDL_RenderCommand*)"]
        RCQT["render_commands_tail<br/>(SDL_RenderCommand*)"]
        RCP["render_commands_pool<br/>(SDL_RenderCommand*)"]
        VD["vertex_data<br/>(void*)"]
        VDU["vertex_data_used<br/>(size_t)"]
        VDA["vertex_data_allocation<br/>(size_t)"]
        RCG["render_command_generation<br/>(Uint32)"]
    end
    
    subgraph "Command Queue (Active)"
        CMD1["SDL_RenderCommand<br/>command=CLEAR"]
        CMD2["SDL_RenderCommand<br/>command=DRAW_POINTS"]
        CMD3["SDL_RenderCommand<br/>command=COPY"]
        CMD4["SDL_RenderCommand<br/>command=GEOMETRY"]
    end
    
    subgraph "Command Pool (Reusable)"
        POOL1["SDL_RenderCommand"]
        POOL2["SDL_RenderCommand"]
        POOL3["SDL_RenderCommand"]
    end
    
    subgraph "Vertex Buffer"
        VBUF["Dynamically sized buffer<br/>containing vertex data<br/>for all commands"]
    end
    
    RCQ --> CMD1
    CMD1 --> CMD2
    CMD2 --> CMD3
    CMD3 --> CMD4
    RCQT --> CMD4
    
    RCP --> POOL1
    POOL1 --> POOL2
    POOL2 --> POOL3
    
    VD --> VBUF
    
    CMD2 -.- |"data.draw.first (offset)"| VBUF
    CMD3 -.- |"data.draw.first (offset)"| VBUF
    CMD4 -.- |"data.draw.first (offset)"| VBUF
```

**Sources:** [src/render/SDL_sysrender.h:222-346](), [src/render/SDL_render.c:157-160]()

The `SDL_Renderer` structure maintains several key fields for the command queue:

| Field | Type | Purpose |
|-------|------|---------|
| `render_commands` | `SDL_RenderCommand*` | Head of the active command queue linked list |
| `render_commands_tail` | `SDL_RenderCommand*` | Tail of the active command queue (for O(1) append) |
| `render_commands_pool` | `SDL_RenderCommand*` | Pool of freed commands available for reuse |
| `vertex_data` | `void*` | Dynamically allocated buffer storing vertex data |
| `vertex_data_used` | `size_t` | Number of bytes currently used in vertex buffer |
| `vertex_data_allocation` | `size_t` | Total size of vertex buffer allocation |
| `render_command_generation` | `Uint32` | Monotonically increasing generation counter |

---

## Command Types

SDL defines various command types to represent different rendering operations. Each command type carries different payload data appropriate for that operation.

### SDL_RenderCommandType Enumeration

```mermaid
graph LR
    subgraph "State Commands"
        NOOP["SDL_RENDERCMD_NO_OP"]
        VIEWPORT["SDL_RENDERCMD_SETVIEWPORT"]
        CLIPRECT["SDL_RENDERCMD_SETCLIPRECT"]
        DRAWCOLOR["SDL_RENDERCMD_SETDRAWCOLOR"]
    end
    
    subgraph "Drawing Commands"
        CLEAR["SDL_RENDERCMD_CLEAR"]
        POINTS["SDL_RENDERCMD_DRAW_POINTS"]
        LINES["SDL_RENDERCMD_DRAW_LINES"]
        RECTS["SDL_RENDERCMD_FILL_RECTS"]
        COPY["SDL_RENDERCMD_COPY"]
        COPYEX["SDL_RENDERCMD_COPY_EX"]
        GEOMETRY["SDL_RENDERCMD_GEOMETRY"]
    end
    
    NOOP -.->|"skip"| VIEWPORT
    VIEWPORT -.->|"state"| CLIPRECT
    CLIPRECT -.->|"state"| DRAWCOLOR
    DRAWCOLOR -.->|"state"| CLEAR
    CLEAR -.->|"draw"| POINTS
    POINTS -.->|"draw"| LINES
    LINES -.->|"draw"| RECTS
    RECTS -.->|"draw"| COPY
    COPY -.->|"draw"| COPYEX
    COPYEX -.->|"draw"| GEOMETRY
```

**Sources:** [src/render/SDL_sysrender.h:155-168]()

### SDL_RenderCommand Structure

The `SDL_RenderCommand` structure ([src/render/SDL_sysrender.h:170-206]()) contains a discriminated union. The `draw` sub-union is shared by all draw commands and includes metadata such as texture references and blending modes.

| Command Type | Data Union | Key Fields Used |
|---|---|---|
| `SDL_RENDERCMD_NO_OP` | — | No payload; skipped by backends |
| `SDL_RENDERCMD_SETVIEWPORT` | `data.viewport` | `first`, `rect` |
| `SDL_RENDERCMD_SETCLIPRECT` | `data.cliprect` | `enabled`, `rect` |
| `SDL_RENDERCMD_SETDRAWCOLOR` | `data.color` | `first`, `color_scale`, `color` |
| `SDL_RENDERCMD_CLEAR` | `data.color` | `color_scale`, `color` |
| `SDL_RENDERCMD_DRAW_POINTS` | `data.draw` | `first`, `count`, `color`, `blend` |
| `SDL_RENDERCMD_DRAW_LINES` | `data.draw` | `first`, `count`, `color`, `blend` |
| `SDL_RENDERCMD_FILL_RECTS` | `data.draw` | `first`, `count`, `color`, `blend` |
| `SDL_RENDERCMD_COPY` | `data.draw` | `first`, `count`, `texture`, `texture_scale_mode` |
| `SDL_RENDERCMD_COPY_EX` | `data.draw` | `first`, `count`, `texture`, `texture_scale_mode` |
| `SDL_RENDERCMD_GEOMETRY` | `data.draw` | `first`, `count`, `texture`, `gpu_render_state` |

**Sources:** [src/render/SDL_sysrender.h:170-206]()

---

## Command Allocation and Pooling

SDL uses a pooling mechanism to avoid repeated allocation and deallocation of command structures. Commands are allocated from a pool when available, and returned to the pool after flushing.

### Command Allocation Flow

```mermaid
graph TB
    START["AllocateRenderCommand() [src/render/SDL_render.c]"]
    CHECK_POOL{"render_commands_pool<br/>!= NULL?"}
    REUSE["Reuse command from pool<br/>result = pool head<br/>pool = result->next"]
    ALLOC["Allocate new command<br/>SDL_calloc(1, sizeof)"]
    CHECK_ALLOC{"Allocation<br/>successful?"}
    APPEND["Append to command queue<br/>tail->next = result<br/>tail = result"]
    RETURN["Return command pointer"]
    FAIL["Return NULL"]
    
    START --> CHECK_POOL
    CHECK_POOL -->|Yes| REUSE
    CHECK_POOL -->|No| ALLOC
    REUSE --> APPEND
    ALLOC --> CHECK_ALLOC
    CHECK_ALLOC -->|Yes| APPEND
    CHECK_ALLOC -->|No| FAIL
    APPEND --> RETURN
```

**Sources:** [src/render/SDL_render.c:412-436]() (estimated based on standard renderer implementation)

### Command Pool Recycling

When the command queue is flushed, all commands are moved to the pool for reuse:

```mermaid
graph LR
    subgraph "Before Flush"
        Q1["Active Queue<br/>cmd1→cmd2→cmd3"]
        P1["Pool<br/>pool1→pool2"]
    end
    
    subgraph "After Flush"
        Q2["Active Queue<br/>NULL"]
        P2["Pool<br/>cmd1→cmd2→cmd3→pool1→pool2"]
    end
    
    Q1 -.->|"FlushRenderCommands()"| Q2
    P1 -.->|"tail->next = pool"| P2
```

**Sources:** [src/render/SDL_render.c:326-330]() (estimated based on standard renderer implementation)

---

## Vertex Data Management

Vertex data for drawing commands is stored in a separate dynamically allocated buffer. Commands reference offsets into this buffer rather than storing vertex data directly.

### Vertex Buffer Allocation

The vertex buffer uses an exponential growth strategy. When more space is needed, the buffer doubles in size. Alignment requirements are handled by calculating an aligned offset.

| Component | Description |
|-----------|-------------|
| **Offset** | Commands store `data.draw.first` as byte offset into vertex buffer |
| **Count** | Commands store `data.draw.count` as number of vertices/primitives |
| **Alignment** | Vertices are aligned to specified boundaries |
| **Format** | Vertex format is backend-specific |
| **`SDL_VertexSolid`** | Common type for solid color draws: `SDL_FPoint position` + `SDL_FColor color` |

`SDL_VertexSolid` is defined at [src/render/SDL_sysrender.h:208-212]() and is used by backends for non-textured primitives.

**Sources:** [src/render/SDL_sysrender.h:208-212]()

---

## Command Queuing Operations

Drawing operations queue commands using a consistent pattern: prepare state, allocate command, have backend populate vertex data.

### Command Queuing Pattern

```mermaid
sequenceDiagram
    participant App as Application
    participant API as SDL_RenderAPI [src/render/SDL_render.c]
    participant State as State Management
    participant Backend as Backend QueueXXX
    participant Verts as Vertex Buffer
    
    App->>API: SDL_RenderGeometry()
    
    API->>State: Queue state changes (Color, Viewport, Clip)
    
    API->>Backend: renderer->QueueGeometry()
    Backend->>Verts: SDL_AllocateRenderVertices()
    Verts-->>Backend: vertex_ptr, offset
    Backend->>Backend: Populate vertex data
    Backend->>Backend: Set cmd->data.draw.first = offset
    Backend->>Backend: Set cmd->data.draw.count = num
    Backend-->>API: true
    
    API-->>App: true
```

**Sources:** [src/render/SDL_sysrender.h:228-246]()

---

## Queue Flushing

The command queue is flushed (executed) at specific trigger points. Flushing transfers the batched commands to the backend for execution and resets the queue for new commands.

### Flush Trigger Points

The command queue must be flushed before any operation that would invalidate the deferred state:

1. **`SDL_RenderPresent`**: Presenting the frame to the display.
2. **`SDL_RenderReadPixels`**: Reading back pixel data from the render target.
3. **Texture Modification**: Calling `SDL_UpdateTexture` or `SDL_LockTexture` on a texture referenced in the queue.
4. **Target Change**: Changing the render target with `SDL_SetRenderTarget`.

### Resource Dependency Tracking

`SDL_Texture` and `SDL_TexturePalette` carry a `last_command_generation` field to track whether they are referenced by commands in the current (unflushed) queue.

| Resource Type | Field |
|---|---|
| `SDL_Texture` | `last_command_generation` [src/render/SDL_sysrender.h:115]() |
| `SDL_TexturePalette` | `last_command_generation` [src/render/SDL_sysrender.h:78]() |
| `SDL_GPURenderState` | `last_command_generation` [src/render/SDL_sysrender.h:138]() |

**Sources:** [src/render/SDL_sysrender.h:74-153]()

---

## Backend Command Processing

Backends implement the `RunCommandQueue` function to process the entire queue of batched commands. This is where actual graphics API calls are made.

### RunCommandQueue Flow

```mermaid
graph TB
    START["RunCommandQueue<br/>(commands, vertices, vertsize)"]
    ITERATE["Iterate command list<br/>cmd = commands"]
    CHECK_NULL{"cmd != NULL?"}
    SWITCH["Switch on cmd->command"]
    
    subgraph "Command Handlers [Backend-specific]"
        VIEWPORT["SETVIEWPORT:<br/>Set backend viewport"]
        CLIPRECT["SETCLIPRECT:<br/>Set backend scissor"]
        DRAWCOLOR["SETDRAWCOLOR:<br/>Update shader uniforms"]
        CLEAR["CLEAR:<br/>Clear render target"]
        POINTS["DRAW_POINTS:<br/>Draw point primitives"]
        GEOMETRY["GEOMETRY:<br/>Arbitrary geometry"]
    end
    
    NEXT["cmd = cmd->next"]
    DONE["Return true"]
    
    START --> ITERATE
    ITERATE --> CHECK_NULL
    CHECK_NULL -->|Yes| SWITCH
    CHECK_NULL -->|No| DONE
    
    SWITCH --> VIEWPORT
    SWITCH --> CLIPRECT
    SWITCH --> DRAWCOLOR
    SWITCH --> CLEAR
    SWITCH --> POINTS
    SWITCH --> GEOMETRY
    
    VIEWPORT --> NEXT
    CLIPRECT --> NEXT
    DRAWCOLOR --> NEXT
    CLEAR --> NEXT
    POINTS --> NEXT
    GEOMETRY --> NEXT
    
    NEXT --> CHECK_NULL
```

**Sources:** [src/render/SDL_sysrender.h:236]()

### Backend Integration Points

Backends must implement several functions to integrate with the command queue system:

| Function | Purpose |
|---|---|
| `QueueSetViewport` | Queue viewport state [src/render/SDL_sysrender.h:228]() |
| `QueueSetDrawColor` | Queue draw color state [src/render/SDL_sysrender.h:229]() |
| `QueueDrawPoints` | Queue point primitives [src/render/SDL_sysrender.h:230]() |
| `QueueDrawLines` | Queue line primitives [src/render/SDL_sysrender.h:231]() |
| `QueueFillRects` | Queue filled rectangles [src/render/SDL_sysrender.h:232]() |
| `QueueCopy` | Queue textured copy [src/render/SDL_sysrender.h:233]() |
| `QueueCopyEx` | Queue rotated copy [src/render/SDL_sysrender.h:234]() |
| `QueueGeometry` | Queue arbitrary geometry [src/render/SDL_sysrender.h:235]() |
| `RunCommandQueue` | Execute entire command queue [src/render/SDL_sysrender.h:236]() |

**Sources:** [src/render/SDL_sysrender.h:222-246]()

---

# Page: Render Backend Implementations

# Render Backend Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/README-ngage.md
- src/audio/ngage/SDL_ngageaudio.c
- src/audio/ngage/SDL_ngageaudio.cpp
- src/audio/ngage/SDL_ngageaudio.h
- src/audio/ngage/SDL_ngageaudio.hpp
- src/main/ngage/SDL_sysmain_main.cpp
- src/render/direct3d/SDL_render_d3d.c
- src/render/direct3d11/D3D11_PixelShader_Common.hlsli
- src/render/direct3d11/SDL_render_d3d11.c
- src/render/direct3d12/D3D12_PixelShader_Common.hlsli
- src/render/direct3d12/SDL_render_d3d12.c
- src/render/gpu/SDL_render_gpu.c
- src/render/metal/SDL_render_metal.m
- src/render/ngage/SDL_render_ngage.c
- src/render/ngage/SDL_render_ngage.cpp
- src/render/ngage/SDL_render_ngage_c.h
- src/render/ngage/SDL_render_ngage_c.hpp
- src/render/ngage/SDL_render_ops.cpp
- src/render/ngage/SDL_render_ops.hpp
- src/render/opengl/SDL_render_gl.c
- src/render/opengles2/SDL_render_gles2.c
- src/render/ps2/SDL_render_ps2.c
- src/render/psp/SDL_render_psp.c
- src/render/software/SDL_render_sw.c
- src/render/vitagxm/SDL_render_vita_gxm.c
- src/render/vulkan/SDL_render_vulkan.c
- src/render/vulkan/SDL_shaders_vulkan.c
- src/render/vulkan/SDL_shaders_vulkan.h
- src/render/vulkan/VULKAN_PixelShader_Advanced.h
- src/render/vulkan/VULKAN_PixelShader_Advanced_YUV.h
- src/render/vulkan/VULKAN_PixelShader_Colors.h
- src/render/vulkan/VULKAN_PixelShader_Common.hlsli
- src/render/vulkan/VULKAN_PixelShader_Textures.h
- src/render/vulkan/VULKAN_VertexShader.h
- src/render/vulkan/compile_shaders.bat
- src/video/ngage/SDL_ngagevideo.c

</details>



This page documents the various backend implementations available for `SDL_Renderer` and their architecture. For information about the render command queue system that feeds these backends, see [Render Command Queue and Batching](#3.1.1). For the modern explicit GPU API, see [Modern GPU API (SDL_GPU)](#3.2).

SDL's 2D renderer supports multiple graphics API backends including Direct3D 9/11/12, OpenGL, OpenGL ES2, Vulkan, Metal, a GPU backend built on SDL_GPU, a software rasterizer, and platform-specific backends for game consoles. Each backend implements the same interface defined by `SDL_RenderDriver` but uses different underlying graphics APIs and optimization strategies.

## Backend Architecture

### Driver Registration and Selection

All render backends are registered in the static `render_drivers[]` array at compile time based on platform and configuration. The `SDL_CreateRenderer()` function iterates through this array to select an appropriate backend.

**Driver Selection Flow**

```mermaid
graph TB
    App["SDL_CreateRenderer()"]
    NameCheck["Check 'name' parameter"]
    Priority["for (i = 0; i < SDL_arraysize(render_drivers); ++i)"]
    CreateDevice["driver->CreateRenderer(renderer, window, props)"]
    Success["return renderer"]
    
    App --> NameCheck
    NameCheck -->|"name != NULL"| FindDriver["Find matching driver by name"]
    NameCheck -->|"name == NULL"| Priority
    FindDriver --> CreateDevice
    Priority --> CreateDevice
    CreateDevice -->|"CreateRenderer() returns true"| Success
    CreateDevice -->|"returns false"| Priority
    
    subgraph "render_drivers[] Priority Order"
        D3D11["render_drivers[0]<br/>D3D11_RenderDriver"]
        D3D12["render_drivers[1]<br/>D3D12_RenderDriver"]
        D3D9["render_drivers[2]<br/>D3D_RenderDriver"]
        Metal["render_drivers[3]<br/>METAL_RenderDriver"]
        GL["render_drivers[4]<br/>GL_RenderDriver"]
        GLES2["render_drivers[5]<br/>GLES2_RenderDriver"]
        Vulkan["render_drivers[6]<br/>VULKAN_RenderDriver"]
        GPU["render_drivers[7]<br/>GPU_RenderDriver"]
        SW["render_drivers[8]<br/>SW_RenderDriver"]
        
        D3D11 --> D3D12
        D3D12 --> D3D9
        D3D9 --> Metal
        Metal --> GL
        GL --> GLES2
        GLES2 --> Vulkan
        Vulkan --> GPU
        GPU --> SW
    end
```

The actual drivers included in `render_drivers[]` depend on compile-time configuration:
- Windows typically includes: D3D11, D3D12, D3D9, GL, GLES2, Vulkan, GPU, SW
- macOS/iOS includes: Metal, GL, GPU, SW
- Linux includes: GL, GLES2, Vulkan, GPU, SW

**Sources:** `render_drivers` registration is managed in `src/render/SDL_render.c`.

### SDL_RenderDriver Interface

Each backend provides an `SDL_RenderDriver` structure containing:
- `CreateRenderer`: Function pointer to backend's initialization function.
- `name`: String identifier for the backend (e.g., "direct3d12", "vulkan").

The `CreateRenderer` function allocates and populates an `SDL_Renderer` structure with function pointers for all rendering operations.

**Backend Interface Structure**

```mermaid
classDiagram
    class SDL_RenderDriver {
        +bool (*CreateRenderer)(SDL_Renderer*, SDL_Window*, SDL_PropertiesID)
        +const char *name
    }
    
    class SDL_Renderer {
        +void (*WindowEvent)(...)
        +bool (*GetOutputSize)(...)
        +bool (*SupportsBlendMode)(...)
        +bool (*CreateTexture)(...)
        +bool (*UpdateTexture)(...)
        +bool (*LockTexture)(...)
        +void (*UnlockTexture)(...)
        +bool (*SetRenderTarget)(...)
        +bool (*QueueSetViewport)(...)
        +bool (*QueueSetDrawColor)(...)
        +bool (*QueueDrawPoints)(...)
        +bool (*QueueDrawLines)(...)
        +bool (*QueueFillRects)(...)
        +bool (*QueueCopy)(...)
        +bool (*QueueCopyEx)(...)
        +bool (*QueueGeometry)(...)
        +bool (*RunCommandQueue)(...)
        +SDL_Surface* (*RenderReadPixels)(...)
        +bool (*RenderPresent)(...)
        +void (*DestroyTexture)(...)
        +void (*DestroyRenderer)(...)
        +bool (*SetVSync)(...)
        +void* internal
    }
    
    class D3D12_RenderData {
        +ID3D12Device1 *d3dDevice
        +ID3D12CommandQueue *commandQueue
        +ID3D12GraphicsCommandList2 *commandList
        +IDXGISwapChain4 *swapChain
        +ID3D12RootSignature *rootSignatures[NUM_ROOTSIGS]
        +D3D12_PipelineState *pipelineStates
        +int pipelineStateCount
        +D3D12_VertexBuffer vertexBuffers[SDL_D3D12_NUM_VERTEX_BUFFERS]
        +int currentVertexBuffer
    }
    
    class VULKAN_RenderData {
        +VkDevice device
        +VkPhysicalDevice physicalDevice
        +VkCommandBuffer currentCommandBuffer
        +VkSwapchainKHR swapchain
        +VULKAN_PipelineState *pipelineStates
        +int pipelineStateCount
        +VULKAN_Buffer vertexBuffers[SDL_VULKAN_NUM_VERTEX_BUFFERS]
        +int currentVertexBuffer
    }
    
    class GPU_RenderData {
        +SDL_GPUDevice *device
        +GPU_Shaders shaders
        +GPU_PipelineCache pipeline_cache
        +SDL_GPUTransferBuffer *transfer_buf
        +SDL_GPUBuffer *buffer
        +SDL_GPUSampler *samplers[RENDER_SAMPLER_COUNT]
    }
    
    SDL_RenderDriver --> SDL_Renderer : "CreateRenderer() allocates"
    SDL_Renderer --> D3D12_RenderData : "internal pointer"
    SDL_Renderer --> VULKAN_RenderData : "internal pointer"
    SDL_Renderer --> GPU_RenderData : "internal pointer"
```

**Sources:** [src/render/direct3d12/SDL_render_d3d12.c:179-259](), [src/render/vulkan/SDL_render_vulkan.c:290-391](), [src/render/gpu/SDL_render_gpu.c:86-127]()

## Common Backend Patterns

### Vertex Data Structures

Most hardware backends use similar vertex structures for batching geometry. The common pattern includes position, texture coordinates, and color:

| Backend | Vertex Structure | Members |
|---------|-----------------|---------|
| D3D12 | `D3D12_VertexPositionColor` | `pos`, `tex`, `color` [src/render/direct3d12/SDL_render_d3d12.c:99-105]() |
| D3D11 | `D3D11_VertexPositionColor` | `pos`, `tex`, `color` [src/render/direct3d11/SDL_render_d3d11.c:104-110]() |
| Vulkan | `VULKAN_VertexPositionColor` | `pos`, `tex`, `color` [src/render/vulkan/SDL_render_vulkan.c:216-221]() |
| PSP | `VertTCV` | `u`, `v`, `col`, `x`, `y`, `z` [src/render/psp/SDL_render_psp.c:140-143]() |

### Shader Constants and Uniforms

Backends use constant buffers or uniform buffers to pass per-draw parameters to shaders.

```mermaid
graph LR
    subgraph "Vertex Shader Constants"
        VS_MVP["Model-View-Projection Matrix"]
    end
    
    subgraph "Pixel/Fragment Shader Constants"
        PS_ColorScale["color_scale"]
        PS_TextureType["texture_type"]
        PS_InputType["input_type"]
        PS_Tonemap["tonemap_method/factors"]
        PS_SDR["sdr_white_point"]
        PS_Texel["texel/texture dimensions"]
        PS_YCbCr["YCbCr_matrix"]
    end
    
    VS_MVP --> Vertex["Vertex Shader"]
    PS_ColorScale --> Pixel["Pixel/Fragment Shader"]
```

**Sources:** [src/render/direct3d12/SDL_render_d3d12.c:79-97](), [src/render/direct3d11/SDL_render_d3d11.c:78-96](), [src/render/gpu/SDL_render_gpu.c:44-62]()

## Modern Hardware Backends

### Direct3D 12 Backend

The D3D12 backend uses explicit command lists and synchronization.
- **Data Structure**: `D3D12_RenderData` manages `ID3D12Device1`, `ID3D12CommandQueue`, and `ID3D12GraphicsCommandList2` [src/render/direct3d12/SDL_render_d3d12.c:179-259]().
- **Pipeline States**: Caches `ID3D12PipelineState` objects in `D3D12_PipelineState` structures [src/render/direct3d12/SDL_render_d3d12.c:153-161]().
- **Resource Management**: Uses a pool allocator `D3D12_SRVPoolNode` to reuse Shader Resource View (SRV) heap indices [src/render/direct3d12/SDL_render_d3d12.c:171-177]().

### Direct3D 11 Backend

The D3D11 backend provides a stable hardware path for Windows platforms.
- **Data Structure**: `D3D11_RenderData` tracks the `ID3D11Device1` and `ID3D11DeviceContext1` [src/render/direct3d11/SDL_render_d3d11.c:156-209]().
- **State Caching**: Tracks `currentShader`, `currentBlendState`, and `currentRenderTargetView` to minimize redundant API calls [src/render/direct3d11/SDL_render_d3d11.c:190-209]().

### Vulkan Backend

The Vulkan backend provides high-performance cross-platform rendering.
- **Command Buffers**: Manages a command pool and command buffers via `VULKAN_RenderData` [src/render/vulkan/SDL_render_vulkan.c:303-313]().
- **Validation**: Integrates Khronos validation layers when `SDL_HINT_RENDER_VULKAN_DEBUG` is enabled [src/render/vulkan/SDL_render_vulkan.c:32-47]().
- **Vertex Buffers**: Uses a circular pool of `SDL_VULKAN_NUM_VERTEX_BUFFERS` (256) to handle batching [src/render/vulkan/SDL_render_vulkan.c:26]().

### Metal Backend

The Metal backend is the primary hardware path for Apple platforms (macOS, iOS, tvOS, visionOS).
- **Data Management**: Implemented via `SDL3METAL_RenderData` Objective-C class [src/render/metal/SDL_render_metal.m:129-148]().
- **Pipeline Caching**: Uses `METAL_ShaderPipelines` to cache `MTLRenderPipelineState` objects based on fragment function and render target format [src/render/metal/SDL_render_metal.m:107-127]().
- **Texture Handling**: `SDL3METAL_TextureData` manages `id<MTLTexture>` for main textures and YUV/NV12 planes [src/render/metal/SDL_render_metal.m:161-174]().

### GPU Backend

The GPU backend wraps the `SDL_GPU` subsystem.
- **State Management**: `GPU_RenderData` tracks `SDL_GPURenderPass`, `SDL_GPUCommandBuffer`, and `SDL_GPUViewport` [src/render/gpu/SDL_render_gpu.c:107-124]().
- **Shaders**: Uses `GPU_Shaders` and a `GPU_PipelineCache` to manage graphics pipelines [src/render/gpu/SDL_render_gpu.c:90-91]().

## Legacy and Software Backends

### OpenGL / GLES2 Backends
- **OpenGL**: Uses `GL_RenderData` to manage the `SDL_GLContext` and a `GL_DrawStateCache` [src/render/opengl/SDL_render_gl.c:93-132]().
- **GLES2**: Specifically optimized for mobile/web; on Emscripten, it uses Vertex Buffer Objects (VBOs) [src/render/opengles2/SDL_render_gles2.c:36-40]().

### Software Backend
- **Target**: Renders directly to an `SDL_Surface` using CPU-side blitting and drawing [src/render/software/SDL_render_sw.c:51-53]().
- **Activation**: `SW_ActivateRenderer` retrieves the window surface via `SDL_GetWindowSurface` if needed [src/render/software/SDL_render_sw.c:55-70]().

## Console and Specialized Backends

### PSP (PlayStation Portable)
- **Architecture**: Based on the GU (Graphics Utility) library.
- **Memory**: Tracks textures in VRAM and handles "hot-list" spilling to system memory via `PSP_TextureData` [src/render/psp/SDL_render_psp.c:56-70]().
- **Sync**: Uses VBlank callbacks `psp_on_vblank` for synchronization [src/render/psp/SDL_render_psp.c:202-207]().

### PS2 (PlayStation 2)
- **Architecture**: Uses `gsKit` and `dmaKit` for the Emotion Engine and Graphics Synthesizer [src/render/ps2/SDL_render_ps2.c:27-31]().
- **Buffers**: Implements double buffering with `gsKit_flip` and synchronization with `gsKit_sync` [src/render/ps2/SDL_render_ps2.c:72-94]().

### Vita (PlayStation Vita)
- **Architecture**: Uses the GXM API.
- **Rendering**: Uses `sceGxmBeginScene` to start frame processing on either the backbuffer or a texture render target [src/render/vitagxm/SDL_render_vita_gxm.c:152-174]().

**Sources:**
- D3D12: [src/render/direct3d12/SDL_render_d3d12.c]()
- D3D11: [src/render/direct3d11/SDL_render_d3d11.c]()
- Vulkan: [src/render/vulkan/SDL_render_vulkan.c]()
- Metal: [src/render/metal/SDL_render_metal.m]()
- GPU: [src/render/gpu/SDL_render_gpu.c]()
- OpenGL: [src/render/opengl/SDL_render_gl.c]()
- GLES2: [src/render/opengles2/SDL_render_gles2.c]()
- Software: [src/render/software/SDL_render_sw.c]()
- PSP: [src/render/psp/SDL_render_psp.c]()
- PS2: [src/render/ps2/SDL_render_ps2.c]()
- Vita: [src/render/vitagxm/SDL_render_vita_gxm.c]()

---

# Page: Modern GPU API (SDL_GPU)

# Modern GPU API (SDL_GPU)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- include/SDL3/SDL_gpu.h
- src/gpu/SDL_gpu.c
- src/gpu/SDL_sysgpu.h
- src/gpu/d3d12/SDL_gpu_d3d12.c
- src/gpu/metal/SDL_gpu_metal.m
- src/gpu/vulkan/SDL_gpu_vulkan.c
- test/testgpu_simple_clear.c
- test/testgpu_spinning_cube.c

</details>



## Purpose and Scope

SDL_GPU is a modern, explicit graphics API that provides cross-platform access to GPU hardware for 3D rendering and compute operations. It follows the design philosophy of modern APIs like Vulkan, Direct3D 12, and Metal, offering explicit control over GPU resources, command buffer submission, and synchronization [include/SDL3/SDL_gpu.h:24-29]().

This page covers the high-level architecture and core concepts of SDL_GPU. For details on resource management (buffers, textures, samplers), see [GPU Resource Management](#3.2.1). For pipeline and shader specifics, see [GPU Pipeline and Shader System](#3.2.2). For backend implementation details, see [GPU Backend Implementations](#3.2.3). For the simpler 2D rendering system, see [2D Rendering System (SDL_Renderer)](#3.1).

Sources: [include/SDL3/SDL_gpu.h:24-153]()

## Relationship to SDL_Renderer

SDL_GPU and SDL_Renderer serve different use cases:

| Feature | SDL_Renderer (2D) | SDL_GPU (Modern 3D) |
|---------|------------------|---------------------|
| **Complexity** | Simple, immediate-mode API | Explicit, command buffer-based |
| **Use Case** | 2D games, UI, sprites | 3D graphics, compute, advanced 2D |
| **Control** | High-level, automatic batching | Low-level, manual control |
| **Performance** | Good for 2D | Optimal for complex scenes |
| **Learning Curve** | Easy | Moderate to steep |

SDL_Renderer is recommended for 2D applications where simplicity is valued [include/SDL3/SDL_gpu.h:139-143](). Notably, `SDL_Renderer` can be created to use an existing `SDL_GPUDevice` via `SDL_CreateGPURenderer()` [test/testgpu_spinning_cube.c:168-172]().

Sources: [include/SDL3/SDL_gpu.h:138-143](), [test/testgpu_spinning_cube.c:168-172]()

## Core Architecture and Components

The architecture follows a hierarchical structure where the device is the top-level object, command buffers batch operations, and passes group related commands.

Title: SDL_GPU Architecture: API Flow and Core Objects
```mermaid
graph TB
    App["Application Code"]
    
    subgraph "SDL_GPU Public API"
        CreateDevice["SDL_CreateGPUDevice()"]
        AcquireCmdBuf["SDL_AcquireGPUCommandBuffer()"]
        BeginRender["SDL_BeginGPURenderPass()"]
        BeginCompute["SDL_BeginGPUComputePass()"]
        BeginCopy["SDL_BeginGPUCopyPass()"]
        Submit["SDL_SubmitGPUCommandBuffer()"]
    end
    
    subgraph "Core Objects"
        Device["SDL_GPUDevice"]
        CmdBuffer["SDL_GPUCommandBuffer"]
        RenderPass["SDL_GPURenderPass"]
        ComputePass["SDL_GPUComputePass"]
        CopyPass["SDL_GPUCopyPass"]
    end
    
    subgraph "Resources"
        Buffer["SDL_GPUBuffer"]
        Texture["SDL_GPUTexture"]
        Sampler["SDL_GPUSampler"]
        Shader["SDL_GPUShader"]
        GraphicsPipeline["SDL_GPUGraphicsPipeline"]
        ComputePipeline["SDL_GPUComputePipeline"]
    end
    
    subgraph "Internal Headers"
        CBHeader["CommandBufferCommonHeader"]
        RPStruct["RenderPass struct"]
        CPStruct["ComputePass struct"]
    end
    
    App --> CreateDevice
    CreateDevice --> Device
    Device --> AcquireCmdBuf
    AcquireCmdBuf --> CmdBuffer
    
    CmdBuffer --> BeginRender
    CmdBuffer --> BeginCompute
    CmdBuffer --> BeginCopy
    
    BeginRender --> RenderPass
    BeginCompute --> ComputePass
    BeginCopy --> CopyPass
    
    CmdBuffer -.-> CBHeader
    RenderPass -.-> RPStruct
    ComputePass -.-> CPStruct
    
    Device --> Buffer
    Device --> Texture
    Device --> Sampler
    Device --> Shader
    Device --> GraphicsPipeline
    Device --> ComputePipeline
```

Sources: [include/SDL3/SDL_gpu.h:406-598](), [src/gpu/SDL_sysgpu.h:46-97]()

## Device Creation and Backend Selection

The `SDL_GPUDevice` represents the GPU context and is created through `SDL_CreateGPUDevice()` [include/SDL3/SDL_gpu.h:33](). The backend is selected based on available shader formats and platform support [include/SDL3/SDL_gpu.h:119-124]().

Title: Backend Selection and Device Mapping
```mermaid
graph LR
    App["Application"]
    
    subgraph "SDL_CreateGPUDevice"
        ShaderFormats["SDL_GPUShaderFormat flags"]
    end
    
    subgraph "Backend Implementation Files"
        VulkanFile["SDL_gpu_vulkan.c"]
        D3D12File["SDL_gpu_d3d12.c"]
        MetalFile["SDL_gpu_metal.m"]
    end
    
    subgraph "Internal Renderer Types"
        VulkanDev["VulkanRenderer"]
        D3D12Dev["D3D12Renderer"]
        MetalDev["MetalRenderer"]
    end
    
    App --> ShaderFormats
    
    ShaderFormats --> VulkanFile
    ShaderFormats --> D3D12File
    ShaderFormats --> MetalFile
    
    VulkanFile --> VulkanDev
    D3D12File --> D3D12Dev
    MetalFile --> MetalDev
```

Sources: [include/SDL3/SDL_gpu.h:119-124](), [src/gpu/vulkan/SDL_gpu_vulkan.c:41-43](), [src/gpu/d3d12/SDL_gpu_d3d12.c:37-38](), [src/gpu/metal/SDL_gpu_metal.m:35-36]()

## Command Buffer and Pass Model

SDL_GPU uses a command buffer-based rendering model where operations are recorded and submitted in batches [include/SDL3/SDL_gpu.h:50-55]().

Title: Command Buffer Lifecycle and Internal State
```mermaid
graph TB
    subgraph "API Operations"
        Acquire["SDL_AcquireGPUCommandBuffer()"]
        BeginRP["SDL_BeginGPURenderPass()"]
        EndRP["SDL_EndGPURenderPass()"]
        Submit["SDL_SubmitGPUCommandBuffer()"]
    end
    
    subgraph "CommandBufferCommonHeader [src/gpu/SDL_sysgpu.h]"
        submitted["bool submitted"]
        render_pass_in_progress["render_pass.in_progress"]
        compute_pass_in_progress["compute_pass.in_progress"]
        copy_pass_in_progress["copy_pass.in_progress"]
    end
    
    Acquire --> submitted
    BeginRP --> render_pass_in_progress
    EndRP --> render_pass_in_progress
    Submit --> submitted
```

Key characteristics:
- **Command buffers** (`SDL_GPUCommandBuffer`) collect all instructions for a frame [include/SDL3/SDL_gpu.h:51-52]().
- **Passes** (`SDL_GPURenderPass`, `SDL_GPUComputePass`) group related commands [include/SDL3/SDL_gpu.h:62-65]().
- Commands are **deferred** - they execute on the GPU after submission [include/SDL3/SDL_gpu.h:93-94]().
- State is **pass-local** - it resets between passes [include/SDL3/SDL_gpu.h:87-88]().

Sources: [src/gpu/SDL_sysgpu.h:46-97](), [src/gpu/SDL_gpu.c:36-67](), [include/SDL3/SDL_gpu.h:50-94]()

## Render Pass Workflow

A render pass encapsulates all rendering to a specific set of color and depth/stencil targets [include/SDL3/SDL_gpu.h:62-68]().

Title: Render Pass Recording Flow
```mermaid
graph TB
    Begin["SDL_BeginGPURenderPass()"]
    BindPipe["SDL_BindGPUGraphicsPipeline()"]
    SetView["SDL_SetGPUViewport()"]
    BindRes["SDL_BindGPUVertexBuffers()"]
    Draw["SDL_DrawGPUPrimitives()"]
    End["SDL_EndGPURenderPass()"]
    
    Begin --> BindPipe
    BindPipe --> SetView
    SetView --> BindRes
    BindRes --> Draw
    Draw --> End
```

Important notes:
- `SDL_GPUGraphicsPipeline` must be bound before drawing [src/gpu/SDL_gpu.c:109-112]().
- State persists within a pass but resets when the pass ends [include/SDL3/SDL_gpu.h:87-88]().
- Load/store operations in `SDL_GPUColorTargetInfo` control target behavior [test/testgpu_simple_clear.c:93-101]().

Sources: [include/SDL3/SDL_gpu.h:62-88](), [src/gpu/SDL_gpu.c:109-113](), [test/testgpu_simple_clear.c:93-101]()

## Resource Types and Usage

Resources are created through device functions and used in passes. Each resource type has specific usage flags.

- **SDL_GPUBuffer**: Used for vertices, indices, uniforms, or storage [src/gpu/SDL_sysgpu.h:38]().
- **SDL_GPUTexture**: Used for sampled images, color targets, or depth targets [src/gpu/SDL_sysgpu.h:66-72]().
- **SDL_GPUSampler**: Controls how textures are sampled [include/SDL3/SDL_gpu.h:46]().
- **SDL_GPUTransferBuffer**: Used for CPU-GPU data transfer [include/SDL3/SDL_gpu.h:98-102]().

Sources: [include/SDL3/SDL_gpu.h:414-598](), [src/gpu/SDL_sysgpu.h:31-102]()

## Resource Cycling Mechanism

SDL_GPU implements automatic resource cycling to prevent CPU-GPU synchronization stalls. When a resource is modified while still in use by the GPU, SDL can "cycle" to a new internal instance.

Title: Resource Cycling Logic
```mermaid
graph TB
    subgraph "Cycle Trigger"
        Upload["SDL_UploadToGPUBuffer(..., cycle=true)"]
        Map["SDL_MapGPUTransferBuffer(..., cycle=true)"]
    end
    
    subgraph "Internal Management"
        VulkanCycle["VULKAN_INTERNAL_CycleBuffer [SDL_gpu_vulkan.c]"]
        MetalTrack["TRACK_RESOURCE [SDL_gpu_metal.m]"]
    end
    
    Upload --> VulkanCycle
    Map --> VulkanCycle
```

Key functions with cycle parameters include `SDL_UploadToGPUBuffer()` and `SDL_MapGPUTransferBuffer()` [src/gpu/SDL_gpu.c:24-28](). The `TRACK_RESOURCE` macro in Metal helps manage this lifecycle [src/gpu/metal/SDL_gpu_metal.m:43-62]().

Sources: [src/gpu/SDL_gpu.c:24-28](), [src/gpu/metal/SDL_gpu_metal.m:43-62]()

## Coordinate System

SDL_GPU uses a **left-handed coordinate system** [include/SDL3/SDL_gpu.h:269-287]():

| Space | Origin | Ranges | Direction |
|-------|--------|--------|-----------|
| **NDC** | Center | x: [-1, 1], y: [-1, 1], z: [0, 1] | +Y up, +Z away |
| **Viewport** | Top-left | (0,0) to (width, height) | +Y down |
| **Texture** | Top-left | (0,0) to (1, 1) | +Y down |

The Vulkan backend handles the conversion from negative `VkViewport` height internally to maintain consistency [src/gpu/vulkan/SDL_gpu_vulkan.c:58-60]().

Sources: [include/SDL3/SDL_gpu.h:269-287](), [src/gpu/vulkan/SDL_gpu_vulkan.c:58-60]()

## Performance Considerations

- **Minimize State Changes**: Beginning a pass is relatively expensive; keep passes long where possible [include/SDL3/SDL_gpu.h:62-68]().
- **Resource Cycling**: Use cycling to avoid blocking the CPU when updating resources [src/gpu/SDL_gpu.c:24-28]().
- **Uniform Data**: Use `SDL_PushGPUVertexUniformData` for small, per-draw data to avoid heavy buffer updates [include/SDL3/SDL_gpu.h:289-307]().
- **Memory Limits**: Be aware of internal limits like `MAX_FRAMES_IN_FLIGHT` (3) and `MAX_VERTEX_BUFFERS` (16) [src/gpu/SDL_sysgpu.h:31-42]().

Sources: [include/SDL3/SDL_gpu.h:62-307](), [src/gpu/SDL_sysgpu.h:31-42]()

---

# Page: GPU Resource Management

# GPU Resource Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- include/SDL3/SDL_gpu.h
- src/gpu/SDL_gpu.c
- src/gpu/SDL_sysgpu.h
- src/gpu/d3d12/SDL_gpu_d3d12.c
- src/gpu/metal/SDL_gpu_metal.m
- src/gpu/vulkan/SDL_gpu_vulkan.c
- test/testgpu_simple_clear.c
- test/testgpu_spinning_cube.c

</details>



## Overview

This page documents GPU resource management in SDL's modern GPU API. It covers five core resource types—`SDL_GPUBuffer`, `SDL_GPUTexture`, `SDL_GPUSampler`, `SDL_GPUTransferBuffer`, and `SDL_GPUFence`—along with their creation parameters, the transfer buffer system for CPU↔GPU data movement, the automatic cycling mechanism for handling in-flight resources, and resource lifetime management.

All GPU resources are owned by an `SDL_GPUDevice` and created through device-level factory functions [include/SDL3/SDL_gpu.h:33-49](). Resource handles are opaque and backend-specific; the same public API maps to native Vulkan, D3D12, or Metal objects depending on the active backend [src/gpu/SDL_sysgpu.h:46-83]().

For details on graphics and compute pipelines, see GPU Pipeline and Shader System. For backend-specific implementation details including memory management strategies, see GPU Backend Implementations.

---

## Resource Types at a Glance

All resource types are opaque handles owned by an `SDL_GPUDevice`. Each is created by a device-level factory function and released back to the device when done. Handles are not sharable across devices.

| Handle Type | Purpose | Create Function | Release Function |
|---|---|---|---|
| `SDL_GPUBuffer` | Vertex, index, indirect draw, compute storage | `SDL_CreateGPUBuffer` | `SDL_ReleaseGPUBuffer` |
| `SDL_GPUTexture` | Sampled images, render targets, storage textures | `SDL_CreateGPUTexture` | `SDL_ReleaseGPUTexture` |
| `SDL_GPUSampler` | Sampling parameters for texture reads | `SDL_CreateGPUSampler` | `SDL_ReleaseGPUSampler` |
| `SDL_GPUTransferBuffer` | Staging area for CPU↔GPU data transfer | `SDL_CreateGPUTransferBuffer` | `SDL_ReleaseGPUTransferBuffer` |
| `SDL_GPUFence` | CPU-side synchronization for command buffer completion | `SDL_SubmitGPUCommandBufferAndAcquireFence` | `SDL_ReleaseGPUFence` |

Sources: [include/SDL3/SDL_gpu.h:413-435](), [include/SDL3/SDL_gpu.h:437-453](), [include/SDL3/SDL_gpu.h:455-473](), [include/SDL3/SDL_gpu.h:475-485](), [include/SDL3/SDL_gpu.h:588-598]()

---

**Resource Lifecycle Diagram**

```mermaid
graph TB
    Device["SDL_GPUDevice"]
    
    Device -->|SDL_CreateGPUBuffer| Buffer["SDL_GPUBuffer"]
    Device -->|SDL_CreateGPUTexture| Texture["SDL_GPUTexture"]
    Device -->|SDL_CreateGPUSampler| Sampler["SDL_GPUSampler"]
    Device -->|SDL_CreateGPUTransferBuffer| TransferBuffer["SDL_GPUTransferBuffer"]
    
    Buffer -->|SDL_ReleaseGPUBuffer| Released["Resource Released<br/>(deferred if in-flight)"]
    Texture -->|SDL_ReleaseGPUTexture| Released
    Sampler -->|SDL_ReleaseGPUSampler| Released
    TransferBuffer -->|SDL_ReleaseGPUTransferBuffer| Released
    
    Buffer -.used in.-> CommandBuffer["SDL_GPUCommandBuffer<br/>(holds reference)"]
    Texture -.used in.-> CommandBuffer
    
    CommandBuffer -->|SDL_SubmitGPUCommandBuffer| Submitted["Submitted to GPU"]
    Submitted -->|"GPU completes execution"| Unbound["Resource unbound<br/>(actual destruction)"]
```

Sources: [include/SDL3/SDL_gpu.h:413-598](), [src/gpu/vulkan/SDL_gpu_vulkan.c:557-586]()

---

## SDL_GPUBuffer

`SDL_GPUBuffer` holds arbitrary binary data on the GPU. It is used for vertices, indices, indirect draw commands, and general-purpose storage accessed by graphics and compute shaders [include/SDL3/SDL_gpu.h:413-435]().

### Buffer Usage Flags

A buffer must be created with at least one usage flag via `SDL_GPUBufferCreateInfo.usage` (`SDL_GPUBufferUsageFlags`). Multiple flags may be combined.

| Flag | Description |
|---|---|
| `SDL_GPU_BUFFERUSAGE_VERTEX` | Bound as a vertex buffer via `SDL_BindGPUVertexBuffers` |
| `SDL_GPU_BUFFERUSAGE_INDEX` | Bound as an index buffer via `SDL_BindGPUIndexBuffer` |
| `SDL_GPU_BUFFERUSAGE_INDIRECT` | Used as source for `SDL_DrawGPUPrimitivesIndirect` / `SDL_DispatchGPUComputeIndirect` |
| `SDL_GPU_BUFFERUSAGE_GRAPHICS_STORAGE_READ` | Read-only storage in vertex/fragment shaders |
| `SDL_GPU_BUFFERUSAGE_COMPUTE_STORAGE_READ` | Read-only storage in compute shaders |
| `SDL_GPU_BUFFERUSAGE_COMPUTE_STORAGE_WRITE` | Writable storage in compute shaders |

Sources: [include/SDL3/SDL_gpu.h:958-973]()

### Creation

```c
SDL_GPUBufferCreateInfo buf_info;
buf_info.usage = SDL_GPU_BUFFERUSAGE_VERTEX;
buf_info.size  = sizeof(vertex_data);
buf_info.props = 0;
SDL_GPUBuffer *buf = SDL_CreateGPUBuffer(device, &buf_info);
```
Sources: [test/testgpu_spinning_cube.c:632-636]()

### Binding in a Render Pass

```c
SDL_GPUBufferBinding binding;
binding.buffer = buf;
binding.offset = 0;
SDL_BindGPUVertexBuffers(render_pass, 0, &binding, 1);
```
Sources: [test/testgpu_spinning_cube.c:704-707]()

---

## SDL_GPUTexture

`SDL_GPUTexture` is an image resource on the GPU. It may serve as a sampled texture, color/depth render target, or compute storage texture depending on its usage flags [include/SDL3/SDL_gpu.h:455-473]().

### Texture Types

`SDL_GPUTextureCreateInfo.type` (`SDL_GPUTextureType`) determines the dimensionality.

| Enum Value | Description |
|---|---|
| `SDL_GPU_TEXTURETYPE_2D` | Standard 2D image |
| `SDL_GPU_TEXTURETYPE_2D_ARRAY` | Array of 2D layers |
| `SDL_GPU_TEXTURETYPE_3D` | Volumetric 3D image |
| `SDL_GPU_TEXTURETYPE_CUBE` | Cube map (6 faces) |
| `SDL_GPU_TEXTURETYPE_CUBE_ARRAY` | Array of cube maps |

Sources: [include/SDL3/SDL_gpu.h:921-928]()

### Texture Usage Flags

`SDL_GPUTextureCreateInfo.usage` (`SDL_GPUTextureUsageFlags`) controls how the texture may be used.

| Flag | Description |
|---|---|
| `SDL_GPU_TEXTUREUSAGE_SAMPLER` | Readable via a sampler in shaders |
| `SDL_GPU_TEXTUREUSAGE_COLOR_TARGET` | Render pass color attachment |
| `SDL_GPU_TEXTUREUSAGE_DEPTH_STENCIL_TARGET` | Render pass depth/stencil attachment |
| `SDL_GPU_TEXTUREUSAGE_GRAPHICS_STORAGE_READ` | Storage read in vertex/fragment stage |
| `SDL_GPU_TEXTUREUSAGE_COMPUTE_STORAGE_READ` | Storage read in compute stage |
| `SDL_GPU_TEXTUREUSAGE_COMPUTE_STORAGE_WRITE` | Storage write in compute stage |
| `SDL_GPU_TEXTUREUSAGE_COMPUTE_STORAGE_SIMULTANEOUS_READ_WRITE` | Reads and writes within the same compute shader |

Sources: [include/SDL3/SDL_gpu.h:884-912]()

### Texture Formats

`SDL_GPUTextureFormat` covers unorm/snorm/float/uint/int color formats, BC and ASTC compressed formats, and depth/stencil formats. Universally guaranteed formats include `R8G8B8A8_UNORM`, `B8G8R8A8_UNORM`, and `D16_UNORM` [include/SDL3/SDL_gpu.h:674-882](). Backends map these to native formats like `VkFormat` [src/gpu/vulkan/SDL_gpu_vulkan.c:129-166]() or `MTLPixelFormat` [src/gpu/metal/SDL_gpu_metal.m:92-133]().

### Creation Example

```c
SDL_GPUTextureCreateInfo ci;
ci.type                = SDL_GPU_TEXTURETYPE_2D;
ci.format              = SDL_GPU_TEXTUREFORMAT_D16_UNORM;
ci.usage               = SDL_GPU_TEXTUREUSAGE_DEPTH_STENCIL_TARGET;
ci.width               = w;
ci.height              = h;
ci.layer_count_or_depth = 1;
ci.num_levels          = 1;
ci.sample_count        = SDL_GPU_SAMPLECOUNT_1;
ci.props               = 0;
SDL_GPUTexture *depth = SDL_CreateGPUTexture(device, &ci);
```
Sources: [test/testgpu_spinning_cube.c:557-576]()

---

## SDL_GPUSampler

`SDL_GPUSampler` encapsulates the sampling state used when a shader reads from a texture: filtering, mip mapping, and address wrapping [include/SDL3/SDL_gpu.h:475-485]().

### Creation Example

```c
SDL_GPUSamplerCreateInfo sci;
SDL_zero(sci);
sci.min_filter     = SDL_GPU_FILTER_NEAREST;
sci.mag_filter     = SDL_GPU_FILTER_NEAREST;
sci.mipmap_mode    = SDL_GPU_SAMPLERMIPMAPMODE_NEAREST;
sci.address_mode_u = SDL_GPU_SAMPLERADDRESSMODE_CLAMP_TO_EDGE;
sci.address_mode_v = SDL_GPU_SAMPLERADDRESSMODE_CLAMP_TO_EDGE;
sci.address_mode_w = SDL_GPU_SAMPLERADDRESSMODE_CLAMP_TO_EDGE;
SDL_GPUSampler *sampler = SDL_CreateGPUSampler(device, &sci);
```
Sources: [test/testgpu_spinning_cube.c:225-238]()

---

## SDL_GPUTransferBuffer

`SDL_GPUTransferBuffer` is a CPU-accessible staging buffer used to move data to or from the GPU [include/SDL3/SDL_gpu.h:437-453]().

### Transfer Buffer Usage

`SDL_GPUTransferBufferCreateInfo.usage` (`SDL_GPUTransferBufferUsage`) must be set to `UPLOAD` (CPU → GPU) or `DOWNLOAD` (GPU → CPU) [include/SDL3/SDL_gpu.h:984-988]().

### Map/Unmap

The CPU accesses a transfer buffer's memory by mapping it:

```c
void *ptr = SDL_MapGPUTransferBuffer(device, transfer_buf, /*cycle=*/false);
SDL_memcpy(ptr, my_data, my_data_size);
SDL_UnmapGPUTransferBuffer(device, transfer_buf);
```
Sources: [include/SDL3/SDL_gpu.h:557-586]()

---

## Cycling Mechanism

### Concept

When a command buffer is submitted, GPU execution is asynchronous. A resource used in a pending command buffer is considered **bound**. To avoid complex manual synchronization, resources support a **cycle** parameter on write operations [include/SDL3/SDL_gpu.h:309-354]().

When `cycle = true` and the resource is bound:
- The API rotates to the next available unbound internal resource in a pool.
- After cycling, data in the resource is considered undefined until written again.

### Internal Implementation (Container Pattern)

Each public SDL GPU resource handle points to a **container** structure that manages a pool of backend-specific resource objects.

**Vulkan Buffer Container and Cycling**

```mermaid
graph TB
    subgraph PublicAPI["Public API Layer"]
        PublicHandle["SDL_GPUBuffer<br/>(opaque handle)"]
    end
    
    subgraph VulkanContainer["VulkanBufferContainer"]
        ActivePtr["activeBuffer pointer"]
        BufferArray["buffers array"]
        Count["bufferCount, bufferCapacity"]
        Dedicated["dedicated flag"]
    end
    
    subgraph BufferPool["Buffer Pool"]
        Active["VulkanBuffer<br/>(active, in-use)"]
        Pool1["VulkanBuffer<br/>(pooled)"]
        Pool2["VulkanBuffer<br/>(pooled)"]
    end
    
    subgraph ActiveBufferStruct["Active VulkanBuffer Structure"]
        VkBufferHandle["VkBuffer handle"]
        MemRegion["VulkanMemoryUsedRegion"]
        RefCount["referenceCount<br/>(SDL_AtomicInt)"]
    end
    
    PublicHandle -.cast to.-> VulkanContainer
    VulkanContainer --> ActivePtr
    VulkanContainer --> BufferArray
    ActivePtr --> Active
    BufferArray --> Active
    BufferArray --> Pool1
    BufferArray --> Pool2
    Active --> VkBufferHandle
    Active --> RefCount
```

Sources: [src/gpu/vulkan/SDL_gpu_vulkan.c:557-587](), [src/gpu/vulkan/SDL_gpu_vulkan.c:654-668]()

Each command buffer increments the `referenceCount` when it records a resource binding, ensuring resources are not destroyed while in-flight on the GPU [src/gpu/metal/SDL_gpu_metal.m:43-62]().

---

## Backend Limits

`SDL_sysgpu.h` defines the hard per-stage resource binding limits respected by all backends:

| Limit Constant | Value | Meaning |
|---|---|---|
| `MAX_TEXTURE_SAMPLERS_PER_STAGE` | 16 | Max sampler bindings per shader stage |
| `MAX_STORAGE_TEXTURES_PER_STAGE` | 8 | Max storage texture bindings per shader stage |
| `MAX_STORAGE_BUFFERS_PER_STAGE` | 8 | Max storage buffer bindings per shader stage |
| `MAX_UNIFORM_BUFFERS_PER_STAGE` | 4 | Max uniform buffer slots per shader stage |
| `MAX_VERTEX_BUFFERS` | 16 | Max vertex buffer bindings |
| `MAX_COLOR_TARGET_BINDINGS` | 8 | Max simultaneous color render targets |

Sources: [src/gpu/SDL_sysgpu.h:31-42]()

---

# Page: GPU Pipeline and Shader System

# GPU Pipeline and Shader System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- include/SDL3/SDL_gpu.h
- src/gpu/SDL_gpu.c
- src/gpu/SDL_sysgpu.h
- src/gpu/d3d12/SDL_gpu_d3d12.c
- src/gpu/metal/SDL_gpu_metal.m
- src/gpu/vulkan/SDL_gpu_vulkan.c
- src/render/direct3d11/D3D11_PixelShader_Common.hlsli
- src/render/direct3d12/D3D12_PixelShader_Common.hlsli
- src/render/vulkan/SDL_shaders_vulkan.c
- src/render/vulkan/SDL_shaders_vulkan.h
- src/render/vulkan/VULKAN_PixelShader_Advanced.h
- src/render/vulkan/VULKAN_PixelShader_Advanced_YUV.h
- src/render/vulkan/VULKAN_PixelShader_Colors.h
- src/render/vulkan/VULKAN_PixelShader_Common.hlsli
- src/render/vulkan/VULKAN_PixelShader_Textures.h
- src/render/vulkan/VULKAN_VertexShader.h
- src/render/vulkan/compile_shaders.bat
- test/testgpu_simple_clear.c
- test/testgpu_spinning_cube.c

</details>



This document explains the pipeline and shader compilation system in SDL's GPU API. It covers shader creation from pre-compiled bytecode, graphics and compute pipeline state objects, and the resource binding model that determines how shaders access textures, buffers, and samplers.

For information about GPU buffers, textures, and resource management, see [3.2.1 GPU Resource Management](). For backend-specific implementations of pipeline creation, see [3.2.3 GPU Backend Implementations]().

## Overview

The SDL GPU API uses a **pipeline state object (PSO)** model similar to Vulkan, D3D12, and Metal. Pipelines are immutable objects that encapsulate all rendering or compute state. Applications create pipelines during initialization, then bind them during render or compute passes.

The system has two pipeline types:
- **Graphics pipelines** (`SDL_GPUGraphicsPipeline`) - used in render passes for drawing. [include/SDL3/SDL_gpu.h:47-49]()
- **Compute pipelines** (`SDL_GPUComputePipeline`) - used in compute passes for GPU computation. [include/SDL3/SDL_gpu.h:105-109]()

Both pipeline types require **shaders** (`SDL_GPUShader`) which are compiled from backend-specific bytecode formats. [include/SDL3/SDL_gpu.h:119-125]()

Sources: [include/SDL3/SDL_gpu.h:47-125]()

## Shader System

### Shader Format Support

SDL GPU requires **pre-compiled shaders** in platform-specific formats. The API does not perform shader compilation at runtime. Applications must provide shaders in one or more of these formats:

| Format | Backend | Description |
|--------|---------|-------------|
| `SDL_GPU_SHADERFORMAT_SPIRV` | Vulkan | SPIR-V bytecode |
| `SDL_GPU_SHADERFORMAT_DXBC` | D3D12 (legacy) | DirectX Bytecode (Shader Model 5.0) |
| `SDL_GPU_SHADERFORMAT_DXIL` | D3D12 | DirectX Intermediate Language (Shader Model 6.0+) |
| `SDL_GPU_SHADERFORMAT_MSL` | Metal | Metal Shading Language source |
| `SDL_GPU_SHADERFORMAT_METALLIB` | Metal | Metal library format |

Applications query supported formats using `SDL_GetGPUShaderFormats()` and select the appropriate shader variant. [include/SDL3/SDL_gpu.h:1394-1402]()

Sources: [include/SDL3/SDL_gpu.h:120-125](), [include/SDL3/SDL_gpu.h:1394-1402]()

### Shader Creation and Resource Declaration

#### Shader Creation Flow

```mermaid
graph TB
    Bytecode["Pre-compiled Shader Bytecode<br/>(SPIR-V, DXIL, MSL, etc.)"]
    CreateInfo["SDL_GPUShaderCreateInfo<br/>- format<br/>- code + code_size<br/>- stage<br/>- entrypoint<br/>- num_samplers/textures/buffers"]
    CreateShader["SDL_CreateGPUShader()"]
    ShaderModule["SDL_GPUShader<br/>(Opaque Handle)"]
    
    VulkanShader["VulkanShader<br/>- VkShaderModule<br/>- entrypointName<br/>- stage<br/>- resource counts"]
    D3D12Shader["D3D12Shader<br/>- ID3DBlob bytecode<br/>- resource counts"]
    MetalShader["MetalShader<br/>- MTLFunction<br/>- resource counts"]
    
    Bytecode --> CreateInfo
    CreateInfo --> CreateShader
    CreateShader --> ShaderModule
    
    ShaderModule -.Vulkan.-> VulkanShader
    ShaderModule -.D3D12.-> D3D12Shader
    ShaderModule -.Metal.-> MetalShader
```

Sources: [include/SDL3/SDL_gpu.h:1394-1444](), [src/gpu/vulkan/SDL_gpu_vulkan.c:605-615]()

#### Resource Declaration Requirements

Shaders **must** declare their resource requirements in `SDL_GPUShaderCreateInfo`. This allows backends to pre-allocate descriptor sets or root signatures:

```c
typedef struct SDL_GPUShaderCreateInfo
{
    size_t code_size;
    const Uint8 *code;
    const char *entrypoint;
    SDL_GPUShaderFormat format;
    SDL_GPUShaderStage stage;
    
    Uint32 num_samplers;              // Combined texture-sampler bindings
    Uint32 num_storage_textures;      // Read-only storage textures
    Uint32 num_storage_buffers;       // Read-only storage buffers
    Uint32 num_uniform_buffers;       // Uniform buffers
    SDL_PropertiesID props;
} SDL_GPUShaderCreateInfo;
```

The GPU API enforces limits on these counts per stage, such as `MAX_TEXTURE_SAMPLERS_PER_STAGE` (16) and `MAX_STORAGE_TEXTURES_PER_STAGE` (8). [src/gpu/SDL_sysgpu.h:31-34]()

Sources: [include/SDL3/SDL_gpu.h:1414-1444](), [src/gpu/SDL_sysgpu.h:31-34]()

### Shader Stage Types

```c
typedef enum SDL_GPUShaderStage
{
    SDL_GPU_SHADERSTAGE_VERTEX,
    SDL_GPU_SHADERSTAGE_FRAGMENT
} SDL_GPUShaderStage;
```
Note: Compute shaders are defined within the `SDL_GPUComputePipelineCreateInfo` structure rather than using a standalone `SDL_GPUShader` object in the public API. [include/SDL3/SDL_gpu.h:1340-1360]()

Sources: [include/SDL3/SDL_gpu.h:1406-1412](), [src/gpu/d3d12/SDL_gpu_d3d12.c:134](), [src/gpu/metal/SDL_gpu_metal.m:41]()

## Graphics Pipeline

### Graphics Pipeline State Object

A graphics pipeline (`SDL_GPUGraphicsPipeline`) encapsulates **all fixed-function and programmable state** required for rendering:

#### Pipeline State Components

```mermaid
graph TB
    Pipeline["SDL_GPUGraphicsPipeline"]
    
    VertexInput["Vertex Input State<br/>SDL_GPUVertexInputState<br/>- vertex_buffer_descriptions<br/>- vertex_attributes"]
    Shaders["Shader Stages<br/>- vertex_shader<br/>- fragment_shader"]
    Rasterizer["Rasterizer State<br/>SDL_GPURasterizerState<br/>- fill_mode<br/>- cull_mode<br/>- front_face<br/>- depth_bias"]
    Multisample["Multisample State<br/>SDL_GPUMultisampleState<br/>- sample_count<br/>- sample_mask"]
    DepthStencil["Depth/Stencil State<br/>SDL_GPUDepthStencilState<br/>- depth_test/write<br/>- stencil_ops"]
    TargetInfo["Target Info<br/>SDL_GPUGraphicsPipelineTargetInfo<br/>- color_target_descriptions<br/>- depth_stencil_format"]
    Primitive["Primitive Topology<br/>- TRIANGLELIST<br/>- TRIANGLESTRIP<br/>- LINELIST<br/>- POINTLIST"]
    
    Pipeline --> VertexInput
    Pipeline --> Shaders
    Pipeline --> Rasterizer
    Pipeline --> Multisample
    Pipeline --> DepthStencil
    Pipeline --> TargetInfo
    Pipeline --> Primitive
```

Sources: [include/SDL3/SDL_gpu.h:1258-1338]()

### Vertex Input Configuration

The vertex input state defines how vertex buffers map to shader inputs.

#### Vertex Buffer Descriptions
```c
typedef struct SDL_GPUVertexBufferDescription
{
    Uint32 slot;                          // Binding slot (0-15)
    Uint32 pitch;                         // Stride in bytes
    SDL_GPUVertexInputRate input_rate;    // PER_VERTEX or PER_INSTANCE
    Uint32 instance_step_rate;            // For instancing
} SDL_GPUVertexBufferDescription;
```

#### Vertex Attributes
```c
typedef struct SDL_GPUVertexAttribute
{
    Uint32 location;                      // Shader input location
    Uint32 buffer_slot;                   // References buffer description slot
    SDL_GPUVertexElementFormat format;    // Data type (FLOAT3, etc.)
    Uint32 offset;                        // Offset within vertex
} SDL_GPUVertexAttribute;
```

Sources: [include/SDL3/SDL_gpu.h:1048-1094](), [include/SDL3/SDL_gpu.h:1096-1117]()

### Rasterization State

Controls how primitives are converted to fragments.
```c
typedef struct SDL_GPURasterizerState
{
    SDL_GPUFillMode fill_mode;          // FILL or LINE (wireframe)
    SDL_GPUCullMode cull_mode;          // NONE, FRONT, BACK, FRONT_AND_BACK
    SDL_GPUFrontFace front_face;        // COUNTER_CLOCKWISE or CLOCKWISE
    float depth_bias_constant_factor;
    float depth_bias_slope_factor;
    float depth_bias_clamp;
    bool enable_depth_bias;
    bool enable_depth_clip;             
} SDL_GPURasterizerState;
```

Sources: [include/SDL3/SDL_gpu.h:1156-1172]()

### Depth and Stencil State

```c
typedef struct SDL_GPUDepthStencilState
{
    bool depth_test_enable;
    bool depth_write_enable;
    SDL_GPUCompareOp compare_op;        // LESS, GREATER, EQUAL, etc.
    bool stencil_test_enable;
    SDL_GPUStencilOpState back_stencil_state;
    SDL_GPUStencilOpState front_stencil_state;
    Uint8 compare_mask;
    Uint8 write_mask;
    bool enable_depth_bounds_test;
    float min_depth_bounds;
    float max_depth_bounds;
} SDL_GPUDepthStencilState;
```

Sources: [include/SDL3/SDL_gpu.h:1130-1154]()

## Compute Pipeline

### Compute Pipeline State

Compute pipelines encapsulate the compute shader and workgroup dimensions. Unlike graphics pipelines, they are created directly from bytecode or pre-compiled formats.

```c
typedef struct SDL_GPUComputePipelineCreateInfo
{
    size_t code_size;
    const Uint8 *code;
    const char *entrypoint;
    SDL_GPUShaderFormat format;
    
    Uint32 num_samplers;
    Uint32 num_readonly_storage_textures;
    Uint32 num_readonly_storage_buffers;
    Uint32 num_readwrite_storage_textures;
    Uint32 num_readwrite_storage_buffers;
    Uint32 num_uniform_buffers;
    
    Uint32 threadcount_x;  // Workgroup size
    Uint32 threadcount_y;
    Uint32 threadcount_z;
    
    SDL_PropertiesID props;
} SDL_GPUComputePipelineCreateInfo;
```

Sources: [include/SDL3/SDL_gpu.h:1340-1392]()

### Compute Execution Flow

```mermaid
graph TB
    CreateInfo["SDL_GPUComputePipelineCreateInfo<br/>- shader code<br/>- threadcount_x/y/z<br/>- resource counts"]
    CreatePipeline["SDL_CreateGPUComputePipeline()"]
    Pipeline["SDL_GPUComputePipeline"]
    
    ComputePass["SDL_GPUComputePass"]
    BindPipeline["SDL_BindGPUComputePipeline()"]
    BindResources["Bind Storage Buffers/Textures<br/>SDL_BindGPUComputeStorageBuffers()<br/>SDL_BindGPUComputeStorageTextures()"]
    Dispatch["SDL_DispatchGPUCompute()<br/>(groupcount_x, groupcount_y, groupcount_z)"]
    
    CreateInfo --> CreatePipeline
    CreatePipeline --> Pipeline
    
    Pipeline --> BindPipeline
    ComputePass --> BindPipeline
    BindPipeline --> BindResources
    BindResources --> Dispatch
```

Sources: [include/SDL3/SDL_gpu.h:105-116](), [include/SDL3/SDL_gpu.h:1340-1392]()

## Resource Binding Architecture

The GPU API uses a **slot-based resource binding model** where resources are bound to numbered slots that match shader declarations.

### Resource Binding Limits per Stage

| Resource Type | Graphics (Vertex/Fragment) | Compute |
|---------------|---------------------------|---------|
| Samplers | 16 | 16 |
| Storage Textures (read-only) | 8 | 8 |
| Storage Buffers (read-only) | 8 | 8 |
| Storage Textures (read-write) | N/A | 8 |
| Storage Buffers (read-write) | N/A | 8 |
| Uniform Buffers | 4 | 4 |

Sources: [src/gpu/SDL_sysgpu.h:31-36]()

### Descriptor Set Layout System (Vulkan)

Vulkan implements resource binding using descriptor sets. The backend caches layouts based on the resource counts provided in the pipeline creation info. [src/gpu/vulkan/SDL_gpu_vulkan.c:826-861]()

```mermaid
graph TB
    subgraph "Vulkan_Pipeline_Resource_Layout"
        PipelineLayout["VkPipelineLayout"]
        DescSet0["Descriptor Set 0<br/>Vertex Resources"]
        DescSet1["Descriptor Set 1<br/>Vertex Uniform Buffers"]
        DescSet2["Descriptor Set 2<br/>Fragment Resources"]
        DescSet3["Descriptor Set 3<br/>Fragment Uniform Buffers"]
    end
    
    subgraph "Vulkan_Resource_Layout_Hash"
        HashKey["GraphicsPipelineResourceLayoutHashTableKey<br/>- vertex counts<br/>- fragment counts"]
    end
    
    subgraph "Vulkan_Descriptor_Set_Layout"
        DSLayout["DescriptorSetLayout<br/>- VkDescriptorSetLayout<br/>- resource counts"]
    end
    
    PipelineLayout --> DescSet0
    PipelineLayout --> DescSet1
    PipelineLayout --> DescSet2
    PipelineLayout --> DescSet3
    
    DescSet0 --> DSLayout
    DescSet1 --> DSLayout
    DescSet2 --> DSLayout
    DescSet3 --> DSLayout
    
    HashKey -.generates.-> PipelineLayout
```

Sources: [src/gpu/vulkan/SDL_gpu_vulkan.c:826-861]()

### Root Signature System (D3D12)

D3D12 uses root signatures to define resource binding. The `ID3D12RootSignature` is generated based on the combined resource requirements of the bound shaders. [src/gpu/d3d12/SDL_gpu_d3d12.c:126]()

Sources: [src/gpu/d3d12/SDL_gpu_d3d12.c:126]()

## Performance Considerations

### Pipeline Creation Cost
**Pipeline creation is expensive** as it involves driver-side shader compilation and state validation. Applications should create all necessary pipelines during initialization.

### Descriptor Set Management
The Vulkan backend uses a `DESCRIPTOR_POOL_SIZE` (128) to manage allocations. Command buffers track allocated descriptor sets and return them to pools upon completion to minimize overhead. [src/gpu/vulkan/SDL_gpu_vulkan.c:79]()

Sources: [src/gpu/vulkan/SDL_gpu_vulkan.c:79](), [include/SDL3/SDL_gpu.h:154-156]()

---

# Page: GPU Backend Implementations

# GPU Backend Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- include/SDL3/SDL_gpu.h
- src/gpu/SDL_gpu.c
- src/gpu/SDL_sysgpu.h
- src/gpu/d3d12/SDL_gpu_d3d12.c
- src/gpu/metal/SDL_gpu_metal.m
- src/gpu/vulkan/SDL_gpu_vulkan.c
- src/gpu/xr/SDL_gpu_openxr.c
- src/gpu/xr/SDL_openxrdyn.c
- src/joystick/hidapi/SDL_hidapi_gamesir.c
- src/video/khronos/openxr/openxr.h
- src/video/khronos/openxr/openxr_loader_negotiation.h
- src/video/khronos/openxr/openxr_platform.h
- src/video/khronos/openxr/openxr_platform_defines.h
- src/video/khronos/openxr/openxr_reflection.h
- src/video/khronos/openxr/openxr_reflection_parent_structs.h
- src/video/khronos/openxr/openxr_reflection_structs.h
- src/video/khronos/vulkan/vulkan_core.h
- test/testgpu_simple_clear.c
- test/testgpu_spinning_cube.c

</details>



## Purpose and Scope

This page documents the backend implementations of SDL_GPU: Vulkan, Direct3D 12, and Metal, as well as OpenXR integration. It covers backend selection, texture format conversion, command buffer management, memory allocation strategies, and platform-specific features. For information about the GPU API's general architecture and resource types, see [Modern GPU API (SDL_GPU)](https://wiki.libsdl.org/SDL3/3.2). For shader compilation and pipeline creation, see [GPU Pipeline and Shader System](https://wiki.libsdl.org/SDL3/3.2.2).

## Backend Architecture Overview

SDL_GPU abstracts modern graphics APIs through a unified interface. Each backend implements the `SDL_GPURenderer` structure (often referred to as driver data) and provides platform-specific driver implementations.

**Backend Bootstrap Array and Driver Registration**

```mermaid
graph TB
    subgraph "Public API Layer"
        SDL_CreateGPUDevice["SDL_CreateGPUDevice() [include/SDL3/SDL_gpu.h:33]"]
        SDL_ClaimWindowForGPUDevice["SDL_ClaimWindowForGPUDevice() [include/SDL3/SDL_gpu.h:34]"]
    end
    
    subgraph "Core Implementation"
        backends_array["backends[] array [src/gpu/SDL_gpu.c:514-530]"]
        SDL_GPUBootstrap["SDL_GPUBootstrap struct"]
    end
    
    subgraph "Backend Entries"
        VulkanDriver["VulkanDriver [&VulkanDriver]"]
        D3D12Driver["D3D12Driver [&D3D12Driver]"]
        MetalDriver["MetalDriver [&MetalDriver]"]
    end
    
    subgraph "Vulkan Backend Files"
        vk_driver_c["src/gpu/vulkan/SDL_gpu_vulkan.c"]
        VulkanRenderer["VulkanRenderer [typedef struct]"]
        VULKAN_CreateDevice["VULKAN_CreateDevice()"]
    end
    
    subgraph "D3D12 Backend Files"
        d3d12_driver_c["src/gpu/d3d12/SDL_gpu_d3d12.c"]
        D3D12Renderer["D3D12Renderer [typedef struct]"]
        D3D12_CreateDevice["D3D12_CreateDevice()"]
    end
    
    subgraph "Metal Backend Files"
        metal_driver_m["src/gpu/metal/SDL_gpu_metal.m"]
        MetalRenderer["MetalRenderer [typedef struct]"]
        METAL_CreateDevice["METAL_CreateDevice()"]
    end
    
    SDL_CreateGPUDevice --> backends_array
    backends_array --> VulkanDriver
    backends_array --> D3D12Driver
    backends_array --> MetalDriver
    
    VulkanDriver --> vk_driver_c
    vk_driver_c --> VULKAN_CreateDevice
    VULKAN_CreateDevice --> VulkanRenderer
    
    D3D12Driver --> d3d12_driver_c
    d3d12_driver_c --> D3D12_CreateDevice
    D3D12_CreateDevice --> D3D12Renderer
    
    MetalDriver --> metal_driver_m
    metal_driver_m --> METAL_CreateDevice
    METAL_CreateDevice --> MetalRenderer
```

Sources: [src/gpu/SDL_gpu.c:514-530](), [include/SDL3/SDL_gpu.h:33-34]()

**Backend Driver Selection Order**

The backend selection occurs at device creation. The bootstrap array defines the priority order based on platform availability and provided shader formats.

| Priority | Backend | Platforms | Shader Format |
|----------|---------|-----------|---------------|
| 1 | Metal | macOS, iOS, tvOS | MSL (MetalLib) |
| 2 | Direct3D 12 | Windows, Xbox | DXIL, DXBC |
| 3 | Vulkan | Windows, Linux, Android, Switch | SPIRV |

Sources: [src/gpu/SDL_gpu.c:514-530](), [include/SDL3/SDL_gpu.h:119-129]()

## Texture Format Conversion

Each backend maintains conversion logic mapping `SDL_GPUTextureFormat` enums to native API formats.

**Vulkan Format Conversion**

The Vulkan backend uses a static array `SDLToVK_TextureFormat[]` for primary mapping.

```mermaid
graph TB
    subgraph "Vulkan Format Mapping"
        SDL_FMT["SDL_GPUTextureFormat [include/SDL3/SDL_gpu.h]"]
        VK_TABLE["SDLToVK_TextureFormat[] [src/gpu/vulkan/SDL_gpu_vulkan.c:129]"]
        VK_FMT["VkFormat [src/video/khronos/vulkan/vulkan_core.h:108]"]
    end
    
    subgraph "Special Vulkan Cases"
        A8_UNORM["SDL_GPU_TEXTUREFORMAT_A8_UNORM"]
        A8_SWIZZLE["VK_COMPONENT_SWIZZLE_R to Alpha"]
        ASTC_HDR["ASTC HDR Formats"]
        EXT_ASTC["EXT_texture_compression_astc_hdr [src/gpu/vulkan/SDL_gpu_vulkan.c:70]"]
    end
    
    SDL_FMT --> VK_TABLE
    VK_TABLE --> VK_FMT
    A8_UNORM --> A8_SWIZZLE
    ASTC_HDR --> EXT_ASTC
```

Sources: [src/gpu/vulkan/SDL_gpu_vulkan.c:129-235](), [src/gpu/vulkan/SDL_gpu_vulkan.c:69-71](), [src/video/khronos/vulkan/vulkan_core.h:108]()

**Direct3D 12 Format Conversion**

D3D12 requires distinct mappings for depth-stencil views (DSV) versus shader resource views (SRV) to ensure compatibility with hardware requirements.

| SDL Format | D3D12 Color/SRV Format | D3D12 Depth/DSV Format |
|------------|------------------------|------------------------|
| `D16_UNORM` | `DXGI_FORMAT_R16_UNORM` | `DXGI_FORMAT_D16_UNORM` |
| `D32_FLOAT` | `DXGI_FORMAT_R32_FLOAT` | `DXGI_FORMAT_D32_FLOAT` |

Sources: [src/gpu/d3d12/SDL_gpu_d3d12.c:275-490]()

**Metal Format Conversion**

Metal uses `SDLToMetal_TextureFormat()` with `@available` checks to handle platform-specific availability for formats like BC compression on iOS.

Sources: [src/gpu/metal/SDL_gpu_metal.m:92-211]()

## Vulkan Backend Implementation

The Vulkan backend features an aggressive memory sub-allocation strategy and descriptor set management.

### Vulkan Memory Allocation Strategy

Vulkan uses a tiered allocation system to reduce the number of `vkAllocateMemory` calls, which are expensive operations.

| Constant | Value | Purpose |
|----------|-------|---------|
| `SMALL_ALLOCATION_THRESHOLD` | 2 MiB | Allocations smaller than this use sub-allocation |
| `SMALL_ALLOCATION_SIZE` | 16 MiB | Block size for sub-allocators |
| `LARGE_ALLOCATION_INCREMENT` | 64 MiB | Increment for large dedicated allocations |

Sources: [src/gpu/vulkan/SDL_gpu_vulkan.c:75-77]()

**Memory Allocator Data Space**

```mermaid
graph TB
    subgraph "VulkanMemoryAllocator [src/gpu/vulkan/SDL_gpu_vulkan.c:488]"
        subAllocators["subAllocators[VK_MAX_MEMORY_TYPES]"]
    end
    
    subgraph "VulkanMemorySubAllocator"
        allocations["allocations[]: VulkanMemoryAllocation**"]
        sortedFreeRegions["sortedFreeRegions[]: VulkanMemoryFreeRegion**"]
    end
    
    subgraph "VulkanMemoryAllocation"
        vkMem["memory: VkDeviceMemory [src/video/khronos/vulkan/vulkan_core.h:106]"]
        usedRegions["usedRegions[]: VulkanMemoryUsedRegion**"]
    end
    
    subAllocators --> allocations
    allocations --> vkMem
    allocations --> usedRegions
```

Sources: [src/gpu/vulkan/SDL_gpu_vulkan.c:488-546](), [src/video/khronos/vulkan/vulkan_core.h:106]()

### Vulkan Descriptor Set Management

The Vulkan backend manages descriptor sets via a `DescriptorSetCache` associated with each command buffer. It pools sets based on `DescriptorSetLayoutID` and uses `DESCRIPTOR_POOL_SIZE` for pool increments.

Sources: [src/gpu/vulkan/SDL_gpu_vulkan.c:766-860](), [src/gpu/vulkan/SDL_gpu_vulkan.c:79]()

## Direct3D 12 Backend Implementation

The D3D12 backend manages GPU-visible descriptor heaps and root signatures.

**D3D12 Descriptor Heaps**

The backend allocates large heaps to minimize binding overhead.

| Heap Type | Size (Descriptors) | Purpose |
|-----------|-------------------|---------|
| View Heap | 65536 | CBV, SRV, UAV |
| Sampler Heap | 2048 | Samplers |
| Staging Heap | 1024 | Staging/Upload |

Sources: [src/gpu/d3d12/SDL_gpu_d3d12.c:130-132]()

## Metal Backend Implementation

The Metal backend maps SDL resources to Objective-C protocols like `id<MTLBuffer>` and `id<MTLTexture>`.

**Metal Buffer Slots**

Metal reserves lower indices for internal uniforms (such as blit parameters). SDL vertex buffers are offset by `METAL_FIRST_VERTEX_BUFFER_SLOT`.

| Index Range | Usage |
|-------------|-------|
| 0 - 13 | Reserved/Internal |
| 14 - 29 | Vertex Buffers (16 total) |

Sources: [src/gpu/metal/SDL_gpu_metal.m:39]()

## OpenXR Integration

SDL_GPU supports OpenXR for VR/AR applications. This integration requires specific initialization of the XR loader, especially on Android.

**OpenXR Initialization Flow**

```mermaid
graph LR
    subgraph "XR Loader [src/gpu/xr/SDL_openxrdyn.c]"
        LoadLib["SDL_OpenXR_LoadLibrary() [src/gpu/xr/SDL_openxrdyn.c:95]"]
        InitLoader["InitializeAndroidLoader() [src/gpu/xr/SDL_gpu_openxr.c:39]"]
    end
    
    subgraph "GPU Device Creation"
        XR_Init["SDL_OPENXR_INTERNAL_GPUInitOpenXR() [src/gpu/xr/SDL_gpu_openxr.c:90]"]
        EnumLayers["xrEnumerateApiLayerProperties()"]
        CreateInst["xrCreateInstance()"]
    end
    
    LoadLib --> InitLoader
    InitLoader --> XR_Init
    XR_Init --> EnumLayers
    EnumLayers --> CreateInst
```

Sources: [src/gpu/xr/SDL_gpu_openxr.c:39-143](), [src/gpu/xr/SDL_openxrdyn.c:95-176]()

**Android OpenXR Specifics**

On Android, the OpenXR loader must be initialized before any other XR calls. SDL handles the JNI context (`JNIEnv` and `JavaVM`) and the Android Activity during instance creation using `XrInstanceCreateInfoAndroidKHR`.

Sources: [src/gpu/xr/SDL_gpu_openxr.c:144-158]()

## Command Submission and Synchronization

All backends use command buffer structures that track state and lifecycle through a common header.

**Command Buffer Common Header**

The `CommandBufferCommonHeader` is shared across backends to track the status of render, compute, and copy passes.

```mermaid
graph TB
    subgraph "CommandBufferCommonHeader [src/gpu/SDL_sysgpu.h:85]"
        device["device: SDL_GPUDevice*"]
        render_pass["render_pass: RenderPass [src/gpu/SDL_sysgpu.h:66]"]
        compute_pass["compute_pass: ComputePass [src/gpu/SDL_sysgpu.h:52]"]
        submitted["submitted: bool"]
    end
    
    subgraph "Pass State"
        in_progress["in_progress: bool [src/gpu/SDL_sysgpu.h:49]"]
    end
    
    render_pass --> in_progress
    compute_pass --> in_progress
```

Sources: [src/gpu/SDL_sysgpu.h:49-97]()

**Submission Mechanisms**

- **Vulkan**: Uses `vkQueueSubmit` with a `VkFence`. Fences are tracked via `VulkanFenceHandle` with atomic reference counting.
- **D3D12**: Uses `ID3D12CommandQueue::ExecuteCommandLists` and `ID3D12Fence`.
- **Metal**: Uses `[MTLCommandBuffer commit]`.

Sources: [src/gpu/vulkan/SDL_gpu_vulkan.c:482-486](), [src/gpu/d3d12/SDL_gpu_d3d12.c:127-128](), [src/gpu/metal/SDL_gpu_metal.m:61]()

## Built-in Blit Resources

Backends include pre-compiled or runtime-compiled shaders for blitting operations (e.g., texture copying with format conversion).

- **D3D12**: Uses pre-compiled DXIL headers such as `D3D12_Blit.h`.
- **Metal**: Uses runtime-compiled MSL from `Metal_Blit.h`.
- **Vulkan**: Uses SPIR-V shaders.

Sources: [src/gpu/d3d12/SDL_gpu_d3d12.c:43-57](), [src/gpu/metal/SDL_gpu_metal.m:77]()

---

# Page: Surface and Pixel Manipulation

# Surface and Pixel Manipulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- include/SDL3/SDL_pixels.h
- include/SDL3/SDL_surface.h
- src/video/SDL_RLEaccel.c
- src/video/SDL_blit.c
- src/video/SDL_blit.h
- src/video/SDL_blit_0.c
- src/video/SDL_blit_1.c
- src/video/SDL_blit_A.c
- src/video/SDL_blit_N.c
- src/video/SDL_blit_auto.c
- src/video/SDL_blit_auto.h
- src/video/SDL_blit_slow.c
- src/video/SDL_pixels.c
- src/video/SDL_pixels_c.h
- src/video/SDL_surface.c
- src/video/sdlgenblit.pl
- test/testautomation_pixels.c
- test/testautomation_render.c
- test/testautomation_surface.c

</details>



## Purpose and Scope

SDL surfaces (`SDL_Surface`) are CPU-accessible pixel buffers stored in system RAM. They provide the fundamental data structure for software-based image manipulation, supporting operations including blitting (pixel copying), format conversion, alpha blending, color keying, and geometric transformations. [include/SDL3/SDL_surface.h:25-31]()

Surfaces exist independently from GPU resources and serve multiple purposes:
- Loading and saving image files (BMP, PNG, JPG). [include/SDL3/SDL_surface.h:32-37]()
- Software rendering and pixel manipulation. [include/SDL3/SDL_surface.h:25-27]()
- Intermediate storage before uploading to GPU textures.
- Fallback rendering path when hardware acceleration is unavailable.

This page covers surface lifecycle, pixel access patterns, blitting operations, and integration points with SDL's rendering systems. For detailed pixel format encoding and color space interpretation, see [Pixel Format System](#3.3.1). For the optimized blitting implementation including SIMD paths and RLE acceleration details, see [Optimized Blitting Pipeline](#3.3.2). For image loading details, see [Image I/O and Format Support](#3.3.3).

Sources: [include/SDL3/SDL_surface.h:22-42](), [src/video/SDL_surface.c:1-50]()

---

## SDL_Surface Structure

The `SDL_Surface` structure represents a rectangular array of pixels stored in CPU-accessible memory.

### Core Structure Definition

The `SDL_Surface` structure is defined in [include/SDL3/SDL_surface.h:138-150]() with the following layout:

**SDL_Surface Core Fields**

```mermaid
graph TB
    subgraph "Public SDL_Surface Fields [include/SDL3/SDL_surface.h]"
        Surface["SDL_Surface"]
        Surface --> flags["flags: SDL_SurfaceFlags"]
        Surface --> format["format: SDL_PixelFormat"]
        Surface --> dimensions["w, h: int"]
        Surface --> pitch["pitch: int"]
        Surface --> pixels["pixels: void*"]
        Surface --> refcount["refcount: int"]
        Surface --> reserved["reserved: void*"]
    end
    
    subgraph "Internal Data Space [src/video/SDL_surface.c]"
        Surface --> fmt["fmt: SDL_PixelFormatDetails*"]
        Surface --> palette["palette: SDL_Palette*"]
        Surface --> map["map: SDL_BlitMap"]
        Surface --> clip_rect["clip_rect: SDL_Rect"]
        Surface --> colorspace["colorspace: SDL_Colorspace"]
    end
    
    subgraph "System Flags [include/SDL3/SDL_surface.h]"
        flags --> F1["SDL_SURFACE_PREALLOCATED"]
        flags --> F2["SDL_SURFACE_LOCK_NEEDED"]
        flags --> F3["SDL_SURFACE_LOCKED"]
        flags --> F4["SDL_SURFACE_SIMD_ALIGNED"]
    end
```

Sources: [include/SDL3/SDL_surface.h:138-150](), [src/video/SDL_surface.c:137-148]()

### Surface Flags

| Flag | Description |
|------|-------------|
| `SDL_SURFACE_PREALLOCATED` | Surface uses externally-managed pixel memory. [include/SDL3/SDL_surface.h:70]() |
| `SDL_SURFACE_LOCK_NEEDED` | Surface requires locking before pixel access. [include/SDL3/SDL_surface.h:71]() |
| `SDL_SURFACE_LOCKED` | Surface is currently locked. [include/SDL3/SDL_surface.h:72]() |
| `SDL_SURFACE_SIMD_ALIGNED` | Pixel memory is SIMD-aligned for performance. [include/SDL3/SDL_surface.h:73]() |

The `SDL_MUSTLOCK(S)` macro evaluates whether a surface requires locking based on the `SDL_SURFACE_LOCK_NEEDED` flag. [include/SDL3/SDL_surface.h:80]()

Sources: [include/SDL3/SDL_surface.h:68-80](), [src/video/SDL_surface.c:51-60]()

---

## Surface Creation and Lifecycle

### Creation Functions

**Surface Creation Path**

```mermaid
graph TB
    App["Application"]
    
    App --> CreateSurface["SDL_CreateSurface() [src/video/SDL_surface.c:195]"]
    App --> CreateSurfaceFrom["SDL_CreateSurfaceFrom() [src/video/SDL_surface.c:267]"]
    
    CreateSurface --> SizeCalc["SDL_CalculateSurfaceSize() [src/video/SDL_surface.c:97]"]
    SizeCalc --> Malloc["SDL_aligned_alloc()"]
    Malloc --> Init["SDL_InitializeSurface() [src/video/SDL_surface.c:137]"]
    
    CreateSurfaceFrom --> Init
    
    Init --> PmtDetails["SDL_GetPixelFormatDetails()"]
    Init --> DefaultCS["SDL_GetDefaultColorspaceForFormat()"]
    Init --> Clip["clip_rect = {0, 0, w, h}"]
```

**`SDL_CreateSurface(int width, int height, SDL_PixelFormat format)`**

Creates a new surface with SDL-managed pixel memory:
- Calculates required size and pitch using `SDL_CalculateSurfaceSize()`. [src/video/SDL_surface.c:215]()
- Allocates SIMD-aligned memory using `SDL_aligned_alloc()` if the `SDL_HINT_SURFACE_ALIGNED_MEMORY` is enabled. [src/video/SDL_surface.c:232-237]()
- Initializes the surface via `SDL_InitializeSurface()`. [src/video/SDL_surface.c:226]()

**`SDL_CreateSurfaceFrom(int width, int height, SDL_PixelFormat format, void *pixels, int pitch)`**

Wraps existing pixel data without copying:
- Sets the `SDL_SURFACE_PREALLOCATED` flag. [src/video/SDL_surface.c:141]()
- Caller is responsible for the lifetime of the `pixels` buffer. [include/SDL3/SDL_surface.h:179-180]()

Sources: [src/video/SDL_surface.c:195-289](), [include/SDL3/SDL_surface.h:156-204]()

### Destruction

`SDL_DestroySurface(SDL_Surface *surface)` cleans up associated resources:
- Decrements `refcount`. [src/video/SDL_surface.c:482]()
- Frees RLE acceleration data via `SDL_FreeRLE()`. [src/video/SDL_surface.c:491]()
- Releases the `SDL_Palette` if present. [src/video/SDL_surface.c:496]()
- Frees pixel memory if not `SDL_SURFACE_PREALLOCATED`. [src/video/SDL_surface.c:510-512]()

Sources: [src/video/SDL_surface.c:477-521]()

---

## Pixel Access and Locking

### Direct Pixel Access

For surfaces without `SDL_SURFACE_LOCK_NEEDED`, the `pixels` pointer can be accessed directly.

**Pixel Memory Layout**
- `pitch`: The distance in bytes between rows of pixels. [include/SDL3/SDL_surface.h:144]()
- Memory is row-major, top row first. [include/SDL3/SDL_surface.h:113]()
- Pitch calculation accounts for alignment (usually 4-byte aligned for performance). [src/video/SDL_surface.c:83-88]()

Sources: [include/SDL3/SDL_surface.h:112-132](), [src/video/SDL_surface.c:67-95]()

### Surface Locking

Surfaces with RLE acceleration or those requiring hardware synchronization must be locked.

- `SDL_LockSurface(SDL_Surface *surface)`: Prepares the surface for direct pixel access. [include/SDL3/SDL_surface.h:470-496]()
- `SDL_UnlockSurface(SDL_Surface *surface)`: Re-enables optimized blitting paths (like RLE). [include/SDL3/SDL_surface.h:501-510]()

Sources: [include/SDL3/SDL_surface.h:470-510](), [src/video/SDL_surface.c:51-60]()

---

## Blitting Operations

Blitting is the process of copying pixels from a source to a destination surface.

### Blit Pipeline Overview

SDL uses a specialized dispatch system to select the fastest blitting function for a given format pair.

**Blit Function Dispatch**

```mermaid
graph TB
    Start["SDL_BlitSurface() [src/video/SDL_surface.c]"] --> Clip["Rectangle Clipping"]
    Clip --> Map["SDL_CalculateBlit() [src/video/SDL_blit.c:188]"]
    
    Map --> Identity{"Identity Blit?"}
    Identity -- Yes --> Copy["SDL_BlitCopy() [src/video/SDL_blit_copy.c]"]
    
    Identity -- No --> RLE{"RLE Enabled?"}
    RLE -- Yes --> RLEFunc["SDL_RLEBlit() [src/video/SDL_RLEaccel.c]"]
    
    RLE -- No --> Auto{"Optimized Blitter?"}
    Auto -- Yes --> AutoFunc["SDL_CalculateBlitN/A/0/1() [src/video/SDL_blit.c]"]
    Auto -- No --> Slow["SDL_Blit_Slow() [src/video/SDL_blit_slow.c:54]"]
    
    Copy --> Exec["RunBlit(SDL_BlitInfo)"]
    RLEFunc --> Exec
    AutoFunc --> Exec
    Slow --> Exec
```

- **Identity Blit**: Used when formats match and no effects (alpha, colorkey) are active. [src/video/SDL_blit.c:222-226]()
- **Optimized Blitters**: Handled by `SDL_CalculateBlitN` (N-bit), `SDL_CalculateBlitA` (Alpha), etc. [src/video/SDL_blit.c:236-241]()
- **Slow Blit**: The universal fallback blitter that handles all unoptimized cases using per-pixel conversion via `DISEMBLE_RGBA` and `ASSEMBLE_RGBA` macros. [src/video/SDL_blit_slow.c:54-141]()

Sources: [src/video/SDL_blit.c:189-250](), [src/video/SDL_blit.h:80-114](), [src/video/SDL_blit_slow.c:54-81]()

### Blit Map and Caching

The `SDL_BlitMap` structure caches the blit function and modulation data to avoid repeated calculations. [src/video/SDL_blit.h:94-105]()

| Field | Role |
|-------|------|
| `blit` | The selected `SDL_Blit` function pointer. [src/video/SDL_blit.h:97]() |
| `info` | `SDL_BlitInfo` containing pointers and pitch for the operation. [src/video/SDL_blit.h:99]() |
| `dst_palette_version` | Used to detect if the destination palette has changed. [src/video/SDL_blit.h:103]() |

Sources: [src/video/SDL_blit.h:94-105](), [src/video/SDL_blit.c:191-210]()

---

## Alpha Blending and Modulation

Surfaces support several software-based blending effects:

- **Alpha Blending**: Configured via `SDL_SetSurfaceBlendMode()`. [src/video/SDL_surface.c:871-916]()
- **Color Key**: Binary transparency via `SDL_SetSurfaceColorKey()`. [src/video/SDL_surface.c:633-662]()
- **Modulation**: Multiplying source pixels by a color (`SDL_SetSurfaceColorMod`) or alpha (`SDL_SetSurfaceAlphaMod`) value. [src/video/SDL_surface.c:783-833]()

Sources: [src/video/SDL_surface.c:633-916](), [include/SDL3/SDL_surface.h:771-958]()

---

## Performance Considerations

### Optimized Paths
SDL provides SIMD-accelerated blitters for common formats:
- **SSE2**: Optimized alpha blending for 888 formats. [src/video/SDL_blit_A.c:176-210]()
- **AltiVec**: Optimized swizzling and prefetching for PowerPC. [src/video/SDL_blit_N.c:45-163]()
- **SVE2**: ARM-specific optimizations for alpha and N-bit blitting. [src/video/SDL_blit_A.c:28-30](), [src/video/SDL_blit_N.c:29-31]()

### Pixel Expansion
SDL uses lookup tables (`SDL_expand_byte`) to expand partial bytes (e.g., 5-bit color) to the full 8-bit range during blitting to maintain accuracy. [src/video/SDL_pixels.c:128-138]()

Sources: [src/video/SDL_blit_A.c:172-210](), [src/video/SDL_pixels.c:92-143](), [src/video/SDL_blit.h:128-134]()

---

# Page: Pixel Format System

# Pixel Format System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- include/SDL3/SDL_pixels.h
- include/SDL3/SDL_surface.h
- src/video/SDL_RLEaccel.c
- src/video/SDL_blit.c
- src/video/SDL_blit.h
- src/video/SDL_blit_0.c
- src/video/SDL_blit_1.c
- src/video/SDL_blit_A.c
- src/video/SDL_blit_N.c
- src/video/SDL_blit_auto.c
- src/video/SDL_blit_auto.h
- src/video/SDL_blit_slow.c
- src/video/SDL_pixels.c
- src/video/SDL_pixels_c.h
- src/video/SDL_surface.c
- src/video/sdlgenblit.pl
- test/testautomation_pixels.c
- test/testautomation_render.c
- test/testautomation_surface.c
- test/testcolorspace.c

</details>



The Pixel Format System defines how SDL represents and manipulates pixel data in memory. This system provides format enumeration, classification, color component extraction/packing, palette management, and utilities for converting between different pixel representations.

For information about surface-level pixel manipulation, see [Surface and Pixel Manipulation](). For pixel blitting operations, see [Optimized Blitting Pipeline]().

## Format Enumeration and Encoding

SDL defines pixel formats using a compact 32-bit encoding scheme that embeds type, ordering, layout, and size information directly in the format constant.

### Format Constant Encoding

```mermaid
graph LR
    subgraph "SDL_PixelFormat 32-bit Value"
        FLAG["Bits 31-28<br/>Flag (0x1)"]
        TYPE["Bits 27-24<br/>SDL_PixelType"]
        ORDER["Bits 23-20<br/>Order"]
        LAYOUT["Bits 19-16<br/>Layout"]
        BITS["Bits 15-8<br/>Bits per pixel"]
        BYTES["Bits 7-0<br/>Bytes per pixel"]
    end
    
    FLAG --> DEFINE["SDL_DEFINE_PIXELFORMAT()<br/>macro"]
    TYPE --> DEFINE
    ORDER --> DEFINE
    LAYOUT --> DEFINE
    BITS --> DEFINE
    BYTES --> DEFINE
    
    DEFINE --> CONST["SDL_PIXELFORMAT_ARGB8888<br/>0x16362004"]
```

Sources: [include/SDL3/SDL_pixels.h:259-261]()

The `SDL_DEFINE_PIXELFORMAT` macro constructs format constants from component values:

```c
#define SDL_DEFINE_PIXELFORMAT(type, order, layout, bits, bytes) \
    ((1 << 28) | ((type) << 24) | ((order) << 20) | ((layout) << 16) | \
     ((bits) << 8) | ((bytes) << 0))
```

For FourCC formats (YUV, MJPEG), the `SDL_DEFINE_PIXELFOURCC` macro is used instead, which packs four characters into a 32-bit value.

Sources: [include/SDL3/SDL_pixels.h:235-261]()

### Format Type Hierarchy

```mermaid
graph TB
    FORMAT["SDL_PixelFormat"]
    
    FORMAT --> INDEXED["Indexed Formats<br/>SDL_PIXELTYPE_INDEX*"]
    FORMAT --> PACKED["Packed Formats<br/>SDL_PIXELTYPE_PACKED*"]
    FORMAT --> ARRAY["Array Formats<br/>SDL_PIXELTYPE_ARRAY*"]
    FORMAT --> FOURCC["FourCC Formats<br/>YUV/MJPEG"]
    
    INDEXED --> INDEX1["INDEX1LSB/MSB<br/>1 bit per pixel"]
    INDEXED --> INDEX2["INDEX2LSB/MSB<br/>2 bits per pixel"]
    INDEXED --> INDEX4["INDEX4LSB/MSB<br/>4 bits per pixel"]
    INDEXED --> INDEX8["INDEX8<br/>8 bits per pixel"]
    
    PACKED --> PACKED8["PACKED8<br/>RGB332"]
    PACKED --> PACKED16["PACKED16<br/>RGB565, ARGB4444, etc"]
    PACKED --> PACKED32["PACKED32<br/>ARGB8888, XRGB2101010, etc"]
    
    ARRAY --> ARRAYU8["ARRAYU8<br/>RGB24, BGR24"]
    ARRAY --> ARRAYU16["ARRAYU16<br/>RGB48, RGBA64"]
    ARRAY --> ARRAYU32["ARRAYU32<br/>Reserved"]
    ARRAY --> ARRAYF16["ARRAYF16<br/>RGB48_FLOAT, RGBA64_FLOAT"]
    ARRAY --> ARRAYF32["ARRAYF32<br/>RGB96_FLOAT, RGBA128_FLOAT"]
    
    FOURCC --> YUV["YV12, IYUV, YUY2<br/>UYVY, YVYU, NV12<br/>NV21, P010"]
    FOURCC --> MJPG["MJPG"]
```

Sources: [include/SDL3/SDL_pixels.h:134-150](), [include/SDL3/SDL_pixels.h:548-672]()

### Component Ordering

Packed formats specify component order using `SDL_PackedOrder`:
- `XRGB`, `RGBX` - RGB with unused bits.
- `ARGB`, `RGBA`, `ABGR`, `BGRA` - RGB with alpha.

Array formats specify order using `SDL_ArrayOrder`:
- `RGB`, `BGR` - Byte-ordered RGB.
- `RGBA`, `ARGB`, `BGRA`, `ABGR` - Byte-ordered with alpha.

Indexed formats specify bit ordering using `SDL_BitmapOrder`:
- `4321` (LSB first) - Rightmost pixel in low bits.
- `1234` (MSB first) - Leftmost pixel in high bits.

Sources: [include/SDL3/SDL_pixels.h:157-196]()

## Format Details and Classification

### SDL_PixelFormatDetails Structure

The `SDL_PixelFormatDetails` structure provides expanded information about a format, including bit masks and shifts used for component manipulation.

```mermaid
graph TB
    FMT["SDL_PixelFormat<br/>enum constant"]
    DETAILS["SDL_PixelFormatDetails"]
    
    FMT --> |"SDL_GetPixelFormatDetails()"| DETAILS
    
    DETAILS --> FORMAT["format<br/>Original enum value"]
    DETAILS --> BPP["bits_per_pixel<br/>bytes_per_pixel"]
    DETAILS --> MASKS["Rmask, Gmask<br/>Bmask, Amask"]
    DETAILS --> SHIFTS["Rshift, Gshift<br/>Bshift, Ashift"]
    DETAILS --> BITS["Rbits, Gbits<br/>Bbits, Abits"]
    
    MASKS --> EXTRACT["Component<br/>Extraction"]
    SHIFTS --> EXTRACT
    BITS --> LOOKUP["Lookup Table<br/>Selection"]
```

Sources: [include/SDL3/SDL_pixels.h:780-832](), [src/video/SDL_pixels.c:657-927]()

Format details are cached internally. The structure contains masks, shifts, and precision bits for each channel, allowing the software blitter to perform conversions without re-calculating these values from the format constant.

Sources: [src/video/SDL_pixels.c:557-655]()

### Classification Macros

SDL provides macros to classify format characteristics:

| Macro | Purpose | Example Usage |
|-------|---------|---------------|
| `SDL_ISPIXELFORMAT_INDEXED()` | Check if format uses palette | `INDEX8` → true |
| `SDL_ISPIXELFORMAT_PACKED()` | Check if components packed in integer | `ARGB8888` → true |
| `SDL_ISPIXELFORMAT_ARRAY()` | Check if components in byte array | `RGB24` → true |
| `SDL_ISPIXELFORMAT_ALPHA()` | Check if format has alpha channel | `RGBA8888` → true |
| `SDL_ISPIXELFORMAT_10BIT()` | Check if format is 10-bit | `XRGB2101010` → true |
| `SDL_ISPIXELFORMAT_FLOAT()` | Check if format uses floating point | `RGBA64_FLOAT` → true |
| `SDL_ISPIXELFORMAT_FOURCC()` | Check if format is FourCC (YUV) | `YV12` → true |

Sources: [include/SDL3/SDL_pixels.h:382-507]()

## Color Component Extraction and Packing

### Bit Expansion Lookup Tables

SDL uses pre-computed lookup tables to expand partial-bit color components (e.g., 5-bit or 6-bit) to a full 8-bit range (0-255).

```mermaid
graph LR
    BITS["Component Bits<br/>(e.g., 5-bit red)"]
    VALUE["Raw Value<br/>(0-31)"]
    
    BITS --> SELECT["Select Lookup Table<br/>SDL_expand_byte[bits]"]
    VALUE --> INDEX["Index into Table"]
    
    SELECT --> TABLE["lookup_5[]<br/>Pre-computed<br/>0→0, 31→255"]
    INDEX --> TABLE
    
    TABLE --> EXPANDED["8-bit Value<br/>(0-255)"]
```

Sources: [src/video/SDL_pixels.c:92-138](), [src/video/SDL_blit.h:27-28]()

The expansion tables map N-bit values to 8-bit values using bit replication. For 10-bit formats, a separate `SDL_expand_byte_10` table expands 8-bit values to 10-bit range.

Sources: [src/video/SDL_pixels.c:141-144]()

### Pixel Component Macros

The internal blit system defines macros for component extraction and packing:

**RGB Extraction:**
- `RGB_FROM_PIXEL(Pixel, fmt, r, g, b)`: Extracts R, G, B using bitmasks and `SDL_expand_byte`.
- `DISEMBLE_RGB(src, srcbpp, srcfmt, Pixel, r, g, b)`: Retrieves a pixel from memory and extracts components.

**RGBA Extraction:**
- `RGBA_FROM_PIXEL(Pixel, fmt, r, g, b, a)`: Extracts R, G, B, A.
- `DISEMBLE_RGBA(src, srcbpp, srcfmt, Pixel, r, g, b, a)`: Retrieves a pixel and extracts components.

Sources: [src/video/SDL_blit.h:129-228]()

### Color Mapping Functions

```mermaid
graph TB
    subgraph "Color to Pixel"
        RGB["r, g, b, a<br/>8-bit values"]
        FMT["SDL_PixelFormatDetails"]
        
        RGB --> MAP["SDL_MapRGBA()"]
        FMT --> MAP
        MAP --> PIXEL["Uint32 pixel"]
        
        PIXEL --> SHIFT["Shift components<br/>by Rshift, Gshift, etc"]
        SHIFT --> MASK["Apply masks<br/>Rmask, Gmask, etc"]
        MASK --> PACKED["Packed pixel value"]
    end
    
    subgraph "Pixel to Color"
        PIXEL2["Uint32 pixel"]
        FMT2["SDL_PixelFormatDetails"]
        
        PIXEL2 --> GET["SDL_GetRGBA()"]
        FMT2 --> GET
        
        GET --> EXTRACT["Extract components<br/>using masks/shifts"]
        EXTRACT --> EXPAND["Expand to 8-bit<br/>via lookup tables"]
        EXPAND --> RGB2["r, g, b, a<br/>8-bit values"]
    end
```

Sources: [src/video/SDL_pixels.c:1082-1224]()

Key functions:
- `SDL_MapRGB()` / `SDL_MapRGBA()`: Convert 8-bit component values to a pixel value for a specific format. [src/video/SDL_pixels.c:1082-1110]()
- `SDL_GetRGB()` / `SDL_GetRGBA()`: Extract 8-bit component values from a pixel value. [src/video/SDL_pixels.c:1153-1224]()
- `SDL_MapSurfaceRGBA()`: Surface-aware mapping that handles palettes if the surface is indexed. [include/SDL3/SDL_surface.h:698-706]()

## Palette System

### Palette Structure and Lifecycle

```mermaid
graph TB
    PAL["SDL_Palette"]
    COLORS["colors[]<br/>SDL_Color array"]
    NCOLORS["ncolors<br/>Number of entries"]
    REFCOUNT["refcount<br/>Reference count"]
    VERSION["version<br/>Modification counter"]
    
    PAL --> COLORS
    PAL --> NCOLORS
    PAL --> REFCOUNT
    PAL --> VERSION
    
    CREATE["SDL_CreatePalette(ncolors)"]
    SURFACE["SDL_Surface"]
    
    CREATE --> PAL
    PAL --> |"SDL_SetSurfacePalette()"| SURFACE
    SURFACE --> |"Increments refcount"| PAL
    
    SET["SDL_SetPaletteColors()"]
    SET --> |"Updates colors[]<br/>Increments version"| PAL
```

Sources: [include/SDL3/SDL_pixels.h:898-916](), [src/video/SDL_pixels.c:929-1080]()

The palette system supports reference counting, allowing multiple surfaces to share the same palette. The `version` field is incremented whenever colors are updated via `SDL_SetPaletteColors()`, signaling to the blit system that cached mappings (like the `palette_map` in `SDL_BlitInfo`) must be recalculated.

Sources: [src/video/SDL_pixels.c:1016-1025](), [src/video/SDL_pixels.c:1034-1080]()

### Palette Mapping for Blits

When blitting between different indexed surfaces or to an RGB surface, SDL uses a mapping table to accelerate the process.

```mermaid
graph LR
    SRC_PAL["Source Palette<br/>colors[256]"]
    DST_FMT["Destination Format<br/>RGB888"]
    
    SRC_PAL --> MAP["SDL_BlitMap<br/>palette_map hash"]
    DST_FMT --> MAP
    
    MAP --> CACHE["Cached pixel<br/>conversions"]
    
    INDEX["Palette Index<br/>(0-255)"]
    INDEX --> LOOKUP["Hash Table Lookup"]
    LOOKUP --> CACHE
    CACHE --> PIXEL["Destination Pixel"]
```

Sources: [src/video/SDL_blit.c:108-134](), [src/video/SDL_blit_slow.c:54-161]()

The `SDL_BlitMap` structure maintains `src_palette_version` and `dst_palette_version`. If these don't match the current palette versions, the mapping is invalidated and recalculated.

Sources: [src/video/SDL_blit.h:94-105]()

## Format Conversion Utilities

### Format Detection

SDL provides utilities to identify a pixel format based on bitmasks or to retrieve masks for a known format.

**SDL_GetPixelFormatForMasks()**: Finds the closest matching `SDL_PixelFormat` for a given bit depth and RGBA masks.

```mermaid
graph TB
    BPP["Bits per pixel"]
    MASKS["R/G/B/A masks"]
    
    BPP --> DETECT["SDL_GetPixelFormatForMasks()"]
    MASKS --> DETECT
    
    DETECT --> CHECK["Check common<br/>format patterns"]
    CHECK --> MATCH1["8 bpp → INDEX8 or RGB332"]
    CHECK --> MATCH2["16 bpp → RGB565, ARGB1555, etc"]
    CHECK --> MATCH3["24 bpp → RGB24 or BGR24"]
    CHECK --> MATCH4["32 bpp → ARGB8888, XRGB8888, etc"]
    
    MATCH1 --> FORMAT["SDL_PixelFormat"]
    MATCH2 --> FORMAT
    MATCH3 --> FORMAT
    MATCH4 --> FORMAT
```

Sources: [src/video/SDL_pixels.c:399-548]()

**SDL_GetMasksForPixelFormat()**: Decomposes a format constant into its constituent masks and bit depth.

Sources: [src/video/SDL_pixels.c:227-397]()

## Colorspace Integration

Pixel formats are closely tied to colorspaces, which define how the numeric values in the pixels map to real-world colors.

```mermaid
graph TB
    SURFACE["SDL_Surface"]
    FORMAT["format<br/>SDL_PIXELFORMAT_RGBA8888"]
    COLORSPACE["colorspace<br/>SDL_COLORSPACE_SRGB"]
    FMT_DETAILS["SDL_PixelFormatDetails<br/>masks, shifts, bits"]
    
    SURFACE --> FORMAT
    SURFACE --> COLORSPACE
    
    FORMAT --> |"SDL_GetPixelFormatDetails()"| FMT_DETAILS
    FORMAT --> |"SDL_GetDefaultColorspaceForFormat()"| DEFAULT_CS["Default Colorspace"]
    
    FMT_DETAILS --> PIXEL_OPS["Pixel component<br/>extraction/packing"]
    COLORSPACE --> COLOR_OPS["Color interpretation<br/>sRGB, linear, HDR"]
    
    PIXEL_OPS --> BLIT["Blit operations"]
    COLOR_OPS --> BLIT
```

Sources: [src/video/SDL_surface.c:137-189](), [src/video/SDL_pixels_c.h:33]()

When a surface is created, if no colorspace is specified, SDL assigns a default based on the format:
- **YUV Formats**: Typically assigned `SDL_COLORSPACE_BT709_FULL` or similar.
- **Floating Point Formats**: Assigned `SDL_COLORSPACE_SRGB_LINEAR`.
- **Standard RGB Formats**: Assigned `SDL_COLORSPACE_SRGB`.

Sources: [src/video/SDL_surface.c:169-173]()

## Blit System Integration

The pixel format system drives the software blitting pipeline. `SDL_CalculateBlit()` selects the most appropriate blit function based on source and destination formats, flags (like colorkey or alpha blending), and CPU features.

```mermaid
graph TB
    SRC["Source Surface<br/>format, palette"]
    DST["Destination Surface<br/>format, palette"]
    
    SRC --> MAP["SDL_BlitMap"]
    DST --> MAP
    
    MAP --> VALIDATE["SDL_CalculateBlit()<br/>Select blit function"]
    
    VALIDATE --> IDENTITY["Identity check<br/>Same format?"]
    IDENTITY --> |"Yes"| COPY["SDL_BlitCopy<br/>memcpy"]
    IDENTITY --> |"No"| SELECT["Select converter"]
    
    SELECT --> AUTO["Auto-generated<br/>format converters"]
    SELECT --> OPTIMIZED["Hand-optimized<br/>SIMD converters"]
    SELECT --> SLOW["SDL_Blit_Slow<br/>Generic converter"]
    
    AUTO --> BLIT_INFO["SDL_BlitInfo<br/>src_fmt, dst_fmt<br/>conversion params"]
    OPTIMIZED --> BLIT_INFO
    SLOW --> BLIT_INFO
```

Sources: [src/video/SDL_blit.c:188-218](), [src/video/SDL_blit.c:134-184]()

The system uses `SDL_ChooseBlitFunc` to iterate through a table of available blitters, matching the source/destination format pair and required flags. If no optimized blitter is found, it falls back to `SDL_Blit_Slow`.

Sources: [src/video/SDL_blit.c:134-184](), [src/video/SDL_blit_slow.c:54-161]()

---

# Page: Optimized Blitting Pipeline

# Optimized Blitting Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- include/SDL3/SDL_intrin.h
- include/SDL3/SDL_pixels.h
- include/SDL3/SDL_surface.h
- src/audio/SDL_audiotypecvt.c
- src/render/SDL_yuv_sw.c
- src/video/SDL_RLEaccel.c
- src/video/SDL_blit.c
- src/video/SDL_blit.h
- src/video/SDL_blit_0.c
- src/video/SDL_blit_1.c
- src/video/SDL_blit_A.c
- src/video/SDL_blit_N.c
- src/video/SDL_blit_auto.c
- src/video/SDL_blit_auto.h
- src/video/SDL_blit_copy.c
- src/video/SDL_blit_slow.c
- src/video/SDL_fillrect.c
- src/video/SDL_pixels.c
- src/video/SDL_pixels_c.h
- src/video/SDL_stretch.c
- src/video/SDL_surface.c
- src/video/SDL_surface_c.h
- src/video/arm/SDL_sve2_blit_A.c
- src/video/arm/SDL_sve2_blit_A.h
- src/video/arm/SDL_sve2_blit_N.c
- src/video/arm/SDL_sve2_blit_N.h
- src/video/arm/SDL_sve2_extension.h
- src/video/arm/SDL_sve2_swizzle.h
- src/video/sdlgenblit.pl
- src/video/windows/SDL_windowsshape.c
- src/video/x11/SDL_x11shape.c
- test/testautomation_intrinsics.c
- test/testautomation_main.c
- test/testautomation_pixels.c
- test/testautomation_render.c
- test/testautomation_surface.c

</details>



This document describes SDL's optimized surface blitting system, which efficiently copies pixel data between `SDL_Surface` objects with format conversion, blending, and color modulation. The system uses a caching mechanism and hierarchical function selection to choose the fastest possible blit implementation for each source-destination pair.

For information about the `SDL_Surface` structure itself and pixel manipulation operations, see Surface and Pixel Manipulation. For pixel format details, see Pixel Format System.

## Overview

The optimized blitting pipeline selects and caches the most efficient blit function based on surface formats, blend modes, color keys, and other parameters. When `SDL_BlitSurface()` is called, SDL validates a cached `SDL_BlitMap` structure that contains the optimal blit function pointer. If the cache is invalid (due to palette changes or first use), `SDL_CalculateBlit()` selects the best implementation from a hierarchy of specialized blitters.

### Blitting Pipeline Flow

```mermaid
graph TD
    App["SDL_BlitSurface()"]
    ClipCheck["SDL_GetRectClick(): Clip rectangles"]
    ValidMap["SDL_ValidateMap(): Check BlitMap cache"]
    ValidQ{"BlitMap valid?"}
    CalcBlit["SDL_CalculateBlit(): Select optimal blit function"]
    UpdateMap["Store selected function in SDL_BlitMap"]
    CallBlit["Execute cached blit function"]
    LockSurfaces["SDL_LockSurface() if needed"]
    SetupInfo["Setup SDL_BlitInfo parameters"]
    RunBlit["Run blit loop (SIMD/RLE/Slow)"]
    UnlockSurfaces["SDL_UnlockSurface()"]
    Done["Return"]
    
    App --> ClipCheck
    ClipCheck --> ValidMap
    ValidMap --> ValidQ
    ValidQ -->|Invalid| CalcBlit
    ValidQ -->|Valid| CallBlit
    CalcBlit --> UpdateMap
    UpdateMap --> CallBlit
    CallBlit --> LockSurfaces
    LockSurfaces --> SetupInfo
    SetupInfo --> RunBlit
    RunBlit --> UnlockSurfaces
    UnlockSurfaces --> Done
```

Sources: [src/video/SDL_surface.c:1018-1095](), [src/video/SDL_blit.c:32-95]()

## BlitMap Cache System

The `SDL_BlitMap` structure caches the selected blit function and related parameters to avoid re-evaluating the optimal blitter on every call. The cache is invalidated when surface properties change, such as palette modifications or blend mode updates.

### SDL_BlitMap Structure

| Field | Type | Purpose |
|-------|------|---------|
| `identity` | `int` | Flag indicating if src and dst formats are identical |
| `blit` | `SDL_Blit` | Cached high-level blit function pointer |
| `data` | `void*` | Additional data (e.g., RLE encoded surface) |
| `info` | `SDL_BlitInfo` | Parameters for the blit operation |
| `dst_palette_version` | `Uint32` | Destination palette version for cache validation |
| `src_palette_version` | `Uint32` | Source palette version for cache validation |

The `SDL_BlitInfo` structure passed to blit functions contains all necessary parameters:

| Field | Type | Purpose |
|-------|------|---------|
| `src`, `dst` | `Uint8*` | Source and destination pixel pointers |
| `src_w`, `src_h`, `dst_w`, `dst_h` | `int` | Dimensions of blit region |
| `src_pitch`, `dst_pitch` | `int` | Bytes per row in source and destination |
| `src_fmt`, `dst_fmt` | `const SDL_PixelFormatDetails*` | Pixel format details |
| `flags` | `int` | Blit operation flags (blend mode, colorkey, RLE) |
| `r`, `g`, `b`, `a` | `Uint8` | Color and alpha modulation values |
| `colorkey` | `Uint32` | Color key value for transparency |
| `table` | `Uint8*` | Palette mapping table (for indexed formats) |

Sources: [src/video/SDL_blit.h:56-105]()

### Cache Validation Process

```mermaid
graph TD
    Validate["SDL_ValidateMap()"]
    CheckSrc{"src valid?"}
    CheckDst{"dst valid?"}
    CheckPalSrc{"src palette changed?"}
    CheckPalDst{"dst palette changed?"}
    CalcBlit["SDL_CalculateBlit()"]
    UpdateInfo["Update SDL_BlitInfo structure"]
    Valid["Return valid"]
    
    Validate --> CheckSrc
    CheckSrc -->|No| CalcBlit
    CheckDst -->|No| CalcBlit
    CheckSrc -->|Yes| CheckDst
    CheckDst -->|Yes| CheckPalSrc
    CheckPalSrc -->|Yes| CalcBlit
    CheckPalSrc -->|No| CheckPalDst
    CheckPalDst -->|Yes| CalcBlit
    CheckPalDst -->|No| UpdateInfo
    CalcBlit --> UpdateInfo
    UpdateInfo --> Valid
```

Sources: [src/video/SDL_blit.c:32-95]()

## Blit Function Selection

The `SDL_CalculateBlit()` function implements a hierarchical selection process that checks for increasingly specialized blit functions before falling back to the generic slow blitter.

### Selection Hierarchy

```mermaid
graph TD
    Start["SDL_CalculateBlit()"]
    IdentityCheck{"Identity blit?<br/>(same format, no effects)"}
    IdentityBlit["SDL_BlitCopy: memcpy-based fast path"]
    RLECheck{"RLE acceleration<br/>available?"}
    RLEBlit["RLE blit functions"]
    CheckFormat{"Common format<br/>combination?"}
    AutoBlit["Auto-generated optimized blitters<br/>(SDL_blit_auto.c)"]
    Check0{"Indexed<br/>format?"}
    Blit0["SDL_CalculateBlit0():<br/>1/2/4/8-bit indexed blitters"]
    Check1{"Palette<br/>source?"}
    Blit1["SDL_CalculateBlit1():<br/>8-bit source blitters"]
    CheckN{"Standard<br/>RGB formats?"}
    BlitN["SDL_CalculateBlitN():<br/>Format-specific fast paths"]
    CheckA{"Alpha<br/>blending?"}
    BlitA["SDL_CalculateBlitA():<br/>Alpha blending blitters"]
    SlowBlit["SDL_Blit_Slow():<br/>Generic fallback"]
    Done["Store in SDL_BlitMap"]
    
    Start --> IdentityCheck
    IdentityCheck -->|Yes| IdentityBlit
    IdentityCheck -->|No| RLECheck
    RLECheck -->|Yes| RLEBlit
    RLECheck -->|No| CheckFormat
    CheckFormat -->|Yes| AutoBlit
    CheckFormat -->|No| Check0
    Check0 -->|Yes| Blit0
    Check0 -->|No| Check1
    Check1 -->|Yes| Blit1
    Check1 -->|No| CheckN
    CheckN -->|Yes| BlitN
    CheckN -->|No| CheckA
    CheckA -->|Yes| BlitA
    CheckA -->|No| SlowBlit
    
    IdentityBlit --> Done
    RLEBlit --> Done
    AutoBlit --> Done
    Blit0 --> Done
    Blit1 --> Done
    BlitN --> Done
    BlitA --> Done
    SlowBlit --> Done
```

Sources: [src/video/SDL_blit.c:97-217]()

### Blit Function Categories

| Category | Source File | Purpose | Example Use Cases |
|----------|-------------|---------|-------------------|
| Identity | `SDL_blit_copy.c` | Fast memcpy when formats match | Screen refresh, buffer swap |
| RLE | `SDL_RLEaccel.c` | Run-length encoded surfaces | Sprites with colorkey, transparent UI |
| Auto-generated | `SDL_blit_auto.c` | Generated 32-bit format conversions | ARGB8888 ↔ RGBA8888 |
| Indexed (0-bit) | `SDL_blit_0.c` | 1/2/4-bit indexed sources | Monochrome fonts, low-color icons |
| Indexed (1-bit) | `SDL_blit_1.c` | 8-bit indexed sources | Paletted images, retro graphics |
| N-bit | `SDL_blit_N.c` | Common RGB format conversions | RGB565 ↔ XRGB8888 conversions |
| Alpha | `SDL_blit_A.c` | Alpha blending operations | Translucent overlays, fading effects |
| Slow | `SDL_blit_slow.c` | Generic pixel-by-pixel fallback | Uncommon format pairs, HDR surfaces |

Sources: [src/video/SDL_blit.c:97-217](), [src/video/SDL_blit.h:108-114]()

## Identity Blits

Identity blits handle the special case where source and destination surfaces have identical formats and no color modulation, alpha blending, or color keying is required. This allows using fast memory copy operations.

The identity check in `SDL_CalculateBlit()` sets `map->identity = 1` when:
- `src->format == dst->format`
- No color modulation (`r == 255 && g == 255 && b == 255 && a == 255`)
- No color key (`!(info->flags & SDL_COPY_COLORKEY)`)
- Blend mode is `SDL_BLENDMODE_NONE`

Sources: [src/video/SDL_blit.c:97-217](), [src/video/SDL_blit_copy.c:1-150]()

## RLE Acceleration

Run-Length Encoding (RLE) provides a significant performance boost for surfaces with large transparent or repeated pixel regions, commonly used in sprites and UI elements with color keys or alpha channels.

### RLE Encoding Format

RLE encodes surfaces as a stream of segments: `<skip> <run> <data>`.
- `<skip>`: Number of transparent pixels to skip.
- `<run>`: Number of opaque pixels to copy.
- `<data>`: The actual pixel values to blit.

Two encoding schemes exist:
1. **Colorkey RLE**: For surfaces with binary transparency.
2. **Alpha RLE**: For surfaces with per-pixel alpha values.

RLE surfaces are marked with the `SDL_INTERNAL_SURFACE_RLEACCEL` flag. The encoded data is stored in `map->data` and freed when the surface is destroyed.

Sources: [src/video/SDL_RLEaccel.c:1-1850](), [src/video/SDL_blit.c:141-158]()

## Auto-Generated Optimized Blitters

SDL uses a generation script to produce hundreds of optimized blit functions for common 32-bit format conversions. These include SIMD implementations for SSE2, SSE4.1, AVX2, NEON, LSX, and LASX.

### Auto-Generated Blitter Selection

```mermaid
graph TD
    CheckFormats{"Both src and dst<br/>in auto-generated set?"}
    DetectCPU["Detect CPU capabilities:<br/>SDL_HasAVX2(), SDL_HasSSE2()"]
    SearchTable["Search SDL_GeneratedBlitFuncTable"]
    CheckCPU{"CPU supports<br/>blit variant?"}
    UseOptimized["Use SIMD-optimized blit"]
    UseGeneric["Use generic C blit"]
    StoreFunc["Store function pointer"]
    Continue["Continue to other blitters"]
    
    CheckFormats -->|Yes| DetectCPU
    CheckFormats -->|No| Continue
    DetectCPU --> SearchTable
    SearchTable --> CheckCPU
    CheckCPU -->|Yes| UseOptimized
    CheckCPU -->|No| UseGeneric
    UseOptimized --> StoreFunc
    UseGeneric --> StoreFunc
```

Sources: [src/video/SDL_blit_auto.c:1-20000](), [src/video/SDL_blit_auto.h:1-30]()

## Format-Specific Fast Paths

### SDL_CalculateBlitN: N-bit Format Conversions

Provides optimized blitters for common RGB format conversions, including SIMD variants.

**SIMD Implementations:**
- **SSE2/SSE4.1**: `Blit888to888SurfaceAlphaSSE2` [src/video/SDL_blit_A.c:176-243]().
- **AltiVec**: Includes cache prefetching control using `DST_CTRL` [src/video/SDL_blit_N.c:113-115]().
- **NEON/LSX**: Architecture-specific vector processing for ARM and LoongArch [include/SDL3/SDL_intrin.h:86-100]().

Sources: [src/video/SDL_blit_N.c:1-5000](), [src/video/SDL_blit_A.c:1-2000]()

## Generic Slow Blitter

The `SDL_Blit_Slow()` function serves as the universal fallback. It handles all possible pixel format combinations, scaling, and blend modes through a generic pixel-by-pixel approach.

### Slow Blitter Pipeline

```mermaid
graph TD
    Start["SDL_Blit_Slow()"]
    GetAccess["GetPixelAccessMethod():<br/>Index8, RGB, RGBA, 10Bit, Large"]
    InitScale["Initialize scaling increments"]
    LoopY["For each destination row"]
    LoopX["For each destination pixel"]
    CalcSrcPos["Calculate source position"]
    ReadSrc["Read source pixel using access method"]
    CheckColorkey{"Colorkey?"}
    CheckBlend{"Blending?"}
    ReadDst["Read destination pixel"]
    BlendPixel["ALPHA_BLEND_RGB()"]
    ConvertFormat["Convert to destination format"]
    WriteDst["Write destination pixel"]
    
    Start --> GetAccess
    GetAccess --> InitScale
    InitScale --> LoopY
    LoopY --> LoopX
    LoopX --> CalcSrcPos
    CalcSrcPos --> ReadSrc
    ReadSrc --> CheckColorkey
    CheckColorkey -->|Match| LoopX
    CheckColorkey -->|No match| CheckBlend
    CheckBlend -->|Yes| ReadDst
    ReadDst --> BlendPixel
    BlendPixel --> ConvertFormat
    CheckBlend -->|No| ConvertFormat
    ConvertFormat --> WriteDst
    WriteDst --> LoopX
```

Sources: [src/video/SDL_blit_slow.c:54-245]()

## Tiled and 9-Grid Blitting

SDL3 introduces specialized blitting modes for UI and background rendering:

- **Tiled Blitting**: Repeatedly blits a source surface to fill a destination area using `SDL_BlitSurfaceTiled` [include/SDL3/SDL_surface.h:614-633]().
- **9-Grid (Nine-Slice) Blitting**: Scales a surface while preserving corners or edges via `SDL_BlitSurface9Grid` [include/SDL3/SDL_surface.h:640-664]().

These operations leverage the underlying optimized blitting pipeline but include additional logic to handle coordinates and scaling segments. Scaling behavior is influenced by `SDL_ScaleMode` (Nearest, Linear, or PixelArt) [include/SDL3/SDL_surface.h:87-93]().

Sources: [include/SDL3/SDL_surface.h:614-664](), [src/video/SDL_surface.c:1150-1250]()

---

# Page: Image I/O and Format Support

# Image I/O and Format Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- build-scripts/check_stdlib_usage.py
- src/SDL_internal.h
- src/video/SDL_bmp.c
- src/video/SDL_stb.c
- src/video/SDL_stb_c.h
- src/video/SDL_yuv.c
- src/video/stb_image.h
- src/video/yuv2rgb/yuv_rgb.h
- src/video/yuv2rgb/yuv_rgb_common.h
- src/video/yuv2rgb/yuv_rgb_internal.h
- src/video/yuv2rgb/yuv_rgb_lsx.c
- src/video/yuv2rgb/yuv_rgb_lsx.h
- src/video/yuv2rgb/yuv_rgb_sse.c
- src/video/yuv2rgb/yuv_rgb_sse.h
- src/video/yuv2rgb/yuv_rgb_std.c
- src/video/yuv2rgb/yuv_rgb_std.h
- src/video/yuv2rgb/yuv_rgb_std_func.h
- test/testyuv.c
- test/testyuv_cvt.c
- test/testyuv_cvt.h

</details>



This document describes SDL3's built-in image loading and saving capabilities, covering BMP and PNG format support, format auto-detection, and the I/O abstraction layer. For general surface manipulation and blitting operations, see [Optimized Blitting Pipeline](#3.3.2). For pixel format conversion, see [Pixel Format System](#3.3.1).

## Overview and Scope

SDL3 provides native support for loading and saving images in two formats:
- **BMP (Windows Bitmap)**: Full read/write support with native implementation. [src/video/SDL_bmp.c:1-935]()
- **PNG (Portable Network Graphics)**: Read/write support via `stb_image` and `stb_image_write` integration. [src/video/SDL_stb.c:1-230]()

The image I/O system is built on SDL's `SDL_IOStream` abstraction, allowing images to be loaded from files, memory buffers, or custom I/O sources. All image operations return `SDL_Surface` objects in system RAM for CPU-side manipulation. [src/video/SDL_bmp.c:200-215]()

For loading other image formats (JPEG, TIFF, WebP, etc.), applications should use the [SDL_image](https://wiki.libsdl.org/SDL3_image) satellite library. [src/video/SDL_bmp.c:28-30]()

**Sources:** [src/video/SDL_bmp.c:1-35](), [src/video/SDL_stb.c:1-50](), [src/video/stb_image.h:1-42]()

## SDL_IOStream Abstraction Layer

All image loading and saving functions operate on `SDL_IOStream` objects rather than file paths directly. This abstraction provides a unified interface for various data sources.

### Data Flow for Image I/O

```mermaid
graph TB
    subgraph "I/O Sources"
        File["SDL_IOFromFile()<br/>File System"]
        Mem["SDL_IOFromMem()<br/>Memory Buffer"]
        Dynamic["SDL_IOFromDynamicMem()<br/>Growable Buffer"]
        Custom["SDL_IOFromReadWrite()<br/>Custom Callbacks"]
    end

    subgraph "I/O Abstraction"
        IOStream["SDL_IOStream<br/>(Abstract Interface)"]
    end
    
    subgraph "Image Operations"
        LoadBMP["SDL_LoadBMP_IO()"]
        SaveBMP["SDL_SaveBMP_IO()"]
        LoadPNG["SDL_LoadPNG_IO()"]
        SavePNG["SDL_SavePNG_IO()"]
        LoadSurface["SDL_LoadSurface_IO()"]
    end
    
    File --> IOStream
    Mem --> IOStream
    Dynamic --> IOStream
    Custom --> IOStream
    
    IOStream --> LoadBMP
    IOStream --> SaveBMP
    IOStream --> LoadPNG
    IOStream --> SavePNG
    IOStream --> LoadSurface
```

Each loading function accepts a `closeio` parameter that determines whether the `SDL_IOStream` is automatically closed after the operation completes (even on error). [src/video/SDL_bmp.c:200-202]()

**Sources:** [src/video/SDL_bmp.c:200-202](), [src/video/SDL_stb.c:173-190]()

## Format Detection and Auto-Loading

The generic `SDL_LoadSurface()` and `SDL_LoadSurface_IO()` functions automatically detect the image format by examining the file header signature.

### Loader Dispatch Logic

```mermaid
graph LR
    Start["SDL_LoadSurface_IO(src)"]
    DetectBMP["SDL_IsBMP(src)<br/>Check for 'BM' magic"]
    LoadBMP["SDL_LoadBMP_IO(src)"]
    LoadPNG["SDL_LoadPNG_IO(src)"]
    Surface["SDL_Surface*"]
    Error["NULL + SDL_SetError()"]
    
    Start --> DetectBMP
    DetectBMP -->|"magic[0]=='B' &&<br/>magic[1]=='M'"| LoadBMP
    DetectBMP -->|"else"| LoadPNG
    LoadBMP -->|"success"| Surface
    LoadBMP -->|"failure"| Error
    LoadPNG -->|"success"| Surface
    LoadPNG -->|"failure"| Error
```

The detection process involves reading the first 2 bytes from the stream. If they match the BMP signature (`'B'`, `'M'`), the BMP loader is invoked. [src/video/SDL_bmp.c:180-198]()

**Sources:** [src/video/SDL_bmp.c:180-198]()

## BMP Format Support

SDL implements a robust BMP loader and saver supporting multiple Windows DIB (Device Independent Bitmap) header versions.

### BMP Loading Architecture

```mermaid
graph TB
    Start["SDL_LoadBMP_IO(src, closeio)"]
    ValidateMagic["Validate BMP Magic<br/>'BM' signature"]
    ReadFileHeader["Read BITMAPFILEHEADER<br/>14 bytes"]
    ReadInfoHeader["Read BITMAPINFOHEADER<br/>or variants"]
    DetectVersion["Detect Header Version<br/>biSize check"]
    
    subgraph "Header Entities"
        V1["BITMAPCOREHEADER (12)"]
        V2["BITMAPINFOHEADER (40)"]
        V3["BITMAPV2INFOHEADER (52)"]
        V4["BITMAPV3INFOHEADER (56)"]
        V5["BITMAPV4HEADER (108)"]
        V6["BITMAPV5HEADER (124)"]
    end
    
    ParseMasks["Parse Color Masks<br/>BI_BITFIELDS"]
    LoadPalette["Load Color Palette<br/>SDL_Palette"]
    
    subgraph "Decoding Paths"
        Uncompressed["Read Raw Pixels<br/>BI_RGB"]
        RLE4["readRlePixels()<br/>BI_RLE4"]
        RLE8["readRlePixels()<br/>BI_RLE8"]
    end
    
    AlphaCorrect["CorrectAlphaChannel()"]
    CreateSurface["SDL_CreateSurface()"]
    
    Start --> ValidateMagic
    ValidateMagic --> ReadFileHeader
    ReadFileHeader --> ReadInfoHeader
    ReadInfoHeader --> DetectVersion
    DetectVersion --> V1
    DetectVersion --> V2
    DetectVersion --> V3
    DetectVersion --> V4
    DetectVersion --> V5
    DetectVersion --> V6
    
    V2 --> ParseMasks
    V3 --> ParseMasks
    V4 --> ParseMasks
    ParseMasks --> CreateSurface
    CreateSurface --> LoadPalette
    LoadPalette --> Uncompressed
    LoadPalette --> RLE4
    LoadPalette --> RLE8
    Uncompressed --> AlphaCorrect
    AlphaCorrect --> End["Return SDL_Surface*"]
```

**Sources:** [src/video/SDL_bmp.c:200-592]()

### RLE Compression Decoder

For `BI_RLE4` and `BI_RLE8` compressed BMPs, the loader implements a state machine decoder in `readRlePixels`. It handles encoded runs, absolute mode, and escape codes for end-of-line, end-of-bitmap, and delta positioning. [src/video/SDL_bmp.c:66-149]()

### Alpha Channel Correction

Many 32-bit BMPs contain an alpha channel that is uninitialized (all zeros). The function `CorrectAlphaChannel` scans the image; if all alpha values are zero, it forces them to `0xFF` (opaque) to prevent the image from being invisible when rendered. [src/video/SDL_bmp.c:151-178]()

### BMP Saving Architecture

The saver selects the output format based on surface properties. It defaults to `BITMAPV5HEADER` to support alpha transparency unless specific hints are set. [src/video/SDL_bmp.c:594-935]()

| Feature | Support | Notes |
|---------|---------|-------|
| **Bit Depths** | 1, 4, 8, 15, 16, 24, 32 | [src/video/SDL_bmp.c:368-427]() |
| **Compression** | BI_RGB, BI_RLE4, BI_RLE8, BI_BITFIELDS | [src/video/SDL_bmp.c:40-46]() |
| **Header Versions** | Core, V1, V2, V3, V4, V5 | [src/video/SDL_bmp.c:217-350]() |

**Sources:** [src/video/SDL_bmp.c:594-935](), [src/video/SDL_bmp.c:40-46]()

## stb_image Integration

SDL3 integrates `stb_image.h` internally to provide PNG and JPEG decoding support, particularly for the camera subsystem and generic loading.

### PNG and MJPG Loading

The integration is encapsulated in `src/video/SDL_stb.c`. SDL maps its `SDL_IOStream` callbacks to `stbi_io_callbacks` to allow `stb_image` to read directly from SDL's I/O abstraction. [src/video/SDL_stb.c:173-190]()

```mermaid
graph TB
    subgraph "SDL Code Entity Space"
        API["SDL_LoadPNG_IO()"]
        Wrap["SDL_LoadSTB_IO()"]
        Callbacks["stbi_io_callbacks"]
    end

    subgraph "stb_image Space"
        STBLoad["stbi_load_from_callbacks()"]
        PNGDec["PNG Decoder"]
        JPGDec["stbi__jpeg_load()"]
    end

    API --> Wrap
    Wrap --> STBLoad
    STBLoad --> Callbacks
    Callbacks -->|"IMG_LoadSTB_IO_read"| API
    STBLoad --> PNGDec
    STBLoad --> JPGDec
```

**Sources:** [src/video/SDL_stb.c:1-230](), [src/video/stb_image.h:1-150]()

### Format Conversion and YUV Support

The `stb` integration also handles conversion of Motion JPEG (MJPG) data to NV12 or other YUV formats via `SDL_ConvertPixels_STB`. This is used primarily for camera stream processing. [src/video/SDL_stb.c:113-170]()

- **MJPG to NV12**: Uses `stbi__jpeg_load` with a custom `stbi__nv12` destination to decode directly into planar YUV memory. [src/video/SDL_stb.c:86-110]()
- **Intermediate Conversions**: If a non-NV12 YUV format is requested, it decodes to NV12 first and then uses `SDL_ConvertPixelsAndColorspace` for the final conversion. [src/video/SDL_stb.c:140-148]()

**Sources:** [src/video/SDL_stb.c:86-170](), [src/video/SDL_yuv.c:50-182]()

### Security and Capabilities
- **Security**: `stb_image` is a public domain image loader. SDL uses it for PNG and JPEG decoding. [src/video/stb_image.h:1-20]()
- **Limitations**: SDL's `stb` integration specifically enables `STBI_ONLY_PNG` and `STBI_ONLY_JPEG` while disabling other formats like GIF and HDR to minimize footprint. [src/video/SDL_stb.c:57-62]()

## Implementation Details

### BMP Header Parsing
The loader identifies the header version by reading the `biSize` field. It supports the legacy `BITMAPCOREHEADER` (12 bytes) and the modern `BITMAPV5HEADER` (124 bytes). [src/video/SDL_bmp.c:217-350]()

### Palette Management
For indexed BMPs (1, 4, or 8-bit), SDL creates an `SDL_Palette` and populates it with colors read from the file. [src/video/SDL_bmp.c:454-500]()

### Row Padding
BMP files require rows to be aligned to 4-byte boundaries. The loader and saver calculate padding accordingly. [src/video/SDL_bmp.c:519-525]()

**Sources:** [src/video/SDL_bmp.c:217-350](), [src/video/SDL_bmp.c:454-500](), [src/video/SDL_bmp.c:519-525]()

---

# Page: HDR and Colorspace Management

# HDR and Colorspace Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- build-scripts/SDL_migration.cocci
- docs/README-migration.md
- include/SDL3/SDL_oldnames.h
- include/SDL3/SDL_render.h
- include/SDL3/SDL_video.h
- src/dynapi/SDL_dynapi.c
- src/dynapi/SDL_dynapi.sym
- src/dynapi/SDL_dynapi_overrides.h
- src/dynapi/SDL_dynapi_procs.h
- src/events/SDL_windowevents.c
- src/render/SDL_render.c
- src/render/SDL_sysrender.h
- src/video/SDL_sysvideo.h
- src/video/SDL_video.c
- test/testcolorspace.c

</details>



This document describes SDL3's colorspace and HDR (High Dynamic Range) management system, which spans across surfaces, 2D rendering, and the GPU API. SDL3 provides comprehensive support for managing color spaces, HDR output, and tone mapping to enable accurate color reproduction and HDR content display.

For general pixel format information, see [Pixel Format System](#3.3.1). For surface-specific operations, see [Surface and Pixel Manipulation](#3.3). For renderer-specific features, see [2D Rendering System (SDL_Renderer)](#3.1). For GPU-specific features, see [Modern GPU API (SDL_GPU)](#3.2).

## Overview

SDL3 encodes colorspace information as an `SDL_Colorspace` type (32-bit value) that defines how pixel data should be interpreted. A colorspace specifies:

- **Color type**: `SDL_COLOR_TYPE_RGB` or `SDL_COLOR_TYPE_YCBCR`
- **Color primaries**: `SDL_COLOR_PRIMARIES_*` (BT709, BT2020, etc.)
- **White point**: `SDL_WHITE_POINT_*` (D65, etc.)
- **Transfer characteristic**: `SDL_TRANSFER_CHARACTERISTICS_*` (sRGB, PQ, Linear, etc.)
- **Matrix coefficients**: `SDL_MATRIX_COEFFICIENTS_*` (BT709, BT2020, etc.)
- **Color range**: `SDL_COLOR_RANGE_FULL` or `SDL_COLOR_RANGE_LIMITED`
- **Chroma location**: `SDL_CHROMA_LOCATION_*` (LEFT, CENTER, TOPLEFT)

The colorspace value is constructed from these components using bit-field encoding defined in [include/SDL3/SDL_pixels.h:79-458](). The system supports HDR workflows by allowing linear color spaces with values exceeding 1.0, and provides tone mapping operators for conversion between different dynamic ranges.

Sources: [include/SDL3/SDL_pixels.h:79-458]()

## SDL_Colorspace Fundamentals

### Colorspace Bit Layout

Diagram: SDL_Colorspace Bit-Field Encoding

```mermaid
graph TB
    subgraph "SDL_Colorspace_32bit"
        CS["SDL_Colorspace"]
        
        BIT0_3["Bits 0-3"]
        BIT4_7["Bits 4-7"]
        BIT8_11["Bits 8-11"]
        BIT12_16["Bits 12-16"]
        BIT17_21["Bits 17-21"]
        BIT22_26["Bits 22-26"]
    end
    
    CS --> BIT0_3
    CS --> BIT4_7
    CS --> BIT8_11
    CS --> BIT12_16
    CS --> BIT17_21
    CS --> BIT22_26
    
    BIT0_3 --> TYPE["SDL_ColorType"]
    BIT4_7 --> RANGE["SDL_ColorRange"]
    BIT8_11 --> CHROMA["SDL_ChromaLocation"]
    BIT12_16 --> PRIM["SDL_ColorPrimaries"]
    BIT17_21 --> TRANSFER["SDL_TransferCharacteristics"]
    BIT22_26 --> MATRIX["SDL_MatrixCoefficients"]
    
    TYPE --> RGB["SDL_COLOR_TYPE_RGB = 0"]
    TYPE --> YCBCR["SDL_COLOR_TYPE_YCBCR = 1"]
    
    RANGE --> RFULL["SDL_COLOR_RANGE_FULL = 1"]
    RANGE --> RLIMITED["SDL_COLOR_RANGE_LIMITED = 0"]
    
    TRANSFER --> TSRGB["SDL_TRANSFER_CHARACTERISTICS_SRGB"]
    TRANSFER --> TLINEAR["SDL_TRANSFER_CHARACTERISTICS_LINEAR"]
    TRANSFER --> TPQ["SDL_TRANSFER_CHARACTERISTICS_PQ"]
```

The encoding is done using macros `SDL_DEFINE_COLORSPACE`, `SDL_COLORSPACETYPE`, `SDL_COLORSPACERANGE`, etc. defined in [include/SDL3/SDL_pixels.h:79-155](). Each component is extracted using bit masking and shifting operations.

Sources: [include/SDL3/SDL_pixels.h:79-155](), [include/SDL3/SDL_pixels.h:245-261]()

### Common Colorspaces

| Colorspace | Description | Transfer | Primaries | Usage |
|------------|-------------|----------|-----------|-------|
| `SDL_COLORSPACE_SRGB` | Standard RGB | sRGB | BT709 | Default for RGB surfaces and SDR rendering |
| `SDL_COLORSPACE_SRGB_LINEAR` | Linear RGB | Linear | BT709 | HDR rendering, allows values > 1.0 |
| `SDL_COLORSPACE_HDR10` | HDR10 | PQ (ST2084) | BT2020 | HDR surfaces, 10-bit HDR content |
| `SDL_COLORSPACE_BT709_FULL` | Rec. 709 Full Range | BT709 | BT709 | Video content |
| `SDL_COLORSPACE_BT2020_FULL` | Rec. 2020 Full Range | BT2020 | BT2020 | Wide color gamut video |

Sources: [include/SDL3/SDL_pixels.h:460-686]()

### Default Colorspace Selection

SDL automatically assigns default colorspaces based on pixel format:

```mermaid
graph LR
    FORMAT["Pixel Format"]
    
    FLOAT["Floating Point Format"]
    HDR10_FMT["10-bit Format (R10G10B10A2)"]
    RGB["Other RGB Format"]
    YUV["YUV Format"]
    
    FORMAT --> FLOAT
    FORMAT --> HDR10_FMT
    FORMAT --> RGB
    FORMAT --> YUV
    
    FLOAT --> SRGB_LINEAR["SDL_COLORSPACE_SRGB_LINEAR"]
    HDR10_FMT --> HDR10["SDL_COLORSPACE_HDR10"]
    RGB --> SRGB["SDL_COLORSPACE_SRGB"]
    YUV --> BT709["SDL_COLORSPACE_BT709_FULL"]
```

Sources: [src/video/SDL_surface.c:169-173](), [include/SDL3/SDL_surface.h:292-294]()

## Colorspace in Surfaces (SDL_Surface)

### Surface Colorspace Management

Diagram: SDL_Surface Colorspace API Structure

```mermaid
graph TB
    subgraph "SDL_Surface_struct"
        SURFACE["SDL_Surface"]
        CS_FIELD["colorspace field"]
        PROPS_FIELD["SDL_PropertiesID props"]
        FMT_FIELD["const SDL_PixelFormatDetails *fmt"]
    end
    
    SURFACE --> CS_FIELD
    SURFACE --> PROPS_FIELD
    SURFACE --> FMT_FIELD
    
    subgraph "API_Functions"
        SET["SDL_SetSurfaceColorspace(surface, colorspace)"]
        GET["SDL_GetSurfaceColorspace(surface)"]
        GETPROP["SDL_GetSurfaceProperties(surface)"]
        GETDEFAULT["SDL_GetDefaultColorspaceForFormat(format)"]
    end
    
    SET --> CS_FIELD
    GET --> CS_FIELD
    GETPROP --> PROPS_FIELD
    GETDEFAULT --> CS_FIELD
    
    subgraph "HDR_Properties"
        SDR_WP["SDL_PROP_SURFACE_SDR_WHITE_POINT_FLOAT"]
        HDR_HR["SDL_PROP_SURFACE_HDR_HEADROOM_FLOAT"]
        TONEMAP["SDL_PROP_SURFACE_TONEMAP_OPERATOR_STRING"]
    end
    
    PROPS_FIELD --> SDR_WP
    PROPS_FIELD --> HDR_HR
    PROPS_FIELD --> TONEMAP
```

The `SDL_Surface` struct contains a `colorspace` field of type `SDL_Colorspace` that is set during surface initialization in `SDL_InitializeSurface` [src/video/SDL_surface.c:169-173](). The colorspace determines how pixel values are interpreted and affects operations like blitting and format conversion.

Sources: [include/SDL3/SDL_surface.h:269-307](), [src/video/SDL_surface.c:137-178](), [src/video/SDL_surface.c:304-312]()

### HDR Surface Properties

For HDR10 and floating-point surfaces, additional properties control HDR behavior:

| Property | Type | Default | Description |
|----------|------|---------|-------------|
| `SDL_PROP_SURFACE_SDR_WHITE_POINT_FLOAT` | float | 203.0 (HDR10)<br>1.0 (float) | Value representing 100% diffuse white |
| `SDL_PROP_SURFACE_HDR_HEADROOM_FLOAT` | float | 0.0 | Maximum dynamic range in terms of SDR white point |
| `SDL_PROP_SURFACE_TONEMAP_OPERATOR_STRING` | string | "chrome" | Tone mapping operator: "chrome", "*=N", "none" |

The SDR white point defines the reference brightness level. Values above this represent HDR content. The HDR headroom specifies how much brighter than the SDR white point the display can go.

Sources: [include/SDL3/SDL_surface.h:226-239]()

### Tone Mapping Operators

Diagram: Surface Tone Mapping Property Values

```mermaid
graph LR
    subgraph "SDL_PROP_SURFACE_TONEMAP_OPERATOR_STRING"
        PROP["SDL_PROP_SURFACE_TONEMAP_OPERATOR_STRING"]
        
        CHROME["chrome"]
        SCALE["*=N (e.g., *=0.5)"]
        NONE["none"]
    end
    
    PROP --> CHROME
    PROP --> SCALE
    PROP --> NONE
    
    subgraph "Operator_Behavior"
        CHROME_OP["Chrome tone mapper algorithm"]
        SCALE_OP["Linear scale by factor N in linear space"]
        NONE_OP["No tone mapping, values may clip"]
    end
    
    CHROME --> CHROME_OP
    SCALE --> SCALE_OP
    NONE --> NONE_OP
```

The tone mapping operator is specified via `SDL_PROP_SURFACE_TONEMAP_OPERATOR_STRING` property on an `SDL_Surface`. The property accepts three types of values:

- `"chrome"`: Default operator, implements Chrome browser's HDR tone mapping algorithm
- `"*=N"`: Linear scaling operator where N is a floating-point multiplier applied in linear color space
- `"none"`: No tone mapping applied; out-of-range values will be clipped

The tone mapping is applied during format conversion operations like `SDL_ConvertSurfaceAndColorspace()` and `SDL_BlitSurface()` when converting from higher to lower dynamic range.

Sources: [include/SDL3/SDL_surface.h:234-239](), [src/dynapi/SDL_dynapi_procs.h:98]()

## Colorspace in 2D Rendering (SDL_Renderer)

### Renderer Output Colorspace

Diagram: SDL_Renderer Colorspace Configuration Flow

```mermaid
graph TB
    subgraph "Creation_Path"
        CREATE["SDL_CreateRendererWithProperties(props)"]
        GETPROP["SDL_GetNumberProperty(props, SDL_PROP_RENDERER_CREATE_OUTPUT_COLORSPACE_NUMBER)"]
        SETUP["SDL_SetupRendererColorspace(renderer, props)"]
    end
    
    CREATE --> SETUP
    SETUP --> GETPROP
    
    subgraph "SDL_Renderer_struct"
        RENDERER["SDL_Renderer"]
        OUTPUT_CS["output_colorspace field"]
        TARGET["target field (SDL_Texture*)"]
    end
    
    GETPROP --> OUTPUT_CS
    RENDERER --> OUTPUT_CS
    RENDERER --> TARGET
    
    subgraph "Linear_Check_Function"
        LINEAR_CHECK["SDL_RenderingLinearSpace(renderer)"]
        CHECK_TARGET["if (renderer->target)"]
        USE_TARGET_CS["return target->colorspace == SDL_COLORSPACE_SRGB_LINEAR"]
        USE_OUTPUT_CS["return renderer->output_colorspace == SDL_COLORSPACE_SRGB_LINEAR"]
    end
    
    LINEAR_CHECK --> CHECK_TARGET
    CHECK_TARGET -->|Yes| USE_TARGET_CS
    CHECK_TARGET -->|No| USE_OUTPUT_CS
    
    subgraph "Backend_Support"
        D3D11["D3D11_RenderDriver"]
        D3D12["D3D12_RenderDriver"]
        METAL["METAL_RenderDriver"]
        VULKAN["VULKAN_RenderDriver"]
    end
    
    OUTPUT_CS --> D3D11
    OUTPUT_CS --> D3D12
    OUTPUT_CS --> METAL
    OUTPUT_CS --> VULKAN
```

The `SDL_Renderer` structure contains an `output_colorspace` field that is initialized by `SDL_SetupRendererColorspace()` in [src/render/SDL_render.c:178-181](). The default value is `SDL_COLORSPACE_SRGB`. When set to `SDL_COLORSPACE_SRGB_LINEAR`, the renderer enables HDR rendering where color values can exceed 1.0.

The function `SDL_RenderingLinearSpace()` in [src/render/SDL_render.c:183-196]() determines whether linear colorspace is active by checking either the current render target's colorspace or the output colorspace.

Sources: [include/SDL3/SDL_render.h:286-294](), [src/render/SDL_render.c:178-196]()

### Renderer HDR Properties

When a renderer is created with `SDL_COLORSPACE_SRGB_LINEAR` and HDR is enabled on the display:

| Property | Type | Description |
|----------|------|-------------|
| `SDL_PROP_RENDERER_OUTPUT_COLORSPACE_NUMBER` | SDL_Colorspace | Current output colorspace (read-only) |
| `SDL_PROP_RENDERER_HDR_ENABLED_BOOLEAN` | bool | True if HDR is active on the display |
| `SDL_PROP_RENDERER_SDR_WHITE_POINT_FLOAT` | float | SDR white value in linear colorspace |
| `SDL_PROP_RENDERER_HDR_HEADROOM_FLOAT` | float | Additional HDR headroom available |

These properties are dynamic and update when `SDL_EVENT_WINDOW_HDR_STATE_CHANGED` is sent.

Sources: [include/SDL3/SDL_render.h:483-497]()

### Color Conversion Utilities

Diagram: SDL_ConvertToLinear and SDL_ConvertFromLinear Implementation

```mermaid
graph LR
    subgraph "sRGB_to_Linear"
        CONVERT_TO["SDL_ConvertToLinear(SDL_FColor *color)"]
        R_LINEAR["color->r = SDL_sRGBtoLinear(color->r)"]
        G_LINEAR["color->g = SDL_sRGBtoLinear(color->g)"]
        B_LINEAR["color->b = SDL_sRGBtoLinear(color->b)"]
    end
    
    CONVERT_TO --> R_LINEAR
    CONVERT_TO --> G_LINEAR
    CONVERT_TO --> B_LINEAR
    
    subgraph "Linear_to_sRGB"
        CONVERT_FROM["SDL_ConvertFromLinear(SDL_FColor *color)"]
        R_SRGB["color->r = SDL_sRGBfromLinear(color->r)"]
        G_SRGB["color->g = SDL_sRGBfromLinear(color->g)"]
        B_SRGB["color->b = SDL_sRGBfromLinear(color->b)"]
    end
    
    CONVERT_FROM --> R_SRGB
    CONVERT_FROM --> G_SRGB
    CONVERT_FROM --> B_SRGB
```

The functions `SDL_ConvertToLinear()` and `SDL_ConvertFromLinear()` in [src/render/SDL_render.c:198-210]() modify `SDL_FColor` structures in-place by applying sRGB transfer functions. These are used internally when `SDL_RenderingLinearSpace()` returns true to ensure correct color space for blending operations.

The underlying transfer functions `SDL_sRGBtoLinear()` and `SDL_sRGBfromLinear()` implement the IEC 61966-2-1 standard sRGB transfer characteristic.

Sources: [src/render/SDL_render.c:183-210]()

## Colorspace in GPU API (SDL_GPU)

### Swapchain Composition Modes

The GPU API uses `SDL_GPUSwapchainComposition` to specify the presentation mode:

```mermaid
graph TB
    subgraph "SDL_GPUSwapchainComposition"
        SDR["SDL_GPU_SWAPCHAINCOMPOSITION_SDR"]
        SDR_LINEAR["SDL_GPU_SWAPCHAINCOMPOSITION_SDR_LINEAR"]
        HDR_EXT["SDL_GPU_SWAPCHAINCOMPOSITION_HDR_EXTENDED_LINEAR"]
        HDR10["SDL_GPU_SWAPCHAINCOMPOSITION_HDR10_ST2084"]
    end
    
    subgraph "Characteristics"
        SDR --> SRGB_NL["sRGB Non-Linear Transfer<br/>B8G8R8A8_UNORM"]
        SDR_LINEAR --> SRGB_L["sRGB Transfer + Linear Framebuffer<br/>B8G8R8A8_UNORM_SRGB"]
        HDR_EXT --> LINEAR["Linear Transfer<br/>R16G16B16A16_FLOAT<br/>Extended range"]
        HDR10 --> PQ["PQ (ST2084) Transfer<br/>R10G10B10A2_UNORM<br/>BT2020 primaries"]
    end
```

Sources: [include/SDL3/SDL_gpu.h:994-1006]()

### GPU Texture Formats and Colorspaces

The GPU API supports various texture formats suitable for different colorspaces:

**HDR Texture Formats:**
- `SDL_GPU_TEXTUREFORMAT_R16G16B16A16_FLOAT` - 16-bit floating-point per channel
- `SDL_GPU_TEXTUREFORMAT_R32G32B32A32_FLOAT` - 32-bit floating-point per channel
- `SDL_GPU_TEXTUREFORMAT_R10G10B10A2_UNORM` - 10-bit per RGB channel, 2-bit alpha
- `SDL_GPU_TEXTUREFORMAT_R11G11B10_UFLOAT` - Packed 11/11/10-bit floating-point

**sRGB Texture Formats:**
- `SDL_GPU_TEXTUREFORMAT_R8G8B8A8_UNORM_SRGB`
- `SDL_GPU_TEXTUREFORMAT_B8G8R8A8_UNORM_SRGB`

Sources: [include/SDL3/SDL_gpu.h:759-882]()

## HDR Display and Window Integration

### Window HDR State Change Events

Diagram: HDR State Change Event Flow

```mermaid
graph TB
    subgraph "Display_HDR_Changes"
        DISPLAY["SDL_VideoDisplay"]
        HDR_PROPS["HDR.SDR_white_level<br/>HDR.HDR_headroom"]
        DRIVER_CHECK["SDL_DriverSendsHDRChanges(_this)"]
    end
    
    DISPLAY --> HDR_PROPS
    DISPLAY --> DRIVER_CHECK
    
    subgraph "Window_Update"
        CHECK_WINDOW["SDL_CheckWindowDisplayChanged(window)"]
        UPDATE_HDR["SDL_SetWindowHDRProperties(window, &HDR, send_event=true)"]
        EVENT["SDL_EVENT_WINDOW_HDR_STATE_CHANGED"]
    end
    
    DRIVER_CHECK -->|true| CHECK_WINDOW
    CHECK_WINDOW --> UPDATE_HDR
    UPDATE_HDR --> EVENT
    
    subgraph "Window_HDR_Fields"
        WINDOW["SDL_Window"]
        WIN_PROPS["SDL_PROP_WINDOW_HDR_ENABLED_BOOLEAN<br/>SDL_PROP_WINDOW_SDR_WHITE_LEVEL_FLOAT<br/>SDL_PROP_WINDOW_HDR_HEADROOM_FLOAT"]
    end
    
    WINDOW --> WIN_PROPS
    UPDATE_HDR --> WIN_PROPS
```

Windows track HDR state. When a display's HDR capabilities change and `SDL_DriverSendsHDRChanges()` returns true [src/video/SDL_video.c:222](), the function `SDL_SetWindowHDRProperties()` updates the window's HDR properties and sends `SDL_EVENT_WINDOW_HDR_STATE_CHANGED` to the application.

The window properties `SDL_PROP_WINDOW_HDR_ENABLED_BOOLEAN`, `SDL_PROP_WINDOW_SDR_WHITE_LEVEL_FLOAT`, and `SDL_PROP_WINDOW_HDR_HEADROOM_FLOAT` reflect the current HDR state.

Sources: [src/video/SDL_video.c:222-225](), [include/SDL3/SDL_video.h:856-869]()

### Display HDR Properties Structure

The `SDL_VideoDisplay` structure contains HDR output properties. These values are initialized in `SDL_AddVideoDisplay()` [src/video/SDL_video.c:846-902]().

| Property | Description |
|----------|-------------|
| `SDR_white_level` | Luminance value representing SDR white (nits) |
| `HDR_headroom` | Additional headroom available beyond SDR white (multiplier) |

For platforms that support dynamic HDR changes (indicated by `VIDEO_DEVICE_CAPS_SENDS_HDR_CHANGES` capability flag), the video driver can update these values at runtime, triggering window property updates.

Sources: [src/video/SDL_video.c:846-902](), [src/video/SDL_video.c:222]()

## Practical Usage Patterns

### Creating an HDR-Capable Renderer

```c
// Create properties for HDR rendering
SDL_PropertiesID props = SDL_CreateProperties();
SDL_SetNumberProperty(props, SDL_PROP_RENDERER_CREATE_OUTPUT_COLORSPACE_NUMBER, 
                      SDL_COLORSPACE_SRGB_LINEAR);
SDL_SetPointerProperty(props, SDL_PROP_RENDERER_CREATE_WINDOW_POINTER, window);

// Create the renderer
SDL_Renderer *renderer = SDL_CreateRendererWithProperties(props);
SDL_DestroyProperties(props);

// Check if HDR is enabled
bool hdr_enabled = SDL_GetBooleanProperty(
    SDL_GetRendererProperties(renderer),
    SDL_PROP_RENDERER_HDR_ENABLED_BOOLEAN,
    false
);
```

Sources: [include/SDL3/SDL_render.h:278-296](), [include/SDL3/SDL_render.h:483-497]()

### Creating an HDR Surface

```c
// Create a floating-point surface for HDR content
SDL_Surface *hdr_surface = SDL_CreateSurface(
    width, height, 
    SDL_PIXELFORMAT_RGBA128_FLOAT
);

// Set HDR properties
SDL_PropertiesID props = SDL_GetSurfaceProperties(hdr_surface);
SDL_SetFloatProperty(props, SDL_PROP_SURFACE_SDR_WHITE_POINT_FLOAT, 1.0f);
SDL_SetFloatProperty(props, SDL_PROP_SURFACE_HDR_HEADROOM_FLOAT, 4.0f);
SDL_SetStringProperty(props, SDL_PROP_SURFACE_TONEMAP_OPERATOR_STRING, "chrome");
```

Sources: [include/SDL3/SDL_surface.h:226-266](), [src/video/SDL_surface.c:195-230]()

### Creating HDR GPU Swapchain

```c
// Claim window for HDR
bool claimed = SDL_ClaimWindowForGPUDevice(
    device,
    window,
    SDL_GPU_SWAPCHAINCOMPOSITION_HDR_EXTENDED_LINEAR,
    SDL_GPU_PRESENTMODE_VSYNC
);
```

Sources: [include/SDL3/SDL_gpu.h:994-1006](), [src/dynapi/SDL_dynapi_procs.h:73]()

---

# Page: Audio Subsystem

# Audio Subsystem

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- include/SDL3/SDL_audio.h
- src/audio/SDL_audio.c
- src/audio/SDL_audiocvt.c
- src/audio/SDL_sysaudio.h
- src/audio/SDL_wave.c
- src/audio/disk/SDL_diskaudio.c
- src/audio/pipewire/SDL_pipewire.c
- src/audio/pipewire/SDL_pipewire.h
- src/audio/pulseaudio/SDL_pulseaudio.c
- src/audio/pulseaudio/SDL_pulseaudio.h
- test/loopwave.c

</details>



## Overview

The Audio Subsystem provides SDL3's audio playback and recording capabilities through a three-tier architecture that separates hardware representation from application-level audio contexts. This design allows multiple independent audio streams to coexist on the same physical device while maintaining clean isolation between different parts of an application.

**Key Features:**
- Playback and recording support through a unified API.
- Multiple logical devices per physical device ([include/SDL3/SDL_audio.h:47-69]()).
- Automatic format conversion and resampling via `SDL_AudioStream` ([include/SDL3/SDL_audio.h:27-33]()).
- Hotplug detection and automatic default device migration ([include/SDL3/SDL_audio.h:62-69]()).
- Platform-specific drivers including WASAPI, PulseAudio, PipeWire, CoreAudio, and AAudio ([src/audio/SDL_audio.c:28-105]()).

**Child Pages:**
- **[Audio Device Management](#4.1)**: Physical and logical device lifecycle, enumeration, hotplug handling, and the "zombie" device mechanism.
- **[Audio Streams and Format Conversion](#4.2)**: `SDL_AudioStream` architecture, format conversion pipeline, resampling, and channel mapping.
- **[Audio Thread Architecture](#4.3)**: Threading model, mixing logic, buffer management, and thread synchronization.
- **[Audio Drivers and Platform Support](#4.4)**: Driver implementations, backend selection, and platform-specific behavior for PulseAudio, WASAPI, etc.

**Sources:** [src/audio/SDL_audio.c:1-105](), [include/SDL3/SDL_audio.h:22-126]()

## Audio Format Reference

### SDL_AudioSpec

`SDL_AudioSpec` ([include/SDL3/SDL_audio.h:417-422]()) is the universal audio description struct passed to nearly every audio API:

| Field | Type | Description |
|-------|------|-------------|
| `format` | `SDL_AudioFormat` | Sample encoding, size, and endianness |
| `channels` | `int` | Number of interleaved channels (1–8) |
| `freq` | `int` | Sample rate: sample frames per second |

The macro `SDL_AUDIO_FRAMESIZE(spec)` computes the byte size of one sample frame as `(bits/8) * channels`.

### SDL_AudioFormat

`SDL_AudioFormat` is a `Uint16` bitmask ([include/SDL3/SDL_audio.h:144-251]()). Bit layout:

| Bits | Mask Constant | Meaning |
|------|---------------|---------|
| 0–7 | `SDL_AUDIO_MASK_BITSIZE` | Sample size in bits (e.g. 8, 16, 32) |
| 8 | `SDL_AUDIO_MASK_FLOAT` | 1 = IEEE 754 float, 0 = integer |
| 12 | `SDL_AUDIO_MASK_BIG_ENDIAN` | 1 = big-endian byte order |
| 15 | `SDL_AUDIO_MASK_SIGNED` | 1 = signed, 0 = unsigned |

Defined format constants include `SDL_AUDIO_S16LE`, `SDL_AUDIO_F32LE`, and others ([include/SDL3/SDL_audio.h:185-236]()).

### Default Audio Specs

When no spec is provided, SDL falls back to these defaults (defined in [src/audio/SDL_sysaudio.h:41-47]()):

| Parameter | Playback Default | Recording Default |
|-----------|-----------------|-------------------|
| `format` | `SDL_AUDIO_S16` | `SDL_AUDIO_S16` |
| `channels` | 2 (stereo) | 1 (mono) |
| `freq` | 44100 Hz | 44100 Hz |

### Channel Layouts

PCM data is interleaved. SDL defines standard channel orderings for 1–8 channels ([include/SDL3/SDL_audio.h:91-119]()):

| Channels | In-memory order |
|----------|----------------|
| 1 (mono) | FRONT |
| 2 (stereo) | FL, FR |
| 6 (5.1) | FL, FR, FC, LFE, BL, BR |
| 8 (7.1) | FL, FR, FC, LFE, BL, BR, SL, SR |

Custom orderings can be applied per-stream via channel maps. SDL swizzles channels internally using `SwizzleAudio()` ([src/audio/SDL_audiocvt.c:153-223]()).

**Sources:** [include/SDL3/SDL_audio.h:144-426](), [src/audio/SDL_sysaudio.h:40-49](), [src/audio/SDL_audiocvt.c:102-223]()

## Three-Tier Architecture

SDL3's audio system is built around three core concepts:

**Three-Tier Object Relationships**

```mermaid
graph TB
    subgraph "current_audio [SDL_AudioDriver]"
        PHD["device_hash_physical<br/>[SDL_HashTable]"]
        LHD["device_hash_logical<br/>[SDL_HashTable]"]
    end

    subgraph "SDL_AudioDevice (Physical hardware endpoint)"
        PHYS["instance_id: SDL_AudioDeviceID<br/>name: char*<br/>spec: SDL_AudioSpec<br/>recording: bool<br/>thread: SDL_Thread*<br/>hidden: SDL_PrivateAudioData*"]
    end

    subgraph "SDL_LogicalAudioDevice (App context)"
        LOG1["instance_id: SDL_AudioDeviceID<br/>physical_device: ptr<br/>gain: float<br/>paused: SDL_AtomicInt"]
        LOG2["instance_id: SDL_AudioDeviceID<br/>physical_device: ptr<br/>gain: float"]
    end

    subgraph "SDL_AudioStream (Data interface)"
        STR1["src_spec / dst_spec: SDL_AudioSpec<br/>gain: float<br/>queue: SDL_AudioQueue*<br/>bound_device: SDL_LogicalAudioDevice*"]
        STR2["src_spec / dst_spec: SDL_AudioSpec<br/>queue: SDL_AudioQueue*"]
    end

    PHD -.->|"maps SDL_AudioDeviceID"| PHYS
    LHD -.->|"maps SDL_AudioDeviceID"| LOG1
    PHYS -->|"logical_devices list"| LOG1
    PHYS -->|"logical_devices list"| LOG2
    LOG1 -->|"bound_streams list"| STR1
    LOG2 -->|"bound_streams list"| STR2
```

Sources: [src/audio/SDL_sysaudio.h:181-199](), [src/audio/SDL_sysaudio.h:245-277](), [src/audio/SDL_sysaudio.h:279-356](), [src/audio/SDL_sysaudio.h:203-239]()

### Physical Devices (`SDL_AudioDevice`)

Physical devices represent actual hardware endpoints. They persist until hardware is disconnected. Each physical device maintains a hardware buffer and is managed via `current_audio.device_hash_physical`. Drivers implement the `SDL_AudioDriverImpl` interface to interact with these ([src/audio/SDL_sysaudio.h:149-171]()).

### Logical Devices (`SDL_LogicalAudioDevice`)

Logical devices represent application-level audio contexts. Each call to `SDL_OpenAudioDevice()` creates a new logical device, allowing different application components to manage volume and pause states independently ([include/SDL3/SDL_audio.h:48-60]()).

### Audio Streams (`SDL_AudioStream`)

Audio streams are the application's primary interface for audio data. They handle format conversion, resampling, and buffering via an internal `SDL_AudioQueue`. Streams are bound to logical devices to facilitate playback or recording ([include/SDL3/SDL_audio.h:27-39]()).

**Sources:** [src/audio/SDL_sysaudio.h:279-356](), [src/audio/SDL_sysaudio.h:245-277](), [src/audio/SDL_sysaudio.h:203-239](), [src/audio/SDL_audio.c:188-227]()

## Audio Data Flow

### Playback Data Flow Diagram

```mermaid
graph TB
    App["Application<br/>SDL_PutAudioStreamData()"]
    
    subgraph "Stream Layer"
        Stream1["SDL_AudioStream"]
        Queue1["SDL_AudioQueue<br/>internal buffer"]
    end
    
    subgraph "Logical Device Layer"
        LogDev1["SDL_LogicalAudioDevice<br/>bound_streams<br/>gain"]
    end
    
    subgraph "Physical Device Layer"
        PhysDev["SDL_AudioDevice<br/>logical_devices<br/>work_buffer"]
        ThreadLoop["SDL_PlaybackAudioThreadIterate()"]
    end
    
    subgraph "Backend Driver"
        WaitDevice["WaitDevice()"]
        GetBuf["GetDeviceBuf()"]
        PlayDevice["PlayDevice()"]
    end
    
    App -->|"SDL_PutAudioStreamData"| Stream1
    Stream1 --> Queue1
    Queue1 -.bound to.-> LogDev1
    LogDev1 -.in list.-> PhysDev
    
    ThreadLoop -->|"mix bound streams"| LogDev1
    ThreadLoop -->|"read from"| Queue1
    ThreadLoop -->|"mix into"| PhysDev
    
    PhysDev --> WaitDevice
    WaitDevice --> GetBuf
    GetBuf --> PlayDevice
```

The audio thread (`SDL_PlaybackAudioThreadIterate()`) pulls data from all bound streams, mixes them into a `work_buffer`, and sends the result to the hardware via the backend driver's `PlayDevice()` implementation ([src/audio/SDL_sysaudio.h:106-107]()).

**Sources:** [src/audio/SDL_audio.c:3044-3260](), [src/audio/SDL_sysaudio.h:279-356](), [src/audio/SDL_sysaudio.h:245-277]()

## Global Audio State

The audio subsystem maintains its state in the `SDL_AudioDriver` structure, accessed via the global `current_audio` variable ([src/audio/SDL_audio.c:107]()).

### SDL_AudioDriver Structure

| Field | Description |
|-------|-------------|
| `name` | Name of the active audio driver (e.g., "wasapi", "pulseaudio") |
| `impl` | `SDL_AudioDriverImpl` containing backend function pointers ([src/audio/SDL_sysaudio.h:149-171]()) |
| `device_hash_physical` | Hashtable of all detected hardware devices |
| `device_hash_logical` | Hashtable of all opened logical devices |
| `subsystem_rwlock` | Protects device lists and global state |

**Sources:** [src/audio/SDL_sysaudio.h:181-199](), [src/audio/SDL_audio.c:107]()

## Driver Architecture Overview

SDL's audio subsystem uses a driver-based architecture. Drivers are registered in the `bootstrap[]` array at [src/audio/SDL_audio.c:28-102]() in priority order.

### Driver Initialization

`SDL_InitAudio()` iterates through the bootstrap array and attempts to initialize each driver until one succeeds. Once a driver is selected, its `DetectDevices` implementation is called to find hardware ([src/audio/SDL_audio.c:940-1050]()).

### Platform Driver Support

SDL3 includes drivers for all major platforms:
- **Linux**: PipeWire, PulseAudio, ALSA, JACK, OSS ([src/audio/SDL_audio.c:32-43, 86-91]()).
- **Windows**: WASAPI, DirectSound ([src/audio/SDL_audio.c:50-55]()).
- **Apple**: CoreAudio ([src/audio/SDL_audio.c:59-61]()).
- **Android**: AAudio, OpenSL ES ([src/audio/SDL_audio.c:62-67]()).
- **Web**: Emscripten ([src/audio/SDL_audio.c:83-85]()).

For detailed information about specific driver implementations, see [Audio Drivers and Platform Support](#4.4).

**Sources:** [src/audio/SDL_audio.c:28-105](), [src/audio/SDL_sysaudio.h:358-365]()

---

# Page: Audio Device Management

# Audio Device Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- include/SDL3/SDL_audio.h
- src/audio/SDL_audio.c
- src/audio/SDL_audiocvt.c
- src/audio/SDL_audioqueue.c
- src/audio/SDL_audioqueue.h
- src/audio/SDL_sysaudio.h
- src/audio/SDL_wave.c
- src/audio/disk/SDL_diskaudio.c
- src/audio/pipewire/SDL_pipewire.c
- src/audio/pipewire/SDL_pipewire.h
- src/audio/pulseaudio/SDL_pulseaudio.c
- src/audio/pulseaudio/SDL_pulseaudio.h
- test/loopwave.c
- test/testaudiohotplug.c
- test/testaudioinfo.c
- test/testaudiorecording.c
- test/testautomation_audio.c
- test/testmultiaudio.c
- test/testsurround.c

</details>



## Purpose and Scope

This document explains SDL3's audio device management system, focusing on the physical vs logical device model, device enumeration and hotplug handling, and the zombie device mechanism that ensures graceful handling of device disconnections.

For information about audio streams and format conversion, see page 4.2. For audio thread architecture and the mixing loop, see page 4.3. For platform-specific audio driver implementations, see page 4.4.

## Physical vs Logical Devices

SDL3 introduces a key architectural distinction between **physical devices** and **logical devices** that enables multiple parts of an application to independently use the same audio hardware.

```mermaid
graph TD
    subgraph "Physical Device Layer"
        PhysicalDevice["SDL_AudioDevice<br/>(Physical Hardware)"]
        DeviceThread["Audio Thread"]
        HardwareAPI["Platform Audio API<br/>(ALSA/WASAPI/CoreAudio)"]
    end
    
    subgraph "Logical Device Layer"
        LogicalDev1["SDL_LogicalAudioDevice #1<br/>(Application Component)"]
        LogicalDev2["SDL_LogicalAudioDevice #2<br/>(VoIP Library)"]
        LogicalDev3["SDL_LogicalAudioDevice #3<br/>(Game Audio)"]
    end
    
    subgraph "Stream Bindings"
        Stream1["SDL_AudioStream"]
        Stream2["SDL_AudioStream"]
        Stream3["SDL_AudioStream"]
        Stream4["SDL_AudioStream"]
    end
    
    Stream1 --> LogicalDev1
    Stream2 --> LogicalDev2
    Stream3 --> LogicalDev3
    Stream4 --> LogicalDev3
    
    LogicalDev1 --> PhysicalDevice
    LogicalDev2 --> PhysicalDevice
    LogicalDev3 --> PhysicalDevice
    
    PhysicalDevice --> DeviceThread
    DeviceThread --> HardwareAPI
```

**Physical Device** (`SDL_AudioDevice`): Represents actual audio hardware (e.g., a sound card, USB headset, or Bluetooth speaker). SDL maintains one physical device object per piece of hardware. These are created by backend drivers via `SDL_AddAudioDevice` [src/audio/SDL_sysaudio.h:70-70]() and persist as long as the hardware is available.

**Logical Device** (`SDL_LogicalAudioDevice`): Represents an application's connection to a physical device. Each call to `SDL_OpenAudioDevice` creates a new logical device [include/SDL3/SDL_audio.h:49-53](). Multiple logical devices can exist on the same physical device, allowing different parts of an application (or different libraries) to manage audio independently without interfering with each other [include/SDL3/SDL_audio.h:53-60](). Each logical device has its own gain setting, pause state, and bound audio streams.

The physical device's audio thread mixes all streams from all logical devices into a single buffer that is sent to the hardware.

**Sources:** [src/audio/SDL_sysaudio.h:51-52](), [include/SDL3/SDL_audio.h:47-68](), [src/audio/SDL_audio.c:1318-1320]()

## Device Instance IDs

SDL assigns a unique `SDL_AudioDeviceID` to each device, encoded with flags that identify its type:

```mermaid
graph LR
    DeviceID["SDL_AudioDeviceID<br/>(32-bit value)"]
    
    DeviceID --> Bit0["Bit 0: Playback=1, Recording=0"]
    DeviceID --> Bit1["Bit 1: Physical=1, Logical=0"]
    DeviceID --> Bits2Plus["Bits 2-31: Unique Counter"]
    
    Playback["Playback Device Example:<br/>0x00000005 = 0b...0101<br/>Counter=1, Physical, Playback"]
    Recording["Recording Device Example:<br/>0x00000004 = 0b...0100<br/>Counter=1, Physical, Recording"]
    LogicalPlay["Logical Playback Example:<br/>0x00000009 = 0b...1001<br/>Counter=2, Logical, Playback"]
```

The bottom two bits encode device characteristics:
- **Bit 0**: Set for playback devices, clear for recording devices.
- **Bit 1**: Set for physical devices, clear for logical devices.
- **Bits 2-31**: Incrementing counter for uniqueness.

Special device IDs:
- `SDL_AUDIO_DEVICE_DEFAULT_PLAYBACK` (`0xFFFFFFFF`): Request system default playback device [include/SDL3/SDL_audio.h:389-389]().
- `SDL_AUDIO_DEVICE_DEFAULT_RECORDING` (`0xFFFFFFFE`): Request system default recording device [include/SDL3/SDL_audio.h:396-396]().

The encoding allows SDL to quickly determine device type without table lookups using internal macros.

**Sources:** [include/SDL3/SDL_audio.h:377-396]()

## Device Enumeration and Discovery

### Driver Bootstrap

SDL maintains a priority-ordered array of audio driver bootstrap entries. During initialization, SDL tries each driver until one succeeds:

```mermaid
graph TD
    Init["SDL_InitAudio()"]
    Bootstrap["bootstrap[] array"]
    
    Init --> CheckBootstrap["Iterate bootstrap entries"]
    CheckBootstrap --> Driver1["PULSEAUDIO_bootstrap"]
    CheckBootstrap --> Driver2["PIPEWIRE_bootstrap"]
    CheckBootstrap --> Driver3["WASAPI_bootstrap"]
    CheckBootstrap --> Driver4["COREAUDIO_bootstrap"]
    CheckBootstrap --> DriverN["...more drivers..."]
    
    Driver1 --> DetectDevices1["DetectDevices()<br/>Find hardware"]
    Driver2 --> DetectDevices2["DetectDevices()<br/>Find hardware"]
    
    DetectDevices1 --> AddDevice["SDL_AddAudioDevice()<br/>Create SDL_AudioDevice"]
    DetectDevices2 --> AddDevice
    
    AddDevice --> HashTable["device_hash_physical<br/>(SDL_HashTable)"]
    AddDevice --> EventQueue["Queue device add event"]
```

The bootstrap array is defined in `src/audio/SDL_audio.c` [src/audio/SDL_audio.c:28-105]() with platform-specific drivers compiled in based on build configuration. Each driver provides a `DetectDevices` function that probes the system and calls `SDL_AddAudioDevice` for each discovered device [src/audio/SDL_sysaudio.h:67-70]().

**Sources:** [src/audio/SDL_audio.c:28-105](), [src/audio/SDL_sysaudio.h:70-71]()

### Device Enumeration API

Applications enumerate devices using:
- `SDL_GetAudioPlaybackDevices(int *count)`: Returns array of playback device IDs [include/SDL3/SDL_audio.h:528-528]().
- `SDL_GetAudioRecordingDevices(int *count)`: Returns array of recording device IDs [include/SDL3/SDL_audio.h:541-541]().
- `SDL_GetAudioDeviceName(SDL_AudioDeviceID devid)`: Get human-readable device name [include/SDL3/SDL_audio.h:558-558]().
- `SDL_GetAudioDeviceFormat(SDL_AudioDeviceID devid, SDL_AudioSpec *spec, int *sample_frames)`: Query device format [include/SDL3/SDL_audio.h:582-582]().

Physical devices are tracked in hash tables within the `current_audio` driver structure.

**Sources:** [src/audio/SDL_audio.c:112-147](), [include/SDL3/SDL_audio.h:520-626]()

## Opening and Closing Audio Devices

### Opening a Device

The `SDL_OpenAudioDevice` function creates a logical device:

```mermaid
graph TD
    App["Application calls<br/>SDL_OpenAudioDevice()"]
    
    App --> ValidateDevID["Validate device ID or<br/>resolve default device"]
    ValidateDevID --> FindPhysical["ObtainPhysicalAudioDevice()<br/>Look up physical device"]
    
    FindPhysical --> CheckOpen["Is physical device<br/>already opened?"]
    CheckOpen -->|No| OpenPhysical["Open physical device<br/>via driver->OpenDevice()"]
    CheckOpen -->|Yes| ReusePhysical["Reuse existing device"]
    
    OpenPhysical --> StartThread["Start audio thread if needed"]
    ReusePhysical --> CreateLogical["Create SDL_LogicalAudioDevice"]
    StartThread --> CreateLogical
    
    CreateLogical --> AssignID["Assign unique logical device ID"]
    AssignID --> AddToHash["Add to device_hash_logical"]
    AddToHash --> LinkToPhysical["Link to physical device<br/>logical_devices list"]
    
    LinkToPhysical --> ReturnID["Return logical device ID"]
```

Key points:
- Multiple logical devices can share one physical device [include/SDL3/SDL_audio.h:57-60]().
- The physical device is only opened once by the backend driver at the OS level [include/SDL3/SDL_audio.h:58-60]().
- Logical devices opened via `SDL_OpenAudioDevice` start **unpaused** [include/SDL3/SDL_audio.h:83-84]().
- Logical devices opened via `SDL_OpenAudioDeviceStream` start **paused** and must be explicitly resumed [include/SDL3/SDL_audio.h:79-81]().

**Default Device Handling**: When `SDL_AUDIO_DEVICE_DEFAULT_PLAYBACK` or `SDL_AUDIO_DEVICE_DEFAULT_RECORDING` is passed, SDL resolves it to the current system default. If the default changes, SDL can automatically migrate logical devices to the new hardware [include/SDL3/SDL_audio.h:62-68]().

**Sources:** [include/SDL3/SDL_audio.h:652-725](), [include/SDL3/SDL_audio.h:73-84]()

### Closing a Device

The physical device is only closed when the last logical device is closed. This avoids unnecessary hardware reinitialization when multiple components are using the same device.

**Sources:** [src/audio/SDL_audio.c:540-573]()

## Device Lifecycle and Hotplug

### Device Creation

When hardware is detected (either at startup or via hotplug), the backend driver calls `SDL_AddAudioDevice`.

```mermaid
graph TD
    Driver["Audio Driver<br/>(PulseAudio/PipeWire/etc)"]
    
    Driver --> AddDevice["SDL_AddAudioDevice()<br/>name, spec, handle"]
    AddDevice --> CreateStruct["Allocate SDL_AudioDevice<br/>Initialize fields"]
    
    CreateStruct --> AssignID["Assign physical device ID"]
    AssignID --> CreateMutex["Create device->lock mutex"]
    CreateMutex --> AddToHash["Insert into<br/>device_hash_physical"]
    
    AddToHash --> QueueEvent["Queue SDL_EVENT_AUDIO_DEVICE_ADDED"]
    QueueEvent --> RefCount["Set initial refcount"]
```

Each physical device maintains its own `refcount` and a `lock` for thread-safe access to its stream list and hardware state [src/audio/SDL_sysaudio.h:101-102]().

**Sources:** [src/audio/SDL_sysaudio.h:70-71](), [src/audio/SDL_sysaudio.h:101-102]()

### Device Disconnection (Zombie Devices)

When a device is unplugged or fails, SDL enters a "zombie" state to prevent application hangs.

**Diagram: Device disconnection and zombie state**

```mermaid
graph TD
    Event["Hardware event<br/>(USB unplugged, etc)"]
    
    Event --> Backend["Backend driver calls<br/>SDL_AudioDeviceDisconnected()"]
    Backend --> ZombieLogic["Mark device as zombie"]
    
    ZombieLogic --> ReplaceCallbacks["Replace driver functions<br/>with Zombie versions"]
    
    ReplaceCallbacks --> ZombieWait["WaitDevice = ZombieWaitDevice<br/>(delays but doesn't block)"]
    ZombieWait --> ZombiePlay["PlayDevice = ZombiePlayDevice<br/>(discards audio data)"]
    ZombiePlay --> ZombieRecord["RecordDevice = ZombieRecordDevice<br/>(returns silence)"]
    
    ZombieRecord --> QueueEvents["Queue REMOVED events<br/>for logical devices"]
```

The zombie mechanism swaps out the device's driver function pointers with no-op versions:

| Original Function | Zombie Replacement | Behavior |
|---|---|---|
| `WaitDevice` | `ZombieWaitDevice` | Delays based on sample rate but never blocks indefinitely [src/audio/SDL_audio.c:302-307](). |
| `PlayDevice` | `ZombiePlayDevice` | Returns success but discards all audio data [src/audio/SDL_audio.c:317-321](). |
| `RecordDevice` | `ZombieRecordDevice` | Returns silence (buffer filled with silence value) [src/audio/SDL_audio.c:323-329](). |

This ensures applications continue to make progress even after device failure. Audio streams bound to zombie devices continue to accept data (which is discarded) or provide silence (for recording), preventing deadlocks.

**Sources:** [src/audio/SDL_audio.c:302-336](), [src/audio/SDL_sysaudio.h:73-74]()

## Audio Thread and Device Processing

Each physical audio device has an associated thread that handles the audio processing loop. The thread is created when the first logical device is opened and destroyed when the last logical device is closed.

The audio thread calls backend driver functions in a loop:
- **Playback**: `SDL_PlaybackAudioThreadSetup` → `SDL_PlaybackAudioThreadIterate` (Loop) → `SDL_PlaybackAudioThreadShutdown`.
- **Recording**: `SDL_RecordingAudioThreadSetup` → `SDL_RecordingAudioThreadIterate` (Loop) → `SDL_RecordingAudioThreadShutdown`.

**Sources:** [src/audio/SDL_sysaudio.h:104-111]()

## Device State Management

### Pause and Resume

Logical devices can be independently paused using `SDL_PauseAudioDevice` [include/SDL3/SDL_audio.h:1020-1020]().

**Diagram: Pause state flow**

```mermaid
graph LR
    App["Application"]
    
    App -->|"SDL_PauseAudioDevice(devid)"| SetPaused["Set logdev->paused"]
    App -->|"SDL_ResumeAudioDevice(devid)"| ClearPaused["Clear logdev->paused"]
    App -->|"SDL_AudioDevicePaused(devid)"| QueryPaused["Read logdev->paused"]
    
    AudioThread["Audio Thread"]
    
    AudioThread --> CheckPaused["For each SDL_LogicalAudioDevice:\ncheck paused flag"]
    CheckPaused -->|"paused"| Skip["Skip all bound streams\nfor this logical device"]
    CheckPaused -->|"not paused"| Process["Mix streams from\nthis logical device"]
```

Pausing a logical device prevents its streams from being processed, but does not affect other logical devices on the same physical device.

**Sources:** [include/SDL3/SDL_audio.h:1020-1051]()

### Gain Control

Each logical device has an independent gain (volume multiplier) that is applied during mixing.

| Function | Description |
|---|---|
| `SDL_SetAudioDeviceGain(devid, gain)` | Set gain on a logical device; `1.0` = full, `0.0` = silent [include/SDL3/SDL_audio.h:1066-1066](). |
| `SDL_GetAudioDeviceGain(devid)` | Query current gain value [include/SDL3/SDL_audio.h:1081-1081](). |

Gain is stored in the logical device structure and applied during the mixing pass.

**Sources:** [include/SDL3/SDL_audio.h:1066-1081]()

### Default Device Changes

When the system default changes (e.g., user plugs in headphones), the backend calls `SDL_DefaultAudioDeviceChanged()` [src/audio/SDL_sysaudio.h:77-77](). Logical devices opened as "default" can be automatically migrated to the new hardware.

**Sources:** [src/audio/SDL_sysaudio.h:77-78]()

### Format Changes

Device format can change dynamically (e.g., sample rate change by the OS). Backend drivers notify SDL via `SDL_AudioDeviceFormatChanged()` [src/audio/SDL_sysaudio.h:80-80]().

**Diagram: Format change propagation**

```mermaid
graph TD
    Backend["Backend Driver<br/>detects format change"]
    
    Backend --> Notify["SDL_AudioDeviceFormatChanged()"]
    Notify --> LockDevice["Lock device"]
    LockDevice --> UpdateSpec["Update device specs"]
    
    UpdateSpec --> UpdateStreams["Update AudioStream formats"]
    UpdateStreams --> ReconfigStreams["Update stream specs<br/>for all bound streams"]
    
    ReconfigStreams --> UnlockDevice["Unlock device"]
```

**Sources:** [src/audio/SDL_sysaudio.h:80-83]()

---

# Page: Audio Streams and Format Conversion

# Audio Streams and Format Conversion

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- include/SDL3/SDL_audio.h
- src/audio/SDL_audio.c
- src/audio/SDL_audiocvt.c
- src/audio/SDL_audiotypecvt.c
- src/audio/SDL_sysaudio.h
- src/audio/SDL_wave.c
- src/audio/disk/SDL_diskaudio.c
- src/audio/pipewire/SDL_pipewire.c
- src/audio/pipewire/SDL_pipewire.h
- src/audio/pulseaudio/SDL_pulseaudio.c
- src/audio/pulseaudio/SDL_pulseaudio.h
- src/render/SDL_yuv_sw.c
- src/video/SDL_blit_copy.c
- src/video/SDL_fillrect.c
- src/video/SDL_stretch.c
- src/video/SDL_surface_c.h
- src/video/windows/SDL_windowsshape.c
- src/video/x11/SDL_x11shape.c
- test/loopwave.c

</details>



This page documents SDL's audio stream system and format conversion pipeline. Audio streams (`SDL_AudioStream`) are the core abstraction for audio data processing in SDL3, handling format conversion, resampling, channel mapping, and gain adjustment. All audio playback and recording flows through audio streams.

For device management and stream binding, see Audio Device Management. For the device audio thread and callback mechanisms, see Audio Thread Architecture.

## Purpose and Scope

`SDL_AudioStream` serves as a versatile audio data queue with automatic format conversion. Applications put data into a stream in one format and retrieve it in another, with SDL handling all intermediate conversions transparently. Streams can be standalone (for format conversion only) or bound to audio devices (for playback or recording).

Key capabilities:
- Format conversion between any supported SDL audio formats [src/audio/SDL_audiocvt.c:102-120]()
- Sample rate conversion (resampling) [src/audio/SDL_audiocvt.c:402-414]()
- Channel count and layout transformation [src/audio/SDL_audiocvt.c:345-374]()
- Gain (volume) adjustment [src/audio/SDL_audiocvt.c:327-341]()
- Data buffering and queuing [src/audio/SDL_audioqueue.h:25-25]() (Internal reference to `SDL_AudioQueue`)

Sources: [include/SDL3/SDL_audio.h:22-126](), [src/audio/SDL_sysaudio.h:203-239]()

## SDL_AudioStream Structure

```mermaid
graph TB
    subgraph "SDL_AudioStream Internal Structure [src/audio/SDL_sysaudio.h]"
        Lock["lock: SDL_Mutex*<br/>Thread synchronization"]
        SrcSpec["src_spec: SDL_AudioSpec<br/>Input format"]
        DstSpec["dst_spec: SDL_AudioSpec<br/>Output format"]
        Queue["queue: SDL_AudioQueue*<br/>Data buffer"]
        SrcChmap["src_chmap: int*<br/>Input channel map"]
        DstChmap["dst_chmap: int*<br/>Output channel map"]
        FreqRatio["freq_ratio: float<br/>Playback speed multiplier"]
        Gain["gain: float<br/>Volume multiplier"]
        WorkBuf["work_buffer: Uint8*<br/>Scratch space"]
        GetCallback["get_callback<br/>Data request callback"]
        PutCallback["put_callback<br/>Data available callback"]
        BoundDevice["bound_device<br/>Logical device binding"]
    end
    
    SrcSpec -.-> Queue
    DstSpec -.-> Queue
    Queue -.-> WorkBuf
    BoundDevice -.-> Queue
```

**Stream Structure Overview**

Sources: [src/audio/SDL_sysaudio.h:203-239]()

### Core Fields

| Field | Type | Purpose |
|-------|------|---------|
| `src_spec` | `SDL_AudioSpec` | Input format specification (format, channels, freq) [src/audio/SDL_sysaudio.h:206]() |
| `dst_spec` | `SDL_AudioSpec` | Output format specification [src/audio/SDL_sysaudio.h:207]() |
| `src_chmap` | `int*` | Input channel mapping array (NULL = default layout) [src/audio/SDL_sysaudio.h:208]() |
| `dst_chmap` | `int*` | Output channel mapping array [src/audio/SDL_sysaudio.h:209]() |
| `freq_ratio` | `float` | Frequency adjustment multiplier (1.0 = normal speed) [src/audio/SDL_sysaudio.h:218]() |
| `gain` | `float` | Volume multiplier (1.0 = unity gain) [src/audio/SDL_sysaudio.h:220]() |
| `queue` | `SDL_AudioQueue*` | Internal data buffer [src/audio/SDL_sysaudio.h:211]() |
| `work_buffer` | `Uint8*` | Temporary buffer for conversions [src/audio/SDL_sysaudio.h:212]() |
| `lock` | `SDL_Mutex*` | Synchronization for thread-safe access [src/audio/SDL_sysaudio.h:205]() |

Sources: [src/audio/SDL_sysaudio.h:203-239]()

### Device Binding

| Field | Purpose |
|-------|---------|
| `bound_device` | Pointer to `SDL_LogicalAudioDevice` if stream is bound to a device [src/audio/SDL_sysaudio.h:232]() |
| `next_binding` / `prev_binding` | Doubly-linked list of streams bound to same device [src/audio/SDL_sysaudio.h:234-235]() |
| `simplified` | True if created via `SDL_OpenAudioDeviceStream` (forbids rebinding) [src/audio/SDL_sysaudio.h:236]() |

When bound to a device, the stream's source or destination format is automatically set to match the device format. Recording devices read from `src_spec`, playback devices write to `dst_spec`.

Sources: [src/audio/SDL_sysaudio.h:232-239](), [src/audio/SDL_audio.c:230-240]()

### Stream Lifecycle

```mermaid
sequenceDiagram
    participant App as Application
    participant Stream as SDL_AudioStream
    participant Queue as SDL_AudioQueue
    participant Global as Global Stream List [current_audio.existing_streams]
    
    App->>Stream: SDL_CreateAudioStream(src_spec, dst_spec)
    Stream->>Queue: SDL_CreateAudioQueue()
    Stream->>Global: OnAudioStreamCreated()
    Note over Global: Add to existing_streams list [src/audio/SDL_audio.c:192]
    Stream-->>App: stream pointer
    
    App->>Stream: SDL_PutAudioStreamData()
    Stream->>Queue: Write converted data
    
    App->>Stream: SDL_GetAudioStreamData()
    Queue->>Stream: Read data
    Stream-->>App: Data in dst_spec format
    
    App->>Stream: SDL_DestroyAudioStream()
    Stream->>Global: OnAudioStreamDestroy()
    Note over Global: Remove from list [src/audio/SDL_audio.c:207]
    Stream->>Queue: Destroy queue
```

Sources: [src/audio/SDL_audiocvt.c:439-473](), [src/audio/SDL_audio.c:188-227]()

## Format Conversion Pipeline

The conversion pipeline transforms audio data from source to destination format through multiple stages, each handling a specific aspect of the transformation.

```mermaid
graph LR
    Input["Input Data<br/>(src_spec)"]
    Swizzle1["SwizzleAudio [src/audio/SDL_audiocvt.c]<br/>Channel Map Input"]
    Endian1["ConvertAudioSwapEndian<br/>to Native"]
    ToFloat["ConvertAudioToFloat<br/>to Float32"]
    Gain["Apply Gain<br/>Multiplication"]
    Channel["Channel Converters<br/>Count Conversion"]
    FromFloat["ConvertAudioFromFloat<br/>from Float32"]
    Endian2["ConvertAudioSwapEndian<br/>to Target Endian"]
    Swizzle2["SwizzleAudio<br/>Channel Map Output"]
    Output["Output Data<br/>(dst_spec)"]
    
    Input --> Swizzle1
    Swizzle1 --> Endian1
    Endian1 --> ToFloat
    ToFloat --> Gain
    Gain --> Channel
    Channel --> FromFloat
    FromFloat --> Endian2
    Endian2 --> Swizzle2
    Swizzle2 --> Output
```

**Conversion Pipeline Stages**

Sources: [src/audio/SDL_audiocvt.c:237-389]()

### Stage-by-Stage Breakdown

The `ConvertAudio` function [src/audio/SDL_audiocvt.c:237-389]() implements the complete pipeline:

**1. Input Channel Map Swizzle** [src/audio/SDL_audiocvt.c:282-286]()
- If `src_map` is provided, remap channels to SDL's standard layout.
- Uses `SwizzleAudio` to reorder channel data [src/audio/SDL_audiocvt.c:153-223]().

**2. Endianness Conversion** [src/audio/SDL_audiocvt.c:301-308]()
- If source and destination differ only by endianness, perform in-place swap.
- Uses `ConvertAudioSwapEndian` [src/audio/SDL_sysaudio.h:115]().

**3. Format to Float32** [src/audio/SDL_audiocvt.c:320-324]()
- Convert from any supported format (U8, S8, S16, S32, F32) to native Float32.
- All subsequent processing operates on Float32 for precision.
- Uses `ConvertAudioToFloat` [src/audio/SDL_sysaudio.h:113]().

**4. Gain Adjustment** [src/audio/SDL_audiocvt.c:327-341]()
- Multiply all samples by the gain factor.
- Integrated into conversion path to avoid extra pass over data.

**5. Channel Count Conversion** [src/audio/SDL_audiocvt.c:345-374]()
- Uses pre-generated channel converter functions [src/audio/SDL_audiocvt.c:100]().
- SIMD-optimized for common cases like mono to stereo [src/audio/SDL_audiocvt.c:63-96]().

**6. Format from Float32** [src/audio/SDL_audiocvt.c:379-382]()
- Convert from Float32 to target format.
- Uses `ConvertAudioFromFloat` [src/audio/SDL_sysaudio.h:114]().

**7. Output Channel Map Swizzle** [src/audio/SDL_audiocvt.c:386-388]()
- If `dst_map` is provided, remap from standard layout to target layout.

Sources: [src/audio/SDL_audiocvt.c:237-389]()

### Optimization: Simple Copy Path

When conditions allow, SDL bypasses the full conversion pipeline:

```c
// Logic from src/audio/SDL_audio.c
if (AudioDeviceCanUseSimpleCopy(device)) {
    device->simple_copy = true;
    // Skip format conversion, use direct memcpy
}
```

Requirements for simple copy [src/audio/SDL_audio.c:230-240]():
- Exactly one logical device on physical device.
- Exactly one stream bound to that device.
- No postmix callback.
- Formats match exactly (including channel maps).

Sources: [src/audio/SDL_audio.c:230-240]()

### Supported Audio Formats

| Format | Bit Size | Type | Endianness |
|--------|----------|------|------------|
| `SDL_AUDIO_U8` | 8 | Unsigned Integer | N/A |
| `SDL_AUDIO_S8` | 8 | Signed Integer | N/A |
| `SDL_AUDIO_S16LE` | 16 | Signed Integer | Little |
| `SDL_AUDIO_S16BE` | 16 | Signed Integer | Big |
| `SDL_AUDIO_S32LE` | 32 | Signed Integer | Little |
| `SDL_AUDIO_S32BE` | 32 | Signed Integer | Big |
| `SDL_AUDIO_F32LE` | 32 | Float | Little |
| `SDL_AUDIO_F32BE` | 32 | Float | Big |

The format is validated by `SDL_IsSupportedAudioFormat` [src/audio/SDL_audiocvt.c:102-120]().

Sources: [include/SDL3/SDL_audio.h:221-251](), [src/audio/SDL_audiocvt.c:102-120]()

## Channel Mapping and Swizzling

Channel maps allow arbitrary reordering of audio channels, enabling non-standard speaker configurations and channel routing.

### Default Channel Layouts

SDL defines standard channel orders for common speaker configurations [include/SDL3/SDL_audio.h:86-119]():

| Channels | Layout |
|----------|--------|
| 1 (Mono) | FRONT |
| 2 (Stereo) | FL, FR |
| 3 (2.1) | FL, FR, LFE |
| 4 (Quad) | FL, FR, BL, BR |
| 5 (4.1) | FL, FR, LFE, BL, BR |
| 6 (5.1) | FL, FR, FC, LFE, BL, BR |
| 7 (6.1) | FL, FR, FC, LFE, BC, SL, SR |
| 8 (7.1) | FL, FR, FC, LFE, BL, BR, SL, SR |

Sources: [include/SDL3/SDL_audio.h:86-119]()

### Channel Map Array

A channel map is an `int` array with one element per channel. The value at index `i` indicates which input channel should be copied to output channel `i`.

**Special value:** `-1` means fill that output channel with silence [src/audio/SDL_audiocvt.c:170]().

Sources: [src/audio/SDL_audiocvt.c:153-223]()

### Channel Map Validation

```mermaid
graph TD
    Start["Channel Map Validation"]
    CheckBogus{"SDL_ChannelMapIsBogus() [src/audio/SDL_audiocvt.c]"}
    CheckDefault{"SDL_ChannelMapIsDefault()"}
    Invalid["Reject: Invalid mapping"]
    SetNull["Set to NULL<br/>(use default)"]
    SetMap["Store channel map"]
    
    Start --> CheckBogus
    CheckBogus -->|"Value < -1 or >= channels"| Invalid
    CheckBogus -->|Valid| CheckDefault
    CheckDefault -->|"All channels map to self"| SetNull
    CheckDefault -->|Custom mapping| SetMap
```

Sources: [src/audio/SDL_audiocvt.c:127-150]()

## Resampling

Resampling changes the sample rate of audio data, necessary when the input rate differs from the output rate or when adjusting playback speed.

### Frequency Ratio

The `freq_ratio` field controls resampling behavior [src/audio/SDL_sysaudio.h:218]():
- Minimum: 0.01 (1/100 speed).
- Maximum: 100.0 (100x speed).

Sources: [src/audio/SDL_audiocvt.c:732-747]()

### Resample Rate Calculation

**Rate Calculation** [src/audio/SDL_audiocvt.c:402-414]():
The internal logic calculates a fixed-point `resample_rate`. When `resample_rate` is 0, no resampling is performed and data is copied directly.

Sources: [src/audio/SDL_audiocvt.c:402-414]()

## Gain Control

Gain adjustment multiplies audio samples by a scalar value to control volume.

### Gain Application

Gain is applied during the native Float32 stage of the conversion pipeline [src/audio/SDL_audiocvt.c:327-341](). This is optimized to avoid an additional pass over the data.

Sources: [src/audio/SDL_audiocvt.c:327-341]()

## Stream Callbacks

Callbacks enable on-demand audio data handling without polling.

### Callback Types

- **Put Callback**: Fired when data is added to the stream.
- **Get Callback**: Fired when the stream needs more data (e.g., device needs playback data).

Sources: [include/SDL3/SDL_audio.h:1052-1123]()

## Binding to Devices

Streams can operate standalone or be bound to logical audio devices for actual playback/recording.

### Format Synchronization

When a stream is bound, `UpdateAudioStreamFormatsPhysical` [src/audio/SDL_audio.c:243-277]() updates the stream's format to match the physical device's native capabilities or the logical device's requirements.

Sources: [src/audio/SDL_audio.c:243-277]()

## Thread Safety

All public stream operations are protected by `stream->lock` [src/audio/SDL_sysaudio.h:205]().

**Manual Locking:**
- `SDL_LockAudioStream(stream)` - Acquire lock [src/audio/SDL_audiocvt.c:516-524]().
- `SDL_UnlockAudioStream(stream)` - Release lock [src/audio/SDL_audiocvt.c:526-534]().

Sources: [src/audio/SDL_audiocvt.c:516-534]()

---

# Page: Audio Thread Architecture

# Audio Thread Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- include/SDL3/SDL_audio.h
- include/SDL3/SDL_init.h
- include/SDL3/SDL_main.h
- include/SDL3/SDL_main_impl.h
- include/SDL3/SDL_mutex.h
- include/SDL3/SDL_thread.h
- src/audio/SDL_audio.c
- src/audio/SDL_audiocvt.c
- src/audio/SDL_sysaudio.h
- src/audio/SDL_wave.c
- src/audio/disk/SDL_diskaudio.c
- src/audio/pipewire/SDL_pipewire.c
- src/audio/pipewire/SDL_pipewire.h
- src/audio/pulseaudio/SDL_pulseaudio.c
- src/audio/pulseaudio/SDL_pulseaudio.h
- src/thread/SDL_thread.c
- src/thread/SDL_thread_c.h
- src/thread/n3ds/SDL_systhread.c
- src/thread/ps2/SDL_systhread.c
- src/thread/psp/SDL_systhread.c
- src/thread/pthread/SDL_systhread.c
- src/thread/vita/SDL_systhread.c
- src/thread/windows/SDL_systhread.c
- test/loopwave.c

</details>



This page documents SDL's audio threading architecture, including thread lifecycle management, buffer processing pipelines, synchronization mechanisms, and zombie device handling. It covers how physical audio devices spawn dedicated threads to process audio data for all associated logical devices.

For information about physical and logical device management, see Audio Device Management. For details on audio stream format conversion and processing, see Audio Streams and Format Conversion. For platform-specific audio driver implementations, see Audio Drivers and Platform Support.

## Threading Model Overview

SDL's audio subsystem uses a **one-thread-per-physical-device** model. Each `SDL_AudioDevice` (physical device) spawns a single dedicated thread that processes audio for all `SDL_LogicalAudioDevice` instances associated with that physical device. This architecture allows multiple independent logical devices to share hardware efficiently while maintaining isolation.

### Code Entity Space: Threading Components

The following diagram maps high-level threading concepts to the specific structures and functions defined in the `SDL` codebase.

```mermaid
graph TB
    subgraph "Application_Thread_Space"
        APP["Application Code"]
        OPEN["SDL_OpenAudioDevice() [SDL_audio.c]"]
        BIND["SDL_BindAudioStream() [SDL_audio.c]"]
        PUT["SDL_PutAudioStreamData() [SDL_audio.c]"]
    end

    subgraph "Physical_Device_Thread_[SDL_AudioDevice]"
        SETUP1["SDL_PlaybackAudioThreadSetup()"]
        ITERATE1["SDL_PlaybackAudioThreadIterate() loop"]
        SHUTDOWN1["SDL_PlaybackAudioThreadShutdown()"]
    end

    subgraph "Physical_Device_Structure_[SDL_sysaudio.h]"
        DEVICE["SDL_AudioDevice"]
        LOCK1["device->lock (SDL_Mutex)"]
        THREAD1["device->thread (SDL_Thread)"]
        LOGDEV_LIST["device->logical_devices (Linked List)"]
        WORK_BUF["device->work_buffer"]
    end

    subgraph "Logical_Device_Entities_[SDL_sysaudio.h]"
        LOGDEV["SDL_LogicalAudioDevice"]
        POSTMIX["logdev->postmix callback"]
        STREAMS["logdev->bound_streams"]
    end

    APP --> OPEN
    APP --> BIND
    APP --> PUT

    OPEN --> LOGDEV
    BIND --> STREAMS
    PUT --> STREAMS

    THREAD1 --> SETUP1
    SETUP1 --> ITERATE1
    ITERATE1 --> SHUTDOWN1

    ITERATE1 --> LOCK1
    ITERATE1 --> LOGDEV_LIST
    LOGDEV_LIST --> LOGDEV
```

**Sources:** [src/audio/SDL_sysaudio.h:245-356](), [src/audio/SDL_sysaudio.h:104-111](), [src/audio/SDL_audio.c:2399-2455]()

## Thread Lifecycle and Priority

Audio threads are created when the first logical device is opened on a physical device and destroyed when the last logical device is closed. The lifecycle consists of three phases:

| Phase | Function | Purpose |
|-------|----------|---------|
| **Setup** | `SDL_PlaybackAudioThreadSetup()` / `SDL_RecordingAudioThreadSetup()` | Initialize thread context, set priority, and call backend `ThreadInit` |
| **Iterate** | `SDL_PlaybackAudioThreadIterate()` / `SDL_RecordingAudioThreadIterate()` | Main processing loop body; performs mixing or recording |
| **Shutdown** | `SDL_PlaybackAudioThreadShutdown()` / `SDL_RecordingAudioThreadShutdown()` | Clean up thread resources and call backend `ThreadDeinit` |

### Thread Priority

Audio threads run at elevated priorities to minimize latency and prevent audio glitches. SDL uses `SDL_SetCurrentThreadPriority` within the setup functions:

- **Playback threads:** `SDL_THREAD_PRIORITY_TIME_CRITICAL` (highest priority) [src/audio/SDL_audio.c:2410-2410]()
- **Recording threads:** `SDL_THREAD_PRIORITY_HIGH` (elevated but lower than playback) [src/audio/SDL_audio.c:2436-2436]()

**Sources:** [src/audio/SDL_audio.c:2403-2453](), [src/audio/SDL_sysaudio.h:104-111](), [include/SDL3/SDL_thread.h:111-116]()

## Playback Thread Processing Pipeline

The playback thread processes audio in a continuous loop, mixing all logical devices and their bound streams into a single output buffer for the hardware.

### Simple Copy Optimization

When a physical device has exactly one logical device with one bound stream and no postmix callback, SDL bypasses the mixing pipeline entirely to reduce CPU overhead.

```c
static bool AudioDeviceCanUseSimpleCopy(SDL_AudioDevice *device)
{
    SDL_assert(device != NULL);
    return (
        device->logical_devices &&  // there's a logical device
        !device->logical_devices->next &&  // there's only _ONE_ logical device
        !device->logical_devices->postmix && // there isn't a postmix callback
        device->logical_devices->bound_streams &&  // there's a bound stream
        !device->logical_devices->bound_streams->next_binding  // there's only _ONE_ bound stream.
    );
}
```

**Sources:** [src/audio/SDL_audio.c:230-240]()

### Mixing Algorithm

The full mixing path operates primarily in floating-point (`SDL_AUDIO_F32`) for precision:

1.  **Initialize:** Clear `device->work_buffer` to silence value [src/audio/SDL_audio.c:1915-1915]().
2.  **For each logical device:**
    *   Skip if paused (`SDL_GetAtomicInt(&logdev->paused)`) [src/audio/SDL_audio.c:1924-1927]().
    *   **For each bound stream:**
        *   Retrieve converted audio using `SDL_GetAudioStreamDataAdjustGain()` [src/audio/SDL_audio.c:1953-1953]().
        *   Mix into `work_buffer` (additive mixing) [src/audio/SDL_audio.c:1958-1958]().
    *   Call postmix callback if set: `logdev->postmix()` [src/audio/SDL_audio.c:1976-1976]().
3.  **Convert:** Transform `work_buffer` from `SDL_AUDIO_F32` to the physical device's native format [src/audio/SDL_audio.c:1999-1999]().
4.  **Output:** Obtain the hardware buffer via `GetDeviceBuf()` and submit via `PlayDevice()` [src/audio/SDL_audio.c:2016-2022]().

**Sources:** [src/audio/SDL_audio.c:1896-2039](), [src/audio/SDL_sysaudio.h:121-124]()

## Recording Thread Processing Pipeline

Recording threads capture audio from hardware and distribute it to all bound streams on all logical devices.

1.  **Capture:** Call `WaitRecordingDevice()` and `RecordDevice()` to fill the work buffer with hardware data [src/audio/SDL_audio.c:2094-2101]().
2.  **For each logical device:**
    *   If not paused, convert captured audio to `SDL_AUDIO_F32` [src/audio/SDL_audio.c:2118-2121]().
    *   Apply `logdev->gain` [src/audio/SDL_audio.c:2126-2126]().
    *   Execute `logdev->postmix()` callback if present [src/audio/SDL_audio.c:2130-2130]().
    *   **For each bound stream:**
        *   Convert to stream's input format and push via `SDL_PutAudioStreamData()` [src/audio/SDL_audio.c:2152-2152]().

**Sources:** [src/audio/SDL_audio.c:2076-2175]()

## Synchronization Mechanisms

The audio threading model employs multiple synchronization primitives to coordinate between application threads and audio threads.

### Locking Hierarchy

To prevent deadlocks, locks must be acquired in a strict order:

1.  `current_audio.subsystem_rwlock` (Global) — guards global device hash tables [src/audio/SDL_audio.c:196-196]().
2.  `device->lock` (Per-Device Mutex) — guards logical device list and device state [src/audio/SDL_audio.c:1775-1775]().
3.  `stream->lock` (Per-Stream Mutex) — guards individual audio stream queues.

### Thread Control

| Primitive | Purpose |
|-----------|---------|
| `device->shutdown` | `SDL_AtomicInt` used to signal the audio thread to terminate [src/audio/SDL_sysaudio.h:345-345](). |
| `device->zombie` | `SDL_AtomicInt` indicating the physical device is disconnected but logical devices remain [src/audio/SDL_sysaudio.h:346-346](). |
| `device->close_cond` | `SDL_Condition` used to wait for the audio thread to finish shutdown [src/audio/SDL_sysaudio.h:352-352](). |

**Sources:** [src/audio/SDL_sysaudio.h:245-356](), [src/audio/SDL_audio.c:395-461](), [include/SDL3/SDL_mutex.h:33-36]()

## Zombie Device Handling

When a physical device is disconnected (e.g., unplugging a USB headset), it enters a **zombie state**. SDL replaces the driver's function pointers with "zombie" stubs to prevent the application from crashing while it migrates streams.

```mermaid
graph LR
    NORMAL["[Active_Device]"]
    DISCONNECT["SDL_AudioDeviceDisconnected()"]
    ZOMBIE["[Zombie_Device]"]
    
    subgraph "Zombie_Stubs_[SDL_audio.c]"
        Z_WAIT["ZombieWaitDevice()"]
        Z_PLAY["ZombiePlayDevice()"]
        Z_REC["ZombieRecordDevice()"]
    end

    NORMAL --> DISCONNECT
    DISCONNECT --> ZOMBIE
    ZOMBIE --> Z_WAIT
    ZOMBIE --> Z_PLAY
    ZOMBIE --> Z_REC
```

*   **ZombieWaitDevice:** Simply performs an `SDL_Delay` based on the buffer size to simulate timing [src/audio/SDL_audio.c:302-310]().
*   **ZombiePlayDevice:** A no-op that returns `true`, effectively discarding audio [src/audio/SDL_audio.c:312-315]().
*   **ZombieRecordDevice:** Fills the provided buffer with silence [src/audio/SDL_audio.c:323-328]().

**Sources:** [src/audio/SDL_audio.c:302-335](), [src/audio/SDL_sysaudio.h:72-74]()

## Backend Integration

The `SDL_AudioDriverImpl` structure defines the interface between the core audio thread and platform-specific drivers.

### Driver Interface Entity Mapping

```mermaid
graph TD
    THREAD["SDL_PlaybackAudioThreadIterate()"]
    IMPL["SDL_AudioDriverImpl"]
    
    THREAD -->|"1. Block for timing"| WAIT["impl->WaitDevice()"]
    THREAD -->|"2. Request buffer"| GETBUF["impl->GetDeviceBuf()"]
    THREAD -->|"3. Submit audio"| PLAY["impl->PlayDevice()"]
    
    subgraph "Driver_Implementations"
        PULSE["PulseAudio (SDL_pulseaudio.c)"]
        PW["PipeWire (SDL_pipewire.c)"]
        DISK["Disk (SDL_diskaudio.c)"]
    end
    
    IMPL --- PULSE
    IMPL --- PW
    IMPL --- DISK
```

### Backend Threading Modes

1.  **SDL-Managed Threads:** Most drivers set `ProvidesOwnCallbackThread = false`. SDL creates the thread and calls `WaitDevice`/`PlayDevice` in a loop.
2.  **Backend-Managed Threads:** Drivers like CoreAudio or PulseAudio may manage their own callback threads. PulseAudio uses a `pa_threaded_mainloop` [src/audio/pulseaudio/SDL_pulseaudio.c:51-51](). PipeWire uses a `pw_thread_loop` [src/audio/pipewire/SDL_pipewire.c:66-66]().

**Sources:** [src/audio/SDL_sysaudio.h:149-171](), [src/audio/pulseaudio/SDL_pulseaudio.c:73-82](), [src/audio/pipewire/SDL_pipewire.c:66-75]()

## Buffer Management

The audio thread uses `device->work_buffer` as a staging area.

*   **Allocation:** The buffer size is determined by `device->buffer_size`, which is calculated during format changes [src/audio/SDL_audio.c:1270-1300]().
*   **Default Frames:** If not specified by a hint, the frame count is derived from the frequency via `SDL_GetDefaultSampleFramesFromFreq` [src/audio/SDL_audio.c:154-173]().

**Sources:** [src/audio/SDL_audio.c:151-173](), [src/audio/SDL_sysaudio.h:338-343]()

---

# Page: Audio Drivers and Platform Support

# Audio Drivers and Platform Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- include/SDL3/SDL_audio.h
- src/audio/SDL_audio.c
- src/audio/SDL_audiocvt.c
- src/audio/SDL_sysaudio.h
- src/audio/SDL_wave.c
- src/audio/aaudio/SDL_aaudio.c
- src/audio/aaudio/SDL_aaudio.h
- src/audio/aaudio/SDL_aaudiofuncs.h
- src/audio/alsa/SDL_alsa_audio.c
- src/audio/coreaudio/SDL_coreaudio.m
- src/audio/directsound/SDL_directsound.c
- src/audio/disk/SDL_diskaudio.c
- src/audio/dsp/SDL_dspaudio.c
- src/audio/n3ds/SDL_n3dsaudio.c
- src/audio/netbsd/SDL_netbsdaudio.c
- src/audio/openslES/SDL_openslES.c
- src/audio/openslES/SDL_openslES.h
- src/audio/pipewire/SDL_pipewire.c
- src/audio/pipewire/SDL_pipewire.h
- src/audio/pulseaudio/SDL_pulseaudio.c
- src/audio/pulseaudio/SDL_pulseaudio.h
- src/audio/qnx/SDL_qsa_audio.c
- src/audio/sndio/SDL_sndioaudio.c
- src/audio/vita/SDL_vitaaudio.c
- src/audio/wasapi/SDL_wasapi.c
- src/audio/wasapi/SDL_wasapi.h
- src/core/windows/SDL_immdevice.c
- src/core/windows/SDL_immdevice.h
- src/video/android/SDL_androidevents.c
- src/video/android/SDL_androidkeyboard.c
- src/video/android/SDL_androidkeyboard.h
- test/loopwave.c

</details>



This page documents the platform-specific audio driver implementations in SDL3, how each driver conforms to the internal driver abstraction, and the mechanics of device enumeration, hotplug, and audio I/O for each supported platform. For information about how logical and physical devices are managed at the SDL API level, see Audio Device Management. For details on the audio mixing thread architecture that these drivers plug into, see Audio Thread Architecture.

---

## The Driver Abstraction

Every audio driver is defined by an `AudioBootStrap` structure and a set of implementation functions. The global `bootstrap` array in `src/audio/SDL_audio.c` defines the priority and availability of backends at runtime.

| Driver Name | Bootstrap Variable | Source File |
|---|---|---|
| `wasapi` | `WASAPI_bootstrap` | [src/audio/SDL_audio.c:51]() |
| `pulseaudio` | `PULSEAUDIO_bootstrap` | [src/audio/SDL_audio.c:36]() |
| `pipewire` | `PIPEWIRE_bootstrap` | [src/audio/SDL_audio.c:39]() |
| `alsa` | `ALSA_bootstrap` | [src/audio/SDL_audio.c:42]() |
| `coreaudio` | `COREAUDIO_bootstrap` | [src/audio/SDL_audio.c:60]() |
| `aaudio` | `AAUDIO_bootstrap` | [src/audio/SDL_audio.c:63]() |
| `emscripten` | `EMSCRIPTENAUDIO_bootstrap` | [src/audio/SDL_audio.c:84]() |

**Audio Driver Selection Flow**

```mermaid
graph TD
    A["SDL_Init(SDL_INIT_AUDIO)"] --> B["SDL_InitAudio(driver_name)"]
    B["SDL_InitAudio"] --> C{"driver_name != NULL?"}
    C -- "Yes" --> D["Attempt specific bootstrap"]
    C -- "No" --> E["Iterate bootstrap[] array"]
    E --> F["Check SDL_HINT_AUDIO_DRIVER"]
    F --> G["Call bootstrap->init()"]
    G -- "Success" --> H["Set current_audio driver"]
    G -- "Failure" --> E
```
Sources: [src/audio/SDL_audio.c:27-105](), [src/audio/SDL_sysaudio.h:55-58]()

---

## Linux Backends

### PipeWire
PipeWire is the modern Linux standard and is preferred over PulseAudio in the bootstrap order when both are available [src/audio/SDL_audio.c:33-35]().

- **Initialization**: Loads `libpipewire-0.3.so` dynamically if `SDL_AUDIO_DRIVER_PIPEWIRE_DYNAMIC` is defined [src/audio/pipewire/SDL_pipewire.c:96-127]().
- **Stream Model**: Uses `pw_stream` objects created via `pw_stream_new_simple` [src/audio/pipewire/SDL_pipewire.c:83-84]().
- **Data Flow**: The driver interacts with the PipeWire graph by dequeuing and queuing buffers via `pw_stream_dequeue_buffer` and `pw_stream_queue_buffer` [src/audio/pipewire/SDL_pipewire.c:89-90]().

### PulseAudio
PulseAudio utilizes a `pa_threaded_mainloop` to handle asynchronous events without blocking the main SDL thread [src/audio/pulseaudio/SDL_pulseaudio.c:51]().

- **Context Management**: Creates a `pa_context` via `pa_context_new_with_proplist` [src/audio/pulseaudio/SDL_pulseaudio.c:90-92]().
- **Data Flow**: Uses `pa_stream_write` for playback [src/audio/pulseaudio/SDL_pulseaudio.c:117-118]() and `pa_stream_peek` for recording [src/audio/pulseaudio/SDL_pulseaudio.c:122]().
- **Channel Mapping**: Automatically initializes channel maps using `pa_channel_map_init_auto` [src/audio/pulseaudio/SDL_pulseaudio.c:66-67]().

### ALSA
The Advanced Linux Sound Architecture driver communicates directly with kernel-level PCM devices.

- **Device Naming**: Probes for devices using `snd_device_name_hint` and `snd_device_name_get_hint` [src/audio/alsa/SDL_alsa_audio.c:86-87]().
- **Configuration**: Uses `snd_pcm_hw_params_t` and `snd_pcm_sw_params_t` to negotiate hardware constraints [src/audio/alsa/SDL_alsa_audio.c:60-61]().
- **I/O**: Implements `snd_pcm_writei` for interleaved playback and `snd_pcm_readi` for recording [src/audio/alsa/SDL_alsa_audio.c:54-55]().

Sources: [src/audio/pipewire/SDL_pipewire.c:55-176](), [src/audio/pulseaudio/SDL_pulseaudio.c:42-131](), [src/audio/alsa/SDL_alsa_audio.c:51-112]()

---

## Windows: WASAPI

WASAPI (Windows Audio Session API) is the primary driver for modern Windows. It is designed to be "pull-mode" where the system requests data via an event handle.

### Management Thread and COM
WASAPI requires COM initialization and often demands that certain operations (like device activation) occur on a consistent thread. SDL handles this by spawning a `ManagementThread` and proxying tasks to it [src/audio/wasapi/SDL_wasapi.c:86-100]().

**WASAPI Task Proxying**
```mermaid
sequenceDiagram
    participant Main as "SDL Audio Thread"
    participant MT as "ManagementThreadMainloop"
    participant Win as "Windows WASAPI API"
    
    Main->>MT: "WASAPI_ProxyToManagementThread(task)"
    MT->>Win: "IAudioClient::Initialize"
    Win-->>MT: "HRESULT"
    MT-->>Main: "Signal task_complete_sem"
```
Sources: [src/audio/wasapi/SDL_wasapi.c:102-169]()

### Low Latency Support
The driver attempts to use `AvSetMmThreadCharacteristicsW` with the `"Pro Audio"` characteristic to ensure the audio thread receives high-priority scheduling from the Windows MMCSS [src/audio/wasapi/SDL_wasapi.c:46-51]().

---

## Apple: CoreAudio

CoreAudio is the unified backend for macOS and iOS.

- **Device IDs**: On macOS, devices are identified by `AudioDeviceID`. SDL wraps these in `SDLCoreAudioHandle` to manage lifetime and direction [src/audio/coreaudio/SDL_coreaudio.m:48-52]().
- **Notifications**: Listens for `kAudioHardwarePropertyDevices` to handle hardware hotplug [src/audio/coreaudio/SDL_coreaudio.m:67-71]().
- **Status Monitoring**: Uses `kAudioDevicePropertyDeviceIsAlive` to detect when a device is unplugged [src/audio/coreaudio/SDL_coreaudio.m:85-89]().

Sources: [src/audio/coreaudio/SDL_coreaudio.m:44-116]()

---

## Android Backends

### AAudio
AAudio is the high-performance, low-latency API for Android (API 26+).

- **Data Callback**: AAudio operates via `AAUDIO_dataCallback`, which SDL uses to feed or pull PCM data [src/audio/aaudio/SDL_aaudio.c:101-167]().
- **Error Handling**: Uses `AAUDIO_errorCallback` to detect device disconnects. It flags `error_callback_triggered` in the private data [src/audio/aaudio/SDL_aaudio.c:90-99]().
- **Dynamic Loading**: Loads `libaaudio.so` at runtime via `SDL_LoadObject` to maintain compatibility [src/audio/aaudio/SDL_aaudio.c:54-61]().

### OpenSL ES
The legacy fallback for Android. It uses a buffer queue mechanism (`SLAndroidSimpleBufferQueueItf`) to process audio fragments.

Sources: [src/audio/aaudio/SDL_aaudio.c:35-167](), [src/video/android/SDL_androidevents.c:97-111]()

---

## Audio Data Conversion and Formats

Regardless of the driver, SDL ensures data is compatible with the hardware via `SDL_AudioStream` and internal conversion functions.

| Function | Purpose | Source |
|---|---|---|
| `ConvertAudioToFloat` | Converts any SDL format to F32 for mixing | [src/audio/SDL_sysaudio.h:113]() |
| `ConvertAudioFromFloat` | Converts mixed F32 data to the driver's native format | [src/audio/SDL_sysaudio.h:114]() |
| `ConvertAudioSwapEndian` | Handles Big/Little Endian mismatches | [src/audio/SDL_sysaudio.h:115]() |
| `SwizzleAudio` | Reorders channels based on a channel map | [src/audio/SDL_audiocvt.c:153-154]() |

### Channel Mapping
SDL supports up to 8 channels (7.1 surround) [src/audio/SDL_sysaudio.h:49](). Drivers can provide a `channel_map` to `SDL_AudioStream` to ensure that "Front Left" in SDL always maps to the correct hardware channel [src/audio/SDL_audiocvt.c:127-150]().

Sources: [src/audio/SDL_audiocvt.c:102-200](), [src/audio/SDL_sysaudio.h:40-50]()

---

# Page: Input Systems

# Input Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- include/SDL3/SDL_gamepad.h
- include/SDL3/SDL_haptic.h
- include/SDL3/SDL_joystick.h
- include/SDL3/SDL_keyboard.h
- include/SDL3/SDL_mouse.h
- include/SDL3/SDL_sensor.h
- src/joystick/SDL_gamepad.c
- src/joystick/SDL_joystick.c
- src/joystick/SDL_joystick_c.h
- src/joystick/SDL_sysjoystick.h
- src/joystick/controller_list.h
- src/joystick/controller_type.c
- src/joystick/controller_type.h
- src/joystick/hidapi/SDL_hidapi_8bitdo.c
- src/joystick/hidapi/SDL_hidapijoystick.c
- src/joystick/hidapi/SDL_hidapijoystick_c.h
- src/joystick/usb_ids.h
- test/gamepadutils.c
- test/gamepadutils.h
- test/testcontroller.c

</details>



This page provides an overview of SDL's input handling layer, covering the device types supported, the driver architecture used to abstract platform differences, and how raw hardware input is translated into SDL events. The input systems covered here include joysticks, gamepads, keyboard, mouse, touch, and pen devices.

For details on how input events flow through the event queue once generated, see the Event System page (page [8]()). For platform-specific input seat implementations (e.g., Wayland's `wl_keyboard`/`wl_pointer`), see page [6.1.2]().

---

## Subsystem Overview

SDL's input layer is divided into several independent subsystems, each with its own initialization, device tracking, and event dispatch path. All of them feed into the unified SDL event queue.

| Subsystem | Init Flag | Public Header | Core Implementation |
|---|---|---|---|
| Joystick | `SDL_INIT_JOYSTICK` | `SDL_joystick.h` | `src/joystick/SDL_joystick.c` |
| Gamepad | `SDL_INIT_GAMEPAD` | `SDL_gamepad.h` | `src/joystick/SDL_gamepad.c` |
| Keyboard | (part of video) | `SDL_keyboard.h` | `src/events/SDL_keyboard.c` |
| Mouse | (part of video) | `SDL_mouse.h` | `src/events/SDL_mouse.c` |
| Touch | (part of video) | `SDL_touch.h` | `src/events/SDL_touch.c` |
| Sensor | `SDL_INIT_SENSOR` | `SDL_sensor.h` | `src/sensor/` |

The joystick and gamepad subsystems share initialization and locking infrastructure. The keyboard, mouse, and touch subsystems are initialized as part of the video subsystem.

**Subsystem relationships:**

```mermaid
graph TD
    App["Application"]
    JS["SDL_INIT_JOYSTICK"]
    GP["SDL_INIT_GAMEPAD"]
    Video["Video Subsystem"]
    EQ["SDL Event Queue"]
    
    App --> JS
    App --> GP
    App --> Video

    JS --> EQ
    GP -->|"watches joystick events via SDL_GamepadEventWatcher"| EQ
    Video -->|"keyboard / mouse / touch events"| EQ
```

Sources: [src/joystick/SDL_joystick.c:51-115](), [src/joystick/SDL_gamepad.c:77-80](), [include/SDL3/SDL_gamepad.h:47-49]()

---

## Joystick Subsystem

### Driver Architecture

The joystick subsystem uses a driver table, `SDL_joystick_drivers[]`, defined in [src/joystick/SDL_joystick.c:51-115](). Each entry is a pointer to an `SDL_JoystickDriver` struct implementing a fixed vtable of operations.

```mermaid
classDiagram
    class SDL_JoystickDriver {
        +Init() bool
        +GetCount() int
        +Detect() void
        +GetDeviceName(device_index) const_char_ptr
        +GetDevicePath(device_index) const_char_ptr
        +GetDeviceInstanceID(device_index) SDL_JoystickID
        +Open(device_index) SDL_Joystick_ptr
        +Rumble(joystick, low, high) bool
        +Update(joystick) void
        +Close(joystick) void
    }
    class SDL_HIDAPI_JoystickDriver
    class SDL_LINUX_JoystickDriver
    class SDL_WINDOWS_JoystickDriver
    class SDL_DARWIN_JoystickDriver
    class SDL_ANDROID_JoystickDriver
    class SDL_VIRTUAL_JoystickDriver
    SDL_JoystickDriver <|-- SDL_HIDAPI_JoystickDriver
    SDL_JoystickDriver <|-- SDL_LINUX_JoystickDriver
    SDL_JoystickDriver <|-- SDL_WINDOWS_JoystickDriver
    SDL_JoystickDriver <|-- SDL_DARWIN_JoystickDriver
    SDL_JoystickDriver <|-- SDL_ANDROID_JoystickDriver
    SDL_JoystickDriver <|-- SDL_VIRTUAL_JoystickDriver
```

Sources: [src/joystick/SDL_joystick.c:51-115](), [src/joystick/SDL_sysjoystick.h:160-230]()

Drivers are tried in priority order. HIDAPI is listed first and takes precedence for devices it supports. Platform-specific drivers (DirectInput/XInput on Windows, IOKit on macOS, evdev on Linux) handle the rest.

### Device Identity: SDL_JoystickID and SDL_GUID

- `SDL_JoystickID` ([include/SDL3/SDL_joystick.h:106]()) is a per-session unique identifier assigned when a device connects. It is never reused. Value 0 is invalid.
- `SDL_GUID` is a stable 128-bit identifier encoding the bus type, vendor ID, product ID, version, and a CRC of the device name. It is used for gamepad mapping lookups.

GUID construction is handled by `SDL_CreateJoystickGUID` in [src/joystick/SDL_joystick_c.h:65]().

### SDL_Joystick Internal Structure

The `SDL_Joystick` struct ([src/joystick/SDL_sysjoystick.h:77-147]()) tracks all runtime state for an open joystick:

| Field | Type | Description |
|---|---|---|
| `instance_id` | `SDL_JoystickID` | Per-session identifier |
| `guid` | `SDL_GUID` | Stable hardware identifier |
| `naxes` / `axes` | `int` / `SDL_JoystickAxisInfo*` | Axis count and state |
| `nbuttons` / `buttons` | `int` / `bool*` | Button states |
| `nhats` / `hats` | `int` / `Uint8*` | Hat switch states |
| `ntouchpads` / `touchpads` | `int` / `SDL_JoystickTouchpadInfo*` | Built-in touchpad state |
| `nsensors` / `sensors` | `int` / `SDL_JoystickSensorInfo*` | IMU sensor state |
| `low_frequency_rumble` | `Uint16` | Active rumble intensity |
| `connection_state` | `SDL_JoystickConnectionState` | Wired / wireless / unknown |

All fields are guarded by `SDL_event_lock` ([src/joystick/SDL_joystick.c:121]()). Access from multiple threads requires calling `SDL_LockJoysticks()` / `SDL_UnlockJoysticks()` ([include/SDL3/SDL_joystick.h:189-205]()).

### Joystick Type Classification

SDL classifies joysticks into types via `SDL_JoystickType` ([include/SDL3/SDL_joystick.h:124-137]()):

| Type | Notes |
|---|---|
| `SDL_JOYSTICK_TYPE_GAMEPAD` | Standard gamepad with face buttons |
| `SDL_JOYSTICK_TYPE_WHEEL` | Racing wheel |
| `SDL_JOYSTICK_TYPE_ARCADE_STICK` | Fight stick |
| `SDL_JOYSTICK_TYPE_FLIGHT_STICK` | HOTAS / flight joystick |
| `SDL_JOYSTICK_TYPE_THROTTLE` | Throttle control |
| `SDL_JOYSTICK_TYPE_DANCE_PAD` | Dance pad |
| `SDL_JOYSTICK_TYPE_GUITAR` | Guitar Hero style guitar |
| `SDL_JOYSTICK_TYPE_DRUM_KIT` | Drum kit |

Sources: [include/SDL3/SDL_joystick.h:87-137](), [src/joystick/SDL_joystick.c:51-115]()

---

## Gamepad Subsystem

The gamepad API sits on top of the joystick layer. It translates raw joystick axes, buttons, and hats into named logical controls using a mapping database.

### Abstraction Model

**Gamepad mapping flow:**

```mermaid
flowchart LR
    HW["Physical Hardware"]
    JD["SDL_Joystick\n(raw: axis N, button M, hat K)"]
    MAP["GamepadMapping_t\nmapping string"]
    GP["SDL_Gamepad\n(logical: SDL_GamepadButton, SDL_GamepadAxis)"]
    EQ["SDL Event Queue\nSDL_EVENT_GAMEPAD_*"]

    HW --> JD
    JD -->|"SDL_GamepadEventWatcher"| MAP
    MAP --> GP
    GP --> EQ
```

Sources: [include/SDL3/SDL_gamepad.h:23-45](), [src/joystick/SDL_gamepad.c:133-149]()

### SDL_Gamepad Structure

`SDL_Gamepad` ([src/joystick/SDL_gamepad.c:133-149]()) wraps an `SDL_Joystick`:

| Field | Description |
|---|---|
| `joystick` | Pointer to the underlying `SDL_Joystick` |
| `type` | `SDL_GamepadType` (Xbox360, PS5, Switch Pro, etc.) |
| `face_style` | Button label style (ABXY, Sony, etc.) |
| `mapping` | Active `GamepadMapping_t*` |
| `bindings` / `num_bindings` | Array of `SDL_GamepadBinding` describing input→output mappings |

### Gamepad Types

`SDL_GamepadType` ([include/SDL3/SDL_gamepad.h:111-126]()):
Values include `SDL_GAMEPAD_TYPE_XBOX360`, `SDL_GAMEPAD_TYPE_PS5`, `SDL_GAMEPAD_TYPE_NINTENDO_SWITCH_PRO`, etc.

### Logical Buttons and Axes

Buttons are named by position, not by label, so they remain consistent across controller families. Examples include `SDL_GAMEPAD_BUTTON_SOUTH` (Xbox A, PS Cross, Switch B) and `SDL_GAMEPAD_BUTTON_NORTH` (Xbox Y, PS Triangle, Switch X) ([include/SDL3/SDL_gamepad.h:152-180]()).

Axes ([include/SDL3/SDL_gamepad.h:222-232]()) include `SDL_GAMEPAD_AXIS_LEFTX`, `SDL_GAMEPAD_AXIS_RIGHT_TRIGGER`, etc.

### Gamepad Mapping Format

Mappings are strings containing the GUID, name, and binding tokens. Example:
`341a3608000000000000504944564944,Afterglow PS3 Controller,a:b1,b:b2,y:b3,x:b0...` ([include/SDL3/SDL_gamepad.h:326-328]()).

Sources: [src/joystick/SDL_gamepad.c:133-149](), [include/SDL3/SDL_gamepad.h:100-232]()

---

## HIDAPI Driver System

HIDAPI is the highest-priority joystick driver. It handles specific controllers with dedicated, protocol-aware drivers that expose features not available through generic OS joystick APIs.

### Architecture

```mermaid
flowchart TD
    HIDAPI["SDL_HIDAPI_JoystickDriver\n(src/joystick/hidapi/SDL_hidapijoystick.c)"]
    DList["SDL_HIDAPI_drivers[]\narray of SDL_HIDAPI_DeviceDriver*"]
    Dev["SDL_HIDAPI_Device\nper physical HID device"]
    HIDDev["SDL_hid_device\nOS HID handle"]

    HIDAPI --> DList
    DList --> Dev
    Dev --> HIDDev

    DriverPS5["SDL_HIDAPI_DriverPS5"]
    DriverXboxOne["SDL_HIDAPI_DriverXboxOne"]
    DriverSwitch["SDL_HIDAPI_DriverSwitch"]

    DList --> DriverPS5
    DList --> DriverXboxOne
    DList --> DriverSwitch
```

Sources: [src/joystick/hidapi/SDL_hidapijoystick.c:40-115](), [src/joystick/hidapi/SDL_hidapijoystick_c.h:122-144]()

### SDL_HIDAPI_DeviceDriver Interface

Every HIDAPI sub-driver implements `SDL_HIDAPI_DeviceDriver` ([src/joystick/hidapi/SDL_hidapijoystick_c.h:122-144]()), providing methods for `InitDevice`, `UpdateDevice`, `RumbleJoystick`, and `SetJoystickLED`.

### Available Drivers

Drivers are provided for PlayStation (PS3, PS4, PS5), Xbox (360, One), Nintendo (Switch, Wii, GameCube), and many third-party vendors like 8BitDo and Flydigi ([src/joystick/hidapi/SDL_hidapijoystick.c:40-115]()).

Sources: [src/joystick/hidapi/SDL_hidapijoystick.c:40-115](), [src/joystick/hidapi/SDL_hidapijoystick_c.h:1-170]()

---

## Keyboard, Mouse, and Touch

### Keyboard Input
Keyboard input provides `SDL_Scancode` (physical position) and `SDL_Keycode` (logical value) ([include/SDL3/SDL_keyboard.h:210-213]()). Use `SDL_GetKeyboardState()` to query the current snapshot of pressed keys ([include/SDL3/SDL_keyboard.h:159]()).

### Mouse Input
Mouse input supports multiple mice via `SDL_MouseID` ([include/SDL3/SDL_mouse.h:81]()). Features include `SDL_SetWindowRelativeMouseMode()` for FPS-style motion and custom cursor management via `SDL_SetCursor()` ([include/SDL3/SDL_mouse.h:35-43]()).

### Touch and Pen Input
Touch input tracks multiple fingers via `SDL_FingerID` on devices identified by `SDL_TouchID`. Pen input (tablets) provides pressure sensitivity and tilt information.

Sources: [include/SDL3/SDL_keyboard.h:1-220](), [include/SDL3/SDL_mouse.h:1-150]()

---

## Related Pages

- **[Joystick and Gamepad System](#5.1)** — Document the two-tier joystick/gamepad architecture and device lifecycle
- **[HIDAPI and Device-Specific Drivers](#5.2)** — Explain HIDAPI integration and device-specific drivers
- **[Gamepad Mapping Database](#5.3)** — Detail the gamepad mapping system and database format
- **[Keyboard Input Processing](#5.4)** — Cover keyboard event generation and text input
- **[Mouse and Pointer Input](#5.5)** — Document mouse events, relative mode, and cursor management
- **[Touch and Pen Input](#5.6)** — Explain multi-touch events and pen/tablet input
- **[Haptic Feedback and Sensors](#5.7)** — Document the haptic force-feedback API and sensor subsystem

---

# Page: Joystick and Gamepad System

# Joystick and Gamepad System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- include/SDL3/SDL_gamepad.h
- include/SDL3/SDL_haptic.h
- include/SDL3/SDL_joystick.h
- include/SDL3/SDL_keyboard.h
- include/SDL3/SDL_mouse.h
- include/SDL3/SDL_sensor.h
- src/joystick/SDL_gamepad.c
- src/joystick/SDL_joystick.c
- src/joystick/SDL_joystick_c.h
- src/joystick/SDL_sysjoystick.h
- src/joystick/controller_list.h
- src/joystick/controller_type.c
- src/joystick/controller_type.h
- src/joystick/hidapi/SDL_hidapi_8bitdo.c
- src/joystick/hidapi/SDL_hidapijoystick.c
- src/joystick/hidapi/SDL_hidapijoystick_c.h
- src/joystick/usb_ids.h
- test/gamepadutils.c
- test/gamepadutils.h
- test/testcontroller.c

</details>



The Joystick and Gamepad System provides two complementary APIs for controller input: `SDL_Joystick` for low-level, raw device access, and `SDL_Gamepad` for high-level, standardized input mapped to a console-style controller layout. This dual-layer architecture allows applications to choose between direct hardware control and cross-platform consistency.

For keyboard and mouse input, see [Keyboard Input Processing](#5.4) and [Mouse and Pointer Input](#5.5). For device-specific driver implementations, see [HIDAPI and Device-Specific Drivers](#5.2). For the mapping database format, see [Gamepad Mapping Database](#5.3).

## Dual API Architecture

SDL provides two distinct APIs for controller input, layered on top of each other:

**Controller System Overview**
```mermaid
graph TB
    subgraph "Application Layer"
        APP["Application Code"]
    end
    
    subgraph "High-Level API"
        GAMEPAD_API["SDL_Gamepad API<br/>SDL_gamepad.h"]
        GAMEPAD_IMPL["SDL_Gamepad Implementation<br/>src/joystick/SDL_gamepad.c"]
        MAPPING["Mapping System<br/>GamepadMapping_t"]
    end
    
    subgraph "Low-Level API"
        JOYSTICK_API["SDL_Joystick API<br/>SDL_joystick.h"]
        JOYSTICK_IMPL["SDL_Joystick Implementation<br/>src/joystick/SDL_joystick.c"]
    end
    
    subgraph "Driver Layer"
        HIDAPI["HIDAPI Driver<br/>SDL_HIDAPI_JoystickDriver"]
        RAWINPUT["Raw Input Driver<br/>SDL_RAWINPUT_JoystickDriver"]
        XINPUT["XInput Driver<br/>SDL_WINDOWS_JoystickDriver"]
        LINUX["Linux Driver<br/>SDL_LINUX_JoystickDriver"]
    end
    
    subgraph "Hardware"
        HW["Controller Hardware"]
    end
    
    APP --> GAMEPAD_API
    APP --> JOYSTICK_API
    
    GAMEPAD_API --> GAMEPAD_IMPL
    GAMEPAD_IMPL --> MAPPING
    GAMEPAD_IMPL --> JOYSTICK_IMPL
    
    JOYSTICK_API --> JOYSTICK_IMPL
    
    JOYSTICK_IMPL --> HIDAPI
    JOYSTICK_IMPL --> RAWINPUT
    JOYSTICK_IMPL --> XINPUT
    JOYSTICK_IMPL --> LINUX
    
    HIDAPI --> HW
    RAWINPUT --> HW
    XINPUT --> HW
    LINUX --> HW
```

**Sources:** [include/SDL3/SDL_joystick.h:23-59](), [include/SDL3/SDL_gamepad.h:23-75](), [src/joystick/SDL_joystick.c:51-115]()

The **SDL_Joystick API** treats controllers as an arbitrary collection of axes, buttons, and hat switches. Applications access inputs by numeric index (e.g., "button 3" or "axis 2"). This provides maximum flexibility but requires applications to handle device-specific layouts. [include/SDL3/SDL_joystick.h:25-30]()

The **SDL_Gamepad API** maps these raw inputs to standardized positions (e.g., `SDL_GAMEPAD_BUTTON_SOUTH`, `SDL_GAMEPAD_AXIS_LEFTX`). A gamepad is conceptually a console-style controller with:
- Face buttons (South/East/West/North)
- D-pad
- Two analog sticks
- Shoulder buttons and triggers
- System buttons (Start/Back/Guide)

**Sources:** [include/SDL3/SDL_gamepad.h:32-42]()

## Joystick API: Low-Level Input

### Device Lifecycle

**Joystick State Machine**
```mermaid
graph LR
    DETECT["Device Detection"]
    OPEN["SDL_OpenJoystick<br/>SDL_JoystickID → SDL_Joystick*"]
    POLL["Event Polling<br/>SDL_PumpEvents"]
    QUERY["State Queries<br/>SDL_GetJoystickAxis<br/>SDL_GetJoystickButton"]
    CLOSE["SDL_CloseJoystick"]
    REMOVE["Device Removal"]
    
    DETECT --> OPEN
    OPEN --> POLL
    OPEN --> QUERY
    POLL --> CLOSE
    QUERY --> CLOSE
    CLOSE --> REMOVE
```

**Sources:** [include/SDL3/SDL_joystick.h:97-106](), [src/joystick/SDL_joystick.c:121-124]()

Joysticks are identified by `SDL_JoystickID` (instance ID), which is unique for the lifetime of the connection and is never reused. [include/SDL3/SDL_joystick.h:97-106](). The system maintains a global list of joysticks in `SDL_joysticks`. [src/joystick/SDL_joystick.c:121]()

### SDL_Joystick Structure

The core joystick structure tracks all input state. While the struct itself is opaque in the public API [include/SDL3/SDL_joystick.h:94](), the internal definition [src/joystick/SDL_sysjoystick.h:77-147]() contains:

| Field | Type | Purpose |
|-------|------|---------|
| `instance_id` | `SDL_JoystickID` | Unique instance identifier |
| `name` | `char*` | Device name |
| `guid` | `SDL_GUID` | Platform-dependent device identifier |
| `naxes` | `int` | Number of analog axes |
| `axes` | `SDL_JoystickAxisInfo*` | Axis state array |
| `nbuttons` | `int` | Number of buttons |
| `buttons` | `bool*` | Button state array |
| `nhats` | `int` | Number of hat switches |
| `hats` | `Uint8*` | Hat state array |

**Sources:** [src/joystick/SDL_sysjoystick.h:77-147]()

### Input Types

**Axes**: Analog inputs reporting values from `SDL_JOYSTICK_AXIS_MIN` (-32768) to `SDL_JOYSTICK_AXIS_MAX` (32767). [include/SDL3/SDL_joystick.h:162-173]().

**Buttons**: Digital inputs with binary state (pressed/released). Accessed by zero-based index.

**Hats**: Directional switches reporting 8 possible directions plus centered state using bitmask values.

**Sources:** [include/SDL3/SDL_joystick.h:162-173]()

### Virtual Joystick

SDL can create software-defined virtual joysticks that appear identical to hardware devices. [include/SDL3/SDL_joystick.h:52-59]().

| Function | Description |
|----------|-------------|
| `SDL_AttachVirtualJoystick` | Create virtual joystick |
| `SDL_SetJoystickVirtualAxis` | Set axis state |
| `SDL_SetJoystickVirtualButton` | Set button state |

Virtual joysticks are backed by `SDL_VIRTUAL_JoystickDriver`. [src/joystick/SDL_joystick.c:101]()

**Sources:** [include/SDL3/SDL_joystick.h:52-59](), [src/joystick/SDL_joystick.c:101]()

## Gamepad API: Standardized Input

### Gamepad Mapping Process

**Mapping Transformation Flow**
```mermaid
graph TB
    JOYSTICK["SDL_Joystick<br/>Raw Inputs"]
    ISMAPPED["SDL_IsGamepad<br/>Check Mapping"]
    MAPPING_DB["Mapping Database<br/>s_pSupportedGamepads"]
    BINDINGS["SDL_GamepadBinding[]<br/>Input→Output Mapping"]
    GAMEPAD["SDL_Gamepad"]
    EVENTS["Gamepad Events<br/>SDL_EVENT_GAMEPAD_*"]
    
    JOYSTICK --> ISMAPPED
    ISMAPPED -->|Has Mapping| MAPPING_DB
    MAPPING_DB --> BINDINGS
    BINDINGS --> GAMEPAD
    ISMAPPED -->|No Mapping| REJECT["Not a Gamepad"]
    
    GAMEPAD --> EVENTS
```

**Sources:** [src/joystick/SDL_gamepad.c:124-128](), [src/joystick/SDL_gamepad.c:133-149]()

A joystick becomes a gamepad only if a mapping exists for its GUID. [include/SDL3/SDL_gamepad.h:38-42]().

### SDL_Gamepad Structure

The internal `SDL_Gamepad` structure links a gamepad to its underlying joystick and mapping configuration.

```c
struct SDL_Gamepad
{
    SDL_Joystick *joystick;               // Underlying joystick device
    int ref_count;
    const char *name;                     // Gamepad name
    SDL_GamepadType type;                 // Controller type (Xbox, PS, Switch, etc.)
    SDL_GamepadFaceStyle face_style;      // Button layout style
    GamepadMapping_t *mapping;            // Active mapping
    int num_bindings;                     // Number of bindings
    SDL_GamepadBinding *bindings;         // Input→Output bindings
    struct SDL_Gamepad *next;            // Next in list
};
```

**Sources:** [src/joystick/SDL_gamepad.c:133-149]()

### Gamepad Types and Buttons

The system recognizes standard controller types via `SDL_GamepadType`. [include/SDL3/SDL_gamepad.h:111-127]()

| `SDL_GamepadType` | Description |
|-----------------|-------------|
| `SDL_GAMEPAD_TYPE_STANDARD` | Generic console-style gamepad |
| `SDL_GAMEPAD_TYPE_XBOX360` | Xbox 360 controller |
| `SDL_GAMEPAD_TYPE_PS4` | PlayStation 4 DualShock 4 |
| `SDL_GAMEPAD_TYPE_PS5` | PlayStation 5 DualSense |

Standard gamepad buttons follow the face button diamond pattern. [include/SDL3/SDL_gamepad.h:153-182]()

| Button | Description |
|--------|-------------|
| `SDL_GAMEPAD_BUTTON_SOUTH` | Bottom face button (Xbox A, PlayStation Cross) |
| `SDL_GAMEPAD_BUTTON_EAST` | Right face button (Xbox B, PlayStation Circle) |
| `SDL_GAMEPAD_BUTTON_WEST` | Left face button (Xbox X, PlayStation Square) |
| `SDL_GAMEPAD_BUTTON_NORTH` | Top face button (Xbox Y, PlayStation Triangle) |

**Sources:** [include/SDL3/SDL_gamepad.h:111-127](), [include/SDL3/SDL_gamepad.h:153-182]()

## Driver Architecture

### Driver Bootstrap Array

SDL initializes joystick drivers from a priority-ordered static array `SDL_joystick_drivers[]`. [src/joystick/SDL_joystick.c:51-115]()

**Joystick Driver Priority**
```mermaid
graph TD
    D1["SDL_HIDAPI_JoystickDriver (highest priority)"]
    D2["SDL_PRIVATE_JoystickDriver"]
    D3["SDL_GAMEINPUT_JoystickDriver"]
    D4["SDL_RAWINPUT_JoystickDriver"]
    D5["SDL_WINDOWS_JoystickDriver"]
    D12["SDL_VIRTUAL_JoystickDriver"]

    D1 --> D2 --> D3 --> D4 --> D5 --> D12
```

**Sources:** [src/joystick/SDL_joystick.c:51-115]()

### HIDAPI Driver System

The HIDAPI driver (`SDL_HIDAPI_JoystickDriver`) provides device-specific implementations for various USB/Bluetooth controllers. [src/joystick/hidapi/SDL_hidapijoystick.c:23-40]().

It manages specific sub-drivers for hardware like:
- **PS4/PS5**: `SDL_HIDAPI_DriverPS4`, `SDL_HIDAPI_DriverPS5` [src/joystick/hidapi/SDL_hidapijoystick.c:55-59]()
- **Switch**: `SDL_HIDAPI_DriverSwitch` [src/joystick/hidapi/SDL_hidapijoystick.c:79]()
- **8BitDo**: `SDL_HIDAPI_Driver8BitDo` [src/joystick/hidapi/SDL_hidapijoystick.c:100]()

**Sources:** [src/joystick/hidapi/SDL_hidapijoystick.c:40-115]()

## Thread Safety and Locking

The joystick subsystem uses a mutex `SDL_event_lock` to protect shared state and guarantee that the joystick list won't change during processing. [include/SDL3/SDL_joystick.h:180-185]()

| Function | Purpose |
|----------|---------|
| `SDL_LockJoysticks()` | Acquire joystick lock [include/SDL3/SDL_joystick.h:189]() |
| `SDL_UnlockJoysticks()` | Release joystick lock [include/SDL3/SDL_joystick.h:207]() |

**Sources:** [include/SDL3/SDL_joystick.h:189-207]()

## Device Identification

### SDL_GUID and USB IDs

The `SDL_GUID` is a 128-bit identifier that identifies the class of the device. [include/SDL3/SDL_joystick.h:40-43](). The system uses USB VID/PID pairs to identify specific controllers. [src/joystick/usb_ids.h:25-71]().

Common Vendor IDs:
- **Microsoft**: `0x045e` [src/joystick/usb_ids.h:48]()
- **Sony**: `0x054c` [src/joystick/usb_ids.h:64]()
- **Nintendo**: `0x057e` [src/joystick/usb_ids.h:51]()
- **Valve**: `0x28de` [src/joystick/usb_ids.h:68]()

**Sources:** [include/SDL3/SDL_joystick.h:40-43](), [src/joystick/usb_ids.h:25-71]()

---

# Page: HIDAPI and Device-Specific Drivers

# HIDAPI and Device-Specific Drivers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- android-project/app/src/main/java/org/libsdl/app/HIDDeviceBLESteamController.java
- android-project/app/src/main/java/org/libsdl/app/HIDDeviceManager.java
- android-project/app/src/main/java/org/libsdl/app/HIDDeviceUSB.java
- android-project/app/src/main/java/org/libsdl/app/SDLAudioManager.java
- src/dialog/unix/SDL_zenitymessagebox.c
- src/dialog/unix/SDL_zenitymessagebox.h
- src/haptic/hidapi/SDL_hidapihaptic_c.h
- src/hidapi/SDL_hidapi.c
- src/hidapi/SDL_hidapi_c.h
- src/hidapi/SDL_hidapi_libusb.h
- src/hidapi/SDL_hidapi_windows.h
- src/hidapi/android/hid.cpp
- src/hidapi/ios/hid.m
- src/hidapi/libusb/hid.c
- src/hidapi/libusb/hidapi_thread_pthread.h
- src/hidapi/libusb/hidapi_thread_sdl.h
- src/hidapi/linux/hid.c
- src/hidapi/mac/hid.c
- src/hidapi/windows/hid.c
- src/joystick/hidapi/SDL_hidapi_gamecube.c
- src/joystick/hidapi/SDL_hidapi_luna.c
- src/joystick/hidapi/SDL_hidapi_ps3.c
- src/joystick/hidapi/SDL_hidapi_ps4.c
- src/joystick/hidapi/SDL_hidapi_ps5.c
- src/joystick/hidapi/SDL_hidapi_shield.c
- src/joystick/hidapi/SDL_hidapi_sinput.c
- src/joystick/hidapi/SDL_hidapi_sinput.h
- src/joystick/hidapi/SDL_hidapi_stadia.c
- src/joystick/hidapi/SDL_hidapi_steam.c
- src/joystick/hidapi/SDL_hidapi_steam_hori.c
- src/joystick/hidapi/SDL_hidapi_steam_triton.c
- src/joystick/hidapi/SDL_hidapi_steamdeck.c
- src/joystick/hidapi/SDL_hidapi_switch.c
- src/joystick/hidapi/SDL_hidapi_switch2.c
- src/joystick/hidapi/SDL_hidapi_xbox360.c
- src/joystick/hidapi/SDL_hidapi_xbox360w.c
- src/joystick/hidapi/SDL_hidapi_xboxone.c
- src/joystick/hidapi/SDL_report_descriptor.c
- src/joystick/hidapi/SDL_report_descriptor.h
- src/joystick/hidapi/steam/controller_constants.h
- src/joystick/hidapi/steam/controller_structs.h
- src/misc/SDL_libusb.c
- src/misc/SDL_libusb.h
- src/thread/n3ds/SDL_sysmutex_c.h
- test/testdescriptor.c
- test/testevdev.c

</details>



## Purpose and Scope

This page documents SDL's HIDAPI joystick driver system, which provides the highest-priority driver layer for USB and Bluetooth HID game controllers. HIDAPI enables direct communication with controllers, bypassing platform-specific APIs to deliver device-specific features like RGB LEDs, touchpads, gyroscopes, and advanced rumble effects.

For information about the higher-level gamepad API that provides standardized button mappings, see [Gamepad Mapping Database](#5.3). For the overall joystick/gamepad architecture, see [Joystick and Gamepad System](#5.1).

**Key responsibilities of the HIDAPI layer:**
- Direct HID communication with controllers via `SDL_hid_*` functions.
- Device-specific protocol implementations for PlayStation, Xbox, Nintendo, and other controllers.
- Feature detection and capability reporting (rumble, LEDs, sensors, touchpads).
- Device hotplug detection and management.
- Combined device handling (e.g., pairing JoyCons into a single controller).

Sources: [src/hidapi/SDL_hidapi.c:1-131](), [src/joystick/hidapi/SDL_hidapi_switch.c:21-33]()

## HIDAPI Driver System Architecture

### Driver Priority Order

HIDAPI sits at the top of SDL's joystick driver stack, claiming supported devices before platform-specific drivers can access them.

```mermaid
graph TB
    App["Application"]
    JoyAPI["SDL Joystick API"]
    
    subgraph "Driver Priority Order"
        HIDAPI["SDL_HIDAPI_JoystickDriver<br/>(Highest Priority)"]
        PRIVATE["SDL_PRIVATE_JoystickDriver"]
        GAMEINPUT["SDL_GAMEINPUT_JoystickDriver"]
        RAWINPUT["SDL_RAWINPUT_JoystickDriver"]
        WINDOWS["SDL_WINDOWS_JoystickDriver"]
        WGI["SDL_WGI_JoystickDriver"]
        Platform["Platform-Specific Drivers<br/>(Linux, Darwin, Android, etc.)"]
        VIRTUAL["SDL_VIRTUAL_JoystickDriver"]
    end
    
    subgraph "HIDAPI Device Drivers"
        direction LR
        PS5["SDL_HIDAPI_DriverPS5"]
        PS4["SDL_HIDAPI_DriverPS4"]
        Xbox["SDL_HIDAPI_DriverXboxOne"]
        Switch["SDL_HIDAPI_DriverSwitch"]
        Steam["SDL_HIDAPI_DriverSteam"]
        More["... 20+ more drivers"]
    end
    
    App --> JoyAPI
    JoyAPI --> HIDAPI
    HIDAPI --> PRIVATE
    PRIVATE --> GAMEINPUT
    GAMEINPUT --> RAWINPUT
    RAWINPUT --> WINDOWS
    WINDOWS --> WGI
    WGI --> Platform
    Platform --> VIRTUAL
    
    HIDAPI -.claims device.-> PS5
    HIDAPI -.claims device.-> PS4
    HIDAPI -.claims device.-> Xbox
    HIDAPI -.claims device.-> Switch
    HIDAPI -.claims device.-> Steam
    HIDAPI -.claims device.-> More
```

Sources: [src/hidapi/SDL_hidapi.c:38-131](), [src/joystick/hidapi/SDL_hidapi_ps5.c:23-30]()

### Core HIDAPI Structures

The system relies on a central discovery mechanism and device-specific contexts. For example, the PlayStation 5 driver maintains a complex state including rumble, LED anim, and adaptive trigger effects.

```mermaid
graph TB
    subgraph "SDL_HIDAPI_discovery Structure"
        Discovery["SDL_HIDAPI_discovery"]
        DiscProps["• m_bInitialized<br/>• m_unDeviceChangeCounter<br/>• m_unLastDetect<br/>• m_hwndMsg (Win32)<br/>• m_notificationPort (macOS)"]
    end
    
    subgraph "SDL_DriverPS5_Context Structure"
        PS5Ctx["SDL_DriverPS5_Context"]
        PS5Props["• device: SDL_HIDAPI_Device*<br/>• joystick: SDL_Joystick*<br/>• effects_state: DS5EffectsState_t<br/>• calibration: IMUCalibrationData[6]"]
    end
    
    subgraph "Device Drivers"
        DriverSwitch["SDL_hidapi_switch.c"]
        DriverPS5["SDL_hidapi_ps5.c"]
        DriverXbox["SDL_hidapi_xboxone.c"]
    end
    
    Discovery -.notifies.-> DriverPS5
    Discovery -.notifies.-> DriverSwitch
    Discovery -.notifies.-> DriverXbox
    DriverPS5 --> PS5Ctx
```

Sources: [src/hidapi/SDL_hidapi.c:106-131](), [src/joystick/hidapi/SDL_hidapi_ps5.c:206-258]()

## Device-Specific Driver Interface

Each device driver implements logic to handle its unique packet structures and initialization sequences.

### Driver Interface Methods

While the high-level interface is standardized, the internal implementation varies significantly. For example, the Xbox One driver uses a state machine for initialization:

| State | Enum Name | Description |
|--------|-----------|-------------|
| 0 | `XBOX_ONE_INIT_STATE_ANNOUNCED` | Device first detected |
| 1 | `XBOX_ONE_INIT_STATE_IDENTIFYING` | Querying device capabilities |
| 2 | `XBOX_ONE_INIT_STATE_STARTUP` | Sending power-on and LED packets |
| 3 | `XBOX_ONE_INIT_STATE_PREPARE_INPUT` | Finalizing input mode |
| 4 | `XBOX_ONE_INIT_STATE_COMPLETE` | Ready for polling |

Sources: [src/joystick/hidapi/SDL_hidapi_xboxone.c:107-114](), [src/joystick/hidapi/SDL_hidapi_xboxone.c:220-227]()

### Device Lifecycle (Switch Example)

The Nintendo Switch Pro controller driver demonstrates a typical lifecycle of subcommand exchanges:

```mermaid
stateDiagram-v2
    [*] --> Init: Discovery detects Switch Pro
    Init --> Handshake: Send Proprietary Handshake (0x02)
    Handshake --> BaudRate: Request High Speed (0x03)
    BaudRate --> Calibration: Read SPI Flash (0x10)
    note right of Calibration
        Reads Factory/User Stick 
        and IMU Calibration data
    end note
    Calibration --> FullState: Set Input Report Mode (0x03)
    FullState --> Polling: Receive 0x30/0x31 Reports
    Polling --> Rumble: Send Rumble (0x10)
```

Sources: [src/joystick/hidapi/SDL_hidapi_switch.c:76-114](), [src/joystick/hidapi/SDL_hidapi_switch.c:137-220]()

## Protocol Implementation Details

### PlayStation 5 (DualSense)
The PS5 driver supports complex features like the lightbar and microphone LED. It uses specific report IDs for USB vs Bluetooth effects.

- **USB Effects**: `k_EPS5ReportIdUsbEffects` (0x02) [src/joystick/hidapi/SDL_hidapi_ps5.c:59]()
- **Bluetooth Effects**: `k_EPS5ReportIdBluetoothEffects` (0x31) [src/joystick/hidapi/SDL_hidapi_ps5.c:60]()
- **Calibration**: Uses feature report `k_EPS5FeatureReportIdCalibration` (0x05) [src/joystick/hidapi/SDL_hidapi_ps5.c:67]()
- **Data Packets**: Processes `PS5StatePacket_t` for full state or `PS5SimpleStatePacket_t` for basic input. [src/joystick/hidapi/SDL_hidapi_ps5.c:72-133]()

### Xbox One / Series X
The Xbox driver handles various revisions, including Elite paddles and the Share button.

- **Init Packets**: Sends a sequence including `xbox_init_power_on` and `xbox_init_enable_led`. [src/joystick/hidapi/SDL_hidapi_xboxone.c:61-105]()
- **Elite Paddles**: Detected via `ControllerHasPaddles` for Elite Series 1 and 2. [src/joystick/hidapi/SDL_hidapi_xboxone.c:160-163]()
- **Share Button**: Detected on Xbox Series X controllers via `ControllerHasShareButton`. [src/joystick/hidapi/SDL_hidapi_xboxone.c:180-183]()
- **Home LED**: Controlled via `SetHomeLED` using packet ID 0x0A. [src/joystick/hidapi/SDL_hidapi_xboxone.c:200-209]()

### Nintendo Switch
Supports the Pro Controller and Joy-Cons, including IMU (gyro/accel) scaling.

- **IMU Scaling**: Gyro scale is `14.2842f`, Accel scale is `4096.f`. [src/joystick/hidapi/SDL_hidapi_switch.c:60-61]()
- **Rumble Frequency**: Writes are capped at `RUMBLE_WRITE_FREQUENCY_MS` (30ms) to prevent Bluetooth disconnects. [src/joystick/hidapi/SDL_hidapi_switch.c:51-55]()
- **Packet Structure**: Processes `SwitchControllerStatePacket_t` and `SwitchControllerIMUState_t`. [src/joystick/hidapi/SDL_hidapi_switch.c:169-192]()

## Platform-Specific HID Backends

HIDAPI relies on low-level backends to communicate with the OS.

### Windows (Win32)
Uses `hid.dll` and `cfgmgr32.dll` to locate and open devices.
- **Internal Device**: Represented by `struct hid_device_` containing a Win32 `HANDLE` and `OVERLAPPED` structures for async I/O. [src/hidapi/windows/hid.c:188-203]()
- **Functions**: Dynamically resolves `HidD_GetAttributes`, `HidD_GetHidGuid`, `HidD_SetFeature` from `hid.dll`. [src/hidapi/windows/hid.c:96-109]()
- **Notification**: Uses a hidden window and `WM_DEVICECHANGE` to detect hotplug events. [src/hidapi/SDL_hidapi.c:162-178]()

### Linux (libusb / hidraw)
Can use either a direct `hidraw` interface or `libusb` for broader compatibility.
- **libusb Backend**: Manages USB configurations and interfaces via `libusb_claim_interface`. [src/hidapi/libusb/hid.c:95-141]()
- **hidraw Backend**: Uses `ioctl` calls like `HIDIOCSFEATURE` and `HIDIOCGFEATURE`. [src/hidapi/linux/hid.c:58-64]()
- **Discovery**: Uses `udev` to monitor device arrival/removal via `m_pUdevMonitor`. [src/hidapi/SDL_hidapi.c:126-131]()

### macOS
Uses the IOKit framework.
- **Device Structure**: Wraps `IOHIDDeviceRef` and manages a dedicated thread for the run loop. [src/hidapi/mac/hid.c:125-145]()
- **Notification**: Uses `IONotificationPortRef` and `CallbackIOServiceFunc` to handle device arrival. [src/hidapi/SDL_hidapi.c:181-191]()

## Combined Device Handling

### Switch 2 and Joy-Con Pairing
The Switch 2 driver (`SDL_hidapi_switch2.c`) handles newer Nintendo protocols and supports calibration parsing for sticks and triggers.

- **Stick Calibration**: Parses neutral, max, and min values from an 18-byte data block in `ParseStickCalibration`. [src/joystick/hidapi/SDL_hidapi_switch2.c:136-155]()
- **Bulk Data**: Uses `libusb` for high-speed bulk transfers via `SendBulkData` and `RecvBulkData`. [src/joystick/hidapi/SDL_hidapi_switch2.c:157-201]()

## Configuration Hints

HIDAPI behavior is heavily influenced by SDL Hints:

| Hint | File Reference | Purpose |
|------|----------------|---------|
| `SDL_HINT_JOYSTICK_HIDAPI_PS4` | [src/joystick/hidapi/SDL_hidapi_ps4.c:193]() | Enable/disable DS4 HIDAPI driver |
| `SDL_HINT_JOYSTICK_HIDAPI_STEAM` | [src/joystick/hidapi/SDL_hidapi_steam.c:40]() | Enable/disable Steam Controller HIDAPI driver |
| `SDL_HINT_JOYSTICK_HIDAPI_SWITCH` | [src/joystick/hidapi/SDL_hidapi_switch.c:28]() | Enable/disable Switch HIDAPI driver |
| `SDL_HINT_JOYSTICK_HIDAPI_XBOXONE` | [src/joystick/hidapi/SDL_hidapi_xboxone.c:25]() | Enable/disable Xbox One HIDAPI driver |

Sources: [src/joystick/hidapi/SDL_hidapi_ps4.c:183-197](), [src/joystick/hidapi/SDL_hidapi_steam.c:34-45]()

---

# Page: Gamepad Mapping Database

# Gamepad Mapping Database

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/joystick/SDL_gamepad.c
- src/joystick/SDL_gamepad_db.h
- src/joystick/SDL_joystick.c
- src/joystick/SDL_joystick_c.h
- src/joystick/SDL_sysjoystick.h
- src/joystick/controller_list.h
- src/joystick/controller_type.c
- src/joystick/controller_type.h
- src/joystick/haiku/SDL_haikujoystick.cc
- src/joystick/hidapi/SDL_hidapi_8bitdo.c
- src/joystick/hidapi/SDL_hidapijoystick.c
- src/joystick/hidapi/SDL_hidapijoystick_c.h
- src/joystick/n3ds/SDL_sysjoystick.c
- src/joystick/ps2/SDL_sysjoystick.c
- src/joystick/psp/SDL_sysjoystick.c
- src/joystick/usb_ids.h
- src/joystick/vita/SDL_sysjoystick.c

</details>



This page documents the SDL gamepad mapping database: its format in `src/joystick/SDL_gamepad_db.h`, how mapping strings are structured and parsed, how mappings are conditionally applied based on platform and hints, and how controllers are identified by type. For information on the higher-level `SDL_Gamepad` API that consumes these mappings, see Joystick and Gamepad System. For information on device-specific HIDAPI drivers that may bypass mappings for known controllers, see HIDAPI and Device-Specific Drivers.

---

## Database File Structure

The database is defined in [src/joystick/SDL_gamepad_db.h:31-31]() as a statically allocated array of C strings:

```c
static const char *s_GamepadMappings[] = {
    // ... mapping entries ...
    NULL
};
```

This file is `#include`d directly into `SDL_gamepad.c` [src/joystick/SDL_gamepad.c:29-29](). It is not a header in the traditional sense—it is a data table included exactly once at the definition site.

The database is divided into sections guarded by platform preprocessor macros:

| Preprocessor Guard | Applies To |
|---|---|
| `SDL_PRIVATE_GAMEPAD_DEFINITIONS` | Private/OEM definitions (optional, external) [src/joystick/SDL_gamepad_db.h:33-33]() |
| `SDL_JOYSTICK_XINPUT` | Windows XInput wildcard entry [src/joystick/SDL_gamepad_db.h:35-37]() |
| `SDL_JOYSTICK_WGI` | Windows Gaming Input (WGI) entries [src/joystick/SDL_gamepad_db.h:38-46]() |
| `SDL_JOYSTICK_DINPUT` | Windows DirectInput entries [src/joystick/SDL_gamepad_db.h:47-63]() |

**Database section layout:**

```mermaid
flowchart TD
    A["s_GamepadMappings[] in SDL_gamepad_db.h"]
    A --> B["#ifdef SDL_PRIVATE_GAMEPAD_DEFINITIONS\nOEM entries"]
    A --> C["#ifdef SDL_JOYSTICK_XINPUT\nxinput wildcard entry"]
    A --> D["#ifdef SDL_JOYSTICK_WGI\nWGI entries (platform:Windows, driver=WGI)"]
    A --> E["#ifdef SDL_JOYSTICK_DINPUT\nDInput entries (platform:Windows)"]
    A --> Z["NULL terminator"]
```

Sources: [src/joystick/SDL_gamepad_db.h:31-63](), [src/joystick/SDL_gamepad.c:29-29]()

---

## Mapping String Format

Each entry is a comma-separated ASCII string with the following positional fields, followed by a variable number of `key:value` bindings:

```
<GUID>,<Name>,[crc:XXXX,][key:value,...,]
```

Example:
`030000007e0500000920000000007701,Nintendo Switch Pro Controller,a:b0,b:b1,back:b8,dpdown:h0.4,...,hint:!SDL_GAMECONTROLLER_USE_BUTTON_LABELS:=1,` [src/joystick/SDL_gamepad_db.h:41-41]()

**Anatomy of a mapping string:**

```mermaid
flowchart LR
    S["Mapping String"] --> G["GUID\n(32 hex chars)\nidentifies device"]
    S --> N["Name\n(human readable string)\n2nd comma-field"]
    S --> B["Binding fields\nkey:value pairs\ncomma-separated"]
    B --> BT["Button bindings\ne.g. a:b1, guide:b12"]
    B --> AX["Axis bindings\ne.g. leftx:a0, lefttrigger:a3"]
    B --> HT["Hat bindings\ne.g. dpup:h0.1"]
    B --> MD["Metadata fields\ncrc:, platform:, hint:, sdk:, type:"]
```

Sources: [src/joystick/SDL_gamepad_db.h:31-63](), [src/joystick/SDL_gamepad.c:46-60]()

---

### GUID Format

The GUID is a 32-character hexadecimal string representing 16 bytes. For standard USB/Bluetooth hardware devices, the byte layout is constructed via `SDL_CreateJoystickGUID()` [src/joystick/SDL_joystick_c.h:65-65]().

| Byte Offset | Field | Description |
|---|---|---|
| 0–1 | Bus type | Little-endian bus ID (e.g., `0x0003` = USB) [src/joystick/SDL_sysjoystick.h:163-163]() |
| 2–3 | CRC | 16-bit CRC of descriptor [src/joystick/SDL_joystick_c.h:80-80]() |
| 4–5 | Vendor ID | USB VID, little-endian [src/joystick/SDL_joystick_c.h:71-71]() |
| 8–9 | Product ID | USB PID, little-endian [src/joystick/SDL_joystick_c.h:72-72]() |
| 12–13 | Version | USB bcdDevice, little-endian [src/joystick/SDL_joystick_c.h:77-77]() |

**GUID byte layout diagram:**

```mermaid
block-beta
  columns 16
  B0["03"] B1["00"] B2["00"] B3["00"] B4["4c"] B5["05"] B6["00"] B7["00"] B8["e6"] B9["0c"] B10["00"] B11["00"] B12["00"] B13["00"] B14["00"] B15["00"]
  L0["BUS\nLE"]:2 L2["CRC\nLE"]:2 L4["VID\nLE"]:2 L6["pad"]:2 L8["PID\nLE"]:2 L10["pad"]:2 L12["VER\nLE"]:2 L14["flags"]:2
```

Special GUID cases:
- **XInput**: The literal string `xinput` is used as a wildcard key [src/joystick/SDL_gamepad_db.h:36-36]().
- **Virtual**: Bus type `0xFF` is used for virtual joysticks [src/joystick/SDL_sysjoystick.h:165-165]().

Sources: [src/joystick/SDL_joystick_c.h:65-80](), [src/joystick/SDL_gamepad_db.h:36-45](), [src/joystick/SDL_sysjoystick.h:162-165]()

---

### Binding Syntax

Each binding maps a **gamepad output** (logical control) to a **joystick input source** (physical control).

**Format:** `<output>:<[modifier]source[modifier]>`

#### Input Source Types

| Syntax | Source Type | Example |
|---|---|---|
| `bN` | Digital button N | `b0` = button 0 [src/joystick/SDL_gamepad.c:65-65]() |
| `aN` | Full-range axis N | `a0` = axis 0 [src/joystick/SDL_gamepad.c:73-73]() |
| `+aN` | Positive half-axis N | `+a5` [src/joystick/SDL_gamepad_db.h:49-49]() |
| `-aN` | Negative half-axis N | `-a0` [src/joystick/SDL_gamepad_db.h:54-54]() |
| `aN~` | Axis N, value inverted | `a3~` [src/joystick/SDL_gamepad_db.h:45-45]() |
| `h0.N` | Hat 0, direction bitmask N | `h0.4` = down [src/joystick/SDL_gamepad_db.h:36-36]() |

Hat bitmask values: `1` = up, `2` = right, `4` = down, `8` = left [src/joystick/SDL_gamepad_db.h:36-45]().

#### Gamepad Output Names
Common outputs include `a`, `b`, `x`, `y`, `back`, `start`, `guide`, `leftshoulder`, `rightshoulder`, `leftstick`, `rightstick`, `dpup`, `dpdown`, `dpleft`, `dpright`, `leftx`, `lefty`, `rightx`, `righty`, `lefttrigger`, and `righttrigger` [src/joystick/SDL_gamepad_db.h:39-45]().

Sources: [src/joystick/SDL_gamepad_db.h:31-63](), [src/joystick/SDL_gamepad.c:61-75]()

---

### Special Metadata Fields

These fields appear in the binding section and affect how the mapping is applied:

| Field | Prefix | Description |
|---|---|---|
| `crc` | `crc:` | 4-hex-digit CRC to disambiguate controllers sharing the same GUID [src/joystick/SDL_gamepad.c:46-47](). |
| `type` | `type:` | Overrides controller type identification [src/joystick/SDL_gamepad.c:48-49](). |
| `face` | `face:` | Specifies the face button style (ABXY, SONY, etc.) [src/joystick/SDL_gamepad.c:50-51](). |
| `platform` | `platform:` | Restricts the mapping to one OS (e.g., `Windows`, `Linux`) [src/joystick/SDL_gamepad.c:52-53](). |
| `hint` | `hint:` | Applies mapping only when a specific SDL hint is set [src/joystick/SDL_gamepad.c:54-55](). |
| `sdk` | `sdk>=:` | Restricts to minimum/maximum SDK version (primarily Android) [src/joystick/SDL_gamepad.c:56-59](). |

Sources: [src/joystick/SDL_gamepad.c:46-60]()

---

## Controller Type Identification

SDL uses several methods to identify a controller's type (e.g., PS5, Xbox Series X, Switch Pro).

### GUID and VID/PID Lookups
The core identification logic resides in `SDL_joystick.c` and `SDL_gamepad.c`. Functions like `SDL_GetGamepadTypeFromVIDPID()` [src/joystick/SDL_joystick_c.h:83-83]() and `SDL_GetGamepadTypeFromGUID()` [src/joystick/SDL_joystick_c.h:84-84]() check against known hardware constants.

**Hardware Identification logic:**

```mermaid
flowchart TD
    A["Identify Controller Type"] --> B["Check SDL_HINT_GAMECONTROLLERTYPE override"]
    B --> C["Check Mapping 'type:' field"]
    C --> D["Check VID/PID in controller_type.h"]
    D --> E{"Known Vendor?"}
    E -->|"0x045e"| F["Xbox (Microsoft)"]
    E -->|"0x054c"| G["PlayStation (Sony)"]
    E -->|"0x057e"| H["Nintendo"]
    F --> F1["Check PID for\nXboxOne, SeriesX, etc."]
```

Specific detection helpers in `SDL_joystick_c.h`:
- `SDL_IsJoystickPS4(vendor, product)` [src/joystick/SDL_joystick_c.h:102-102]()
- `SDL_IsJoystickPS5(vendor, product)` [src/joystick/SDL_joystick_c.h:105-105]()
- `SDL_IsJoystickXboxOne(vendor, product)` [src/joystick/SDL_joystick_c.h:90-90]()
- `SDL_IsJoystickNintendoSwitchPro(vendor, product)` [src/joystick/SDL_joystick_c.h:109-109]()

Sources: [src/joystick/SDL_joystick_c.h:82-154](), [src/joystick/usb_ids.h:27-68](), [src/joystick/controller_type.h:31-73]()

---

## Mapping Implementation in Code

Mappings are stored internally in the `GamepadMapping_t` structure [src/joystick/SDL_gamepad.c:101-108]():

```c
typedef struct GamepadMapping_t
{
    SDL_GUID guid;
    char *name;
    char *mapping;
    SDL_GamepadMappingPriority priority;
    struct GamepadMapping_t *next;
} GamepadMapping_t;
```

When a `SDL_Gamepad` is opened, these strings are parsed into `SDL_GamepadBinding` structures stored within the `SDL_Gamepad` instance [src/joystick/SDL_gamepad.c:133-149]().

### Priority System
Mappings have priorities to ensure user-provided or API-provided mappings override the built-in database [src/joystick/SDL_gamepad.c:92-97]():
1. `SDL_GAMEPAD_MAPPING_PRIORITY_USER`: From `SDL_HINT_GAMECONTROLLERCONFIG`.
2. `SDL_GAMEPAD_MAPPING_PRIORITY_API`: From `SDL_AddGamepadMapping()`.
3. `SDL_GAMEPAD_MAPPING_PRIORITY_DEFAULT`: Built-in database entries in `s_GamepadMappings`.

Sources: [src/joystick/SDL_gamepad.c:92-149]()

---

## Hardware Abstraction and Drivers

While mappings provide a software-level translation, SDL's joystick drivers (defined in `SDL_joystick.c`) handle the raw hardware communication.

| Driver Name | Responsibility |
|---|---|
| `SDL_HIDAPI_JoystickDriver` | Handles supported HID devices via HIDAPI [src/joystick/SDL_joystick.c:53-53]() |
| `SDL_WINDOWS_JoystickDriver` | DirectInput/XInput support on Windows [src/joystick/SDL_joystick.c:65-65]() |
| `SDL_LINUX_JoystickDriver` | Evdev support on Linux [src/joystick/SDL_joystick.c:74-74]() |
| `SDL_VIRTUAL_JoystickDriver` | Software-emulated joysticks [src/joystick/SDL_joystick.c:101-101]() |

**HIDAPI Driver Dispatch:**
The `SDL_HIDAPI_JoystickDriver` further delegates to specific device drivers (e.g., `SDL_HIDAPI_DriverPS5`, `SDL_HIDAPI_DriverSwitch`) to handle proprietary protocols before or instead of applying standard mappings [src/joystick/hidapi/SDL_hidapijoystick.c:40-115]().

Sources: [src/joystick/SDL_joystick.c:51-115](), [src/joystick/hidapi/SDL_hidapijoystick.c:40-115](), [src/joystick/usb_ids.h:27-140]()

---

# Page: Keyboard Input Processing

# Keyboard Input Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- include/SDL3/SDL_keycode.h
- src/core/freebsd/SDL_evdev_kbd_freebsd.c
- src/core/linux/SDL_evdev.c
- src/core/linux/SDL_evdev.h
- src/core/linux/SDL_evdev_kbd.c
- src/core/linux/SDL_evdev_kbd.h
- src/core/openbsd/SDL_wscons_kbd.c
- src/core/openbsd/SDL_wscons_mouse.c
- src/events/SDL_keyboard.c
- src/events/SDL_keyboard_c.h
- src/events/SDL_keymap.c
- src/events/SDL_keymap_c.h
- src/video/cocoa/SDL_cocoakeyboard.m
- src/video/cocoa/SDL_cocoavideo.h
- src/video/gdk/SDL_gdktextinput.cpp
- src/video/gdk/SDL_gdktextinput.h
- src/video/windows/SDL_windowskeyboard.c
- src/video/windows/SDL_windowskeyboard.h
- src/video/x11/SDL_x11keyboard.c
- src/video/x11/SDL_x11keyboard.h
- test/testautomation_keyboard.c

</details>



This page documents SDL3's keyboard input model: how physical key presses are translated to events, the scancode/keycode distinction, modifier tracking, the keymap system, text input, IME composition, and key repeat. For mouse and pointer input see [Mouse and Pointer Input](#5.5). For touch and pen input see [Touch and Pen Input](#5.6). For the event queue that keyboard events flow into, see [Event System](#8).

---

## Scancode vs. Keycode

SDL3 uses two parallel identifiers for keys.

| Concept | Type | Header | Description |
|---|---|---|---|
| **Scancode** | `SDL_Scancode` | `SDL_scancode.h` | Physical key position on the keyboard, independent of layout. `SDL_SCANCODE_A` always refers to the key in the "A" position, regardless of locale. |
| **Keycode** | `SDL_Keycode` (alias for `Uint32`) | `SDL_keycode.h` | The logical character or function a key produces given the current layout and modifier state. `SDLK_a`, `SDLK_RETURN`, etc. |
| **Modifier** | `SDL_Keymod` (alias for `Uint16`) | `SDL_keycode.h` | A bitmask of active modifier keys: `SDL_KMOD_SHIFT`, `SDL_KMOD_CTRL`, `SDL_KMOD_ALT`, `SDL_KMOD_GUI`, `SDL_KMOD_CAPS`, `SDL_KMOD_NUM`, etc. |

Scancodes are the stable, layout-independent identifier used for game controls (e.g., "WASD movement"). Keycodes are used for text or locale-sensitive input.

The macro `SDL_SCANCODE_TO_KEYCODE(X)` converts a scancode to a default keycode by ORing in bit 30 (`SDLK_SCANCODE_MASK`), yielding the layout-independent `SDLK_` value for any key that has no standard Unicode mapping [include/SDL3/SDL_keycode.h:61-63]().

Sources: [include/SDL3/SDL_keycode.h:39-64](), [include/SDL3/SDL_keycode.h:140-145]()

---

## Internal Keyboard State

All keyboard state is kept in a single global `SDL_Keyboard` structure defined in `src/events/SDL_keyboard.c`.

```
SDL_Keyboard (src/events/SDL_keyboard.c, line 47)
├── focus           SDL_Window*          — window currently holding keyboard focus
├── modstate        SDL_Keymod           — bitmask of active modifiers
├── keysource[]     Uint8[SDL_SCANCODE_COUNT] — source flags per key (HARDWARE, VIRTUAL, AUTORELEASE)
├── keystate[]      bool[SDL_SCANCODE_COUNT]  — down/up state per scancode
├── keymap          SDL_Keymap*          — active scancode→keycode mapping table
├── keycode_options Uint32               — hint-controlled keycode display options
├── autorelease_pending bool             — whether keys need synthetic release
└── hardware_timestamp  Uint64          — timestamp of last hardware key event
```

Source flags per key entry are `KEYBOARD_HARDWARE` (0x01), `KEYBOARD_VIRTUAL` (0x02), `KEYBOARD_AUTORELEASE` (0x04), and `KEYBOARD_IGNOREMODIFIERS` (0x08), defined at [src/events/SDL_keyboard.c:35-38]().

Sources: [src/events/SDL_keyboard.c:47-58]()

---

## Multi-Keyboard Support

SDL3 supports enumeration of multiple physical keyboards. Each device gets a `SDL_KeyboardID`, managed in a flat array alongside a hash table for names [src/events/SDL_keyboard.c:60-63]().

| Function | Description |
|---|---|
| `SDL_GetKeyboards(int *count)` | Returns array of all connected `SDL_KeyboardID` values [src/events/SDL_keyboard.c:178-199]() |
| `SDL_GetKeyboardNameForID(SDL_KeyboardID)` | Name string for a specific keyboard [src/events/SDL_keyboard.c:201-222]() |
| `SDL_HasKeyboard()` | Returns true if at least one keyboard is connected [src/events/SDL_keyboard.c:172-176]() |
| `SDL_AddKeyboard(SDL_KeyboardID, name)` | Internal — registers a new keyboard, emits `SDL_EVENT_KEYBOARD_ADDED` [src/events/SDL_keyboard.c:120-148]() |
| `SDL_RemoveKeyboard(SDL_KeyboardID)` | Internal — unregisters, emits `SDL_EVENT_KEYBOARD_REMOVED` [src/events/SDL_keyboard.c:150-170]() |

`SDL_IsKeyboard(vendor, product, num_keys)` rejects devices with fewer than 50 keys (constant `REAL_KEYBOARD_KEY_COUNT`), preventing gamepads and HID devices from being registered as keyboards [src/events/SDL_keyboard.c:99-108]().

Sources: [src/events/SDL_keyboard.c:99-222]()

---

## Key Event Flow

Platform-specific keyboard handlers translate native key events into SDL's unified scancode/keycode model, then route through the core event system.

**Keyboard event processing pipeline**

```mermaid
flowchart TD
    subgraph "Platform Entry Points"
        WL["keyboard_handle_key\n(Wayland wl_keyboard)"]
        WIN["WIN_WindowProc\nWM_KEYDOWN/WM_KEYUP"]
        EVDEV["SDL_EVDEV_translate_keycode\n(Linux evdev)"]
    end

    subgraph "Platform Scancode Translation"
        WL_TRANS["SDL_GetScancodeFromKeySym\nxkb_state_key_get_one_sym"]
        WIN_TRANS["windows_scancode_table[index]\n(Windows)"]
        EVDEV_TRANS["SDL_EVDEV_translate_keycode\n(src/core/linux/SDL_evdev.c)"]
    end

    subgraph "Core Event Generation"
        SENDKEY["SDL_SendKeyboardKey(timestamp, keyboardID,\nrawcode, scancode, down)"]
        INTERNAL["SDL_SendKeyboardKeyInternal\n(src/events/SDL_keyboard.c)"]
        KEYMAPLOOKUP["SDL_GetKeymapKeycode(keymap,\nscancode, modstate)\n→ keycode"]
        MODUPDATE["UpdateModState(scancode, down)\nSDL_keyboard.modstate"]
        STATEUPDATE["SDL_keyboard.keystate[scancode]"]
        PUSH["SDL_PushEvent(&event)"]
    end

    WL --> WL_TRANS
    WIN --> WIN_TRANS
    EVDEV --> EVDEV_TRANS
    
    WL_TRANS --> SENDKEY
    WIN_TRANS --> SENDKEY
    EVDEV_TRANS --> SENDKEY
    
    SENDKEY --> INTERNAL
    INTERNAL --> KEYMAPLOOKUP
    INTERNAL --> MODUPDATE
    INTERNAL --> STATEUPDATE
    INTERNAL --> PUSH
```

Sources: [src/events/SDL_keyboard.c:232-260](), [src/video/windows/SDL_windowskeyboard.c:128-150](), [src/video/x11/SDL_x11keyboard.c:99-108](), [src/core/linux/SDL_evdev.c:134-135]()

---

## Keymap System

The keymap translates `(SDL_Scancode, SDL_Keymod)` pairs into `SDL_Keycode` values. It uses hash tables for bidirectional mapping [src/events/SDL_keymap.c:37-38]().

**Keymap data structures**

```mermaid
flowchart LR
    subgraph "SDL_keymap.c"
        KM["SDL_Keymap (opaque struct)"]
        HT_S2K["scancode_to_keycode\n(SDL_HashTable)"]
        HT_K2S["keycode_to_scancode\n(SDL_HashTable)"]
        KM --> HT_S2K
        KM --> HT_K2S
    end

    SET["SDL_SetKeymapEntry"] --> KM
    GET["SDL_GetKeymapKeycode"] --> KM
    SETGLOBAL["SDL_SetKeymap"] -->|"sets SDL_keyboard.keymap"| KM

    subgraph "Platform Implementation"
        WIN_BUILD["WIN_BuildKeymap\n(ToUnicode API)"]
        X11_INIT["X11_InitKeyboard\n(XkbQueryExtension)"]
    end
    WIN_BUILD --> SET
    X11_INIT --> SET
```

Windows builds keymaps by iterating through `windows_scancode_table` and calling `ToUnicode` to map virtual keys to UTF-32 code points [src/video/windows/SDL_windowskeyboard.c:104-190](). It caches these layouts in `keymap_cache` to handle language switching efficiently [src/video/windows/SDL_windowskeyboard.c:60-64]().

Sources: [src/events/SDL_keymap.c:29-44](), [src/events/SDL_keymap.c:64-96](), [src/video/windows/SDL_windowskeyboard.c:104-190](), [src/video/x11/SDL_x11keyboard.c:110-158]()

---

## Modifier State

`SDL_keyboard.modstate` tracks active modifiers. The keymap system normalizes these into a subset (Shift, Caps, Alt, Mode, and Level5) that affects layout translation [src/events/SDL_keymap.c:46-62]().

| Modifier flag | Key |
|---|---|
| `SDL_KMOD_LSHIFT` / `SDL_KMOD_RSHIFT` | Left / Right Shift |
| `SDL_KMOD_LCTRL` / `SDL_KMOD_RCTRL` | Left / Right Ctrl |
| `SDL_KMOD_LALT` / `SDL_KMOD_RALT` | Left / Right Alt |
| `SDL_KMOD_LGUI` / `SDL_KMOD_RGUI` | Left / Right GUI (Super/Windows/Command) |
| `SDL_KMOD_NUM` | Num Lock |
| `SDL_KMOD_CAPS` | Caps Lock |
| `SDL_KMOD_MODE` | AltGr / Mode key |

Sources: [src/events/SDL_keymap.c:46-62](), [include/SDL3/SDL_keycode.h:351-370]()

---

## Text Input and IME

SDL3 provides a robust text input API, including support for IME (Input Method Editors) required for complex scripts.

### Text Input Functions
- `SDL_StartTextInput(window)`: Activates text input mode.
- `SDL_StopTextInput(window)`: Deactivates text input mode.
- `SDL_SetTextInputArea(window, rect, cursor)`: Notifies the system of where the text is being drawn so the IME candidate window can be positioned [src/video/windows/SDL_windowskeyboard.c:42]().

### IME Events
- `SDL_EVENT_TEXT_INPUT`: Final text committed by the user.
- `SDL_EVENT_TEXT_EDITING`: Intermediate composition string while the user is still typing.
- `SDL_EVENT_TEXT_EDITING_CANDIDATES`: List of available candidates from the IME [src/events/SDL_keyboard_c.h:79]().

**Cocoa IME Implementation (SDL3TranslatorResponder)**

```mermaid
flowchart TD
    subgraph "Cocoa IME (SDL_cocoakeyboard.m)"
        INSERT["insertText:replacementRange:"]
        MARKED["setMarkedText:selectedRange:replacementRange:"]
        UNMARK["unmarkText"]
    end

    subgraph "Core Events"
        TEXT_IN["SDL_SendKeyboardText"]
        TEXT_ED["SDL_SendEditingText"]
    end

    INSERT --> TEXT_IN
    MARKED --> TEXT_ED
    UNMARK --> TEXT_ED
```

Sources: [src/video/windows/SDL_windowskeyboard.c:33-48](), [src/video/cocoa/SDL_cocoakeyboard.m:56-159](), [src/events/SDL_keyboard_c.h:72-80]()

---

## Platform-Specific Implementations

### Windows
Windows uses a LRU (Least Recently Used) cache for keyboard layouts to avoid expensive rebuilds when switching languages [src/video/windows/SDL_windowskeyboard.c:60-102](). It uses `ToUnicode` to generate keymaps [src/video/windows/SDL_windowskeyboard.c:165]().

### X11
X11 uses the XKB extension if available [src/video/x11/SDL_x11keyboard.c:133-151](). It determines the scancode set by "fingerprinting" known keysyms like `XK_Home` and `XK_Prior` against their reported keycodes [src/video/x11/SDL_x11keyboard.c:116-132]().

### Linux Evdev
The Linux `evdev` implementation translates kernel keycodes to SDL scancodes via `SDL_EVDEV_translate_keycode` [src/core/linux/SDL_evdev.c:134](). It also manages a virtual console keyboard state `SDL_EVDEV_keyboard_state` to handle dead keys and accents in the absence of a windowing system [src/core/linux/SDL_evdev_kbd.c:84-106]().

Sources: [src/video/windows/SDL_windowskeyboard.c:60-102](), [src/video/x11/SDL_x11keyboard.c:110-158](), [src/core/linux/SDL_evdev.c:168-223](), [src/core/linux/SDL_evdev_kbd.c:84-106]()

---

## Keycode Display Options

The `SDL_HINT_KEYCODE_OPTIONS` hint allows users to modify how keycodes are generated for certain layouts [src/events/SDL_keyboard.c:66-86]().

| Option | Flag |
|---|---|
| `hide_numpad` | `KEYCODE_OPTION_HIDE_NUMPAD` |
| `french_numbers` | `KEYCODE_OPTION_FRENCH_NUMBERS` |
| `latin_letters` | `KEYCODE_OPTION_LATIN_LETTERS` |

Sources: [src/events/SDL_keyboard.c:42-45](), [src/events/SDL_keyboard.c:66-86]()

---

# Page: Mouse and Pointer Input

# Mouse and Pointer Input

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/README-wayland.md
- src/events/SDL_mouse.c
- src/events/SDL_mouse_c.h
- src/video/android/SDL_androidmouse.c
- src/video/cocoa/SDL_cocoamouse.m
- src/video/cocoa/SDL_cocoavideo.m
- src/video/cocoa/SDL_cocoawindow.h
- src/video/cocoa/SDL_cocoawindow.m
- src/video/haiku/SDL_bvideo.cc
- src/video/wayland/SDL_waylandevents.c
- src/video/wayland/SDL_waylandevents_c.h
- src/video/wayland/SDL_waylandmouse.c
- src/video/wayland/SDL_waylandvideo.c
- src/video/wayland/SDL_waylandvideo.h
- src/video/wayland/SDL_waylandwindow.c
- src/video/wayland/SDL_waylandwindow.h
- src/video/windows/SDL_windowsmouse.c
- src/video/x11/SDL_x11mouse.c
- test/testcustomcursor.c
- test/testhotplug.c
- test/testlock.c
- test/testmouse.c
- test/testrwlock.c
- test/testsprite.cpp
- test/testthread.c
- test/testutils.c
- test/testutils.h
- test/torturethread.c
- wayland-protocols/xdg-session-management-v1.xml

</details>



This page details SDL's mouse and pointer input system, covering event generation, motion tracking, button handling, cursor management, and platform-specific implementations. This includes both traditional mouse devices and other pointing devices that generate mouse-compatible events.

**Related Topics:** For touch and pen input with pressure/tilt support, see [Touch and Pen Input](#5.6). For keyboard input processing, see [Keyboard Input Processing](#5.4). For the unified event queue system, see [Event System](#8).

---

## Mouse Input Architecture

SDL's mouse system provides a unified abstraction over platform-specific pointer input mechanisms. Mouse events flow from platform drivers through the video subsystem into the event queue, where applications retrieve them via `SDL_PollEvent()` or `SDL_WaitEvent()`.

### Core Components and Data Flow

```mermaid
graph TB
    subgraph "Platform Layer"
        WIN_RAW["Windows Raw Input<br/>src/video/windows/SDL_windowsrawinput.c"]
        WIN_MSG["Windows WM_MOUSE*<br/>WIN_WindowProc"]
        COCOA_NSE["Cocoa NSEvent<br/>src/video/cocoa/SDL_cocoawindow.m"]
        WAYLAND_P["Wayland wl_pointer<br/>src/video/wayland/SDL_waylandevents.c"]
    end
    
    subgraph "SDL Mouse Core"
        SEND_MOTION["SDL_SendMouseMotion()<br/>src/events/SDL_mouse.c:212"]
        SEND_BUTTON["SDL_SendMouseButton()<br/>src/events/SDL_mouse.c:218"]
        MOUSE_STATE["SDL_Mouse state<br/>src/events/SDL_mouse.c:38"]
        REL_MODE["Relative Mode Handler<br/>SDL_SetRelativeMouseMode"]
    end
    
    subgraph "Event Queue"
        MOTION_EVENT["SDL_MouseMotionEvent"]
        BUTTON_EVENT["SDL_MouseButtonEvent"]
        WHEEL_EVENT["SDL_MouseWheelEvent"]
        EVENT_QUEUE["SDL_PushEvent()"]
    end
    
    subgraph "Application"
        POLL["SDL_PollEvent()"]
        APP_CODE["Application Event Handler"]
    end
    
    WIN_RAW --> SEND_MOTION
    WIN_MSG --> SEND_MOTION
    WIN_MSG --> SEND_BUTTON
    COCOA_NSE --> SEND_MOTION
    COCOA_NSE --> SEND_BUTTON
    WAYLAND_P --> SEND_MOTION
    
    SEND_MOTION --> MOUSE_STATE
    SEND_BUTTON --> MOUSE_STATE
    REL_MODE --> MOUSE_STATE
    
    SEND_MOTION --> MOTION_EVENT
    SEND_BUTTON --> BUTTON_EVENT
    
    MOTION_EVENT --> EVENT_QUEUE
    BUTTON_EVENT --> EVENT_QUEUE
    WHEEL_EVENT --> EVENT_QUEUE
    
    EVENT_QUEUE --> POLL
    POLL --> APP_CODE
```

Sources: [src/events/SDL_mouse.c:38-42](), [src/events/SDL_mouse.c:212-220](), [src/video/cocoa/SDL_cocoawindow.m:137-154](), [src/video/wayland/SDL_waylandevents.c:193-201]()

### SDL_Mouse Global State

The `SDL_Mouse` structure maintains global mouse state including position, button state, cursor, and operational modes. It is managed as a static instance `SDL_mouse` in `SDL_mouse.c`.

| Field | Purpose |
|-------|---------|
| `x`, `y` | Current mouse position in window coordinates [src/events/SDL_mouse_c.h:122-123]() |
| `last_x`, `last_y` | The last reported x and y coordinates [src/events/SDL_mouse_c.h:126]() |
| `relative_mode` | Whether relative mouse mode is active [src/events/SDL_mouse_c.h:132]() |
| `focus` | Window with current mouse focus [src/events/SDL_mouse_c.h:121]() |
| `capture_window` | Window currently capturing mouse input [src/events/SDL_mouse_c.h:160]() |
| `cur_cursor` | Currently active cursor [src/events/SDL_mouse_c.h:168]() |
| `double_click_time` | Milliseconds for double-click detection [src/events/SDL_mouse_c.h:146]() |
| `double_click_radius` | Pixel radius for double-click detection [src/events/SDL_mouse_c.h:147]() |

Sources: [src/events/SDL_mouse.c:38-42](), [src/events/SDL_mouse_c.h:72-173]()

---

## Mouse Motion Processing

Mouse motion events are generated when the pointer moves within a window or in relative mode. SDL processes platform-specific motion data, applies scaling, and handles special modes like relative mouse input.

### Motion Event Generation Pipeline

```mermaid
graph TB
    subgraph "Platform Input"
        PLAT_MOTION["Platform Motion Event<br/>Raw coordinates"]
        WAYLAND_SCALE["Wayland Scaling<br/>src/video/wayland/SDL_waylandwindow.c:100"]
    end
    
    subgraph "Coordinate Processing"
        WIN_SCALE["Window Scaling<br/>DPI/HiDPI adjustment"]
        SYS_SCALE["ApplySystemScale<br/>src/events/SDL_mouse_c.h:108"]
    end
    
    subgraph "Motion Processing"
        ABS_MODE["Absolute Mode<br/>SDL_PrivateSendMouseMotion"]
        REL_MODE_PROC["Relative Mode<br/>Accumulate deltas"]
        WARP_EMUL["Warp Emulation<br/>src/events/SDL_mouse.c:115"]
    end
    
    subgraph "Event Generation"
        MOTION_EVT["SDL_MouseMotionEvent<br/>type: SDL_EVENT_MOUSE_MOTION"]
        SET_STATE["Update SDL_Mouse state"]
    end
    
    PLAT_MOTION --> WAYLAND_SCALE
    WAYLAND_SCALE --> WIN_SCALE
    WIN_SCALE --> SYS_SCALE
    SYS_SCALE --> ABS_MODE
    SYS_SCALE --> REL_MODE_PROC
    
    REL_MODE_PROC --> WARP_EMUL
    WARP_EMUL --> MOTION_EVT
    ABS_MODE --> MOTION_EVT
    
    MOTION_EVT --> SET_STATE
```

Sources: [src/events/SDL_mouse.c:115-125](), [src/events/SDL_mouse_c.h:108-112](), [src/video/wayland/SDL_waylandwindow.c:100-112]()

### Relative Mouse Mode

Relative mode hides the cursor and reports only motion deltas. SDL supports several implementations:

1.  **Native Relative Mode**: Platform-specific APIs for raw motion. Wayland uses `zwp_relative_pointer_v1` [src/video/wayland/SDL_waylandevents_c.h:183]().
2.  **Warp Emulation**: Warping the cursor to the window center and calculating deltas. This is controlled by the `SDL_HINT_MOUSE_WARP_EMULATION` hint [src/events/SDL_mouse.c:115-125]().
3.  **Speed Scaling**: Relative motion can be scaled via `SDL_HINT_MOUSE_RELATIVE_SPEED_SCALE` [src/events/SDL_mouse.c:88-99]().

Sources: [src/events/SDL_mouse.c:88-125](), [src/video/wayland/SDL_waylandevents_c.h:181-190]()

---

## Mouse Button Events

Button events are generated for presses and releases, including automatic double-click detection.

### Button and Click Tracking

SDL tracks button states per `SDL_MouseID` to handle multiple input sources [src/events/SDL_mouse_c.h:62-70]().

| Feature | Implementation |
|---------|----------------|
| **Double Click** | Detected using `double_click_time` and `double_click_radius` thresholds [src/events/SDL_mouse.c:49-73](). |
| **Multi-click** | `SDL_MouseClickState` tracks `click_count` for rapid successive clicks [src/events/SDL_mouse_c.h:54-60](). |
| **Touch Emulation** | Touch events can generate synthetic mouse events if `SDL_HINT_TOUCH_MOUSE_EVENTS` is set [src/events/SDL_mouse.c:127-132](). |

Sources: [src/events/SDL_mouse.c:49-73](), [src/events/SDL_mouse_c.h:54-70]()

---

## Cursor Management

SDL supports system cursors, color cursors from surfaces, and animated cursors.

### Cursor Lifecycle

```mermaid
graph LR
    subgraph "Creation"
        SYS["SDL_CreateSystemCursor"]
        SURF["SDL_CreateColorCursor"]
        ANIM["SDL_CreateAnimatedCursor"]
    end
    
    subgraph "Internal State"
        DATA["SDL_CursorData<br/>Platform-specific handle"]
        CURSOR["SDL_Cursor struct"]
    end
    
    subgraph "Display"
        SET["SDL_SetCursor"]
        SHOW["SDL_ShowCursor"]
    end
    
    SYS --> DATA
    SURF --> DATA
    ANIM --> DATA
    DATA --> CURSOR
    CURSOR --> SET
    SET --> SHOW
```

**Platform Implementations:**
-   **Windows**: Uses `HCURSOR` and supports animated cursors via `.ani` format emulation [src/video/windows/SDL_windowsmouse.c:83-92]().
-   **Cocoa**: Uses `NSCursor` and custom `invisibleCursor` for hiding [src/video/cocoa/SDL_cocoamouse.m:46-71]().
-   **Wayland**: Uses `wl_cursor_theme` and `wl_buffer`. Supports the `wp_cursor_shape_v1` protocol for server-side cursor shapes [src/video/wayland/SDL_waylandmouse.c:85-98](), [src/video/wayland/SDL_waylandevents_c.h:60]().

Sources: [src/video/windows/SDL_windowsmouse.c:111-131](), [src/video/cocoa/SDL_cocoamouse.m:73-117](), [src/video/wayland/SDL_waylandmouse.c:85-98]()

---

## Mouse Capture and Confinement

### Mouse Capture
When a mouse button is pressed, SDL can automatically capture the mouse to ensure the window receives the release event even if the cursor leaves the window. This is managed by `SDL_UpdateMouseCapture` [src/events/SDL_mouse.c:209]().

### Pointer Confinement
Windows can confine the pointer to a specific area using `SDL_SetWindowMouseRect`.
-   **Cocoa**: Uses the `mouseConfinementRect` property on `NSWindow` [src/video/cocoa/SDL_cocoawindow.m:71-74]().
-   **Wayland**: Implements confinement via `zwp_confined_pointer_v1` and `zwp_locked_pointer_v1` protocols [src/video/wayland/SDL_waylandevents_c.h:185-186]().

Sources: [src/events/SDL_mouse.c:209](), [src/video/cocoa/SDL_cocoawindow.m:71-74](), [src/video/wayland/SDL_waylandevents_c.h:185-186]()

---

## Platform-Specific Implementation Details

### Wayland Event Handling
Wayland mouse input is processed through the `wl_pointer` listener. It handles `enter`, `leave`, `motion`, and `button` events. Coordinates are scaled between logical units and pixels using `PointToPixel` and `PixelToPoint` [src/video/wayland/SDL_waylandwindow.c:100-112]().
-   **Relative Pointer**: When enabled, SDL uses the `zwp_relative_pointer_v1` protocol to receive unaccelerated motion deltas [src/video/wayland/SDL_waylandevents.c:41]().
-   **Cursor Themes**: Wayland loads cursor themes via DBus properties (`cursor-size`, `cursor-theme`) or the `XCURSOR_THEME` environment variable [src/video/wayland/SDL_waylandmouse.c:122-123]().

### Cocoa (macOS)
Cocoa handles mouse events through the `SDL3Window` class, which implements `NSResponder` methods.
-   **Warping**: Cocoa implements mouse warping via `CGWarpMouseCursorPosition`.
-   **Dragging**: `draggingUpdated:` handles file drag-and-drop position reporting [src/video/cocoa/SDL_cocoawindow.m:181-202]().

### Windows Raw Input
Windows supports high-precision mouse input through the Raw Input API. This allows SDL to receive sub-pixel motion and bypass system mouse acceleration [src/video/windows/SDL_windowsmouse.c:27-32]().

Sources: [src/video/wayland/SDL_waylandevents.c:41](), [src/video/wayland/SDL_waylandmouse.c:122-123](), [src/video/cocoa/SDL_cocoawindow.m:181-202](), [src/video/windows/SDL_windowsmouse.c:27-32]()

---

# Page: Touch and Pen Input

# Touch and Pen Input

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- android-project/app/proguard-rules.pro
- android-project/app/src/main/java/org/libsdl/app/SDL.java
- android-project/app/src/main/java/org/libsdl/app/SDLControllerManager.java
- android-project/app/src/main/java/org/libsdl/app/SDLDummyEdit.java
- android-project/app/src/main/java/org/libsdl/app/SDLInputConnection.java
- android-project/app/src/main/java/org/libsdl/app/SDLSurface.java
- include/SDL3/SDL_pen.h
- include/SDL3/SDL_touch.h
- src/core/android/SDL_android.c
- src/core/android/SDL_android.h
- src/events/SDL_pen.c
- src/events/SDL_pen_c.h
- src/events/SDL_touch.c
- src/events/SDL_touch_c.h
- src/joystick/android/SDL_sysjoystick.c
- src/joystick/android/SDL_sysjoystick_c.h
- src/video/android/SDL_androidpen.c
- src/video/cocoa/SDL_cocoapen.m
- src/video/uikit/SDL_uikitview.m
- src/video/x11/SDL_x11pen.c
- src/video/x11/SDL_x11pen.h
- test/testpen.c

</details>



This document describes SDL3's touch and pen/stylus input systems, covering multi-touch tracking, tablet/stylus support, pressure sensitivity, and the translation between touch, pen, and mouse events. Touch input handles multi-finger gestures from touchscreens, while pen input supports pressure-sensitive styluses and tablets with advanced axis data.

For mouse and pointer input, see [Mouse and Pointer Input](). For keyboard input, see [Keyboard Input Processing]().

## Overview and Architecture

SDL3 provides unified APIs for touch and pen input across platforms, with separate device tracking for touchscreens and pen/tablet devices. The system handles multi-touch point tracking, pen pressure and tilt, and configurable event translation between input modalities.

**Key Components:**
- **Touch Devices**: Trackpads, touchscreens with multi-finger support.
- **Pen Devices**: Styluses, tablet pens with pressure/tilt sensing.
- **Event Translation**: Configurable conversion between touch/pen/mouse events.
- **Coordinate Normalization**: Platform-independent normalized coordinates (0.0-1.0).

Sources: [include/SDL3/SDL_touch.h:23-37](), [include/SDL3/SDL_pen.h:23-62](), [src/events/SDL_pen.c:23-43]()

## Touch Input Architecture

### Touch Device and Point Management

SDL tracks touch devices by `SDL_TouchID` and individual touch points (fingers) by `SDL_FingerID` [include/SDL3/SDL_touch.h:62-76](). Touch coordinates are normalized to the range [0.0, 1.0] relative to the window dimensions, with pressure values also normalized [include/SDL3/SDL_touch.h:102-108]().

```mermaid
graph TB
    subgraph "Touch Input Flow"
        PLATFORM["Platform Touch Events<br/>(MotionEvent, wl_touch, etc)"]
        TOUCH_POINT["SDL_Finger"]
        TRACKING["Internal Device Tracking"]
        EVENTS["SDL Touch Events<br/>SDL_EVENT_FINGER_*"]
    end
    
    subgraph "SDL_Finger State"
        POINT_ID["SDL_FingerID id"]
        POINT_X["float x (0.0-1.0)"]
        POINT_Y["float y (0.0-1.0)"]
        POINT_P["float pressure (0.0-1.0)"]
    end
    
    subgraph "Event Types"
        FINGER_DOWN["SDL_EVENT_FINGER_DOWN"]
        FINGER_UP["SDL_EVENT_FINGER_UP"]
        FINGER_MOTION["SDL_EVENT_FINGER_MOTION"]
    end
    
    PLATFORM --> TRACKING
    TRACKING --> TOUCH_POINT
    TOUCH_POINT --> POINT_ID
    TOUCH_POINT --> POINT_X
    TOUCH_POINT --> POINT_Y
    TOUCH_POINT --> POINT_P
    TOUCH_POINT --> EVENTS
    
    EVENTS --> FINGER_DOWN
    EVENTS --> FINGER_UP
    EVENTS --> FINGER_MOTION
```

Sources: [include/SDL3/SDL_touch.h:62-108](), [android-project/app/src/main/java/org/libsdl/app/SDLSurface.java:128-151]()

### Multi-Touch Tracking

SDL differentiates between device types to handle coordinates correctly. `SDL_TouchDeviceType` indicates if a device is direct (screen) or indirect (trackpad) [include/SDL3/SDL_touch.h:83-89]().

| Device Type | Description |
|----------|---------|
| `SDL_TOUCH_DEVICE_DIRECT` | Touch screen with window-relative coordinates. |
| `SDL_TOUCH_DEVICE_INDIRECT_ABSOLUTE` | Trackpad with absolute device coordinates. |
| `SDL_TOUCH_DEVICE_INDIRECT_RELATIVE` | Trackpad with screen cursor-relative coordinates. |

Sources: [include/SDL3/SDL_touch.h:83-89]()

## Pen and Tablet Input Architecture

### Pen Device Management

Pen/stylus input is handled through `SDL_PenID` [include/SDL3/SDL_pen.h:93](). Unlike touch points, a `SDL_PenID` remains consistent for the tool's life as long as it stays in proximity [include/SDL3/SDL_pen.h:43-47](). Internally, SDL maintains a list of `SDL_Pen` structures protected by `pen_device_rwlock` [src/events/SDL_pen.c:31-49]().

**Pen Tool State Structure:**

```mermaid
classDiagram
    class SDL_Pen {
        +SDL_PenID instance_id
        +char* name
        +SDL_PenInfo info
        +float axes[SDL_PEN_AXIS_COUNT]
        +float x
        +float y
        +SDL_PenInputFlags input_state
        +void* driverdata
    }
    
    class SDL_PenInfo {
        +Uint32 capabilities
        +Uint32 max_tilt
        +Uint32 num_buttons
    }
    
    SDL_Pen --> SDL_PenInfo
```

Sources: [src/events/SDL_pen.c:31-43](), [include/SDL3/SDL_pen.h:114-123]()

### Pen Axes and Properties

Pen devices support multiple axes beyond simple X/Y coordinates, normalized or reported in degrees [include/SDL3/SDL_pen.h:128-150]():

| Axis | Description | Range |
|------|-------------|-------|
| `SDL_PEN_AXIS_PRESSURE` | Stylus pressure | 0.0 to 1.0 |
| `SDL_PEN_AXIS_XTILT` | Horizontal tilt angle | -90.0 to 90.0 |
| `SDL_PEN_AXIS_YTILT` | Vertical tilt angle | -90.0 to 90.0 |
| `SDL_PEN_AXIS_DISTANCE` | Distance to surface | 0.0 to 1.0 |
| `SDL_PEN_AXIS_ROTATION` | Barrel rotation | -180 to 179.9 |
| `SDL_PEN_AXIS_SLIDER` | Finger wheel / Slider | 0.0 to 1.0 |

Sources: [include/SDL3/SDL_pen.h:140-150]()

### Pen Proximity and Input Flags

Pens track "proximity" (detection by the digitizer) separately from "down" (physical contact) [include/SDL3/SDL_pen.h:33-35](). `SDL_PenInputFlags` report the current state of the pen [include/SDL3/SDL_pen.h:114-124]():

- `SDL_PEN_INPUT_DOWN`: Pen is pressed against the surface.
- `SDL_PEN_INPUT_BUTTON_1` through `BUTTON_5`: Barrel buttons.
- `SDL_PEN_INPUT_ERASER_TIP`: The eraser end of the tool is being used.
- `SDL_PEN_INPUT_IN_PROXIMITY`: The tool is within sensing range.

Sources: [include/SDL3/SDL_pen.h:114-124](), [src/events/SDL_pen.c:208-218]()

## Event Translation System

SDL3 provides bidirectional event translation between touch, pen, and mouse events to ensure compatibility with applications designed for a single input type.

### Translation Logic and Virtual IDs

When a pen or touch device generates an event, SDL can simulate mouse or touch events. These simulated events carry special `which` IDs to allow applications to filter them out if they handle the raw input directly [include/SDL3/SDL_mouse.h:50-55]().

| Source | Virtual Mouse ID | Virtual Touch ID |
|--------|------------------|------------------|
| **Touch** | `SDL_TOUCH_MOUSEID` (-1) | N/A |
| **Pen** | `SDL_PEN_MOUSEID` (-2) | `SDL_PEN_TOUCHID` (-2) |
| **Mouse** | N/A | `SDL_MOUSE_TOUCHID` (-1) |

Sources: [include/SDL3/SDL_mouse.h:54-55](), [include/SDL3/SDL_touch.h:111-122](), [include/SDL3/SDL_pen.h:96-107]()

### Implementation of Pen-to-Touch Emulation

SDL manages a virtual touch device specifically for pen input. This is toggled via hints and initialized when a pen is detected [src/events/SDL_pen.c:96-113]().

```mermaid
graph TD
    PEN_EVENT["Pen Event Detected"]
    HINT_CHECK{"SDL_HINT_PEN_TOUCH_EVENTS?"}
    DEVICE_INIT["SDL_AddTouch(SDL_PEN_TOUCHID, ...)<br/>'pen_input'"]
    SEND_TOUCH["SDL_SendTouch(SDL_PEN_TOUCHID, ...)"]
    
    PEN_EVENT --> HINT_CHECK
    HINT_CHECK -->|True| DEVICE_INIT
    DEVICE_INIT --> SEND_TOUCH
```

Sources: [src/events/SDL_pen.c:96-122](), [src/events/SDL_pen.c:137-138]()

## Platform Implementation Details

### X11 Pen Support (XInput2)

X11 uses XInput2 to detect pressure-sensitive devices. It heuristically determines if a device is a pen or eraser based on labels (e.g., `abs_pressure`) and Wacom-specific tool properties [src/video/x11/SDL_x11pen.c:32-46]().

- **Tool Identification**: Uses `X11_XInput2DeviceIsPen` to check for pressure valuators [src/video/x11/SDL_x11pen.c:32-46]().
- **Eraser Detection**: Checks the `PEN_ERASER_NAME_TAG` ("eraser") in the device name or via Wacom tool type atoms [src/video/x11/SDL_x11pen.c:49-102]().
- **Wacom Integration**: Extracts serial IDs and proximity status using `X11_XIGetProperty` [src/video/x11/SDL_x11pen.c:154-180]().

Sources: [src/video/x11/SDL_x11pen.c:32-102](), [src/video/x11/SDL_x11pen.c:154-180]()

### Android Touch and Sensor Integration

On Android, touch events are handled in `SDLSurface.java` via `OnTouchListener`. Coordinates are normalized using the surface width and height [android-project/app/src/main/java/org/libsdl/app/SDLSurface.java:34-43]().

- **Normalization**: `mWidth` and `mHeight` are updated in `surfaceChanged` to ensure touch events are correctly scaled to 0.0-1.0 [android-project/app/src/main/java/org/libsdl/app/SDLSurface.java:128-151]().
- **Sensors**: Android's `SensorEventListener` provides data for motion sensors like the accelerometer [android-project/app/src/main/java/org/libsdl/app/SDLSurface.java:34-40](). SDL translates these into `SDL_SensorEvent` data [src/core/android/SDL_android.c:143]().

Sources: [android-project/app/src/main/java/org/libsdl/app/SDLSurface.java:34-92](), [src/core/android/SDL_android.c:136-151]()

### iOS/UIKit Pen Support

On iOS, pen input is detected through `UITouchTypePencil`. The `SDL_uikitview` implementation adds a `UIHoverGestureRecognizer` to handle pencil hovering for pen proximity events [src/video/uikit/SDL_uikitview.m:98-102]().

- **Direct vs Indirect**: SDL distinguishes between direct screen touches and indirect pointer interactions (e.g., trackpads on iPad) using `UITouchTypeIndirectPointer` [src/video/uikit/SDL_uikitview.m:109-111]().

Sources: [src/video/uikit/SDL_uikitview.m:94-112]()

## API Summary

### Core Functions

| Function | Description |
|----------|-------------|
| `SDL_GetTouchDevices` | Returns a list of registered touch devices [include/SDL3/SDL_touch.h:140](). |
| `SDL_GetTouchFingers` | Returns active fingers for a specific touch device [include/SDL3/SDL_touch.h:176](). |
| `SDL_GetPenStatus` | Queries the current state and axis values of a pen [src/events/SDL_pen.c:208](). |
| `SDL_InitPen` | Initializes internal pen structures and hint callbacks [src/events/SDL_pen.c:127](). |

### Internal Structures

- `SDL_Pen`: Main internal representation of a pen device, including axis state and name [src/events/SDL_pen.c:31-43]().
- `SDL_Finger`: Public structure reporting finger ID, position, and pressure [include/SDL3/SDL_touch.h:102-108]().
- `SDL_Touch`: Internal structure managing touch device state and finger arrays [src/events/SDL_touch.c:30-38]().

Sources: [include/SDL3/SDL_touch.h:140-176](), [src/events/SDL_pen.c:31-208](), [src/events/SDL_touch.c:30-38]()

---

# Page: Haptic Feedback and Sensors

# Haptic Feedback and Sensors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- include/SDL3/SDL_gamepad.h
- include/SDL3/SDL_haptic.h
- include/SDL3/SDL_joystick.h
- include/SDL3/SDL_keyboard.h
- include/SDL3/SDL_mouse.h
- include/SDL3/SDL_sensor.h
- src/haptic/SDL_haptic.c
- src/haptic/SDL_syshaptic.h
- src/haptic/android/SDL_syshaptic.c
- src/haptic/darwin/SDL_syshaptic.c
- src/haptic/dummy/SDL_syshaptic.c
- src/haptic/hidapi/SDL_hidapihaptic.c
- src/haptic/hidapi/SDL_hidapihaptic.h
- src/haptic/hidapi/SDL_hidapihaptic_lg4ff.c
- src/haptic/linux/SDL_syshaptic.c
- src/haptic/windows/SDL_dinputhaptic.c
- src/haptic/windows/SDL_dinputhaptic_c.h
- src/haptic/windows/SDL_windowshaptic.c
- src/joystick/hidapi/SDL_hidapi_lg4ff.c
- src/sensor/SDL_sensor.c
- src/sensor/SDL_sensor_c.h
- src/sensor/SDL_syssensor.h
- test/gamepadutils.c
- test/gamepadutils.h
- test/testcontroller.c
- test/testhaptic.c
- test/testrumble.c

</details>



This page documents the SDL3 subsystems responsible for physical force-feedback (Haptic) and motion tracking (Sensor). These systems provide the bridge between software logic and the physical movement or tactile response of hardware devices.

## 1. Haptic Feedback Subsystem

The Haptic subsystem manages force-feedback devices, ranging from simple rumble motors in gamepads to complex periodic effects in flight sticks and racing wheels [include/SDL3/SDL_haptic.h:23-26]().

### 1.1 Architecture and Effect Lifecycle
The haptic API follows an "Upload-and-Run" model. Effects are defined in software, uploaded to the device's internal memory, and then triggered by an ID [include/SDL3/SDL_haptic.h:27-37]().

| Stage | Function | Description |
| :--- | :--- | :--- |
| **Initialization** | `SDL_Init(SDL_INIT_HAPTIC)` | Scans system for haptic-capable hardware [include/SDL3/SDL_haptic.h:29-29](). |
| **Opening** | `SDL_OpenHaptic()` | Gains exclusive access to a haptic device by `SDL_HapticID` [src/haptic/SDL_haptic.c:190-191](). |
| **Definition** | `SDL_HapticEffect` | A union containing effect parameters (Constant, Periodic, Ramp, etc.) [include/SDL3/SDL_haptic.h:816-831](). |
| **Upload** | `SDL_CreateHapticEffect()` | Transfers the effect definition to the hardware [src/haptic/SDL_haptic.c:646-647](). |
| **Playback** | `SDL_RunHapticEffect()` | Triggers the effect for a specified number of iterations [src/haptic/SDL_haptic.c:780-781](). |
| **Cleanup** | `SDL_CloseHaptic()` | Releases the device and destroys all uploaded effects [src/haptic/SDL_haptic.c:899-900](). |

### 1.2 Haptic Data Flow
The following diagram illustrates how a haptic request moves from the application through the SDL object layer to the platform-specific drivers.

**Diagram: Haptic Command Path**
```mermaid
graph TD
    App["Application Code"] -->|SDL_HapticEffect| Core["SDL_haptic.c"]
    Core -->|SDL_Haptic| Obj["SDL_Haptic Object Validation"]
    Obj -->|SDL_SYS_HapticRunEffect| Backend{"Backend Driver"}
    
    Backend -->|ioctl/EVIOCRMFF| Linux["SDL_syshaptic.c (Linux)"]
    Backend -->|IDirectInputDevice8| Win["SDL_dinputhaptic.c (Windows)"]
    Backend -->|HID Report| HID["SDL_hidapihaptic.c"]
    Backend -->|Vibrator Service| Android["SDL_syshaptic.c (Android)"]
```
*Sources: [src/haptic/SDL_haptic.c:110-114](), [src/haptic/linux/SDL_syshaptic.c:88-118](), [src/haptic/windows/SDL_dinputhaptic.c:1-20](), [src/haptic/hidapi/SDL_hidapihaptic.c:1-20]()*

### 1.3 Simple Rumble API
For most gamepads, SDL provides a simplified "Rumble" API that does not require manual effect management.
- `SDL_InitHapticRumble(SDL_Haptic *haptic)`: Initializes the device for simple two-motor rumble [include/SDL3/SDL_haptic.h:54-55]().
- `SDL_PlayHapticRumble(SDL_Haptic *haptic, float strength, Uint32 length)`: Plays a rumble at a specific intensity (0.0 to 1.0) for a duration in milliseconds [include/SDL3/SDL_haptic.h:58-59]().

## 2. Sensor Subsystem

The Sensor subsystem provides access to motion-tracking hardware such as accelerometers and gyroscopes [include/SDL3/SDL_sensor.h:23-28]().

### 2.1 Supported Sensor Types
SDL standardizes several common sensor types to ensure cross-platform compatibility:

| Type | Code Symbol | Description | Data Units |
| :--- | :--- | :--- | :--- |
| **Accelerometer** | `SDL_SENSOR_ACCEL` | Measures 3-axis acceleration [include/SDL3/SDL_sensor.h:136-136](). | m/s² (SI) [include/SDL3/SDL_sensor.h:69-72](). |
| **Gyroscope** | `SDL_SENSOR_GYRO` | Measures 3-axis rate of rotation [include/SDL3/SDL_sensor.h:137-137](). | radians/second [include/SDL3/SDL_sensor.h:109-109](). |

### 2.2 Implementation: Sensor Driver Model
The sensor subsystem uses a driver-based architecture where multiple backends (Android, CoreMotion, Windows, etc.) are registered at runtime [src/sensor/SDL_sensor.c:30-52]().

**Diagram: Sensor Data Flow**
```mermaid
graph TD
    subgraph "Hardware/OS"
        HW["Accelerometer/Gyroscope"]
    end

    subgraph "SDL Sensor Driver (src/sensor/SDL_sensor.c)"
        Poll["Driver->Update()"] -->|Raw Data| Filter["SDL_SendSensorUpdate"]
        Filter --> EvQ["SDL Event Queue"]
    end

    EvQ -->|SDL_EVENT_SENSOR_UPDATE| App["Application Code"]
```
*Sources: [src/sensor/SDL_sensor.c:30-52](), [src/sensor/SDL_sensor.c:106-110]()*

### 2.3 Key Functions
- `SDL_GetSensors(int *count)`: Returns a list of available sensor instance IDs [src/sensor/SDL_sensor.c:138-139]().
- `SDL_OpenSensor(SDL_SensorID instance_id)`: Opens a sensor for data acquisition [src/sensor/SDL_sensor.c:252-253]().
- `SDL_GetSensorData(SDL_Sensor *sensor, float *data, int num_values)`: Retrieves the most recent values from the sensor [src/sensor/SDL_sensor.c:433-434]().

## 3. Interaction with Other Subsystems

### 3.1 Gamepads and Sensors
Modern gamepads (PS5 DualSense, Switch Pro Controller) often contain internal sensors. These can be accessed through the Gamepad API directly:
- `SDL_GamepadHasSensor(SDL_Gamepad *gamepad, SDL_SensorType type)` [include/SDL3/SDL_gamepad.h:1104-1105]().
- `SDL_SetGamepadSensorEnabled(SDL_Gamepad *gamepad, SDL_SensorType type, bool enabled)` [include/SDL3/SDL_gamepad.h:1120-1121]().

### 3.2 IMU Processing and Calibration
For high-precision applications, SDL's test suite demonstrates advanced Inertial Measurement Unit (IMU) processing, including noise profiling and drift calibration [test/testcontroller.c:174-182]().

**Diagram: IMU State Mapping**
| System | Internal Structure | Public Handle | ID Type |
| :--- | :--- | :--- | :--- |
| **Haptic** | `struct SDL_Haptic` [src/haptic/SDL_syshaptic.h]() | `SDL_Haptic*` | `SDL_HapticID` |
| **Sensor** | `struct SDL_Sensor` [src/sensor/SDL_sensor_c.h]() | `SDL_Sensor*` | `SDL_SensorID` |
| **IMU State** | `IMUState` [test/testcontroller.c:142-171]() | N/A (App Level) | N/A |

*Sources: [src/haptic/SDL_haptic.c:215-218](), [src/sensor/SDL_sensor.c:56-56](), [test/testcontroller.c:142-171]()*

## 4. Platform-Specific Implementation Details

### 4.1 Linux
Linux haptic support is primarily implemented via the `evdev` Force Feedback (FF) interface [src/haptic/linux/SDL_syshaptic.c:88-118](). It uses `ioctl` calls to query device features like `FF_CONSTANT` or `FF_RUMBLE`.

### 4.2 Windows
Windows uses two backends for haptics:
1. **DirectInput**: Supports complex effects on older devices and flight sticks [src/haptic/windows/SDL_dinputhaptic.c:1-20]().
2. **XInput**: Used for simple rumble on Xbox-compatible controllers [src/haptic/windows/SDL_windowshaptic.c:1-20]().

### 4.3 HIDAPI Haptics
SDL can communicate directly with hardware using HID reports for devices that support specific protocols, such as Logitech wheels (LG4FF) [src/haptic/hidapi/SDL_hidapihaptic.c:24-26]().

*Sources: [src/haptic/linux/SDL_syshaptic.c:143-174](), [src/haptic/windows/SDL_dinputhaptic.c:1-20](), [src/haptic/hidapi/SDL_hidapihaptic.c:24-26]()*

---

# Page: Platform-Specific Implementations

# Platform-Specific Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- build-scripts/SDL_migration.cocci
- docs/README-migration.md
- include/SDL3/SDL_oldnames.h
- include/SDL3/SDL_render.h
- include/SDL3/SDL_video.h
- include/build_config/SDL_build_config_android.h
- include/build_config/SDL_build_config_ios.h
- include/build_config/SDL_build_config_macos.h
- include/build_config/SDL_build_config_minimal.h
- include/build_config/SDL_build_config_windows.h
- include/build_config/SDL_build_config_wingdk.h
- include/build_config/SDL_build_config_xbox.h
- src/dynapi/SDL_dynapi.c
- src/dynapi/SDL_dynapi.sym
- src/dynapi/SDL_dynapi_overrides.h
- src/dynapi/SDL_dynapi_procs.h
- src/events/SDL_windowevents.c
- src/render/SDL_render.c
- src/render/SDL_sysrender.h
- src/video/SDL_sysvideo.h
- src/video/SDL_video.c

</details>



SDL3 achieves cross-platform compatibility through a driver-based architecture where each operating system implements a common set of interfaces. This page documents how platform-specific code is organized, compiled, and integrated into SDL's subsystem model.

## Platform-Specific Code Organization

Each platform backend consists of:

1.  **Driver Registration** - A `VideoBootStrap` or equivalent structure registered in a global driver table [src/video/SDL_video.c:82-159]().
2.  **Subsystem Implementation** - Platform-specific code implementing the abstract driver interfaces (e.g., `SDL_VideoDevice` [src/video/SDL_sysvideo.h:213-446]()).
3.  **Build Configuration** - Macros in `include/build_config/` that enable or disable drivers at compile time based on the target OS.
4.  **Event Translation** - Platform message loops that translate native events (like Win32 `WM_KEYDOWN` or Wayland `wl_keyboard.key`) to `SDL_Event` structures.

For detailed platform implementations, see:
*   [Wayland Driver](#6.1) — Comprehensive guide to SDL's Wayland implementation including compositor protocols and surface management.
*   [Windows Driver](#6.2) — Comprehensive guide to SDL's Windows implementation including Win32 API integration and message processing.
*   [X11 Driver](#6.3) — Document SDL's X11 implementation including Xlib/XCB integration and window management.
*   [macOS and iOS Platform](#6.4) — Cover Cocoa/UIKit integration, Metal support, and Apple platform-specific features.
*   [Android Platform](#6.5) — Detail JNI bridge, SDLActivity lifecycle, Android-specific input handling, and asset management.
*   [Emscripten and Web Platform](#6.6) — Document SDL's Emscripten/WebAssembly backend including the main loop callback model and browser event integration.

Related documentation:
*   Runtime driver selection: [Cross-Platform Driver Model](#1.4)
*   Build-time configuration: [CMake Configuration System](#7.1)

---

## Driver Architecture Pattern

SDL3 abstracts major subsystems behind a fixed C interface. Each platform provides concrete implementations called *drivers*. At startup, SDL iterates a compiled-in list of candidate drivers in priority order and selects the first one that initializes successfully [src/video/SDL_video.c:82-159]().

### Build Configuration Dispatch

Feature-detection `#define` symbols are set at build time through platform-specific headers in `include/build_config/`.

```mermaid
flowchart TD
    A["SDL_build_config.h"] --> B{"Platform macro"}
    B -->|"SDL_PLATFORM_WINDOWS"| C["SDL_build_config_windows.h"]
    B -->|"SDL_PLATFORM_WINGDK"| D["SDL_build_config_wingdk.h"]
    B -->|"SDL_PLATFORM_XBOXONE\nSDL_PLATFORM_XBOXSERIES"| E["SDL_build_config_xbox.h"]
    B -->|"SDL_PLATFORM_MACOS"| F["SDL_build_config_macos.h"]
    B -->|"SDL_PLATFORM_IOS"| G["SDL_build_config_ios.h"]
    B -->|"SDL_PLATFORM_ANDROID"| H["SDL_build_config_android.h"]
    B -->|"other / new port"| J["SDL_build_config_minimal.h"]
```

Sources: [include/build_config/SDL_build_config_windows.h:1-30](), [include/build_config/SDL_build_config_macos.h:1-30](), [include/build_config/SDL_build_config_android.h:1-30]()

### Video Driver Bootstrap Pattern

Each video driver implements a `VideoBootStrap` structure containing function pointers for driver initialization.

```mermaid
classDiagram
    class VideoBootStrap {
        +const char* name
        +const char* desc
        +SDL_VideoDevice* (*create)()
    }
    class SDL_VideoDevice {
        +const char* name
        +bool (*VideoInit)(SDL_VideoDevice*)
        +void (*VideoQuit)(SDL_VideoDevice*)
        +bool (*CreateSDLWindow)(SDL_VideoDevice*, SDL_Window*)
        +void (*PumpEvents)(SDL_VideoDevice*)
    }
    class Windows_bootstrap["WINDOWS_bootstrap"] {
        <<VideoBootStrap>>
    }
    class Wayland_bootstrap["Wayland_bootstrap"] {
        <<VideoBootStrap>>
    }
    
    VideoBootStrap --> SDL_VideoDevice : creates
    Windows_bootstrap ..|> VideoBootStrap
    Wayland_bootstrap ..|> VideoBootStrap
```

Sources: [src/video/SDL_sysvideo.h:213-446](), [src/video/SDL_video.c:82-159]()

---

## Platform-Specific Event Processing

Each platform implements an event loop that translates native window system messages into SDL events. This is typically driven by the `PumpEvents` function pointer in `SDL_VideoDevice` [src/video/SDL_sysvideo.h:245-245]().

### Event Translation Mapping

```mermaid
flowchart LR
    subgraph "Native Platform Space"
        WIN_MSG["Windows WM_MSG"]
        WL_PROTO["Wayland Protocol Event"]
        AND_JNI["Android JNI Callback"]
    end
    
    subgraph "SDL Internal Dispatcher"
        W_PROC["WIN_WindowProc"]
        W_EV["SDL_SendWindowEvent"]
        K_EV["SDL_SendKeyboardKey"]
        M_EV["SDL_SendMouseMotion"]
    end

    WIN_MSG --> W_PROC
    WL_PROTO --> K_EV
    AND_JNI --> W_EV
    
    W_PROC --> W_EV
    W_PROC --> K_EV
    W_EV --> EQ["SDL_EventQ"]
    K_EV --> EQ
    M_EV --> EQ
```

Sources: [src/events/SDL_windowevents.c:31-150](), [src/video/SDL_video.c:194-197]()

---

## Platform Driver Tables

### Video Subsystems
Available drivers are defined in the `bootstrap` array [src/video/SDL_video.c:82-159]().

| Category | Driver Macro | Implementation Key |
| :--- | :--- | :--- |
| Windows | `SDL_VIDEO_DRIVER_WINDOWS` | `WINDOWS_bootstrap` |
| Wayland | `SDL_VIDEO_DRIVER_WAYLAND` | `Wayland_bootstrap` |
| X11 | `SDL_VIDEO_DRIVER_X11` | `X11_bootstrap` |
| Cocoa (macOS) | `SDL_VIDEO_DRIVER_COCOA` | `COCOA_bootstrap` |
| Android | `SDL_VIDEO_DRIVER_ANDROID` | `Android_bootstrap` |
| Emscripten | `SDL_VIDEO_DRIVER_EMSCRIPTEN` | `Emscripten_bootstrap` |

### Rendering Backends
The 2D rendering system selects from available backends at runtime [src/render/SDL_render.c:110-154]().

| Backend | Driver Macro | Implementation Structure |
| :--- | :--- | :--- |
| Direct3D 11 | `SDL_VIDEO_RENDER_D3D11` | `D3D11_RenderDriver` |
| Direct3D 12 | `SDL_VIDEO_RENDER_D3D12` | `D3D12_RenderDriver` |
| Metal | `SDL_VIDEO_RENDER_METAL` | `METAL_RenderDriver` |
| Vulkan | `SDL_VIDEO_RENDER_VULKAN` | `VULKAN_RenderDriver` |
| OpenGL | `SDL_VIDEO_RENDER_OGL` | `GL_RenderDriver` |
| Software | `SDL_VIDEO_RENDER_SW` | `SW_RenderDriver` |

---

## Platform-Specific API Extensions

SDL provides platform-specific functionality through internal hooks and properties.

### Property System Integration
Many platform-specific handles are now exposed via the `SDL_PropertiesID` system. For example, Wayland uses `SDL_PROP_GLOBAL_VIDEO_WAYLAND_WL_DISPLAY_POINTER` [include/SDL3/SDL_video.h:103-103]().

### Dynamic API System
SDL uses a jump table mechanism (`SDL_DYNAPI`) to maintain ABI stability across different platform builds [src/dynapi/SDL_dynapi.c:38-100](). This allows the platform-specific library to be swapped without recompiling the application.
Sources: [src/dynapi/SDL_dynapi_procs.h:1-100](), [src/dynapi/SDL_dynapi_overrides.h:1-100]()

### Android JNI Bridge
The Android implementation relies on a JNI bridge to communicate between Java-side lifecycle events and the native C core.
Sources: [src/render/SDL_render.c:32-35]()

---

## Dynamic Library Loading

Many platform drivers load their respective system libraries at runtime. This allows a single SDL binary to run on systems with different library versions or missing optional dependencies. This is common for:
*   **Wayland**: `libwayland-client.so`
*   **X11**: `libX11.so`
*   **OpenGL/Vulkan**: Loader libraries for the respective graphics APIs.

Sources: [src/video/SDL_video.c:41-52](), [include/SDL3/SDL_video.h:98-103]()

---

# Page: Wayland Driver

# Wayland Driver

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/README-wayland.md
- src/events/SDL_mouse.c
- src/events/SDL_mouse_c.h
- src/thread/ps2/SDL_systhread_c.h
- src/video/kmsdrm/SDL_kmsdrmdyn.c
- src/video/kmsdrm/SDL_kmsdrmdyn.h
- src/video/wayland/SDL_waylanddyn.c
- src/video/wayland/SDL_waylanddyn.h
- src/video/wayland/SDL_waylandevents.c
- src/video/wayland/SDL_waylandevents_c.h
- src/video/wayland/SDL_waylandkeyboard.c
- src/video/wayland/SDL_waylandkeyboard.h
- src/video/wayland/SDL_waylandmouse.c
- src/video/wayland/SDL_waylandsym.h
- src/video/wayland/SDL_waylandvideo.c
- src/video/wayland/SDL_waylandvideo.h
- src/video/wayland/SDL_waylandwindow.c
- src/video/wayland/SDL_waylandwindow.h
- src/video/x11/SDL_x11dyn.c
- wayland-protocols/xdg-session-management-v1.xml

</details>



The Wayland driver implements SDL's video backend for the Wayland display server protocol, providing window management, display enumeration, input handling, and integration with Wayland compositors on Linux and Unix-like systems. This driver is favored over X11 by default in SDL3 [docs/README-wayland.md:1-5]().

**Key Features:**
- XDG shell protocol for window management (`xdg_wm_base`, `xdg_toplevel`, `xdg_popup`) [src/video/wayland/SDL_waylandwindow.h:53-68]()
- Optional libdecor integration for client-side decorations [src/video/wayland/SDL_waylandvideo.h:61-64]()
- Fractional scaling via `wp_viewporter` and `wp_fractional_scale_v1` [src/video/wayland/SDL_waylandwindow.h:78-79]()
- High-resolution input timestamps via `zwp_input_timestamps_v1` [src/video/wayland/SDL_waylandevents_c.h:136-143]()
- Tablet and pen input via `zwp_tablet_manager_v2` [src/video/wayland/SDL_waylandvideo.h:87]()
- Pointer constraints for relative mouse mode and confinement [src/video/wayland/SDL_waylandvideo.h:66-67]()
- HDR and color management protocol support via `wp_color_manager_v1` and `frog_color_management_factory_v1` [src/video/wayland/SDL_waylandvideo.h:85-86]()

This page provides an overview of the Wayland driver architecture, core protocols, and surface management. For detailed information on specific subsystems:
- Window management, protocols, and scaling: See [Wayland Window Management and Protocols](#6.1.1)
- Input event processing and seat architecture: See [Wayland Input Seat Architecture](#6.1.2)
- Platform driver selection: See [Cross-Platform Driver Model](#1.4)

## Driver Architecture

The Wayland driver follows SDL's standard video driver architecture, implementing the `SDL_VideoDevice` function pointer table with Wayland-specific implementations. The driver is registered via the bootstrap mechanism and is selected at runtime based on the presence of a Wayland display server [src/video/wayland/SDL_waylandvideo.c:80-82]().

**Driver Architecture and Initialization Flow**

```mermaid
graph TB
    subgraph "SDL_VideoCore"
        ["SDL_VideoInit()"]
        ["SDL_VideoDevice VTable"]
    end
    
    subgraph "Wayland_Bootstrap_src_video_wayland"
        ["WAYLAND_bootstrap"]
        ["Wayland_CreateDevice()"]
        ["Wayland_Available()"]
    end
    
    subgraph "SDL_VideoData_State"
        ["wl_display* display"]
        ["wl_registry* registry"]
        ["wl_compositor* compositor"]
        ["shell (xdg_wm_base* / libdecor*)"]
        ["wl_list seat_list"]
        ["SDL_DisplayData** output_list"]
    end
    
    subgraph "Wayland_Native_API"
        ["wl_display_connect()"]
        ["wl_display_get_registry()"]
        ["wl_registry_add_listener()"]
    end
    
    ["SDL_VideoInit()"] --> ["WAYLAND_bootstrap"]
    ["WAYLAND_bootstrap"] --> ["Wayland_Available()"]
    ["Wayland_Available()"] -->|"Check $WAYLAND_DISPLAY"| ["Wayland_CreateDevice()"]
    ["Wayland_CreateDevice()"] --> ["wl_display_connect()"]
    ["wl_display_connect()"] --> ["wl_display* display"]
    ["wl_display* display"] --> ["wl_display_get_registry()"]
    ["wl_display_get_registry()"] --> ["wl_registry* registry"]
    ["wl_registry* registry"] --> ["wl_registry_add_listener()"]
    ["wl_registry_add_listener()"] -->|"Bind protocols"| ["wl_compositor* compositor"]
    ["wl_registry_add_listener()"] --> ["shell (xdg_wm_base* / libdecor*)"]
    ["Wayland_CreateDevice()"] --> ["SDL_VideoDevice VTable"]
    ["SDL_VideoDevice VTable"] -->|"Store in device->internal"| ["wl_display* display"]
```

Sources: [src/video/wayland/SDL_waylandvideo.c:542-709]()

**Driver Bootstrap and Device Creation**

The driver creation process through `Wayland_CreateDevice()`:

1. **Display Connection**: Connects to the Wayland display via `wl_display_connect()` [src/video/wayland/SDL_waylandvideo.c:556]() or accepts an externally-provided display.
2. **State Allocation**: Allocates `SDL_VideoData` structure to store global driver state [src/video/wayland/SDL_waylandvideo.c:573]().
3. **Function Pointers**: Populates `SDL_VideoDevice` function pointer table with Wayland implementations (e.g., `Wayland_VideoInit`, `Wayland_CreateWindow`) [src/video/wayland/SDL_waylandvideo.c:595-680]().
4. **Data Structure Init**: Initializes `seat_list` for input devices and `output_list` for display tracking [src/video/wayland/SDL_waylandvideo.h:97-104]().

Sources: [src/video/wayland/SDL_waylandvideo.c:542-709](), [src/video/wayland/SDL_waylandvideo.h:51-111]()

## Core Data Structures

```mermaid
classDiagram
    class SDL_VideoData {
        +wl_display* display
        +wl_registry* registry
        +wl_compositor* compositor
        +xdg_wm_base* xdg
        +libdecor* libdecor
        +SDL_DisplayData** output_list
        +wl_list seat_list
        +bool display_disconnected
    }
    
    class SDL_DisplayData {
        +wl_output* output
        +zxdg_output_v1* xdg_output
        +double scale_factor
        +int refresh
        +SDL_DisplayID display
    }
    
    class SDL_WindowData {
        +SDL_Window* sdlwindow
        +wl_surface* surface
        +shell_surface union
        +wl_egl_window* egl_window
        +double scale_factor
        +current dimensions
    }
    
    class SDL_WaylandSeat {
        +wl_seat* wl_seat
        +keyboard struct
        +pointer struct
        +touch struct
    }
    
    SDL_VideoData --> SDL_DisplayData : manages
    SDL_VideoData --> SDL_WindowData : owns
    SDL_VideoData --> SDL_WaylandSeat : tracks
```

Sources: [src/video/wayland/SDL_waylandvideo.h:50-111](), [src/video/wayland/SDL_waylandwindow.h:33-241](), [src/video/wayland/SDL_waylandevents_c.h:121-271]()

## Display and Output Management

The Wayland driver manages displays through the `wl_output` protocol interface. Each physical output is represented by an `SDL_DisplayData` structure [src/video/wayland/SDL_waylandvideo.h:113-159]().

**Output Lifecycle**

1. **Binding**: When `wl_output` globals are announced, `display_handle_global()` binds the output [src/video/wayland/SDL_waylandvideo.c:1347]().
2. **Configuration**: The compositor sends geometry, mode, and scale via events.
3. **Done Event**: After all properties are sent, `wl_output.done` triggers display registration or updates [src/video/wayland/SDL_waylandvideo.c:845]().
4. **Primary Selection**: The primary display is determined via DBus queries or heuristics [src/video/wayland/SDL_waylandvideo.c:227-397]().

**Display Sorting and Primary Detection**

The driver identifies a primary display through multiple strategies:
1. **DBus Query**: Queries GNOME's `org.gnome.Mutter.DisplayConfig` interface for primary display coordinates [src/video/wayland/SDL_waylandvideo.c:134-225]().
2. **Heuristic Selection**: When DBus fails, selects based on native resolution, refresh rate, and scale factor [src/video/wayland/SDL_waylandvideo.c:314-367]().
3. **Manual Override**: `SDL_HINT_VIDEO_DISPLAY_PRIORITY` provides explicit ordering [docs/README-wayland.md:31-35]().

Sources: [src/video/wayland/SDL_waylandvideo.c:718-1158](), [src/video/wayland/SDL_waylandvideo.h:113-159]()

## Window Management Overview

Wayland window management uses shell protocols. The driver supports multiple shell surface types defined in `SDL_WindowData` [src/video/wayland/SDL_waylandwindow.h:70-77]():

| Shell Surface Type | Description |
|-------------------|-------------|
| `WAYLAND_SHELL_SURFACE_TYPE_XDG_TOPLEVEL` | Native XDG shell toplevel for standard windows [src/video/wayland/SDL_waylandwindow.h:73](). |
| `WAYLAND_SHELL_SURFACE_TYPE_LIBDECOR` | Libdecor-managed toplevel for client-side decorations [src/video/wayland/SDL_waylandwindow.h:75](). |
| `WAYLAND_SHELL_SURFACE_TYPE_XDG_POPUP` | XDG popup for child windows and menus [src/video/wayland/SDL_waylandwindow.h:74](). |
| `WAYLAND_SHELL_SURFACE_TYPE_CUSTOM` | Custom roleless surface for non-standard protocols [src/video/wayland/SDL_waylandwindow.h:76](). |

For detailed information on window lifecycle and protocols, see [Wayland Window Management and Protocols](#6.1.1).

**Window Geometry and Scaling**

The driver handles window scaling through `wl_surface_set_buffer_scale()` or `wp_viewport` [src/video/wayland/SDL_waylandwindow.c:94-112]().
- `GetWindowScale()`: Returns the effective scale factor based on DPI settings [src/video/wayland/SDL_waylandwindow.c:94-97]().
- `PointToPixel()` / `PixelToPoint()`: Converts between logical points and physical pixels [src/video/wayland/SDL_waylandwindow.c:100-112]().

## Surface and Buffer Management

Wayland surfaces represent renderable content.

**EGL Window Integration**

For OpenGL/GLES rendering, the driver creates a `wl_egl_window` to bridge the Wayland surface with EGL [src/video/wayland/SDL_waylandwindow.h:113](). Resizing the window requires calling `wl_egl_window_resize` [src/video/wayland/SDL_waylandsym.h:100]().

**Shared Memory (SHM) Buffers**

For software rendering and cursors, the driver uses shared memory buffers. Custom cursor images are backed by `wl_buffer` objects created via the SHM interface [src/video/wayland/SDL_waylandmouse.c:53-70]().

## Event Processing

The Wayland driver processes events through libwayland's event queue, integrated with `SDL_PumpEvents()`.

**Event Pumping**

The `Wayland_PumpEvents()` function [src/video/wayland/SDL_waylandevents.c:600]():
1. Dispatches events from the queue using `wl_display_dispatch_pending()` [src/video/wayland/SDL_waylandevents.c:675]().
2. Flushes pending requests to the compositor via `wl_display_flush()` [src/video/wayland/SDL_waylandevents.c:671]().
3. Handles synthesized keyboard repeat events [src/video/wayland/SDL_waylandevents.c:615-661]().

## Input System Overview

Wayland's input model organizes devices into **seats** (`wl_seat`) [src/video/wayland/SDL_waylandevents_c.h:121-271]().

**Seat Structure**

Each `SDL_WaylandSeat` aggregates device-specific state:
- `keyboard`: XKB context, keymaps, and repeat timing [src/video/wayland/SDL_waylandevents_c.h:133-178]().
- `pointer`: Relative motion, constraints, and cursor state [src/video/wayland/SDL_waylandevents_c.h:180-243]().
- `touch`: Active touch point tracking [src/video/wayland/SDL_waylandevents_c.h:245-253]().

For detailed information on input processing, see [Wayland Input Seat Architecture](#6.1.2).

## Protocol Extension System

Wayland functionality is negotiated through protocol extensions bound in `display_handle_global()` [src/video/wayland/SDL_waylandvideo.c:1159-1372]().

| Protocol | Purpose |
|----------|---------|
| `xdg_wm_base` | Core window management [src/video/wayland/SDL_waylandvideo.h:60](). |
| `wp_viewporter` | Surface scaling and cropping [src/video/wayland/SDL_waylandvideo.h:78](). |
| `zwp_text_input_manager_v3` | Advanced IME and text input support [src/video/wayland/SDL_waylandvideo.h:76](). |
| `xdg_toplevel_icon_manager_v1` | Programmatic window icon management [src/video/wayland/SDL_waylandvideo.h:84](). |

Sources: [src/video/wayland/SDL_waylandvideo.h:51-93]()

## Custom and External Surfaces

Applications can create windows with custom surfaces by setting `SDL_PROP_WINDOW_CREATE_WAYLAND_SURFACE_ROLE_CUSTOM_BOOLEAN` [docs/README-wayland.md:102-105](). This allows the application to use non-standard protocols like `wlr_layer_shell` while SDL handles the underlying surface and input [docs/README-wayland.md:97-101]().

Sources: [src/video/wayland/SDL_waylandvideo.c](), [src/video/wayland/SDL_waylandwindow.c](), [src/video/wayland/SDL_waylandevents.c](), [src/video/wayland/SDL_waylandmouse.c](), [src/video/wayland/SDL_waylandvideo.h](), [src/video/wayland/SDL_waylandwindow.h](), [src/video/wayland/SDL_waylandevents_c.h](), [docs/README-wayland.md]()

---

# Page: Wayland Window Management and Protocols

# Wayland Window Management and Protocols

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/README-wayland.md
- src/core/haiku/SDL_BeApp.h
- src/events/SDL_mouse.c
- src/events/SDL_mouse_c.h
- src/video/haiku/SDL_BWin.h
- src/video/haiku/SDL_bframebuffer.cc
- src/video/haiku/SDL_bmessagebox.cc
- src/video/haiku/SDL_bopengl.cc
- src/video/riscos/SDL_riscosmessagebox.c
- src/video/wayland/SDL_waylandevents.c
- src/video/wayland/SDL_waylandevents_c.h
- src/video/wayland/SDL_waylandmessagebox.c
- src/video/wayland/SDL_waylandmessagebox.h
- src/video/wayland/SDL_waylandmouse.c
- src/video/wayland/SDL_waylandvideo.c
- src/video/wayland/SDL_waylandvideo.h
- src/video/wayland/SDL_waylandwindow.c
- src/video/wayland/SDL_waylandwindow.h
- src/video/windows/SDL_windowsmessagebox.c
- wayland-protocols/xdg-session-management-v1.xml

</details>



This document describes SDL's Wayland window management implementation, focusing on window lifecycle, shell protocols, DPI scaling mechanisms, and the integration of various Wayland extension protocols. It covers how SDL creates and manages Wayland windows using `xdg-shell` and `libdecor`, handles window states and geometry, and implements features like DPI-aware scaling, popup windows, and decorations.

For input event processing and seat management, see [Wayland Input Seat Architecture](#6.1.2). For general SDL window management concepts, see [Window and Display Management](#2.1).

---

## Window Shell Surface Architecture

SDL windows on Wayland are backed by shell surfaces that provide the window management interface between the application and compositor. SDL supports multiple shell surface implementations depending on compositor capabilities and configuration.

### Shell Surface Types

```mermaid
graph TB
    subgraph "SDL_WindowData Structure [src/video/wayland/SDL_waylandwindow.h]"
        WinData["SDL_WindowData"]
        ShellType["shell_surface_type enum"]
        ShellUnion["shell_surface union"]
    end
    
    subgraph "Shell Surface Types"
        Unknown["WAYLAND_SHELL_SURFACE_TYPE_UNKNOWN"]
        XdgTop["WAYLAND_SHELL_SURFACE_TYPE_XDG_TOPLEVEL"]
        XdgPop["WAYLAND_SHELL_SURFACE_TYPE_XDG_POPUP"]
        Libdecor["WAYLAND_SHELL_SURFACE_TYPE_LIBDECOR"]
        Custom["WAYLAND_SHELL_SURFACE_TYPE_CUSTOM"]
    end
    
    subgraph "Native Implementations"
        XdgSurf["xdg_surface"]
        XdgToplevel["xdg_toplevel"]
        XdgPopup["xdg_popup + xdg_positioner"]
        LibdecorFrame["libdecor_frame"]
        WlSurface["wl_surface only"]
    end
    
    WinData --> ShellType
    WinData --> ShellUnion
    
    ShellType -.-> Unknown
    ShellType -.-> XdgTop
    ShellType -.-> XdgPop
    ShellType -.-> Libdecor
    ShellType -.-> Custom
    
    XdgTop --> XdgSurf
    XdgSurf --> XdgToplevel
    XdgPop --> XdgSurf
    XdgSurf --> XdgPopup
    Libdecor --> LibdecorFrame
    Custom --> WlSurface
```

Sources: [src/video/wayland/SDL_waylandwindow.h:33-77]()

The `SDL_WindowData` structure maintains the shell surface type and implementation details:

| Shell Type | Use Case | Native Objects | Decorations |
|------------|----------|----------------|-------------|
| `WAYLAND_SHELL_SURFACE_TYPE_XDG_TOPLEVEL` | Standard toplevel windows | `xdg_surface` + `xdg_toplevel` | Server-side only |
| `WAYLAND_SHELL_SURFACE_TYPE_XDG_POPUP` | Popup/dropdown windows | `xdg_surface` + `xdg_popup` + `xdg_positioner` | None |
| `WAYLAND_SHELL_SURFACE_TYPE_LIBDECOR` | Toplevel with client decorations | `libdecor_frame` (wraps xdg-shell) | Client-side via libdecor |
| `WAYLAND_SHELL_SURFACE_TYPE_CUSTOM` | Application-managed windows | `wl_surface` only | Application-managed |

Sources: [src/video/wayland/SDL_waylandwindow.h:70-77](), [src/video/wayland/SDL_waylandwindow.c:600-611]()

### Shell Surface Selection Logic

The shell surface type is determined during window creation in `Wayland_CreateWindow` based on window properties and compositor capabilities. Libdecor is used when available and client-side decorations are needed or preferred.

```mermaid
graph TD
    Start["Wayland_CreateWindow() [src/video/wayland/SDL_waylandwindow.c]"]
    CheckCustom{"Custom surface<br/>property set?"}
    CheckParent{"Has parent<br/>window?"}
    CheckLibdecor{"Use libdecor?"}
    CreateCustom["Create CUSTOM surface"]
    CreatePopup["Create XDG_POPUP"]
    CreateLibdecor["Create LIBDECOR"]
    CreateXdgTop["Create XDG_TOPLEVEL"]
    
    Start --> CheckCustom
    CheckCustom -->|Yes| CreateCustom
    CheckCustom -->|No| CheckParent
    CheckParent -->|Yes| CreatePopup
    CheckParent -->|No| CheckLibdecor
    CheckLibdecor -->|Yes| CreateLibdecor
    CheckLibdecor -->|No| CreateXdgTop
```

Sources: [src/video/wayland/SDL_waylandwindow.c:1785-1920]()

---

## Window Lifecycle and State Management

Wayland windows progress through a specific lifecycle governed by the compositor's configure/ack protocol. SDL tracks this lifecycle to ensure proper synchronization with the compositor.

### Window Status States

```mermaid
stateDiagram-v2
    [*] --> HIDDEN
    HIDDEN --> WAITING_FOR_CONFIGURE: ShowWindow()
    WAITING_FOR_CONFIGURE --> WAITING_FOR_FRAME: xdg_surface.configure
    WAITING_FOR_FRAME --> SHOW_PENDING: First frame committed
    SHOW_PENDING --> SHOWN: Frame callback
    SHOWN --> HIDDEN: HideWindow()
    
    note right of HIDDEN
        Window created but not shown
        shell_surface_status = 0
    end note
    
    note right of WAITING_FOR_CONFIGURE
        Waiting for compositor configure
        shell_surface_status = 1
    end note
    
    note right of WAITING_FOR_FRAME
        Configure acked, need frame
        shell_surface_status = 2
    end note
    
    note right of SHOW_PENDING
        Frame committed, waiting callback
        shell_surface_status = 3
    end note
    
    note right of SHOWN
        Window fully visible
        shell_surface_status = 4
    end note
```

Sources: [src/video/wayland/SDL_waylandwindow.h:78-85](), [src/video/wayland/SDL_waylandwindow.c:1349-1485]()

The window status enum values in `SDL_WindowData` [src/video/wayland/SDL_waylandwindow.h:78-85]():
- `WAYLAND_SHELL_SURFACE_STATUS_HIDDEN = 0`
- `WAYLAND_SHELL_SURFACE_STATUS_WAITING_FOR_CONFIGURE = 1`
- `WAYLAND_SHELL_SURFACE_STATUS_WAITING_FOR_FRAME = 2`
- `WAYLAND_SHELL_SURFACE_STATUS_SHOW_PENDING = 3`
- `WAYLAND_SHELL_SURFACE_STATUS_SHOWN = 4`

### Window State Flags

The compositor communicates window states through the configure event. SDL tracks these in window flags and internal boolean members within `SDL_WindowData`.

Sources: [src/video/wayland/SDL_waylandwindow.c:850-996](), [src/video/wayland/SDL_waylandwindow.h:221-224]()

Key state tracking fields in `SDL_WindowData` [src/video/wayland/SDL_waylandwindow.h:221-241]():
- `floating`: Window is in floating state (not tiled).
- `active`: Window has activation/focus.
- `suspended`: Window is suspended (minimized or hidden).
- `resizing`: Window is being interactively resized.
- `is_fullscreen`: Window is in fullscreen mode.
- `fullscreen_exclusive`: Fullscreen uses exclusive output mode.

---

## Window Geometry and DPI Scaling

SDL implements sophisticated DPI scaling using Wayland's viewport and fractional scale protocols. The geometry system maintains separate logical and physical dimensions.

### Dimension Tracking Structure

The `SDL_WindowData` structure maintains several geometry groups [src/video/wayland/SDL_waylandwindow.h:146-172]():
- `requested`: The in-flight window size request.
- `current`: The current size of the window and drawable backing store.
- `last_configure`: The last compositor requested parameters.
- `system_limits`: System enforced window size limits.

### DPI Scaling Pipeline

```mermaid
graph TD
    Start["ConfigureWindowGeometry() [src/video/wayland/SDL_waylandwindow.c]"]
    CheckMode{"Fullscreen<br/>exclusive?"}
    CalcScale["GetWindowScale()<br/>= scale_to_display ? scale_factor : 1.0"]
    
    FullscreenPath["Fullscreen mode size"]
    NormalPath["Window requested size"]
    
    PointToPixel["PointToPixel()<br/>pixel = point * scale"]
    
    CheckViewport{"Has viewport<br/>protocol?"}
    
    ViewportScale["wp_viewport_set_destination()<br/>Set logical size"]
    BufferScale["wl_surface_set_buffer_scale()<br/>Set integer scale"]
    
    SetBuffer["wl_egl_window_resize()<br/>Set pixel buffer size"]
    
    SendEvents["SDL_SendWindowEvent<br/>RESIZED + PIXEL_SIZE_CHANGED"]
    
    Start --> CheckMode
    CheckMode -->|Yes| FullscreenPath
    CheckMode -->|No| NormalPath
    
    FullscreenPath --> CalcScale
    NormalPath --> CalcScale
    
    CalcScale --> PointToPixel
    
    PointToPixel --> CheckViewport
    
    CheckViewport -->|Yes| ViewportScale
    CheckViewport -->|No| BufferScale
    
    ViewportScale --> SetBuffer
    BufferScale --> SetBuffer
    
    SetBuffer --> SendEvents
```

Sources: [src/video/wayland/SDL_waylandwindow.c:286-598](), [src/video/wayland/SDL_waylandwindow.c:55-73]()

Key functions for coordinate translation [src/video/wayland/SDL_waylandwindow.c:91-112]():
- `PointToPixel()`: Converts logical points to pixels using `GetWindowScale()`.
- `PixelToPoint()`: Converts pixels to logical points.
- `GetWindowScale()`: Determines if `SDL_WINDOW_HIGH_PIXEL_DENSITY` or `scale_to_display` are active to return the appropriate scale factor.

### Fullscreen Mode Scaling

For exclusive fullscreen modes, SDL supports three scaling methods controlled by `SDL_HINT_VIDEO_WAYLAND_MODE_SCALING` [src/video/wayland/SDL_waylandwindow.c:114-143]():
- `WAYLAND_MODE_SCALE_STRETCH`: Stretches mode to fill output.
- `WAYLAND_MODE_SCALE_ASPECT`: Scales maintaining aspect ratio (default).
- `WAYLAND_MODE_SCALE_NONE`: 1:1 pixel mapping.

---

## Popup Window Management

Popup windows in Wayland require special handling for positioning and hierarchy management via `xdg_popup`.

### Popup Positioning System

SDL enforces strict positioning constraints in `EnsurePopupPositionIsValid` [src/video/wayland/SDL_waylandwindow.c:196-231]() to ensure popups intersect or adjoin their parent as required by the spec.

```mermaid
graph TB
    CreatePopup["Wayland_CreateWindow()"]
    CreatePositioner["xdg_wm_base_create_positioner()"]
    
    CheckPosition{"Position valid<br/>per spec?"}
    AdjustPosition["EnsurePopupPositionIsValid()<br/>[src/video/wayland/SDL_waylandwindow.c]"]
    
    CheckLibdecor{"Parent uses<br/>libdecor?"}
    AdjustForDecor["AdjustPopupOffset()"]
    
    SetAnchor["xdg_positioner_set_anchor_rect"]
    SetSize["xdg_positioner_set_size"]
    SetOffset["xdg_positioner_set_offset"]
    
    CreateXdgPopup["xdg_surface_get_popup()"]
    
    CreatePopup --> CreatePositioner
    CreatePositioner --> CheckPosition
    CheckPosition -->|No| AdjustPosition
    CheckPosition -->|Yes| CheckLibdecor
    AdjustPosition --> CheckLibdecor
    
    CheckLibdecor -->|Yes| AdjustForDecor
    CheckLibdecor -->|No| SetAnchor
    AdjustForDecor --> SetAnchor
    
    SetAnchor --> SetSize
    SetSize --> SetOffset
    SetOffset --> CreateXdgPopup
```

Sources: [src/video/wayland/SDL_waylandwindow.c:196-270]()

---

## Window Decorations

SDL supports both server-side and client-side window decorations.

### Libdecor Integration

When `libdecor` is available, SDL uses it to provide client-side decorations on compositors like GNOME that do not support `xdg-decoration-unstable-v1`.

**Libdecor Frame Lifecycle [src/video/wayland/SDL_waylandwindow.c:600-611]():**
- SDL calls `libdecor_decorate()` to create a decorated frame.
- Window capabilities (Resize, Fullscreen, etc.) are managed via `libdecor_frame_set_capabilities()`.
- Decoration dimensions are accounted for during geometry configuration.

Sources: [src/video/wayland/SDL_waylandwindow.c:158-180](), [src/video/wayland/SDL_waylandvideo.c:1256-1305]()

---

## Window Properties and Extension Protocols

SDL integrates numerous Wayland extension protocols to provide advanced window functionality.

### Feature Implementation

| Feature | Protocol | Implementation Site |
|---------|----------|---------------------|
| **Idle Inhibition** | `zwp_idle_inhibit_manager_v1` | `Wayland_SuspendScreenSaver` [src/video/wayland/SDL_waylandwindow.c:2553-2587]() |
| **Activation** | `xdg_activation_v1` | `Wayland_RaiseWindow` [src/video/wayland/SDL_waylandwindow.c:2767-2819]() |
| **Opacity** | `wp_alpha_modifier_v1` | `Wayland_SetWindowOpacity` [src/video/wayland/SDL_waylandwindow.c:2694-2716]() |
| **Window Icons** | `xdg_toplevel_icon_v1` | `Wayland_SetWindowIcon` [src/video/wayland/SDL_waylandwindow.c:2613-2673]() |
| **Fractional Scale** | `wp_fractional_scale_v1` | `fractional_scale_handle_preferred_scale` [src/video/wayland/SDL_waylandwindow.c:1251-1273]() |

### Window Mask Subsurfaces

For windows where the content doesn't fill the logical window size (e.g., specific fullscreen modes on KDE), SDL creates a mask subsurface using `wl_subcompositor` and `wp_single_pixel_buffer_manager_v1` [src/video/wayland/SDL_waylandwindow.c:481-542]().

The mask subsurface structure in `SDL_WindowData` [src/video/wayland/SDL_waylandwindow.h:189-208]():
```c
struct {
    struct wl_surface *surface;
    struct wl_subsurface *subsurface;
    struct wl_buffer *buffer;
    struct wp_viewport *viewport;
    int offset_x, offset_y;
    bool mapped;
    bool opaque;
} mask;
```

Sources: [src/video/wayland/SDL_waylandwindow.h:189-208](), [src/video/wayland/SDL_waylandwindow.c:73-89]()

---

## Window Synchronization and Frame Callbacks

SDL uses Wayland frame callbacks to manage window visibility and state transitions. The `shell_surface_status` [src/video/wayland/SDL_waylandwindow.h:78-85]() tracks if a window is waiting for its first buffer commit or a frame callback before being considered "shown".

### Pending State Synchronization

SDL tracks pending state changes that require compositor acknowledgment using `wl_display_sync`. The `pending_state_deadline_count` [src/video/wayland/SDL_waylandwindow.h:217]() tracks in-flight synchronization requests to prevent UI stalls.

Sources: [src/video/wayland/SDL_waylandwindow.c:613-652](), [src/video/wayland/SDL_waylandwindow.h:217]()

---

# Page: Wayland Input Seat Architecture

# Wayland Input Seat Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/README-wayland.md
- src/events/SDL_mouse.c
- src/events/SDL_mouse_c.h
- src/thread/ps2/SDL_systhread_c.h
- src/video/kmsdrm/SDL_kmsdrmdyn.c
- src/video/kmsdrm/SDL_kmsdrmdyn.h
- src/video/wayland/SDL_waylanddyn.c
- src/video/wayland/SDL_waylanddyn.h
- src/video/wayland/SDL_waylandevents.c
- src/video/wayland/SDL_waylandevents_c.h
- src/video/wayland/SDL_waylandkeyboard.c
- src/video/wayland/SDL_waylandkeyboard.h
- src/video/wayland/SDL_waylandmouse.c
- src/video/wayland/SDL_waylandsym.h
- src/video/wayland/SDL_waylandvideo.c
- src/video/wayland/SDL_waylandvideo.h
- src/video/wayland/SDL_waylandwindow.c
- src/video/wayland/SDL_waylandwindow.h
- src/video/x11/SDL_x11dyn.c
- wayland-protocols/xdg-session-management-v1.xml

</details>



This document describes SDL's implementation of the Wayland seat model for input device management. A **seat** in Wayland represents a logical grouping of input devices (keyboard, pointer, touch, tablet) that share a common focus. This page covers seat lifecycle, input device management, focus tracking, timestamp handling, and input constraints.

For information about Wayland window management and protocols, see [6.1.1](). For general input system architecture, see [5]().

---

## Wayland Seat Concept

In Wayland, a **seat** (`wl_seat`) is a logical collection of input devices that operate as a single unit. Typically, a system has one seat representing the primary user's input devices, but multi-user or multi-station setups may have multiple seats. Each seat can have:

- Zero or one keyboard (`wl_keyboard`)
- Zero or one pointer/mouse (`wl_pointer`)  
- Zero or one touch device (`wl_touch`)
- Zero or more tablet tools (`zwp_tablet_tool_v2`)

All input devices within a seat share focus state: when a window gains focus for the keyboard, it's associated with a specific seat, and that seat's pointer and other devices also reference that same focus context.

### Seat Capabilities

Seat capabilities can change at runtime. A seat might initially have no devices, gain a keyboard and pointer, then lose the pointer when it's unplugged. The compositor signals these changes through `seat.capabilities` events with a bitmask:

| Capability Bit | Value | Meaning |
|----------------|-------|---------|
| `WL_SEAT_CAPABILITY_KEYBOARD` | 0x1 | Seat has a keyboard device |
| `WL_SEAT_CAPABILITY_POINTER` | 0x2 | Seat has a pointer/mouse device |
| `WL_SEAT_CAPABILITY_TOUCH` | 0x4 | Seat has a touch device |

SDL dynamically creates and destroys device objects as capabilities are added and removed.

**Sources:** [src/video/wayland/SDL_waylandevents_c.h:121-271](), [src/video/wayland/SDL_waylandevents.c:2719-2916]()

---

## SDL_WaylandSeat Structure

SDL represents each Wayland seat with an `SDL_WaylandSeat` structure that encapsulates all input devices and their state. The seat maintains references to Wayland protocol objects and tracks focus, timestamps, and device-specific state.

### Seat Structure Overview

```mermaid
graph TB
    Seat["SDL_WaylandSeat"]
    Display["SDL_VideoData"]
    WSeat["wl_seat"]
    
    Keyboard["keyboard<br/>(wl_keyboard)"]
    Pointer["pointer<br/>(wl_pointer)"]
    Touch["touch<br/>(wl_touch)"]
    Tablet["tablet<br/>(zwp_tablet_seat_v2)"]
    TextInput["text_input<br/>(zwp_text_input_v3)"]
    DataDevice["data_device<br/>(SDL_WaylandDataDevice)"]
    
    Seat --> Display
    Seat --> WSeat
    Seat --> Keyboard
    Seat --> Pointer
    Seat --> Touch
    Seat --> Tablet
    Seat --> TextInput
    Seat --> DataDevice
    
    Keyboard --> KbdState["State:<br/>wl_keyboard<br/>timestamps<br/>focus<br/>sdl_keymap<br/>repeat<br/>xkb context"]
    Pointer --> PtrState["State:<br/>wl_pointer<br/>relative_pointer<br/>locked_pointer<br/>confined_pointer<br/>focus<br/>cursor_state"]
    Touch --> TouchState["State:<br/>wl_touch<br/>timestamps<br/>touch points list"]
    Tablet --> TabletState["State:<br/>wl_tablet_seat<br/>tool_list"]
```

**Sources:** [src/video/wayland/SDL_waylandevents_c.h:121-271]()

---

## Seat Lifecycle Management

### Seat Creation

Seats are created when the Wayland compositor advertises them through the `wl_registry`. The seat creation process:

**Seat Creation Sequence**

```mermaid
sequenceDiagram
    participant Compositor
    participant Registry["wl_registry"]
    participant SDL["Wayland_DisplayRegisterObject"]
    participant Init["Wayland_DisplayCreateSeat"]
    participant Seat["SDL_WaylandSeat"]
    
    Compositor->>Registry: global_add(wl_seat, id)
    Registry->>SDL: handle_global(id, "wl_seat")
    SDL->>Init: Wayland_DisplayCreateSeat()
    Init->>Seat: Allocate SDL_WaylandSeat
    Init->>Seat: wl_seat_add_listener()
    Seat->>Seat: Initialize device lists
    Note over Seat: Seat awaits capability events
```

The seat initialization occurs in `Wayland_DisplayCreateSeat`, which binds to the `wl_seat` interface and sets up listeners for seat capabilities.

**Sources:** [src/video/wayland/SDL_waylandevents.c:2919-2967](), [src/video/wayland/SDL_waylandvideo.c:983-1071]()

#### Seat Capability Handling

When the compositor announces seat capabilities (keyboard, pointer, touch), SDL creates or destroys the corresponding device objects. This is handled through the `seat.capabilities` event:

**Capability Event Processing**

```mermaid
graph TB
    CapEvent["seat.capabilities event<br/>(uint32_t capabilities)"]
    
    CheckKbdCap{{"WL_SEAT_CAPABILITY_<br/>KEYBOARD?"}}
    CheckPtrCap{{"WL_SEAT_CAPABILITY_<br/>POINTER?"}}
    CheckTouchCap{{"WL_SEAT_CAPABILITY_<br/>TOUCH?"}}
    
    HasKbd{{"seat->keyboard.<br/>wl_keyboard?"}}
    HasPtr{{"seat->pointer.<br/>wl_pointer?"}}
    HasTouch{{"seat->touch.<br/>wl_touch?"}}
    
    CreateKbd["wl_seat_get_keyboard()<br/>keyboard_handle_keymap()<br/>keyboard_handle_enter()<br/>keyboard_handle_key()"]
    DestroyKbd["wl_keyboard_destroy()<br/>Clean up XKB state"]
    
    CreatePtr["wl_seat_get_pointer()<br/>pointer_handle_enter()<br/>pointer_handle_motion()<br/>pointer_handle_button()"]
    DestroyPtr["wl_pointer_destroy()<br/>Clean up cursor state"]
    
    CreateTouch["wl_seat_get_touch()<br/>touch_handle_down()<br/>touch_handle_motion()<br/>touch_handle_up()"]
    DestroyTouch["wl_touch_destroy()<br/>Clean up touch points"]
    
    CapEvent --> CheckKbdCap
    CapEvent --> CheckPtrCap
    CapEvent --> CheckTouchCap
    
    CheckKbdCap -->|Yes| HasKbd
    CheckKbdCap -->|No| HasKbd
    HasKbd -->|No| CreateKbd
    HasKbd -->|Yes, but removed| DestroyKbd
    
    CheckPtrCap -->|Yes| HasPtr
    CheckPtrCap -->|No| HasPtr
    HasPtr -->|No| CreatePtr
    HasPtr -->|Yes, but removed| DestroyPtr
    
    CheckTouchCap -->|Yes| HasTouch
    CheckTouchCap -->|No| HasTouch
    HasTouch -->|No| CreateTouch
    HasTouch -->|Yes, but removed| DestroyTouch
```

Each device creation involves calling `wl_seat_get_*()`, adding listeners, and initializing state.

**Sources:** [src/video/wayland/SDL_waylandevents.c:2719-2916]()

### Seat Destruction

When a seat is removed or SDL shuts down, `Wayland_SeatDestroy()` is called to clean up all associated resources, including the `wl_seat` handle, keyboard, pointer, and touch interfaces.

**Sources:** [src/video/wayland/SDL_waylandevents.c:2969-3173]()

---

## Input Device Types

### Keyboard Device

The keyboard component manages keyboard input, key repeat, XKB keymap handling, and text input.

**Key Components:**
- `wl_keyboard`: Wayland keyboard object
- `xkb`: XKB context for keymap interpretation
- `repeat`: Key repeat state and timing
- `sdl_keymap`: SDL keymap per layout
- `focus`: Currently focused window

**Keyboard State Structure:**

| Field | Type | Purpose |
|-------|------|---------|
| `wl_keyboard` | `struct wl_keyboard*` | Wayland keyboard object |
| `timestamps` | `struct zwp_input_timestamps_v1*` | High-resolution timestamps |
| `focus` | `SDL_WindowData*` | Window with keyboard focus |
| `sdl_keymap` | `SDL_Keymap**` | Per-layout SDL keymaps |
| `repeat` | `SDL_WaylandKeyboardRepeat` | Key repeat state and timing |
| `xkb.keymap` | `struct xkb_keymap*` | XKB keymap |
| `xkb.state` | `struct xkb_state*` | XKB state tracker |
| `pressed_modifiers` | `SDL_Keymod` | Currently pressed modifiers |
| `locked_modifiers` | `SDL_Keymod` | Locked modifiers (Caps/Num) |

#### XKB Integration

SDL uses the XKB (X Keyboard Extension) library to interpret Wayland keyboard events.

**XKB Integration Flow**

```mermaid
graph TB
    Compositor["Wayland Compositor"]
    Keymap["keyboard.keymap event<br/>(fd, size)"]
    
    Parse["xkb_keymap_new_from_string()"]
    State["xkb_state_new(keymap)"]
    Compose["xkb_compose_table_new_from_locale()"]
    
    KeyEvent["keyboard.key event"]
    UpdateState["xkb_state_update_key()"]
    GetSym["xkb_state_key_get_one_sym()"]
    GetUTF8["xkb_state_key_get_utf8()"]
    
    SDL["SDL_SendKeyboardKey()"]
    
    Compositor --> Keymap
    Keymap --> Parse
    Parse --> State
    Parse --> Compose
    
    KeyEvent --> UpdateState
    UpdateState --> GetSym
    UpdateState --> GetUTF8
    
    GetSym --> SDL
    GetUTF8 --> SDL
```

The XKB state is synchronized with Wayland modifier events through `keyboard.modifiers` events.

**Sources:** [src/video/wayland/SDL_waylandevents_c.h:133-178](), [src/video/wayland/SDL_waylandevents.c:1968-2145]()

### Pointer Device

The pointer component manages mouse/pointer input, cursor state, relative/locked pointer modes, and pointer constraints.

#### Frame-Based Event Processing

Wayland uses a frame-based event model where multiple pointer events are batched together and processed atomically when a `pointer.frame` event arrives.

**Frame-Based Processing Flow**

```mermaid
sequenceDiagram
    participant Compositor
    participant WlPointer["wl_pointer"]
    participant Handlers["Event Handlers"]
    participant PendingFrame["pending_frame"]
    participant Dispatch["pointer_dispatch_*()"]
    participant SDL["SDL Event Queue"]
    
    Compositor->>WlPointer: pointer.motion
    WlPointer->>Handlers: pointer_handle_motion()
    Handlers->>PendingFrame: Store motion data
    
    Compositor->>WlPointer: pointer.button
    WlPointer->>Handlers: pointer_handle_button()
    Handlers->>PendingFrame: Store button data
    
    Compositor->>WlPointer: pointer.frame
    WlPointer->>Handlers: pointer_handle_frame()
    Handlers->>Dispatch: Process all pending events
    
    Dispatch->>SDL: SDL_SendMouseMotion()<br/>SDL_SendMouseButton()<br/>SDL_SendMouseWheel()
    Dispatch->>PendingFrame: Clear pending_frame
```

**Sources:** [src/video/wayland/SDL_waylandevents_c.h:180-247](), [src/video/wayland/SDL_waylandevents.c:779-801](), [src/video/wayland/SDL_waylandevents.c:1125-1146]()

### Touch Device

The touch component manages multi-touch input with a list of active touch points tracked in `seat->touch.points`.

**Touch Point Tracking:**

```mermaid
graph TB
    Down["touch.down event"]
    Motion["touch.motion event"]
    Up["touch.up event"]
    
    AddPoint["Wayland_SeatAddTouch()"]
    UpdatePoint["Wayland_SeatUpdateTouch()"]
    RemovePoint["Wayland_SeatRemoveTouch()"]
    
    PointList["wl_list points"]
    
    Down --> AddPoint
    Motion --> UpdatePoint
    Up --> RemovePoint
    
    AddPoint --> PointList
    UpdatePoint --> PointList
    RemovePoint --> PointList
```

**Sources:** [src/video/wayland/SDL_waylandevents_c.h:249-255](), [src/video/wayland/SDL_waylandevents.c:113-191]()

---

## Focus Management and Reference Counting

SDL tracks focus per input device type and uses reference counting to handle cases where multiple input devices from the same seat focus the same window.

### Window Focus Counters

Each `SDL_WindowData` maintains separate focus counters:

| Counter | Purpose |
|---------|---------|
| `keyboard_focus_count` | Number of keyboards focused on this window |
| `pointer_focus_count` | Number of pointers focused on this window |
| `active_touch_count` | Number of active touch points on this window |

**Sources:** [src/video/wayland/SDL_waylandwindow.h:144-147](), [src/video/wayland/SDL_waylandevents.c:805-825](), [src/video/wayland/SDL_waylandevents.c:861-890]()

---

## Timestamp Handling

Wayland provides timestamps in milliseconds, but SDL uses nanoseconds internally. SDL attempts to detect rollover and adjust these to a high-resolution base.

### Timestamp Architecture

```mermaid
graph TB
    WlEvent["Wayland Event<br/>(uint32_t ms)"]
    HiRes["zwp_input_timestamps_v1<br/>(uint64_t ns)"]
    
    MStoNS["Wayland_EventTimestampMSToNS()"]
    Rollover["Rollover Detection"]
    
    Adjust["Wayland_AdjustEventTimestampBase()"]
    Offset["Align with SDL_GetTicksNS()"]
    
    Final["Final SDL Timestamp"]
    
    WlEvent --> MStoNS
    MStoNS --> Rollover
    Rollover --> Adjust
    
    HiRes --> Adjust
    
    Adjust --> Offset
    Offset --> Final
```

**Sources:** [src/video/wayland/SDL_waylandevents.c:203-249](), [src/video/wayland/SDL_waylandevents.c:283-311]()

---

## Input Grab and Constraints

The Wayland pointer constraints protocol allows SDL to implement relative mouse mode and pointer confinement.

### Pointer Lock (Relative Mode)

When `SDL_SetRelativeMouseMode(true)` is called, SDL creates a `zwp_locked_pointer_v1` and a `zwp_relative_pointer_v1` to handle motion deltas.

**Sources:** [src/video/wayland/SDL_waylandmouse.c:1271-1344](), [src/video/wayland/SDL_waylandevents.c:1148-1258]()

### Pointer Confinement (Mouse Rect)

When `SDL_SetWindowMouseRect()` is called, SDL creates a `zwp_confined_pointer_v1` to restrict the cursor to a specific `wl_region`.

**Sources:** [src/video/wayland/SDL_waylandevents.c:1260-1369]()

---

## Implicit Grab Serial Tracking

Wayland requires a **serial** for operations like window activation or starting a drag-and-drop. This must come from an **implicit grab event** (key press, mouse button press, etc.).

**Serial Update Points**

```mermaid
graph TB
    KbdKey["Keyboard key down/up"]
    MouseBtn["Mouse button down"]
    TouchDown["Touch down"]
    TabletDown["Tablet tool down"]
    
    Update["Wayland_UpdateImplicitGrabSerial()"]
    Store["seat->last_implicit_grab_serial"]
    
    KbdKey --> Update
    MouseBtn --> Update
    TouchDown --> Update
    TabletDown --> Update
    
    Update --> Store
```

**Sources:** [src/video/wayland/SDL_waylandevents_c.h:130-131](), [src/video/wayland/SDL_waylandevents.c:3175-3180]()

---

## Multi-Seat Support

SDL fully supports multiple Wayland seats. All seats are stored in a linked list on the `SDL_VideoData` structure.

**Sources:** [src/video/wayland/SDL_waylandvideo.h:97-98](), [src/video/wayland/SDL_waylandevents.c:2969-2973]()

---

## Key Functions and Entry Points

| Function | Purpose | Location |
|----------|---------|----------|
| `Wayland_DisplayCreateSeat()` | Create a new seat when compositor advertises one | [src/video/wayland/SDL_waylandevents.c:2919-2967]() |
| `Wayland_SeatDestroy()` | Destroy a seat and clean up all resources | [src/video/wayland/SDL_waylandevents.c:2969-3173]() |
| `Wayland_SeatUpdatePointerGrab()` | Update pointer lock/confine state | [src/video/wayland/SDL_waylandevents.c:1371-1453]() |
| `Wayland_EventTimestampMSToNS()` | Convert millisecond timestamp to nanoseconds | [src/video/wayland/SDL_waylandevents.c:224-249]() |
| `Wayland_UpdateImplicitGrabSerial()` | Update the last implicit grab serial for a seat | [src/video/wayland/SDL_waylandevents.c:3175-3180]() |

**Sources:** [src/video/wayland/SDL_waylandevents_c.h:289-305]()

---

# Page: Windows Driver

# Windows Driver

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/core/windows/SDL_hid.c
- src/core/windows/SDL_hid.h
- src/core/windows/SDL_windows.c
- src/core/windows/SDL_windows.h
- src/video/windows/SDL_windowsevents.c
- src/video/windows/SDL_windowsevents.h
- src/video/windows/SDL_windowsrawinput.c
- src/video/windows/SDL_windowsrawinput.h
- src/video/windows/SDL_windowsvideo.c
- src/video/windows/SDL_windowsvideo.h
- src/video/windows/SDL_windowswindow.c
- src/video/windows/SDL_windowswindow.h

</details>



## Purpose and Scope

The Windows driver implements SDL3's platform abstraction layer for the Windows operating system (Windows Vista through Windows 11, including Xbox platforms). It provides window management, event processing, input handling, and display enumeration through the Win32 API. This document covers the driver architecture, window lifecycle, event system, raw input implementation, and DPI scaling support.

For details on specific subsystems, see:
- [Windows Message Processing](#6.2.1) — Detail `WIN_WindowProc`, `WM_*` message handling, event translation, and the message pump.
- [Windows Raw Input System](#6.2.2) — Explain the dedicated raw input thread, `RAWINPUT` processing, and high-precision input handling.
- [Windows DPI and Multi-Monitor Support](#6.2.3) — Cover DPI awareness modes, per-monitor scaling, and `WM_DPICHANGED` handling.

## Driver Registration and Architecture

### VideoBootStrap Structure

The Windows driver registers with SDL's video subsystem through the `VideoBootStrap` structure:

Title: Windows Video Driver Bootstrap
```mermaid
graph TB
    Bootstrap["VideoBootStrap<br/>WINDOWS_bootstrap<br/>[SDL_windowsvideo.c:451]"]
    CreateDevice["WIN_CreateDevice()<br/>[SDL_windowsvideo.c:233]"]
    VideoDevice["SDL_VideoDevice"]
    VideoData["SDL_VideoData<br/>(driver state)"]
    VideoInit["WIN_VideoInit()<br/>[SDL_windowsvideo.c:137]"]
    
    Bootstrap --> CreateDevice
    CreateDevice --> VideoDevice
    VideoDevice --> VideoData
    VideoDevice --> VideoInit
    
    VideoInit --> COMInit["WIN_CoInitialize()<br/>[SDL_windows.c:190]"]
    VideoInit --> DPIAware["WIN_InitDPIAwareness()"]
    VideoInit --> LoadDLLs["Load USER32/SHCORE/DWMAPI"]
```

Sources: [src/video/windows/SDL_windowsvideo.c:451-459](), [src/video/windows/SDL_windowsvideo.c:233-252](), [src/video/windows/SDL_windowsvideo.c:137-138](), [src/core/windows/SDL_windows.c:190-214]()

### Dynamic Library Loading

The driver loads Windows DLLs dynamically to access version-specific APIs and maintain compatibility across OS versions:

| DLL | Functions Loaded | Purpose |
|-----|-----------------|---------|
| `USER32.DLL` | `RegisterTouchWindow`, DPI functions, `GetPointerPenInfo` | Touch input, DPI awareness, pen input |
| `SHCORE.DLL` | `GetDpiForMonitor`, `SetProcessDpiAwareness` | Per-monitor DPI (Windows 8.1+) |
| `DWMAPI.DLL` | `DwmFlush`, `DwmEnableBlurBehindWindow` | Desktop Window Manager integration |
| `DXGI.DLL` | `CreateDXGIFactory` | Display adapter enumeration |
| `HID.DLL` | `SDL_HidD_GetProductString`, `SDL_HidP_GetCaps` | Device name retrieval and raw input |

Function pointers and state are managed within `SDL_VideoData`. The `WIN_LoadHIDDLL` function handles the reference-counted loading of the HID subsystem.

Sources: [src/video/windows/SDL_windowsvideo.c:256-319](), [src/core/windows/SDL_hid.c:38-70]()

### Core Data Structures

**SDL_VideoData** - Driver-wide state:
Tracks global states such as raw input buffers, DPI function pointers, and IME (Input Method Editor) state.

**SDL_WindowData** - Per-window state [src/video/windows/SDL_windowswindow.h:62-108]():

| Field | Type | Purpose |
|-------|------|---------|
| `hwnd` | `HWND` | Native window handle |
| `hdc` | `HDC` | Device context for rendering |
| `wndproc` | `WNDPROC` | Original window procedure (external windows) |
| `mouse_button_flags` | `WPARAM` | Cached mouse button state from wParam |
| `keyboard_hook` | `HHOOK` | Low-level keyboard hook for system key capture |
| `expected_resize` | `bool` | Suppresses redundant resize events |
| `focus_click_pending` | `Uint8` | Bitmask of activation clicks to ignore |

Sources: [src/video/windows/SDL_windowswindow.h:62-108]()

## Window Creation and Management

### Window Style Mapping

The `GetWindowStyle()` function [src/video/windows/SDL_windowswindow.c:79-129]() maps SDL flags to Win32 styles. It uses hints like `SDL_BORDERLESS_WINDOWED_STYLE` to refine the behavior of borderless windows.

| SDL Flag | Win32 Style | Description |
|----------|-------------|-------------|
| `SDL_WINDOW_FULLSCREEN` | `WS_POPUP \| WS_MINIMIZEBOX` | Fullscreen exclusive |
| `SDL_WINDOW_BORDERLESS` | `WS_POPUP \| WS_CAPTION \| WS_SYSMENU` | Borderless with taskbar interaction |
| Normal window | `WS_OVERLAPPED \| WS_CAPTION \| WS_SYSMENU \| WS_MINIMIZEBOX` | Standard window |
| `SDL_WINDOW_RESIZABLE` | `WS_THICKFRAME \| WS_MAXIMIZEBOX` | Resizable frame |

Sources: [src/video/windows/SDL_windowswindow.c:79-129]()

### Window Creation Flow

Title: SDL3 Windows Window Creation
```mermaid
sequenceDiagram
    participant SDL as "SDL Core"
    participant Create as "WIN_CreateWindow"
    participant Adjust as "WIN_AdjustWindowRectWithStyle"
    participant Win32 as "Win32 API"
    
    SDL->>Create: WIN_CreateWindow()
    Create->>Create: GetWindowStyle()
    Create->>Adjust: WIN_AdjustWindowRectWithStyle()
    Adjust->>Win32: AdjustWindowRectExForDpi()
    Win32-->>Adjust: Adjusted Rect
    
    Create->>Win32: CreateWindowEx()
    Win32-->>Create: HWND
    
    Create->>Win32: GetDC(hwnd)
    Create->>Win32: SetProp(hwnd, "SDL_WindowData", data)
    Create->>Win32: ShowWindow()
```

Sources: [src/video/windows/SDL_windowswindow.c:110-141](), [src/video/windows/SDL_windowswindow.c:172-255]()

## Event Processing System

### Message Loop Architecture

SDL pumps Windows messages via `WIN_PumpEvents` [src/video/windows/SDL_windowsevents.h:33](). This calls `PeekMessage` and `DispatchMessage`, which routes to `WIN_WindowProc`.

Title: Windows Event Routing
```mermaid
graph TB
    Pump["WIN_PumpEvents()<br/>[SDL_windowsevents.c:33]"]
    PollRaw["WIN_PollRawInput()<br/>[SDL_windowsevents.c:32]"]
    Peek["PeekMessage()"]
    Dispatch["DispatchMessage()"]
    Proc["WIN_WindowProc()<br/>[SDL_windowsevents.c:31]"]
    SDLEvent["SDL_SendWindowEvent() / SDL_SendKeyboardKey()"]

    Pump --> PollRaw
    Pump --> Peek
    Peek --> Dispatch
    Dispatch --> Proc
    Proc --> SDLEvent
```

Sources: [src/video/windows/SDL_windowsevents.h:31-33]()

### Event Timestamp Conversion

The `WIN_GetEventTimestamp()` function [src/video/windows/SDL_windowsevents.c:157-187]() converts Windows 32-bit millisecond timestamps (`message_tick`) to SDL's 64-bit nanosecond timeline, handling wrapping and maintaining monotonicity.

Sources: [src/video/windows/SDL_windowsevents.c:157-187]()

## Input Systems

### Raw Input

SDL uses a dedicated thread `WIN_RawInputThread` [src/video/windows/SDL_windowsrawinput.c:148-198]() to handle high-precision mouse and keyboard input. This thread uses a hidden message-only window created via `CreateWindowEx(..., HWND_MESSAGE, ...)` to receive `WM_INPUT` messages.

For details, see [Windows Raw Input System](#6.2.2).

Sources: [src/video/windows/SDL_windowsrawinput.c:148-198]()

### Keyboard Scancode Translation

Hardware scancodes from Windows messages are translated using `WindowsScanCodeToSDLScanCode` [src/video/windows/SDL_windowsevents.c:199-241](), which handles extended keys (`KF_EXTENDED`) and special cases like the Pause key.

Sources: [src/video/windows/SDL_windowsevents.c:199-241]()

## Platform Integration

### Device Hotplug Detection

Hotplug detection for keyboards and mice is handled by a background thread `DeviceHotplugThread` [src/core/windows/SDL_hid.c:187-203](). It uses the Configuration Manager API (`CM_Register_Notification`) to receive device arrival and removal notifications (`CM_NOTIFY_ACTION_DEVICEINTERFACEARRIVAL`).

Sources: [src/core/windows/SDL_hid.c:187-203](), [src/core/windows/SDL_hid.c:205-210]()

### External Window Support

SDL can wrap externally-created `HWND` handles. During this process, it stores the original window procedure in `SDL_WindowData.wndproc` [src/video/windows/SDL_windowswindow.h:72]() and subclasses the window with `WIN_WindowProc` to ensure SDL's event translation logic is applied.

Sources: [src/video/windows/SDL_windowswindow.h:72](), [src/video/windows/SDL_windowsevents.h:31]()

---

# Page: Windows Message Processing

# Windows Message Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/core/windows/SDL_hid.c
- src/core/windows/SDL_hid.h
- src/video/windows/SDL_windowsevents.c
- src/video/windows/SDL_windowsevents.h
- src/video/windows/SDL_windowsrawinput.c
- src/video/windows/SDL_windowsrawinput.h
- src/video/windows/SDL_windowsvideo.c
- src/video/windows/SDL_windowsvideo.h
- src/video/windows/SDL_windowswindow.c
- src/video/windows/SDL_windowswindow.h

</details>



## Purpose and Scope

This page documents how SDL3's Windows video backend translates Win32 window messages into SDL events. The central subject is `WIN_WindowProc` in [src/video/windows/SDL_windowsevents.c](), which is registered as the `WNDPROC` for all SDL-managed windows. Supporting topics include the message pump, timestamp conversion, input source detection, focus handling, and the raw input integration.

For the raw input subsystem (WM_INPUT / `GetRawInputBuffer`), see [6.2.2]().  
For DPI awareness and WM_DPICHANGED handling, see [6.2.3]().  
For the overall Windows driver architecture, see [6.2]().

---

## High-Level Flow

Every window created by SDL on Windows registers `WIN_WindowProc` as its window procedure. Windows delivers messages to this function via two paths:

1.  **Message pump path**: `WIN_PumpEvents` calls `PeekMessage`/`DispatchMessage`, which invokes `WIN_WindowProc` for each queued message [src/video/windows/SDL_windowsevents.c:2436-2508]().
2.  **Direct synchronous path**: Some Win32 API calls (e.g., `SetWindowPos`, `ShowWindow`) trigger immediate `SendMessage` calls that bypass the queue.

**Diagram: Message Processing Architecture**

```mermaid
flowchart TD
    OSQueue["Windows Message Queue\n(per-thread)"]
    Pump["WIN_PumpEvents"]
    SetMsgTick["WIN_SetMessageTick\n(message_tick = msg.time)"]
    Proc["WIN_WindowProc\n(hwnd, msg, wParam, lParam)"]
    RawThread["WIN_RawInputThread\n(dedicated thread)"]
    RawBuffer["GetRawInputBuffer"]
    RawMouse["WIN_HandleRawMouseInput"]
    RawKB["WIN_HandleRawKeyboardInput"]
    SDLQueue["SDL_PushEvent\n(SDL Event Queue)"]

    OSQueue --> Pump
    Pump --> SetMsgTick
    SetMsgTick --> Proc
    Proc -->|"SDL_SendMouseMotion\nSDL_SendMouseButton\nSDL_SendWindowEvent"| SDLQueue
    
    RawThread --> RawBuffer
    RawBuffer -->|"RIM_TYPEMOUSE"| RawMouse
    RawBuffer -->|"RIM_TYPEKEYBOARD"| RawKB
    RawMouse --> SDLQueue
    RawKB --> SDLQueue
    
    Pump -.->|"called after message loop"| RawBuffer
```

Sources: [src/video/windows/SDL_windowsevents.c:2436-2508](), [src/video/windows/SDL_windowsevents.c:152-156](), [src/video/windows/SDL_windowsevents.c:1093-1100](), [src/video/windows/SDL_windowsrawinput.c:148-200]()

---

## Key Data Structures

Two structs carry all per-window and per-session state needed during message processing.

### `SDL_WindowData`

Defined in [src/video/windows/SDL_windowswindow.h:62-108](), this struct is attached to every `SDL_Window` and is retrieved inside `WIN_WindowProc` by calling `WIN_GetWindowDataFromHWND`.

| Field | Type | Purpose |
| :--- | :--- | :--- |
| `hwnd` | `HWND` | Win32 window handle [src/video/windows/SDL_windowswindow.h:65]() |
| `hdc` | `HDC` | Device context [src/video/windows/SDL_windowswindow.h:67]() |
| `wndproc` | `WNDPROC` | Saved original wndproc for external windows [src/video/windows/SDL_windowswindow.h:72]() |
| `keyboard_hook` | `HHOOK` | Low-level keyboard hook handle [src/video/windows/SDL_windowswindow.h:73]() |
| `mouse_button_flags` | `WPARAM` | Last known mouse button state [src/video/windows/SDL_windowswindow.h:74]() |
| `last_pointer_update` | `LPARAM` | Used to deduplicate pointer events [src/video/windows/SDL_windowswindow.h:75]() |
| `focus_click_pending` | `Uint8` | Bitmask of buttons to suppress during focus gain [src/video/windows/SDL_windowswindow.h:81]() |
| `in_window_deactivation` | `bool` | Prevents re-entrant focus processing [src/video/windows/SDL_windowswindow.h:85]() |
| `in_modal_loop` | `int` | Depth counter for modal resize/move loops [src/video/windows/SDL_windowswindow.h:89]() |
| `hint_erase_background_mode` | `SDL_WindowEraseBackgroundMode` | Controls WM_ERASEBKGND behavior [src/video/windows/SDL_windowswindow.h:98]() |
| `mouse_tracked` | `bool` | Whether `TrackMouseEvent` is active [src/video/windows/SDL_windowswindow.h:95]() |

### `SDL_VideoData`

Defined in [src/video/windows/SDL_windowsvideo.h:515-665](), this struct holds global driver state including raw input buffers, IME state, and dynamically loaded API function pointers.

Sources: [src/video/windows/SDL_windowswindow.h:62-108](), [src/video/windows/SDL_windowsvideo.h:515-665]()

---

## WIN_WindowProc

`WIN_WindowProc` is the `WNDPROC` callback implemented in [src/video/windows/SDL_windowsevents.c:1093](). It is registered during window creation in `WIN_CreateWindow` [src/video/windows/SDL_windowswindow.c:575]().

The function begins by retrieving the associated `SDL_WindowData` using `WIN_GetWindowDataFromHWND(hwnd)` [src/video/windows/SDL_windowsevents.c:1100](). If the data is not found, the message is forwarded to `DefWindowProc`.

**Diagram: WIN_WindowProc Message Categories**

```mermaid
flowchart TD
    WP["WIN_WindowProc\n(hwnd, msg, wParam, lParam)"]
    GetData["WIN_GetWindowDataFromHWND(hwnd)"]
    
    WP --> GetData
    GetData -->|"data == NULL"| DefWin["DefWindowProc"]
    GetData -->|"data found"| Switch["switch(msg)"]
    
    Switch --> KB["Keyboard Messages\nWM_KEYDOWN, WM_KEYUP\nWM_SYSKEYDOWN, WM_SYSKEYUP\nWM_CHAR, WM_UNICHAR"]
    Switch --> Mouse["Mouse Messages\nWM_MOUSEMOVE\nWM_LBUTTONDOWN/UP\nWM_RBUTTONDOWN/UP\nWM_MBUTTONDOWN/UP\nWM_XBUTTONDOWN/UP\nWM_MOUSEWHEEL\nWM_MOUSEHWHEEL\nWM_MOUSELEAVE"]
    Switch --> Touch["Touch & Pen\nWM_TOUCH\nWM_POINTERDOWN\nWM_POINTERUP\nWM_POINTERUPDATE\nWM_POINTERENTER\nWM_POINTERLEAVE"]
    Switch --> WinState["Window State\nWM_SIZE, WM_MOVE\nWM_ACTIVATE\nWM_SETFOCUS, WM_KILLFOCUS\nWM_SHOWWINDOW\nWM_CLOSE, WM_DESTROY\nWM_ENTERSIZEMOVE\nWM_EXITSIZEMOVE"]
    Switch --> Sys["System\nWM_SYSCOMMAND\nWM_ERASEBKGND\nWM_NCCALCSIZE\nWM_DPICHANGED\nWM_DROPFILES\nWM_DEVICECHANGE\nWM_GETMINMAXINFO"]
```

Sources: [src/video/windows/SDL_windowsevents.c:1093-2350](), [src/video/windows/SDL_windowswindow.c:575]()

---

## Message Categories

### Keyboard Messages

#### WM_KEYDOWN / WM_KEYUP / WM_SYSKEYDOWN / WM_SYSKEYUP

These messages are translated to SDL scancodes by `WindowsScanCodeToSDLScanCode` [src/video/windows/SDL_windowsevents.c:199-241]().

1.  **Scan Code Extraction**: Extracts scan code from `lParam` bits 16-23 [src/video/windows/SDL_windowsevents.c:204]().
2.  **Extended Flags**: Handles `KF_EXTENDED` (bit 24) to identify extended keys like Right Alt or Right Control [src/video/windows/SDL_windowsevents.c:213-215]().
3.  **Multimedia Keys**: For keys without scan codes, uses `MapVirtualKey` with `MAPVK_VK_TO_VSC_EX` [src/video/windows/SDL_windowsevents.c:225]().
4.  **Table Lookup**: Maps the resulting Windows scan code to `SDL_Scancode` via `windows_scancode_table` [src/video/windows/SDL_windowsevents.c:237]().

#### WM_CHAR / WM_UNICHAR

These messages deliver Unicode text. SDL accumulates surrogate pairs using `data->high_surrogate` [src/video/windows/SDL_windowsevents.c:1525-1560]() before sending text to `SDL_SendKeyboardText`.

Sources: [src/video/windows/SDL_windowsevents.c:199-241](), [src/video/windows/SDL_windowsevents.c:1475-1570]()

### Mouse Messages

#### WM_MOUSEMOVE

Extracts cursor position from `lParam` using `GET_X_LPARAM` and `GET_Y_LPARAM` [src/video/windows/SDL_windowsevents.c:1644-1645]().

1.  **Source Detection**: Uses `GetMouseMessageSource` to distinguish between physical mouse, touch, and pen [src/video/windows/SDL_windowsevents.c:431-446]().
2.  **Reconciliation**: Calls `WIN_CheckWParamMouseButtons` to ensure SDL's internal button state matches the Win32 `wParam` bitmask [src/video/windows/SDL_windowsevents.c:1658]().
3.  **Tracking**: If the mouse isn't tracked, calls `TrackMouseEvent` to ensure a `WM_MOUSELEAVE` is generated [src/video/windows/SDL_windowsevents.c:1673-1681]().

#### WM_MOUSEWHEEL / WM_MOUSEHWHEEL

Wheel deltas are extracted from `HIWORD(wParam)` and normalized by `WHEEL_DELTA` [src/video/windows/SDL_windowsevents.c:1861-1891]().

Sources: [src/video/windows/SDL_windowsevents.c:1644-1900](), [src/video/windows/SDL_windowsevents.c:431-446](), [src/video/windows/SDL_windowsevents.c:272-286]()

---

## Window State and Focus

### Focus Handling (WIN_UpdateFocus)

`WIN_UpdateFocus` [src/video/windows/SDL_windowsevents.c:324-394]() is called from `WM_ACTIVATE` [src/video/windows/SDL_windowsevents.c:2103]().

*   **Focus Gain**: Sets keyboard focus, updates clip cursor [src/video/windows/SDL_windowsevents.c:358-369](), and synchronizes modifier keys like Caps Lock using `GetKeyState` [src/video/windows/SDL_windowsevents.c:375-377]().
*   **Focus Loss**: Releases keyboard focus and unclips the cursor [src/video/windows/SDL_windowsevents.c:381-393]().

### Modal Loops

Windows enters a modal loop during window dragging or resizing. `WM_ENTERSIZEMOVE` [src/video/windows/SDL_windowsevents.c:1294]() increments `data->in_modal_loop`, which suppresses certain event processing until `WM_EXITSIZEMOVE` [src/video/windows/SDL_windowsevents.c:1302]() is received.

Sources: [src/video/windows/SDL_windowsevents.c:324-394](), [src/video/windows/SDL_windowsevents.c:1294-1319]()

---

## Timestamp Conversion

SDL converts the 32-bit millisecond timestamp from `GetMessageTime()` into a 64-bit nanosecond timestamp using `WIN_GetEventTimestamp` [src/video/windows/SDL_windowsevents.c:157-187]().

1.  **Initial Offset**: On the first message, it calculates `timestamp_offset = now_ns - message_tick_ns` [src/video/windows/SDL_windowsevents.c:173]().
2.  **Wrap Handling**: It detects when the 32-bit Windows tick wraps around (~49 days) and adjusts the offset by `0x100000000` milliseconds [src/video/windows/SDL_windowsevents.c:175-179]().

Sources: [src/video/windows/SDL_windowsevents.c:157-187]()

---

## Message Pump

### WIN_PumpEvents

The main entry point for event processing is `WIN_PumpEvents` [src/video/windows/SDL_windowsevents.c:2436-2508]().

1.  **Enable Check**: Respects `g_WindowsEnableMessageLoop` hint [src/video/windows/SDL_windowsevents.c:2443]().
2.  **Message Loop**: Calls `PeekMessage`, `TranslateMessage`, and `DispatchMessage` [src/video/windows/SDL_windowsevents.c:2448-2498]().
3.  **Raw Input**: After the loop, calls `WIN_PollRawInput` if enabled [src/video/windows/SDL_windowsevents.c:2502-2505]().

Sources: [src/video/windows/SDL_windowsevents.c:2436-2508](), [src/video/windows/SDL_windowsvideo.c:141-176]()

---

# Page: Windows Raw Input System

# Windows Raw Input System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/core/windows/SDL_hid.c
- src/core/windows/SDL_hid.h
- src/video/windows/SDL_windowsevents.c
- src/video/windows/SDL_windowsevents.h
- src/video/windows/SDL_windowsrawinput.c
- src/video/windows/SDL_windowsrawinput.h
- src/video/windows/SDL_windowsvideo.c
- src/video/windows/SDL_windowsvideo.h
- src/video/windows/SDL_windowswindow.c
- src/video/windows/SDL_windowswindow.h

</details>



## Purpose and Scope

This document describes SDL's Windows Raw Input system, which provides high-frequency, low-latency input processing through a dedicated thread using the Win32 Raw Input API. This system handles mouse and keyboard input independently from the standard Windows message pump, enabling high-precision input and multi-device tracking.

For general Windows event processing and the message loop, see Windows Message Processing. For higher-level input handling and event generation, see Input Systems.

---

## Overview

The Windows Raw Input system is an optional input path that bypasses the standard Windows message queue to receive input events directly from HID devices. This provides several benefits:

- **Lower Latency**: Events are processed on a dedicated high-priority thread.
- **Higher Frequency**: Polling can occur more frequently than the window message loop (supporting 8kHz+ mice).
- **Consistent Timing**: Better timestamp accuracy through dedicated polling and interpolation.
- **Raw Data Access**: Access to unprocessed relative mouse motion without Windows pointer acceleration curves.

The system is enabled via SDL hints and operates independently for mouse and keyboard input.

**Sources**: [src/video/windows/SDL_windowsrawinput.c:35-40](), [src/video/windows/SDL_windowsvideo.c:145-172]()

---

## System Architecture

The diagram below shows the flow from hint configuration to the dedicated thread and eventual event dispatching.

### Input Flow and Entity Mapping

```mermaid
graph TB
    subgraph "Application Layer"
        App["SDL Application"]
        Hints["SDL Hints<br/>SDL_HINT_WINDOWS_RAW_KEYBOARD<br/>SDL_HINT_WINDOWS_RAW_MOUSE"]
    end
    
    subgraph "SDL Video Device (SDL_windowsvideo.c)"
        VideoData["SDL_VideoData (internal)"]
        HintCallbacks["Hint Callbacks<br/>UpdateWindowsRawKeyboard<br/>UpdateWindowsRawMouseNoLegacy"]
    end
    
    subgraph "Raw Input Thread (SDL_windowsrawinput.c)"
        ThreadData["RawInputThreadData<br/>flags, ready_event, signal_event"]
        RawInputThread["WIN_RawInputThread<br/>THREAD_PRIORITY_TIME_CRITICAL"]
        MessageWindow["Message-Only Window<br/>HWND_MESSAGE"]
        DeviceReg["RegisterRawInputDevices"]
    end
    
    subgraph "Input Processing (SDL_windowsevents.c)"
        PollRawInput["WIN_PollRawInput<br/>GetRawInputBuffer"]
        HandleMouse["WIN_HandleRawMouseInput<br/>RAWMOUSE processing"]
        HandleKeyboard["WIN_HandleRawKeyboardInput<br/>RAWKEYBOARD processing"]
    end
    
    subgraph "Event System"
        SendMouse["SDL_SendMouseMotion<br/>SDL_SendMouseButton"]
        SendKeyboard["SDL_SendKeyboardKey"]
    end
    
    App --> Hints
    Hints --> HintCallbacks
    HintCallbacks --> VideoData
    VideoData --> ThreadData
    ThreadData --> RawInputThread
    RawInputThread --> MessageWindow
    RawInputThread --> DeviceReg
    RawInputThread --> PollRawInput
    PollRawInput --> HandleMouse
    PollRawInput --> HandleKeyboard
    HandleMouse --> SendMouse
    HandleKeyboard --> SendKeyboard
```

**Sources**: [src/video/windows/SDL_windowsrawinput.c:41-50](), [src/video/windows/SDL_windowsrawinput.c:148-172](), [src/video/windows/SDL_windowsevents.c:12228-12318]()

---

## Thread Architecture

The raw input system runs on a dedicated thread named `SDLRawInput`. This thread is created when raw input is enabled and runs at `THREAD_PRIORITY_TIME_CRITICAL` to minimize input latency.

### Thread Lifecycle

The thread uses `MsgWaitForMultipleObjects` to sleep efficiently while waiting for either system messages (`QS_RAWINPUT`) or a signal to update configuration or quit.

```mermaid
stateDiagram-v2
    [*] --> Initializing: WIN_SetRawInputEnabled
    Initializing --> CreateWindow: CreateWindowEx(HWND_MESSAGE)
    CreateWindow --> Register: RegisterRawInputDevices
    Register --> Running: SetEvent(ready_event)
    Running --> Iterate: IterateRawInputThread
    Iterate --> Wait: MsgWaitForMultipleObjects
    Wait --> Poll: WIN_PollRawInput (on QS_RAWINPUT)
    Wait --> Update: UpdateRawInputDeviceFlags (on signal_event)
    Update --> Iterate
    Poll --> Iterate
    Iterate --> Cleanup: done flag set
    Cleanup --> [*]
```

**Key Data Structure**: `RawInputThreadData` in `SDL_windowsrawinput.c` manages the lifecycle and synchronization.

| Field | Type | Purpose |
|-------|------|---------|
| `done` | `bool` | Signals thread to exit. |
| `flags` | `SDL_AtomicU32` | Atomic storage for `ENABLE_RAW_MOUSE_INPUT`, `ENABLE_RAW_KEYBOARD_INPUT`, etc. |
| `ready_event` | `HANDLE` | Signaled when the thread has finished initialization. |
| `signal_event` | `HANDLE` | Signaled by the main thread to wake the raw input thread for flag updates. |
| `thread` | `HANDLE` | The Win32 thread handle. |

**Sources**: [src/video/windows/SDL_windowsrawinput.c:41-85](), [src/video/windows/SDL_windowsrawinput.c:148-172]()

---

## Device Registration

Raw input devices are registered using the `RegisterRawInputDevices` API within `UpdateRawInputDeviceFlags`. SDL targets the "Generic Desktop" usage page (`USB_USAGEPAGE_GENERIC_DESKTOP`).

### Registration Configuration

| Device Type | Usage | Flags Used |
|-------------|-------|------------|
| **Mouse** | `USB_USAGE_GENERIC_MOUSE` | `RIDEV_NOLEGACY` (if requested), `RIDEV_REMOVE` |
| **Keyboard** | `USB_USAGE_GENERIC_KEYBOARD` | `RIDEV_NOHOTKEYS`, `RIDEV_INPUTSINK`, `RIDEV_REMOVE` |

When `RIDEV_INPUTSINK` is used, the application receives keyboard input even when the window does not have focus.

**Sources**: [src/video/windows/SDL_windowsrawinput.c:87-146]()

---

## Input Polling and Buffer Processing

`WIN_PollRawInput` (defined in `SDL_windowsevents.c`) is the core function responsible for draining the system's raw input buffer.

### Buffer Management

The system maintains a dynamic buffer to store `RAWINPUT` structures.
- **Initial Size**: Managed by `SDL_VideoData->rawinput_size`.
- **Expansion**: If `GetRawInputBuffer` returns `ERROR_INSUFFICIENT_BUFFER`, the buffer grows by `RAWINPUT_BUFFER_SIZE_INCREMENT`.
- **WOW64 Adjustment**: On 64-bit Windows, 32-bit processes must account for an 8-byte padding in `RAWINPUTHEADER` when using `NEXTRAWINPUTBLOCK`.

**Sources**: [src/video/windows/SDL_windowsevents.c:144-146](), [src/video/windows/SDL_windowsevents.c:12228-12265]()

### Timestamp Interpolation

To maintain smooth motion for high-polling-rate devices, SDL interpolates timestamps across a batch of raw input packets.

```mermaid
graph TD
    StartPoll["Start Poll (poll_start)"]
    GetBuffer["GetRawInputBuffer"]
    CountEvents["Count mouse events in batch"]
    CalcDelta["Delta = poll_finish - poll_start"]
    Loop["For each event"]
    Interpolate["Time = poll_finish - (Delta * (Total - Current) / Total)"]
    Send["SDL_SendMouseMotion(Time, ...)"]
    
    StartPoll --> GetBuffer
    GetBuffer --> CountEvents
    CountEvents --> CalcDelta
    CalcDelta --> Loop
    Loop --> Interpolate
    Interpolate --> Send
    Send --> Loop
```

**Sources**: [src/video/windows/SDL_windowsevents.c:12267-12310]()

---

## Input Handling

### Mouse Input (`WIN_HandleRawMouseInput`)

Processes the `RAWMOUSE` structure.
- **Relative Motion**: Uses `lLastX` and `lLastY`.
- **Absolute Motion**: Handles `MOUSE_MOVE_ABSOLUTE` by scaling coordinates.
- **Buttons**: Maps `RI_MOUSE_*_BUTTON_*` flags to SDL buttons.
- **Wheel**: Processes `RI_MOUSE_WHEEL` and `RI_MOUSE_HWHEEL` data.
- **RDP Support**: Includes logic to handle the "Wobble Cursor" and motion filtering required for Remote Desktop sessions.

**Sources**: [src/video/windows/SDL_windowsevents.c:11985-12158]()

### Keyboard Input (`WIN_HandleRawKeyboardInput`)

Processes the `RAWKEYBOARD` structure.
- **Scancode Mapping**: Uses `MakeCode` and `Flags` (specifically `RI_KEY_E0` and `RI_KEY_E1`) to look up the `SDL_Scancode` in `windows_scancode_table`.
- **Key State**: Distinguishes between `RI_KEY_MAKE` (Down) and `RI_KEY_BREAK` (Up).
- **Prefixes**: Handles complex sequences like the `Pause` key (which generates an `E1` prefix).

**Sources**: [src/video/windows/SDL_windowsevents.c:12160-12226]()

---

## Configuration and Hints

The system behavior is modified via SDL Hints, which are processed in `SDL_windowsvideo.c`.

| Hint | Internal Function | Purpose |
|------|-------------------|---------|
| `SDL_HINT_WINDOWS_RAW_KEYBOARD` | `UpdateWindowsRawKeyboard` | Enables/disables raw keyboard processing. |
| `SDL_HINT_WINDOWS_RAW_KEYBOARD_NOHOTKEYS` | `UpdateWindowsRawKeyboardNoHotkeys` | Sets `RIDEV_NOHOTKEYS` flag. |
| `SDL_HINT_WINDOWS_RAW_KEYBOARD_INPUTSINK` | `UpdateWindowsRawKeyboardInputsink` | Sets `RIDEV_INPUTSINK` flag. |
| `SDL_HINT_WINDOWS_RAW_MOUSE_NO_LEGACY` | `UpdateWindowsRawMouseNoLegacy` | Sets `RIDEV_NOLEGACY` flag for mouse. |

**Sources**: [src/video/windows/SDL_windowsvideo.c:145-171]()

---

# Page: Windows DPI and Multi-Monitor Support

# Windows DPI and Multi-Monitor Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/core/windows/SDL_hid.c
- src/core/windows/SDL_hid.h
- src/video/cocoa/SDL_cocoametalview.m
- src/video/cocoa/SDL_cocoamodes.m
- src/video/uikit/SDL_uikitevents.m
- src/video/uikit/SDL_uikitmetalview.m
- src/video/uikit/SDL_uikitmodes.m
- src/video/uikit/SDL_uikitvideo.m
- src/video/uikit/SDL_uikitviewcontroller.h
- src/video/uikit/SDL_uikitviewcontroller.m
- src/video/uikit/SDL_uikitwindow.h
- src/video/uikit/SDL_uikitwindow.m
- src/video/windows/SDL_windowsevents.c
- src/video/windows/SDL_windowsevents.h
- src/video/windows/SDL_windowsmodes.c
- src/video/windows/SDL_windowsrawinput.c
- src/video/windows/SDL_windowsrawinput.h
- src/video/windows/SDL_windowsvideo.c
- src/video/windows/SDL_windowsvideo.h
- src/video/windows/SDL_windowswindow.c
- src/video/windows/SDL_windowswindow.h

</details>



This page documents SDL's per-monitor DPI awareness system on Windows, including how DPI awareness is declared, how DPI-dependent window frame sizes are computed, how `WM_DPICHANGED` is handled, and how multi-monitor display enumeration works via Win32 and DXGI APIs.

For the Win32 message loop and how `WM_DPICHANGED` is dispatched through `WIN_WindowProc`, see [6.2.1](). For how SDL_Renderer backends use the display geometry produced here, see [3.1]().

---

## DPI Awareness Modes

SDL must declare its process DPI awareness before creating any windows. `WIN_InitDPIAwareness()` in [src/video/windows/SDL_windowsvideo.c:571-584]() reads the `SDL_WINDOWS_DPI_AWARENESS` hint and delegates to the appropriate declaration function.

| Hint value | Function | Win32 context constant |
|---|---|---|
| `permonitorv2` *(default)* | `WIN_DeclareDPIAwarePerMonitorV2` | `DPI_AWARENESS_CONTEXT_PER_MONITOR_AWARE_V2` |
| `permonitor` | `WIN_DeclareDPIAwarePerMonitor` | `DPI_AWARENESS_CONTEXT_PER_MONITOR_AWARE` |
| `system` | `WIN_DeclareDPIAwareSystem` | `DPI_AWARENESS_CONTEXT_SYSTEM_AWARE` |
| `unaware` | `WIN_DeclareDPIAwareUnaware` | `DPI_AWARENESS_CONTEXT_UNAWARE` |

Each function has OS version fallbacks:

- `SetProcessDpiAwarenessContext` — Windows 10 1607+ (preferred path) [src/video/windows/SDL_windowsvideo.c:461-464]().
- `SetProcessDpiAwareness` from `SHCORE.DLL` — Windows 8.1 fallback [src/video/windows/SDL_windowsvideo.c:486-489]().
- `SetProcessDPIAware` from `USER32.DLL` — Windows Vista fallback [src/video/windows/SDL_windowsvideo.c:492-494]().

Per-monitor V2 is the default because it enables automatic non-client area (title bar, borders) DPI scaling and per-window DPI queries, which V1 lacks. A code comment in `WIN_DeclareDPIAwarePerMonitorV2` notes that `SetThreadDpiAwarenessContext` is explicitly avoided here because it does not correctly affect OpenGL rendering [src/video/windows/SDL_windowsvideo.c:466-473]().

**Sources:** [src/video/windows/SDL_windowsvideo.c:454-584]()

---

## Dynamic API Loading

Because DPI-related APIs span multiple Windows versions, SDL dynamically loads all function pointers at device creation in `WIN_CreateDevice()` and stores them in `SDL_VideoData`.

**DPI function pointer loading — `WIN_CreateDevice()`**

```mermaid
flowchart TD
    WCD["WIN_CreateDevice()"]
    WCD --> U32["SDL_LoadObject(\"USER32.DLL\")"]
    WCD --> SHC["SDL_LoadObject(\"SHCORE.DLL\")"]
    WCD --> DXG["SDL_LoadObject(\"DXGI.DLL\")"]

    U32 --> A1["SDL_VideoData.SetProcessDpiAwarenessContext"]
    U32 --> A2["SDL_VideoData.SetThreadDpiAwarenessContext"]
    U32 --> A3["SDL_VideoData.GetThreadDpiAwarenessContext"]
    U32 --> A4["SDL_VideoData.GetAwarenessFromDpiAwarenessContext"]
    U32 --> A5["SDL_VideoData.AdjustWindowRectExForDpi"]
    U32 --> A6["SDL_VideoData.GetDpiForWindow"]
    U32 --> A7["SDL_VideoData.EnableNonClientDpiScaling"]
    U32 --> A8["SDL_VideoData.GetDisplayConfigBufferSizes"]
    U32 --> A9["SDL_VideoData.QueryDisplayConfig"]
    U32 --> A10["SDL_VideoData.DisplayConfigGetDeviceInfo"]
    SHC --> B1["SDL_VideoData.GetDpiForMonitor"]
    SHC --> B2["SDL_VideoData.SetProcessDpiAwareness"]
    DXG --> C1["SDL_VideoData.pDXGIFactory (IDXGIFactory*)"]
```

Any function pointer that fails to load is left `NULL`. All call sites check for `NULL` before calling [src/video/windows/SDL_windowsvideo.c:248-312]().

**Sources:** [src/video/windows/SDL_windowsvideo.c:248-312](), [src/video/windows/SDL_windowsvideo.h:515-640]()

---

## Per-Monitor V2 Awareness Check

`WIN_IsPerMonitorV2DPIAware()` is called throughout the window and display code to switch between DPI-aware and legacy code paths. It uses `GetThreadDpiAwarenessContext()` and `AreDpiAwarenessContextsEqual()` to compare the active context against `DPI_AWARENESS_CONTEXT_PER_MONITOR_AWARE_V2` [src/video/windows/SDL_windowsvideo.c:546-568]().

The `HIGHDPI_DEBUG` preprocessor macro enables verbose logging for all DPI-related paths [src/video/windows/SDL_windowsvideo.c:134](), [src/video/windows/SDL_windowsevents.c:62](), [src/video/windows/SDL_windowswindow.c:59]().

**Sources:** [src/video/windows/SDL_windowsvideo.c:546-568]()

---

## DPI-Aware Window Frame Calculations

Under per-monitor V2, the border and title bar are sized relative to the window's current DPI, not the system DPI. This means `AdjustWindowRectEx` gives incorrect frame sizes; `AdjustWindowRectExForDpi` must be used instead.

Two functions in [src/video/windows/SDL_windowswindow.c]() handle this:

**`WIN_AdjustWindowRectWithStyle()`** [src/video/windows/SDL_windowswindow.c:172-255]()

Takes an `SDL_Window` and its desired client-area dimensions and returns the full outer window rect (including frame) in Windows screen coordinates. It uses `SDL_VideoData->AdjustWindowRectExForDpi` if available [src/video/windows/SDL_windowswindow.c:215-217]().

**`WIN_AdjustWindowRectForHWND()`** [src/video/windows/SDL_windowswindow.c:274-307]()

Same logic but accepts a raw `HWND`. Used when adjusting an external window whose `SDL_Window` wrapper may not exist yet.

**Window rect computation flow**

```mermaid
flowchart TD
    A["WIN_AdjustWindowRectWithStyle() or WIN_AdjustWindowRectForHWND()"]
    A --> B{"WIN_IsPerMonitorV2DPIAware?"}
    B -- "yes" --> C["GetDpiForWindow(hwnd)"]
    C --> D["SDL_VideoData.AdjustWindowRectExForDpi(rect, style, menu, styleEx, dpi)"]
    B -- "no" --> E["AdjustWindowRectEx(rect, style, menu, styleEx)"]
    D --> F["SetWindowPos(hwnd, ...)"]
    E --> F
```

**Sources:** [src/video/windows/SDL_windowswindow.c:172-307]()

---

## WM_DPICHANGED Handling

`WM_DPICHANGED` (defined as `0x02E0` in [src/video/windows/SDL_windowsevents.c:115-117]()) is sent by Windows when a window moves to a monitor with a different DPI. SDL handles it in `WIN_WindowProc` in [src/video/windows/SDL_windowsevents.c]().

The message parameters are:

| Parameter | Content |
|---|---|
| `WPARAM` low word | New X DPI |
| `WPARAM` high word | New Y DPI (always equals X on modern Windows) |
| `LPARAM` | Pointer to `RECT` — suggested window position and size at the new DPI |

SDL uses the suggested `RECT` from `LPARAM` to reposition the window without user-visible flicker. It then fires `SDL_EVENT_WINDOW_DISPLAY_SCALE_CHANGED` so applications can re-query the content scale via `SDL_GetDisplayContentScale`.

`WM_GETDPISCALEDSIZE` (`0x02E4`) is also defined [src/video/windows/SDL_windowsevents.c:118-120](); Windows sends this before `WM_DPICHANGED` to ask the application for its preferred size at the new DPI before issuing the resize.

**Sources:** [src/video/windows/SDL_windowsevents.c:107-120]()

---

## Multi-Monitor Display Enumeration

Display enumeration is implemented in [src/video/windows/SDL_windowsmodes.c]().

### Content Scale per Monitor

`WIN_GetContentScale()` [src/video/windows/SDL_windowsmodes.c:251-275]() returns a monitor's content scale as `effective_dpi / 96.0f`. The query order is:

1. `SDL_VideoData.GetDpiForMonitor(hMonitor, MDT_EFFECTIVE_DPI, ...)` — Windows 8.1+.
2. `GetDeviceCaps(GetDC(NULL), LOGPIXELSX)` — Windows 8.0 and earlier (system-wide DPI only).
3. Hardcoded `USER_DEFAULT_SCREEN_DPI` (96) as a safe default [src/video/windows/SDL_windowsvideo.h:65-67]().

### Refresh Rate Precision via DXGI

`WIN_GetRefreshRate()` [src/video/windows/SDL_windowsmodes.c:214-248]() improves upon the integer `dmDisplayFrequency` field. When an `IDXGIOutput` is available, it calls `IDXGIOutput_FindClosestMatchingMode` to retrieve the exact rational numerator/denominator [src/video/windows/SDL_windowsmodes.c:237-240]().

`WIN_GetDXGIOutput()` [src/video/windows/SDL_windowsmodes.c:117-151]() walks the DXGI hierarchy using `SDL_VideoData.pDXGIFactory` to find the `IDXGIOutput` whose `DXGI_OUTPUT_DESC.DeviceName` matches the GDI device name from `EnumDisplayDevicesW`.

### Friendly Monitor Names

`WIN_GetDisplayNameVista()` [src/video/windows/SDL_windowsmodes.c:315-392]() resolves EDID monitor names by calling `SDL_VideoData.QueryDisplayConfig(QDC_ONLY_ACTIVE_PATHS, ...)` and then `SDL_VideoData.DisplayConfigGetDeviceInfo` with type `DISPLAYCONFIG_DEVICE_INFO_GET_TARGET_NAME`.

**Display enumeration pipeline**

```mermaid
flowchart TD
    RefD["WIN_RefreshDisplays()"]
    RefD --> EDD["EnumDisplayDevicesW()"]
    EDD --> AddD["WIN_AddDisplay(MONITORINFOEXW, hMonitor)"]

    AddD --> GDM["WIN_GetDisplayMode(ENUM_CURRENT_SETTINGS)"]
    AddD --> GCS["WIN_GetContentScale(hMonitor)"]
    AddD --> GDN["WIN_GetDisplayNameVista(deviceName)"]
    AddD --> GDO["WIN_GetDXGIOutput(DeviceName)"]

    GCS --> GDPM["SDL_VideoData.GetDpiForMonitor(MDT_EFFECTIVE_DPI)"]
    GDN --> QDC["SDL_VideoData.QueryDisplayConfig + DisplayConfigGetDeviceInfo"]
    GDO --> DXGI["IDXGIFactory_EnumAdapters + IDXGIAdapter_EnumOutputs"]

    GDM --> GRR["WIN_GetRefreshRate(dxgi_output, devmode)"]
    GRR --> FCCM["IDXGIOutput_FindClosestMatchingMode"]

    AddD --> GModes["WIN_GetDisplayModes()"]
    GModes --> EnumW["EnumDisplaySettingsW(index++)"]
```

**Sources:** [src/video/windows/SDL_windowsmodes.c:117-392]()

---

## HDR and Color Space Properties

SDL queries HDR metadata per monitor using DXGI 1.6, conditional on `HAVE_DXGI1_6_H`.

**`WIN_GetMonitorDESC1()`** [src/video/windows/SDL_windowsmodes.c:394-440]()

Walks all adapters and outputs, queries each `IDXGIOutput` for `IDXGIOutput6`, and calls `IDXGIOutput6_GetDesc1`. Returns the `DXGI_OUTPUT_DESC1` struct which contains `ColorSpace` and luminance limits.

**`WIN_GetHDRProperties()`** [src/video/windows/SDL_windowsmodes.c:540-568]()

Checks `DXGI_OUTPUT_DESC1.ColorSpace` for `DXGI_COLOR_SPACE_RGB_FULL_G2084_NONE_P2020` (PQ/HDR10). If present, populates `SDL_HDROutputProperties` and delegates SDR white level to `WIN_GetSDRWhitePoint()`.

**`WIN_GetSDRWhitePoint()`** [src/video/windows/SDL_windowsmodes.c:512-538]()

Uses `SDL_VideoData.DisplayConfigGetDeviceInfo` with the type id `DISPLAYCONFIG_DEVICE_INFO_GET_SDR_WHITE_LEVEL` (11) to read `SDRWhiteLevel`, dividing by 1000.0f to obtain a normalized float [src/video/windows/SDL_windowsmodes.c:535-536]().

**Sources:** [src/video/windows/SDL_windowsmodes.c:394-568]()

---

## Key Data Structures

| Structure | File | Role |
|---|---|---|
| `SDL_VideoData` | `SDL_windowsvideo.h` | Holds all DPI/DisplayConfig function pointers, `pDXGIFactory`, and library handles [src/video/windows/SDL_windowsvideo.h:385-434]() |
| `SDL_WindowData` | `SDL_windowswindow.h` | Per-window HWND, HDC, and window adjustment state [src/video/windows/SDL_windowswindow.h:62-108]() |
| `SDL_DisplayModeData` | `SDL_windowsmodes.c` | Wraps the raw `DEVMODEW` for each enumerated display mode [src/video/windows/SDL_windowsmodes.c:46-49]() |
| `DISPLAYCONFIG_PATH_INFO` | `SDL_windowsvideo.h` | Full display path info structure (inline for older SDKs) [src/video/windows/SDL_windowsvideo.h:141-146]() |

**Sources:** [src/video/windows/SDL_windowsvideo.h:141-434](), [src/video/windows/SDL_windowswindow.h:62-108](), [src/video/windows/SDL_windowsmodes.c:46-49]()

---

## Key Functions Reference

| Function | File | Purpose |
|---|---|---|
| `WIN_InitDPIAwareness` | `SDL_windowsvideo.c` | Reads hint and sets process DPI awareness [src/video/windows/SDL_windowsvideo.c:571-584]() |
| `WIN_DeclareDPIAwarePerMonitorV2` | `SDL_windowsvideo.c` | Declares per-monitor V2 awareness with OS fallback [src/video/windows/SDL_windowsvideo.c:454-477]() |
| `WIN_IsPerMonitorV2DPIAware` | `SDL_windowsvideo.c` | Returns true when the active context is per-monitor V2 [src/video/windows/SDL_windowsvideo.c:546-568]() |
| `WIN_GetContentScale` | `SDL_windowsmodes.c` | Computes `effective_dpi / 96.0f` for an `HMONITOR` [src/video/windows/SDL_windowsmodes.c:251-275]() |
| `WIN_GetRefreshRate` | `SDL_windowsmodes.c` | Returns precise refresh rate using `IDXGIOutput` [src/video/windows/SDL_windowsmodes.c:214-248]() |
| `WIN_GetHDRProperties` | `SDL_windowsmodes.c` | Reads HDR metadata via `IDXGIOutput6_GetDesc1` [src/video/windows/SDL_windowsmodes.c:540-568]() |
| `WIN_AdjustWindowRectWithStyle` | `SDL_windowswindow.c` | Converts client rect to outer rect with DPI-correct frame [src/video/windows/SDL_windowswindow.c:172-255]() |

**Sources:** [src/video/windows/SDL_windowsvideo.c:454-584](), [src/video/windows/SDL_windowsmodes.c:117-568](), [src/video/windows/SDL_windowswindow.c:172-255]()

---

# Page: X11 Driver

# X11 Driver

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/core/unix/SDL_libthai.c
- src/core/unix/SDL_libthai.h
- src/video/x11/SDL_x11dyn.h
- src/video/x11/SDL_x11events.c
- src/video/x11/SDL_x11events.h
- src/video/x11/SDL_x11messagebox.c
- src/video/x11/SDL_x11modes.c
- src/video/x11/SDL_x11modes.h
- src/video/x11/SDL_x11settings.c
- src/video/x11/SDL_x11settings.h
- src/video/x11/SDL_x11sym.h
- src/video/x11/SDL_x11toolkit.c
- src/video/x11/SDL_x11toolkit.h
- src/video/x11/SDL_x11video.c
- src/video/x11/SDL_x11video.h
- src/video/x11/SDL_x11window.c
- src/video/x11/SDL_x11window.h
- src/video/x11/SDL_x11xinput2.c
- src/video/x11/SDL_x11xinput2.h
- test/testautomation_video.c
- test/testmessage.c

</details>



The X11 Driver is SDL's video backend for Linux and other Unix-like systems using the X Window System (Xlib/XCB). It provides window management, event processing, OpenGL context creation, and display enumeration on X11-based desktop environments.

## Purpose and Scope

The X11 driver implements the `SDL_VideoDevice` interface to abstract X11-specific functionality behind SDL's cross-platform video API. It handles:

- Window creation and management via Xlib and NetWM protocols.
- Event translation from X11 events to SDL events (Keyboard, Mouse, Window, etc.).
- Input management via XInput2 for high-precision mouse and multi-touch.
- Display mode enumeration and fullscreen switching using the XRandR extension.
- OpenGL context creation through GLX or EGL.
- Vulkan surface creation via Xlib/XCB connection.
- Clipboard and Drag-and-Drop operations.
- Native message boxes using a custom toolkit or Zenity fallback.

## Driver Initialization and Bootstrap

The X11 driver is registered in the global video driver bootstrap array. On Linux systems, SDL typically checks for the presence of an X server by attempting to open a display connection.

**X11 Driver Creation Flow:**

```mermaid
graph TB
    subgraph "Bootstrap Space"
        B["X11_bootstrap"]
        C["X11_CreateDevice()"]
    end

    subgraph "Code Entity Space (SDL_x11video.c)"
        InitThr["X11_XInitThreads()"]
        OpenD["X11_XOpenDisplay()"]
        VData["SDL_VideoData"]
        Device["SDL_VideoDevice"]
    end

    B -->|".create"| C
    C --> InitThr
    C --> OpenD
    OpenD -->|Returns| Dpy["Display*"]
    C -->|Allocates| VData
    VData -->|Stores| Dpy
    C -->|Assigns vtable| Device
    Device -->|VideoInit| VInit["X11_VideoInit()"]
```

Sources: [src/video/x11/SDL_x11video.c:90-158](), [src/video/x11/SDL_x11video.c:159-220]()

During `X11_CreateDevice`, the driver initializes threading support via `X11_XInitThreads` (required for multi-threaded GL/Vulkan apps) and opens a connection to the X server. It allocates `SDL_VideoData`, which serves as the primary internal state container for the driver.

Sources: [src/video/x11/SDL_x11video.c:103-131](), [src/video/x11/SDL_x11video.h:46-199]()

## Window Management

X11 windows are created using `X11_CreateWindow`. SDL uses the NetWM (EWMH) and ICCCM standards to communicate with the Window Manager (WM).

**Window Data Structures:**

```mermaid
classDiagram
    class SDL_Window {
        +SDL_WindowData* internal
    }
    class SDL_WindowData {
        +Window xwindow
        +Visual* visual
        +Colormap colormap
        +GC gc
        +XIC ic
        +SDL_VideoData* videodata
        +PendingFocusEnum pending_focus
        +bool mouse_grabbed
    }
    class SDL_VideoData {
        +Display* display
        +Display* request_display
        +SDL_WindowData** windowlist
        +bool net_wm
    }
    SDL_Window --> SDL_WindowData : internal
    SDL_WindowData --> SDL_VideoData : videodata
```

Sources: [src/video/x11/SDL_x11window.h:43-131](), [src/video/x11/SDL_x11video.h:46-199]()

### Window State and NetWM
The driver uses Atoms to set window states such as fullscreen, maximized, or always-on-top. These are handled in `X11_SetNetWMState`, which sends `ClientMessage` events to the root window.

[src/video/x11/SDL_x11window.c:166-182]()

```c
void X11_SetNetWMState(SDL_VideoDevice *_this, Window xwindow, SDL_WindowFlags flags)
{
    SDL_VideoData *videodata = _this->internal;
    Atom _NET_WM_STATE = videodata->atoms._NET_WM_STATE;
    Atom _NET_WM_STATE_FULLSCREEN = videodata->atoms._NET_WM_STATE_FULLSCREEN;
    // ... populates atoms array and sends ClientMessage
}
```

Sources: [src/video/x11/SDL_x11window.c:166-240]()

## Event Processing

The X11 event loop is implemented in `X11_PumpEvents`. It drains the X11 event queue and translates native `XEvent` structures into SDL events.

**Event Data Flow:**

```mermaid
graph LR
    subgraph "X11 Server"
        NativeQueue["X11 Event Queue"]
    end

    subgraph "SDL_x11events.c"
        Pump["X11_PumpEvents()"]
        Dispatch["X11_DispatchEvent()"]
        XI2["X11_HandleGenericEvent()"]
    end

    subgraph "SDL Core"
        SDLEvent["SDL_PushEvent()"]
    end

    NativeQueue -->|XNextEvent| Pump
    Pump --> Dispatch
    Dispatch -->|KeyPress| Key["SDL_SendKeyboardKey()"]
    Dispatch -->|ButtonPress| Mouse["SDL_SendMouseButton()"]
    Dispatch -->|SelectionRequest| Clip["X11_HandleSelectionRequest()"]
    Dispatch -->|GenericEvent| XI2
    XI2 -->|XInput2 Motion| Motion["SDL_SendMouseMotion()"]
```

Sources: [src/video/x11/SDL_x11events.c:1174-1234](), [src/video/x11/SDL_x11events.c:451-1143]()

Key event handlers include:
- `KeyPress` / `KeyRelease`: Handled in `X11_DispatchEvent` to manage keyboard input and IME via `XFilterEvent`.
- `ConfigureNotify`: Triggered when the window is moved or resized by the WM.
- `ClientMessage`: Used for protocols like `WM_DELETE_WINDOW` (window close) and `_NET_WM_PING` (liveness check).
- `XInput2`: Used for high-resolution mouse movement and multi-touch events via `X11_HandleGenericEvent`.

Sources: [src/video/x11/SDL_x11events.c:451-1143](), [src/video/x11/SDL_x11xinput2.c:83-120]()

## Display and Mode Management

The driver uses the XRandR extension to enumerate displays and available video modes.

- `X11_GetDisplayModes`: Queries the X server for available resolutions and refresh rates.
- `X11_SetDisplayMode`: Requests a mode change, often involving the `last_mode_change_deadline` to handle asynchronous WM transitions.
- `X11_GetGlobalContentScale`: Determines DPI scaling by checking the `Xft.dpi` resource from `RESOURCE_MANAGER`, XSETTINGS, or environment variables like `GDK_SCALE`.

Sources: [src/video/x11/SDL_x11modes.c:140-143](), [src/video/x11/SDL_x11modes.c:49-138]()

## Input Integration

### Keyboard
SDL supports both modern XKB and legacy core keyboard mapping. The driver maintains a mapping of X11 KeyCodes to SDL Scancodes in the `keyboard` union within `SDL_VideoData`.

Sources: [src/video/x11/SDL_x11video.h:149-187]()

### Mouse and Touch (XInput2)
The X11 driver heavily relies on XInput2 for:
- Relative mouse motion (bypassing desktop acceleration).
- Smooth scrolling via valuators.
- Multi-touch and Pen input.

Sources: [src/video/x11/SDL_x11xinput2.c:35-139](), [src/video/x11/SDL_x11xinput2.c:151-210]()

## Native UI and Message Boxes

SDL provides a native X11 message box implementation when a window manager or desktop environment tool like Zenity is not available or preferred. This is managed by a custom "toolkit" in `SDL_x11toolkit.c`.

- `X11_ShowMessageBox`: Primary entry point that decides between the X11 toolkit or `SDL_ShowZenityMessageBox`.
- `SDL_ToolkitWindowX11`: A structure representing a lightweight UI window for dialogs.

Sources: [src/video/x11/SDL_x11messagebox.c:26-58](), [src/video/x11/SDL_x11toolkit.c:229-235]()

## Summary of Key Files

| File | Role |
|------|------|
| `SDL_x11video.c` | Driver bootstrap, lifecycle, and `SDL_VideoDevice` vtable implementation. |
| `SDL_x11window.c` | Window creation, NetWM state management, and position/size handling. |
| `SDL_x11events.c` | Main event pump and native-to-SDL event translation. |
| `SDL_x11xinput2.c` | XInput2 extension integration for high-precision input and touch. |
| `SDL_x11modes.c` | Display enumeration and XRandR mode switching. |
| `SDL_x11toolkit.c` | Internal UI toolkit for native X11 message boxes and dialogs. |
| `SDL_x11sym.h` | Dynamic loading definitions for Xlib/Xext/XRandR symbols. |

Sources: [src/video/x11/SDL_x11video.c:1-50](), [src/video/x11/SDL_x11window.c:1-60](), [src/video/x11/SDL_x11events.c:1-45](), [src/video/x11/SDL_x11toolkit.c:1-40]()

---

# Page: macOS and iOS Platform

# macOS and iOS Platform

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitignore
- Xcode/SDLTest/SDLTest.xcodeproj/project.pbxproj
- src/notification/SDL_notification_c.h
- src/notification/cocoa/SDL_cocoanotification.m
- src/notification/dummy/SDL_dummynotification.c
- src/notification/unix/SDL_dbusnotification.c
- src/notification/windows/SDL_windowsnotification.c
- src/video/android/SDL_androidmouse.c
- src/video/cocoa/SDL_cocoaevents.m
- src/video/cocoa/SDL_cocoametalview.m
- src/video/cocoa/SDL_cocoamodes.m
- src/video/cocoa/SDL_cocoamouse.h
- src/video/cocoa/SDL_cocoamouse.m
- src/video/cocoa/SDL_cocoavideo.m
- src/video/cocoa/SDL_cocoawindow.h
- src/video/cocoa/SDL_cocoawindow.m
- src/video/haiku/SDL_bvideo.cc
- src/video/uikit/SDL_CurvedContentHosting.swift
- src/video/uikit/SDL_CurvedContentView.swift
- src/video/uikit/SDL_UIKitBridge-objc.h
- src/video/uikit/SDL_UIKitBridge-swift.h
- src/video/uikit/SDL_UIKitBridge.m
- src/video/uikit/SDL_uikitevents.m
- src/video/uikit/SDL_uikitmetalview.m
- src/video/uikit/SDL_uikitmodes.m
- src/video/uikit/SDL_uikitvideo.m
- src/video/uikit/SDL_uikitviewcontroller.h
- src/video/uikit/SDL_uikitviewcontroller.m
- src/video/uikit/SDL_uikitwindow.h
- src/video/uikit/SDL_uikitwindow.m
- src/video/wayland/SDL_waylandutil.c
- src/video/wayland/SDL_waylandutil.h
- src/video/windows/SDL_windowsmodes.c
- src/video/windows/SDL_windowsmouse.c
- src/video/x11/SDL_x11mouse.c
- test/testcustomcursor.c
- test/testnotification.c
- test/testsprite.cpp
- test/testurl.c
- test/testutils.c
- test/testutils.h

</details>



This page documents SDL's Cocoa (macOS) and UIKit (iOS/tvOS/visionOS) backend implementations, covering window creation and lifecycle, the `SDL3Window`/`SDL3Cocoa_WindowListener` class hierarchy, fullscreen handling, mouse and touch input, and graphics API integration. For the abstract driver interface these backends satisfy, see [Cross-Platform Driver Model](#1.4).

---

## Overview

SDL provides two Apple-platform backends:

| Backend | Guard Macro | Framework | Target Platforms |
|---|---|---|---|
| Cocoa | `SDL_VIDEO_DRIVER_COCOA` | AppKit | macOS |
| UIKit | `SDL_VIDEO_DRIVER_UIKIT` | UIKit | iOS, tvOS, visionOS |

Both backends populate a `SDL_VideoDevice` struct with function pointers satisfying the SDL video driver interface. 

Sources: [`src/video/cocoa/SDL_cocoavideo.m:23-27`](), [`src/video/uikit/SDL_uikitvideo.m:23-43`]()

---

## Cocoa Driver (macOS)

The Cocoa driver is registered via the `COCOA_bootstrap` entry in [`src/video/cocoa/SDL_cocoavideo.m:191-196`](), which pairs a name string (`"cocoa"`) with the `Cocoa_CreateDevice` factory function.

### Cocoa Driver Initialization

**Diagram: Cocoa driver initialization call chain**

```mermaid
flowchart TD
  A["SDL_VideoInit()"] --> B["Cocoa_CreateDevice()"]
  B --> C["Cocoa_RegisterApp()"]
  B --> D["Populate SDL_VideoDevice\nfunction pointers"]
  D --> E["Cocoa_VideoInit()"]
  E --> F["Cocoa_InitModes()"]
  E --> G["Cocoa_InitKeyboard()"]
  E --> H["Cocoa_InitMouse()"]
  E --> I["Cocoa_InitPen()"]
  E --> J["SDL_AddHintCallback\n(SDL_HINT_VIDEO_MAC_FULLSCREEN_MENU_VISIBILITY)"]
```

Sources: [`src/video/cocoa/SDL_cocoavideo.m:57-228`]()

`Cocoa_CreateDevice` enforces that it runs on the main thread ([`src/video/cocoa/SDL_cocoavideo.m:63-64`]()). `Cocoa_VideoInit` reads key hints like `SDL_HINT_VIDEO_MAC_FULLSCREEN_SPACES` and `SDL_HINT_TRACKPAD_IS_TOUCH_ONLY` at startup.

### Core Data Structures

**Diagram: Cocoa backend object relationships**

```mermaid
classDiagram
  class SDL_CocoaVideoData {
    +BOOL allow_spaces
    +BOOL trackpad_is_touch_only
    +CGFloat mainDisplayHeight
    +SDL_Mutex swaplock
  }
  class SDL_CocoaWindowData {
    +SDL_Window window
    +NSWindow nswindow
    +NSView sdlContentView
    +SDL3Cocoa_WindowListener listener
    +NSMutableArray nscontexts
    +SDL_CocoaVideoData videodata
    +BOOL fullscreen_space_requested
    +BOOL in_blocking_transition
    +BOOL was_zoomed
    +bool pending_size
    +bool pending_position
    +bool has_modal_dialog
    +EGLSurface egl_surface
  }
  class SDL3Cocoa_WindowListener {
    +BOOL isFullscreenSpace
    +BOOL inFullscreenTransition
    +PendingWindowOperation pendingWindowOperation
    +BOOL isMoving
    +BOOL isMiniaturizing
    +NSInteger focusClickPending
    +float pendingWindowWarpX
    +float pendingWindowWarpY
    +NSTimer liveResizeTimer
  }
  class SDL3Window {
    <<NSWindow subclass>>
    +canBecomeKeyWindow()
    +canBecomeMainWindow()
    +sendEvent()
    +performDragOperation()
    +findSDLWindow()
  }

  SDL_CocoaWindowData --> SDL3Cocoa_WindowListener : listener
  SDL_CocoaWindowData --> SDL3Window : nswindow
  SDL_CocoaWindowData --> SDL_CocoaVideoData : videodata
  SDL3Cocoa_WindowListener ..> SDL_CocoaWindowData : _data (weak)
```

Sources: [`src/video/cocoa/SDL_cocoawindow.h:45-162`](), [`src/video/cocoa/SDL_cocoawindow.m:61-345`]()

### SDL3Window
`SDL3Window` ([`src/video/cocoa/SDL_cocoawindow.m:76-345`]()) is an `NSWindow` subclass that overrides `canBecomeKeyWindow` ([`src/video/cocoa/SDL_cocoawindow.m:117-125`]()) and `canBecomeMainWindow` ([`src/video/cocoa/SDL_cocoawindow.m:127-135`]()) to handle focus rules and implements `NSDraggingDestination` for drag-and-drop support ([`src/video/cocoa/SDL_cocoawindow.m:164-202`]()).

### SDL3Cocoa_WindowListener
`SDL3Cocoa_WindowListener` ([`src/video/cocoa/SDL_cocoawindow.h:45-134`]()) implements `NSWindowDelegate` and `NSResponder`. It manages window lifecycle events, resizing, and input event dispatching.

### Mouse and Cursor Management
`Cocoa_InitMouse` ([`src/video/cocoa/SDL_cocoamouse.m:427-454`]()) installs the Cocoa mouse implementation. It handles relative mode via `CGAssociateMouseAndMouseCursorPosition` and system cursors, including hidden ones loaded via `LoadHiddenSystemCursor` ([`src/video/cocoa/SDL_cocoamouse.m:131-166`]()).

---

## iOS and tvOS Driver (UIKit)

The UIKit driver supports iOS, tvOS, and visionOS. It is registered via `UIKIT_bootstrap` in [`src/video/uikit/SDL_uikitvideo.m:146-151`]().

### Core UIKit Classes

**Diagram: UIKit platform integration classes**

```mermaid
classDiagram
  class SDL_uikitviewcontroller {
    +SDL_Window window
    +CADisplayLink displayLink
    +doLoop()
    +viewDidLayoutSubviews()
  }
  class SDL_uikitview {
    +SDL_Window sdlwindow
    +UIPointerInteraction indirectPointerInteraction
    +setSDLWindow()
    +touchesBegan()
  }
  class SDL_UIKitWindowData {
    +UIWindow uiwindow
    +SDL_uikitviewcontroller viewcontroller
    +NSMutableArray views
    +NSString settings
  }
  class SDL_uikitappdelegate {
    +UIWindow window
    +applicationDidFinishLaunching()
  }

  SDL_UIKitWindowData --> SDL_uikitviewcontroller : viewcontroller
  SDL_UIKitWindowData --> SDL_uikitview : views (list)
  SDL_uikitviewcontroller --> SDL_uikitview : view (property)
```

Sources: [`src/video/uikit/SDL_uikitwindow.h:39-54`](), [`src/video/uikit/SDL_uikitviewcontroller.h:28-67`](), [`src/video/uikit/SDL_uikitview.h:26-42`]()

### Window and View Management
Unlike macOS, UIKit usually handles one window per display. `UIKit_CreateWindow` ([`src/video/uikit/SDL_uikitwindow.m:141-183`]()) creates a `UIWindow` and attaches an `SDL_uikitviewcontroller`. The `SDL_uikitview` ([`src/video/uikit/SDL_uikitwindow.m:131-136`]()) acts as the primary interaction surface. Setup logic in `SetupWindowData` ([`src/video/uikit/SDL_uikitwindow.m:57-138`]()) configures the native `UIWindow` bounds and scale factors.

### CADisplayLink Game Loop
On iOS/tvOS, SDL can use `CADisplayLink` for its main loop via `SDL_uikitviewcontroller`. It is initialized in `initWithSDLWindow:` ([`src/video/uikit/SDL_uikitviewcontroller.m:91-136`]()) and calls `doLoop:` ([`src/video/uikit/SDL_uikitviewcontroller.m:214-222`]()) on every screen refresh. For visionOS, the display link defaults to 90 FPS ([`src/video/uikit/SDL_uikitviewcontroller.m:197-198`]()).

### Touch and Gesture Input
`SDL_uikitview` handles direct touch and pointer input. The system manages orientation changes via the view controller's `traitCollectionDidChange:` ([`src/video/uikit/SDL_uikitviewcontroller.m:170-173`]()) which updates the system theme.

### Metal and Vulkan Support
Metal views are created via `UIKit_Metal_CreateView` ([`src/video/uikit/SDL_uikitvideo.m:133-136`]()), which returns an `SDL_uikitmetalview`. Vulkan support is provided via MoltenVK integration in `SDL_uikitvulkan.m`.

---

## Platform-Specific Features

### System Themes
Both platforms support system theme detection (Light/Dark mode):
- **macOS**: `Cocoa_GetSystemTheme()` ([`src/video/cocoa/SDL_cocoavideo.m:81`]()).
- **iOS**: `UIKit_GetSystemTheme()` ([`src/video/uikit/SDL_uikitvideo.m:196-211`]()) via `UITraitCollection`.

### Screen Keyboard
iOS provides native screen keyboard support through `SDLUITextField` ([`src/video/uikit/SDL_uikitviewcontroller.m:62-71`]()), which is managed by the view controller to handle text input and prevent standard behaviors like pasting ([`src/video/uikit/SDL_uikitviewcontroller.m:63-70`]()).

### High Refresh Rate
iOS 15+ high refresh rate support (ProMotion) is enabled by configuring the `preferredFrameRateRange` on the `CADisplayLink` ([`src/video/uikit/SDL_uikitviewcontroller.m:116-124`]()).

### visionOS Features
The visionOS implementation supports specific window settings via `SDL_PROP_WINDOW_CREATE_VISIONOS_SETTINGS_STRING` ([`src/video/uikit/SDL_uikitwindow.m:116-123`]()) and curved UI initialization ([`src/video/uikit/SDL_uikitviewcontroller.m:127-134`]()).

Sources: [`src/video/cocoa/SDL_cocoavideo.m:29-180`](), [`src/video/uikit/SDL_uikitvideo.m:49-144`](), [`src/video/uikit/SDL_uikitwindow.m:56-138`](), [`src/video/uikit/SDL_uikitviewcontroller.m:62-222`]()

---

# Page: Android Platform

# Android Platform

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Android.mk
- android-project/app/build.gradle
- android-project/app/jni/Application.mk
- android-project/app/jni/src/CMakeLists.txt
- android-project/app/jni/src/YourSourceHere.c
- android-project/app/proguard-rules.pro
- android-project/app/src/main/AndroidManifest.xml
- android-project/app/src/main/java/org/libsdl/app/SDL.java
- android-project/app/src/main/java/org/libsdl/app/SDLControllerManager.java
- android-project/app/src/main/java/org/libsdl/app/SDLDummyEdit.java
- android-project/app/src/main/java/org/libsdl/app/SDLInputConnection.java
- android-project/app/src/main/java/org/libsdl/app/SDLSurface.java
- android-project/app/src/main/res/values/styles.xml
- android-project/build.gradle
- android-project/gradle/wrapper/gradle-wrapper.properties
- build-scripts/androidbuildlibs.sh
- include/SDL3/SDL_touch.h
- src/core/android/SDL_android.c
- src/core/android/SDL_android.h
- src/events/SDL_touch.c
- src/events/SDL_touch_c.h
- src/joystick/android/SDL_sysjoystick.c
- src/joystick/android/SDL_sysjoystick_c.h
- src/sensor/android/SDL_androidsensor.c
- src/sensor/android/SDL_androidsensor.h
- src/video/uikit/SDL_uikitview.m
- test/android/cmake/AndroidManifest.xml.cmake
- test/android/res/values/styles.xml

</details>



This page documents SDL's Android backend: the JNI bridge between Java-side activity classes and native SDL code, the video driver and EGL surface management, Android-specific audio drivers (AAudio and OpenSL ES), and input event handling on Android.

---

## Architecture Overview

SDL on Android involves two layers that must coordinate closely: a Java-side `Activity` and the native SDL library. The Java layer manages the Android application lifecycle, receives system events, and owns the `SurfaceView`. The native layer runs SDL's main loop and all rendering. Communication between the two is mediated entirely through JNI.

**Android SDL Layer Architecture**

```mermaid
flowchart TD
    subgraph "Java Layer (org.libsdl.app)"
        A["SDLActivity.java"]
        B["SDLAudioManager.java"]
        C["SDLControllerManager.java"]
        D["SDLInputConnection.java"]
        E["SDLSurface.java"]
    end

    subgraph "JNI Bridge (SDL_android.c)"
        F["JNI_OnLoad()"]
        G["SDLActivity_tab[]"]
        H["SDLAudioManager_tab[]"]
        I["SDLControllerManager_tab[]"]
        J["Android_JNI_GetEnv()"]
    end

    subgraph "Native Drivers"
        K["SDL_androidvideo.c"]
        L["SDL_aaudio.c"]
        M["SDL_openslES.c"]
        N["SDL_androidkeyboard.c"]
        O["SDL_androidtouch.c"]
        P["SDL_androidmouse.c"]
        Q["SDL_androidpen.c"]
    end

    A -- "RegisterNatives" --> G
    B -- "RegisterNatives" --> H
    C -- "RegisterNatives" --> I
    G --> F
    H --> F
    I --> F
    F --> J
    J --> K
    J --> L
    J --> M
    J --> N
    J --> O
    J --> P
    J --> Q
```

Sources: [src/core/android/SDL_android.c:570-588](), [src/core/android/SDL_android.h:1-177](), [android-project/app/src/main/java/org/libsdl/app/SDLActivity.java:60-120]()

---

## JNI Bridge

### Initialization Sequence

When the shared library is loaded by the Android runtime, `JNI_OnLoad` in [src/core/android/SDL_android.c:570-588]() is called first. It registers native method tables for the core Java classes:

| Java Class | Native Table | Registration |
|---|---|---|
| `org.libsdl.app.SDLActivity` | `SDLActivity_tab[]` | [src/core/android/SDL_android.c:215-260]() |
| `org.libsdl.app.SDLInputConnection` | `SDLInputConnection_tab[]` | [src/core/android/SDL_android.c:271-274]() |
| `org.libsdl.app.SDLAudioManager` | `SDLAudioManager_tab[]` | [src/core/android/SDL_android.c:288-292]() |
| `org.libsdl.app.SDLControllerManager` | `SDLControllerManager_tab[]` | [src/core/android/SDL_android.c:331-341]() |

After `JNI_OnLoad`, Java calls `nativeSetupJNI` on each class. The helper `checkJNIReady` [src/core/android/SDL_android.c:590-598]() gates SDL startup — it calls `SDL_SetMainReady()` only after all manager classes have completed their setup.

### JNI Method Naming Convention

Method names follow the JNI naming convention encoded with macros in [src/core/android/SDL_android.c:51-57]():

```c
#define SDL_JAVA_PREFIX                         org_libsdl_app
#define SDL_JAVA_INTERFACE(function)            CONCAT1(SDL_JAVA_PREFIX, SDLActivity, function)
#define SDL_JAVA_AUDIO_INTERFACE(function)      CONCAT1(SDL_JAVA_PREFIX, SDLAudioManager, function)
#define SDL_JAVA_CONTROLLER_INTERFACE(function) CONCAT1(SDL_JAVA_PREFIX, SDLControllerManager, function)
```

This produces names such as `Java_org_libsdl_app_SDLActivity_nativeRunMain`.

### JNIEnv Thread-Local Storage

Every native thread that calls JNI must have a valid `JNIEnv`. SDL uses `pthread_key_t mThreadKey` ([src/core/android/SDL_android.c:80]()) to store the `JNIEnv` per thread.

- `Android_JNI_GetEnv()` — returns the current thread's `JNIEnv`, attaching the thread to the JVM if not yet attached. [src/core/android/SDL_android.c:473-502]()
- `Android_JNI_SetupThread()` — explicitly attaches an externally-created thread. [src/core/android/SDL_android.c:505-530]()

### Running SDL_main

`nativeRunMain` [src/core/android/SDL_android.c:755]() is called by Java after surface setup. It:
1. `dlopen`s the application's shared library.
2. `dlsym`s the entry point function (typically `SDL_main`).
3. Builds an `argv` array from the Java string array argument.
4. Calls the entry point, which runs the SDL application.

Sources: [src/core/android/SDL_android.c:51-57](), [src/core/android/SDL_android.c:80-82](), [src/core/android/SDL_android.c:473-530](), [src/core/android/SDL_android.c:755-820]()

---

## Android Lifecycle Management

SDL translates Android activity lifecycle callbacks into `SDL_AndroidLifecycleEvent` values.

```mermaid
stateDiagram-v2
    [*] --> Running : "nativeResume / nativeFocusChanged"
    Running --> Paused : "nativePause"
    Paused --> Running : "nativeResume"
    Running --> Destroyed : "nativeQuit"
    Paused --> Destroyed : "nativeQuit"
    Running --> LowMemory : "nativeLowMemory"
    LowMemory --> Running
```

The enum `SDL_AndroidLifecycleEvent` [src/core/android/SDL_android.h:46-54]() defines the state transitions. `Android_ActivityMutex` [src/core/android/SDL_android.c:167]() protects the activity state from concurrent access between the Java event thread and the native SDL thread.

| Event | Trigger Site |
|---|---|
| `SDL_ANDROID_LIFECYCLE_PAUSE` | `nativePause` [src/core/android/SDL_android.c:165]() |
| `SDL_ANDROID_LIFECYCLE_RESUME` | `nativeResume` [src/core/android/SDL_android.c:168]() |
| `SDL_ANDROID_LIFECYCLE_LOWMEMORY` | `nativeLowMemory` [src/core/android/SDL_android.c:150]() |
| `SDL_ANDROID_LIFECYCLE_DESTROY` | `nativeQuit` [src/core/android/SDL_android.c:162]() |

Sources: [src/core/android/SDL_android.h:46-54](), [src/core/android/SDL_android.c:150-173](), [src/core/android/SDL_android.c:167-170]()

---

## Video Driver

### Driver Bootstrap

The Android video driver is registered via `Android_bootstrap` in [src/video/android/SDL_androidvideo.c:156-161]() with the name `"android"`. `Android_CreateDevice` [src/video/android/SDL_androidvideo.c:84-154]() populates an `SDL_VideoDevice` struct with function pointers.

### Screen Resolution and Insets

Before `SDL_main` runs, `SDLSurface.java` calls `nativeSetScreenResolution` [android-project/app/src/main/java/org/libsdl/app/SDLSurface.java:151]().

| Global Variable | Meaning |
|---|---|
| `Android_SurfaceWidth` | Width of the rendering surface [src/video/android/SDL_androidvideo.c:59]() |
| `Android_DeviceWidth` | Logical device display width [src/video/android/SDL_androidvideo.c:61]() |
| `Android_ScreenDensity` | Pixel density (DPI / 160) [src/video/android/SDL_androidvideo.c:63]() |
| `Android_SafeInsetTop` | Notch/Status bar inset [src/video/android/SDL_androidvideo.c:67]() |

### Window Management

SDL on Android supports exactly one window (`Android_Window` [src/video/android/SDL_androidwindow.c:37]()). `Android_CreateWindow` [src/video/android/SDL_androidwindow.c:39-106]() obtains an `ANativeWindow *` via JNI. If `SDL_WINDOW_OPENGL` is set, it creates an `EGLSurface`.

Sources: [src/video/android/SDL_androidvideo.c:84-161](), [src/video/android/SDL_androidwindow.c:37-106](), [android-project/app/src/main/java/org/libsdl/app/SDLSurface.java:151-201]()

---

## Audio Drivers

Android supports **AAudio** (preferred, API 27+) and **OpenSL ES** (legacy).

### AAudio Driver (`SDL_aaudio.c`)

AAudio is loaded at runtime via `dlopen("libaaudio.so")`. It uses a ring buffer mechanism to synchronize the SDL audio thread with the AAudio data callback.

**AAudio System Bridge**

```mermaid
sequenceDiagram
    participant SDL as "SDL Audio Thread"
    participant Ring as "hidden->mixbuf (Ring Buffer)"
    participant AA as "AAudio Callback"
    
    SDL ->> Ring: "Write audio data" [SDL_aaudio.c:165]
    SDL ->> SDL: "Wait on semaphore" [SDL_aaudio.c:183]
    AA ->> Ring: "Read audio data" [SDL_aaudio.c:122]
    AA ->> SDL: "Signal semaphore" [SDL_aaudio.c:134]
```

Sources: [src/audio/aaudio/SDL_aaudio.c:122-183](), [src/audio/aaudio/SDL_aaudio.c:525-577]()

---

## Input Handling

Input events originate on the Java thread and are dispatched to native code via `SDL_android.c`.

### Touch and Pen Handling

Touch events are handled in `onNativeTouch` [src/core/android/SDL_android.c:120](), while pen events (stylus) use `onNativePen` [src/core/android/SDL_android.c:139]().

**Input Data Flow**

| Java Event | JNI Callback | Native Sink |
|---|---|---|
| `onTouch()` | `onNativeTouch` | `Android_OnTouch` [src/video/android/SDL_androidtouch.c]() |
| `onKey()` | `onNativeKeyDown` | `Android_OnKeyDown` [src/video/android/SDL_androidkeyboard.c]() |
| `onGenericMotion()` | `onNativePen` | `Android_OnPen` [src/video/android/SDL_androidpen.c]() |

### Joystick and Gamepad

`SDLControllerManager.java` manages device discovery. It calls `nativeAddJoystick` [android-project/app/src/main/java/org/libsdl/app/SDLControllerManager.java:36]() when a device is detected. Native events are handled via `onNativeJoy` and `onNativeHat`.

Sources: [src/core/android/SDL_android.c:120-145](), [android-project/app/src/main/java/org/libsdl/app/SDLControllerManager.java:31-51]()

---

## Asset Management

SDL uses Android's `AssetManager` to provide transparent access to files in the APK's `assets/` directory.

- `javaAssetManagerRef`: Global JNI reference to the Java `AssetManager`. [src/core/android/SDL_android.c:165]()
- `asset_manager`: Native `AAssetManager` pointer. [src/core/android/SDL_android.c:164]()

When `SDL_IOFromFile` is called with a path, SDL checks if it exists in the assets via `Android_JNI_FileOpen` [src/core/android/SDL_android.h:106]().

Sources: [src/core/android/SDL_android.c:164-165](), [src/core/android/SDL_android.h:106-114]()

---

# Page: Emscripten and Web Platform

# Emscripten and Web Platform

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- build-scripts/build-web-examples.pl
- examples/template-category.html
- examples/template-homepage.html
- examples/template-placeholder.png
- examples/template.css
- examples/template.html
- src/SDL_assert.c
- src/audio/emscripten/SDL_emscriptenaudio.c
- src/audio/haiku/SDL_haikuaudio.cc
- src/audio/jack/SDL_jackaudio.c
- src/joystick/emscripten/SDL_sysjoystick.c
- src/joystick/emscripten/SDL_sysjoystick_c.h
- src/locale/emscripten/SDL_syslocale.c
- src/stdlib/SDL_stdlib.c
- src/video/emscripten/SDL_emscriptenevents.c
- src/video/emscripten/SDL_emscriptenframebuffer.c
- src/video/emscripten/SDL_emscriptenmouse.c
- src/video/emscripten/SDL_emscriptenvideo.c
- src/video/emscripten/SDL_emscriptenvideo.h

</details>



The Emscripten backend enables SDL3 applications to run within web browsers by compiling C/C++ code to WebAssembly (Wasm). This implementation bridges SDL's cross-platform APIs with the browser's Web APIs, including HTML5 Canvas for video, Web Audio for sound, and various DOM event interfaces for input.

## Execution Model and Main Loop

Web browsers operate on an event-driven, single-threaded execution model where the main thread must remain free to process UI updates and browser events. A traditional infinite `while(1)` loop in a `main()` function will hang the browser tab.

SDL3 addresses this through two primary mechanisms:
1.  **Emscripten Main Loop**: Using `emscripten_set_main_loop`, the application provides a function that the browser calls at the monitor's refresh rate.
2.  **SDL Main Callbacks**: The preferred SDL3 approach using `SDL_AppIterate`, which abstracts the platform-specific callback requirements. The `build-scripts/build-web-examples.pl` script demonstrates how SDL3 examples are packaged into HTML templates that interface with the Emscripten `Module` [build-scripts/build-web-examples.pl:151-161]().

### Main Loop Data Flow

The following diagram illustrates how SDL's Emscripten driver integrates with the browser's execution cycle.

**Diagram: Emscripten Execution Flow**
```mermaid
sequenceDiagram
    participant B as Browser Engine
    participant E as Emscripten Runtime
    participant S as SDL_emscriptenvideo.c
    participant A as Application (SDL_AppIterate)

    B->>E: Request Animation Frame
    E->>S: Emscripten_PumpEvents
    S->>B: Process DOM Events
    E->>A: Call Iterate Callback
    A->>S: SDL_GL_SwapWindow / Update Surface
    S->>B: Update HTML5 Canvas
    A-->>E: Return (Free Thread)
```
Sources: [src/video/emscripten/SDL_emscriptenvideo.c:156-174](), [src/video/emscripten/SDL_emscriptenvideo.c:50]()

## Video and Graphics

The Emscripten video driver (`EMSCRIPTENVID_DRIVER_NAME` "emscripten") targets the HTML5 `<canvas>` element [src/video/emscripten/SDL_emscriptenvideo.c:36]().

### Window Management
*   **Canvas Integration**: SDL windows are associated with specific canvas elements via their `canvas_id` [src/video/emscripten/SDL_emscriptenvideo.h:41](). The driver handles window creation via `Emscripten_CreateWindow` [src/video/emscripten/SDL_emscriptenvideo.c:44]().
*   **Framebuffer**: Software rendering is supported via `Emscripten_CreateWindowFramebuffer`, which sets up the path for transferring pixels from an `SDL_Surface` to the 2D canvas context [src/video/emscripten/SDL_emscriptenvideo.c:176-178]().
*   **OpenGL ES**: Hardware acceleration is provided via WebGL, which SDL exposes as OpenGL ES contexts. The driver implements `Emscripten_GLES_CreateContext` and `Emscripten_GLES_LoadLibrary` to interface with the browser's WebGL context [src/video/emscripten/SDL_emscriptenvideo.c:180-183]().

### System Integration
SDL monitors browser-level state, such as the system theme, using `window.matchMedia` in JavaScript and proxies these changes to the SDL event system via `Emscripten_SendSystemThemeChangedEvent` [src/video/emscripten/SDL_emscriptenvideo.c:72-132]().

## Input Handling

Input is handled by registering JavaScript event listeners on the DOM and translating them into SDL internal events.

### Input Mapping Table
| Input Type | Implementation | Code Entity |
| :--- | :--- | :--- |
| **Keyboard** | Maps DOM `KeyboardEvent.code` to `SDL_Scancode` | `emscripten_scancode_table` [src/video/emscripten/SDL_emscriptenevents.c:42-154]() |
| **Mouse** | Uses `emscripten_request_pointerlock` for relative mode | `Emscripten_SetRelativeMouseMode` [src/video/emscripten/SDL_emscriptenmouse.c:174-197]() |
| **Joystick** | Interfaces with the HTML5 Gamepad API | `Emscripten_JoyStickConnected` [src/joystick/emscripten/SDL_sysjoystick.c:183-204]() |

### Joystick and Gamepad Integration
The Emscripten joystick driver uses `navigator.getGamepads()` to detect hardware [src/joystick/emscripten/SDL_sysjoystick.c:41](). It parses the `gamepad.id` string to extract Vendor and Product IDs for mapping [src/joystick/emscripten/SDL_sysjoystick.c:46-60]().

**Diagram: Browser Event Translation**
```mermaid
graph TD
    subgraph "Browser DOM Space"
        KE["KeyboardEvent.code"]
        ME["MouseEvent"]
        GE["navigator.getGamepads()"]
    end

    subgraph "SDL Emscripten Driver"
        EST["emscripten_scancode_table"]
        EPE["Emscripten_PumpEvents"]
        EJC["Emscripten_JoyStickConnected"]
        GMS["Emscripten_GetGlobalMouseState"]
    end

    KE --> EST
    EST -->|"SDL_SendKeyboardKey"| EK["SDL Event Queue"]
    ME --> EPE
    GE --> EJC
    EJC -->|"SDL_PrivateJoystickAdded"| EK
    EPE -->|"SDL_SendMouseMotion"| EK
    GMS -->|"MAIN_THREAD_EM_ASM"| ME
```
Sources: [src/video/emscripten/SDL_emscriptenevents.c:42-154](), [src/video/emscripten/SDL_emscriptenmouse.c:199-217](), [src/joystick/emscripten/SDL_sysjoystick.c:40-60]()

## Audio Subsystem

The audio backend (`SDL_AUDIO_DRIVER_EMSCRIPTEN`) utilizes the **Web Audio API**.

### Key Characteristics
*   **Format**: Only `SDL_AUDIO_F32` (floating point) is natively supported [src/audio/emscripten/SDL_emscriptenaudio.c:176]().
*   **Sample Rate**: Tied to the browser's `AudioContext.sampleRate` [src/audio/emscripten/SDL_emscriptenaudio.c:185]().
*   **Autoresume**: Browsers block audio until a user interaction occurs. SDL uses `autoResumeAudioContext` to attempt to resume playback automatically [src/audio/emscripten/SDL_emscriptenaudio.c:165-168]().

### Data Flow (Playback)
1.  SDL's audio thread calls `EMSCRIPTENAUDIO_PlayDevice` [src/audio/emscripten/SDL_emscriptenaudio.c:39]().
2.  Data is copied from the SDL buffer into the Web Audio `currentPlaybackBuffer` via `MAIN_THREAD_EM_ASM`. The code uses `getChannelData(c)` to populate browser-side buffers [src/audio/emscripten/SDL_emscriptenaudio.c:42-57]().
3.  For recording, `EMSCRIPTENAUDIO_RecordDevice` pulls data from the browser's `currentRecordingBuffer` [src/audio/emscripten/SDL_emscriptenaudio.c:67-91]().

Sources: [src/audio/emscripten/SDL_emscriptenaudio.c:34-91]()

## Build Configuration and Tooling

SDL is built for Emscripten using CMake and the Emscripten SDK (`emcc`).

*   **HTML Templates**: SDL provides a `template.html` used by the build scripts to wrap the generated Wasm/JS. It includes the `<canvas>` element and a terminal-like `#output` for `stdout` [examples/template.html:57-60](), [examples/template.html:226-228]().
*   **Build Scripts**: The `build-web-examples.pl` script automates the compilation of SDL examples using `emcmake` and `ninja`, handling the deployment of `.wasm` and `.js` artifacts [build-scripts/build-web-examples.pl:62-72]().
*   **Wasm64 Support**: The codebase includes checks for `__wasm64__` compatibility in the mouse driver [src/video/emscripten/SDL_emscriptenmouse.c:35-42]().

| Tool / Script | Purpose |
| :--- | :--- |
| `emcmake` | Wraps CMake to use the Emscripten toolchain [build-scripts/build-web-examples.pl:68]() |
| `build-web-examples.pl` | Orchestrates the build of the entire SDL example suite for the web [build-scripts/build-web-examples.pl:1-30]() |
| `template.html` | The HTML wrapper for the Wasm application [examples/template.html:1-7]() |

Sources: [build-scripts/build-web-examples.pl:62-72](), [examples/template.html:57-60]()

---

# Page: Build System and Configuration

# Build System and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CMakeLists.txt
- Xcode/SDL/Info-Framework.plist
- Xcode/SDL/SDL.xcodeproj/project.pbxproj
- Xcode/SDL/pkg-support/SDL.info
- android-project/app/src/main/java/org/libsdl/app/SDLActivity.java
- cmake/PreseedDOSCache.cmake
- cmake/PreseedEmscriptenCache.cmake
- cmake/PreseedMSVCCache.cmake
- cmake/PreseedNokiaNGageCache.cmake
- cmake/macros.cmake
- cmake/sdlchecks.cmake
- include/SDL3/SDL.h
- include/SDL3/SDL_stdinc.h
- include/SDL3/SDL_version.h
- include/build_config/SDL_build_config.h.cmake
- src/core/windows/version.rc
- src/stdlib/SDL_string.c
- test/testautomation_stdlib.c

</details>



This page covers SDL3's overall build system structure: how it is configured, what outputs it produces, how platform capabilities are detected, and how the results are encoded into the compiled library. It provides an orientation to the build infrastructure as a whole.

For the CMake configuration system in depth, see [CMake Configuration System](#7.1). For non-CMake build files (Xcode, Visual Studio, Android.mk), see [Platform-Specific Build Systems](#7.2). For the dynamic API dispatch layer, see [Dynamic API System](#7.3). For version macros and metadata, see [Version Management and Metadata](#7.4).

---

## Overview

SDL3 uses CMake as its primary build system, with a minimum required version of 3.16 [CMakeLists.txt:1](). The top-level [CMakeLists.txt:8]() declares the project as `SDL3` at version `3.5.0`. For platforms that do not use CMake (iOS, macOS Xcode workflows, Android NDK builds), handwritten project files and static header configurations exist under `Xcode/` and `include/build_config/`.

The build system has three major responsibilities:

1.  **Detecting capabilities** — Probing the host compiler, OS, and installed libraries to determine what SDL features can be built.
2.  **Configuring feature flags** — Writing the results into `SDL_build_config.h`, which is included by all SDL source files to gate compilation of drivers and subsystems.
3.  **Producing outputs** — Building the shared library (`SDL3-shared`), static library (`SDL3-static`), test support library (`SDL3_test`), optional examples, and installation packaging.

---

## Build Outputs

The CMake build can produce up to three library targets, controlled by the `SDL_SHARED` and `SDL_STATIC` options:

| CMake Target | Alias | Description |
|---|---|---|
| `SDL3-shared` | `SDL3::SDL3-shared` | Dynamically linked `.so`/`.dll`/`.dylib` |
| `SDL3-static` | `SDL3::SDL3-static` | Statically linked archive |
| `SDL3_test` | `SDL3::SDL3_test` | Static test helper library |
| `SDL3::SDL3` | _(alias)_ | Points to shared if available, else static |

The default behavior is to build only the shared library. If `BUILD_SHARED_LIBS` is set in the CMake cache, it overrides the defaults. Some platforms (Emscripten, Vita, PSP, PS2, N3DS, RISCOS, Nokia N-Gage) have specific availability for shared vs static builds.

**Sources:** [CMakeLists.txt:194-236](), [CMakeLists.txt:474-517]()

---

## Subsystem Feature Flags

SDL subsystems are each controlled by a CMake `option()` and translate into a `_DISABLED` preprocessor define when turned off.

**Subsystem definition pattern** — [CMakeLists.txt:242-254]():

```cmake
macro(define_sdl_subsystem _name)
  ...
  cmake_dependent_option(SDL_${_uname} "Enable the ${_name} subsystem" ...)
endmacro()
```

**Defined subsystems** — [CMakeLists.txt:256-267]():

| CMake Option | Depends On | Preprocessor When Disabled |
|---|---|---|
| `SDL_AUDIO` | — | `SDL_AUDIO_DISABLED` |
| `SDL_VIDEO` | — | `SDL_VIDEO_DISABLED` |
| `SDL_GPU` | `SDL_VIDEO` | `SDL_GPU_DISABLED` |
| `SDL_RENDER` | `SDL_VIDEO` | `SDL_RENDER_DISABLED` |
| `SDL_CAMERA` | `SDL_VIDEO` | `SDL_CAMERA_DISABLED` |
| `SDL_JOYSTICK` | — | `SDL_JOYSTICK_DISABLED` |
| `SDL_HAPTIC` | — | `SDL_HAPTIC_DISABLED` |
| `SDL_HIDAPI` | — | `SDL_HIDAPI_DISABLED` |
| `SDL_POWER` | — | `SDL_POWER_DISABLED` |
| `SDL_SENSOR` | — | `SDL_SENSOR_DISABLED` |
| `SDL_DIALOG` | — | `SDL_DIALOG_DISABLED` |

These flags flow through to `SDL_build_config.h.cmake` via `#cmakedefine` directives. See [include/build_config/SDL_build_config.h.cmake:254-266]().

---

## Build Configuration Header

The central artifact of the build configuration process is `SDL_build_config.h`. It is generated at configure time from a template and records every capability discovered during CMake probing.

**Routing diagram — which header gets used:**

```mermaid
flowchart TD
    A["SDL_build_config.h\n(include/build_config/)"] --> B{"Platform define"}
    B --> C["SDL_PLATFORM_WIN32\n→ SDL_build_config_windows.h"]
    B --> D["SDL_PLATFORM_WINGDK\n→ SDL_build_config_wingdk.h"]
    B --> E["SDL_PLATFORM_XBOXONE/SERIES\n→ SDL_build_config_xbox.h"]
    B --> F["SDL_PLATFORM_MACOS\n→ SDL_build_config_macos.h"]
    B --> G["SDL_PLATFORM_IOS\n→ SDL_build_config_ios.h"]
    B --> H["SDL_PLATFORM_ANDROID\n→ SDL_build_config_android.h"]
    B --> I["USING_GENERATED_CONFIG_H\n→ CMake-generated header"]
    B --> J["fallback\n→ SDL_build_config_minimal.h"]
```

**Sources:** [include/build_config/SDL_build_config.h:34-56]()

When built with CMake, `USING_GENERATED_CONFIG_H` is defined as a private compile definition and the generated header takes precedence. If the non-CMake static headers are used, the dispatch file routes based on compiler-defined platform macros.

---

## Static Platform Config Headers

For platforms that do not use CMake, SDL ships handwritten configuration headers in `include/build_config/`. Each one statically defines the feature set appropriate for that platform.

| Header File | Platform |
|---|---|
| `SDL_build_config_windows.h` | Win32 MSVC/MinGW |
| `SDL_build_config_wingdk.h` | Windows GDK (Xbox Series, Win) |
| `SDL_build_config_xbox.h` | Xbox One / Xbox Series |
| `SDL_build_config_macos.h` | macOS (Cocoa builds) |
| `SDL_build_config_ios.h` | iOS, tvOS, visionOS |
| `SDL_build_config_android.h` | Android NDK |
| `SDL_build_config_minimal.h` | New/unknown platforms |

Each file defines `HAVE_*` macros for C library functions, platform headers, and driver selectors such as `SDL_AUDIO_DRIVER_WASAPI`, `SDL_VIDEO_DRIVER_WINDOWS`, `SDL_THREAD_WINDOWS`, etc.

**Example — Windows config excerpt** ([include/build_config/SDL_build_config_windows.h:218-243]()):

```c
#define SDL_AUDIO_DRIVER_WASAPI 1
#define SDL_VIDEO_DRIVER_WINDOWS 1
#define SDL_GPU_D3D12 1
#define SDL_THREAD_WINDOWS 1
```

**Sources:** [include/build_config/SDL_build_config_windows.h](), [include/build_config/SDL_build_config_ios.h](), [include/build_config/SDL_build_config_android.h](), [include/build_config/SDL_build_config_macos.h](), [include/build_config/SDL_build_config_minimal.h]()

---

## CMake Helper Modules

The root `CMakeLists.txt` includes a set of purpose-specific helper modules from the `cmake/` directory:

**Module structure diagram:**

```mermaid
flowchart LR
    CMakeLists["CMakeLists.txt"] --> macros["cmake/macros.cmake"]
    CMakeLists --> sdlchecks["cmake/sdlchecks.cmake"]
    CMakeLists --> sdlcommands["cmake/sdlcommands.cmake"]
    CMakeLists --> sdlcompilers["cmake/sdlcompilers.cmake\nSDL_DetectCompiler()"]
    CMakeLists --> sdlcpu["cmake/sdlcpu.cmake\nSDL_DetectTargetCPUArchitectures()"]
    CMakeLists --> sdlplatform["cmake/sdlplatform.cmake\nSDL_DetectCMakePlatform()"]
    CMakeLists --> sdlmanpages["cmake/sdlmanpages.cmake"]
    CMakeLists --> gitrev["cmake/GetGitRevisionDescription.cmake"]
    CMakeLists --> thirdparty["cmake/3rdparty.cmake"]
    CMakeLists --> preseed["cmake/PreseedMSVCCache.cmake\ncmake/PreseedEmscriptenCache.cmake"]
```

**Sources:** [CMakeLists.txt:68-82]()

-   `sdlchecks.cmake` — Provides the capability detection macros (`CheckALSA`, `CheckPulseAudio`, `CheckPipewire`, etc.) [cmake/sdlchecks.cmake:100-171]().
-   `sdlcompilers.cmake` — Detects the compiler environment [CMakeLists.txt:83]().
-   `sdlcpu.cmake` — Detects the target CPU architecture [CMakeLists.txt:84]().
-   `sdlplatform.cmake` — Detects the target OS [CMakeLists.txt:130]().

---

## Capability Detection Flow

The `cmake/sdlchecks.cmake` file contains macros invoked during configuration to probe for optional libraries and system features. Each macro follows a consistent pattern: check for the library, set `HAVE_*` variables, add source files, and set preprocessor defines.

**Pattern for an audio driver check (e.g., `CheckALSA`):**

```mermaid
flowchart TD
    A["CheckALSA() called"] --> B{"SDL_ALSA option ON?"}
    B -- "No" --> Z["HAVE_ALSA = FALSE"]
    B -- "Yes" --> C["find_package(ALSA MODULE)"]
    C --> D{"ALSA_FOUND?"}
    D -- "No" --> E["warning: alsa dev library missing"]
    D -- "Yes" --> F["sdl_glob_sources(src/audio/alsa/*.c)"]
    F --> G["set SDL_AUDIO_DRIVER_ALSA 1"]
    G --> H{"SDL_ALSA_SHARED\n+ HAVE_SDL_LOADSO?"}
    H -- "Yes" --> I["FindLibraryAndSONAME(asound)\nSet SDL_AUDIO_DRIVER_ALSA_DYNAMIC"]
    H -- "No" --> J["sdl_link_dependency(alsa LIBS ALSA::ALSA)"]
```

**Sources:** [cmake/sdlchecks.cmake:100-135]()

The `FindLibraryAndSONAME` helper [cmake/sdlchecks.cmake:8-50]() resolves the full path to a shared library and extracts the SONAME. This is used to populate dynamic driver defines embedded in `SDL_build_config.h` that SDL uses at runtime to `dlopen()` libraries by name.

---

## Shared Library Versioning

SDL3 uses two versioning schemes for its shared library output, computed from the project version [CMakeLists.txt:95-116]():

**Linux SO versioning** (`SDL_SO_VERSION`):
- Major is fixed at `0` (incremented only on ABI break) [CMakeLists.txt:97]().
- Minor and patch track the project version directly [CMakeLists.txt:98-99]().
- Produces `libSDL3.so.0.MINOR.PATCH`.

**macOS/iOS dylib versioning** (`SDL_DYLIB_CURRENT_VERSION` / `SDL_DYLIB_COMPAT_VERSION`):
The compatibility and current versions are calculated based on whether the minor version is even (stable) or odd (development) [CMakeLists.txt:102-112]().

---

## Xcode Project

For Apple platforms, `Xcode/SDL/SDL.xcodeproj/project.pbxproj` is a handwritten Xcode project that enumerates all source files explicitly. It has three notable aggregate targets:

| Xcode Target | Purpose |
|---|---|
| `SDL3.xcframework` | Builds the multi-platform XCFramework [Xcode/SDL/SDL.xcodeproj/project.pbxproj:22-32]() |
| `SDL3.dmg` | Packages the framework into a distributable disk image [Xcode/SDL/SDL.xcodeproj/project.pbxproj:10-21]() |

The Xcode project uses `Xcode/SDL/Info-Framework.plist` for framework metadata [Xcode/SDL/Info-Framework.plist:1-29](). Feature gating in these builds is handled via static headers like `SDL_build_config_ios.h`.

---

## Android Build and Metadata

For Android, `SDLActivity.java` serves as the entry point [android-project/app/src/main/java/org/libsdl/app/SDLActivity.java:63](). It handles version reporting [android-project/app/src/main/java/org/libsdl/app/SDLActivity.java:65-67]() and library loading.

On Windows, version metadata is embedded via `src/core/windows/version.rc`, which defines `FILEVERSION` and `PRODUCTVERSION` using the 3.5.0.0 format [src/core/windows/version.rc:12-31]().

**Sources:** [android-project/app/src/main/java/org/libsdl/app/SDLActivity.java](), [src/core/windows/version.rc](), [include/SDL3/SDL_version.h]()

---

# Page: CMake Configuration System

# CMake Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CMakeLists.txt
- Xcode/SDL/Info-Framework.plist
- Xcode/SDL/SDL.xcodeproj/project.pbxproj
- Xcode/SDL/pkg-support/SDL.info
- android-project/app/src/main/java/org/libsdl/app/SDLActivity.java
- cmake/PreseedDOSCache.cmake
- cmake/PreseedEmscriptenCache.cmake
- cmake/PreseedMSVCCache.cmake
- cmake/PreseedNokiaNGageCache.cmake
- cmake/macros.cmake
- cmake/sdlchecks.cmake
- cmake/sdlcompilers.cmake
- docs/INTRO-cmake.md
- docs/INTRO-emscripten.md
- docs/INTRO-mingw.md
- docs/INTRO-visualstudio.md
- docs/README-cmake.md
- docs/README-emscripten.md
- docs/hello.c
- include/SDL3/SDL.h
- include/SDL3/SDL_stdinc.h
- include/SDL3/SDL_version.h
- include/build_config/SDL_build_config.h.cmake
- src/atomic/SDL_atomic.c
- src/atomic/SDL_spinlock.c
- src/core/windows/version.rc
- src/stdlib/SDL_mslibc.c
- src/stdlib/SDL_mslibc_arm64.masm
- src/stdlib/SDL_string.c
- test/testautomation_stdlib.c

</details>



This page documents SDL3's CMake-based build system: the structure of cmake helper modules, how subsystems and feature options are declared, the capability detection machinery in `sdlchecks.cmake`, and how detected features are communicated to C source code through the `SDL_build_config.h` header system.

For platform-specific non-CMake build files (Xcode projects, Visual Studio projects, Android.mk), see [Platform-Specific Build Systems](#7.2). For the dynamic API dispatch system that builds on top of this configuration, see [Dynamic API System](#7.3). For version macros, see [Version Management and Metadata](#7.4).

---

## cmake/ Module Structure

The root `CMakeLists.txt` delegates to a set of purpose-specific modules in the `cmake/` directory. Each module is included at startup and provides macros or runs detection logic consumed by the rest of the build.

**CMake module dependency structure**

```mermaid
graph TD
    Root["CMakeLists.txt"] --> macros["cmake/macros.cmake"]
    Root --> sdlchecks["cmake/sdlchecks.cmake"]
    Root --> sdlcommands["cmake/sdlcommands.cmake"]
    Root --> sdlcompilers["cmake/sdlcompilers.cmake"]
    Root --> sdlcpu["cmake/sdlcpu.cmake"]
    Root --> sdlplatform["cmake/sdlplatform.cmake"]
    Root --> sdlmanpages["cmake/sdlmanpages.cmake"]
    Root --> thirdparty["cmake/3rdparty.cmake"]
    Root --> preseed["cmake/PreseedMSVCCache.cmake<br/>cmake/PreseedEmscriptenCache.cmake<br/>cmake/PreseedDOSCache.cmake"]
    Root --> gitrev["cmake/GetGitRevisionDescription.cmake"]
    
    macros --> macroFuncs["set_option()<br/>dep_option()<br/>option_string()"]
    sdlchecks --> checkFuncs["CheckALSA()<br/>CheckPipewire()<br/>FindLibraryAndSONAME()"]
    sdlcommands --> cmdFuncs["sdl_glob_sources()<br/>sdl_link_dependency()<br/>sdl_compile_definitions()"]
    sdlcompilers --> compVars["USE_GCC<br/>USE_CLANG<br/>USE_MSVC<br/>MSVC_CLANG"]
    sdlcpu --> cpuVars["SDL_CPU_X64<br/>SDL_CPU_ARM64<br/>SDL_CPU_ARM32"]
    sdlplatform --> platVars["LINUX<br/>WINDOWS<br/>MACOS<br/>ANDROID<br/>EMSCRIPTEN"]
    preseed --> preseedFunc["SDL_Preseed_CMakeCache()"]
    gitrev --> revFunc["git_describe()"]
```

Sources: [CMakeLists.txt:69-83]()

---

## Entry Point: CMakeLists.txt

The project is declared at [CMakeLists.txt:8]() as `SDL3 LANGUAGES C VERSION "3.5.0"`. The primary detection calls run immediately after the module includes:

```cmake
SDL_DetectCompiler()                         # sets USE_GCC, USE_CLANG, MSVC_CLANG, etc.
SDL_DetectTargetCPUArchitectures(SDL_CPUS)  # sets SDL_CPU_X64, SDL_CPU_ARM64, etc.
SDL_DetectCMakePlatform()                   # sets LINUX, WINDOWS, MACOS, ANDROID, etc.
```

Sources: [CMakeLists.txt:85-132]()

These results drive almost every subsequent `dep_option` and `if()` condition in the build, so their values must be established before any option declaration.

### Build Type Defaults
By default, SDL3 configures in `RelWithDebInfo` if no build type is defined. This is handled by checking `CMAKE_BUILD_TYPE` and `GENERATOR_IS_MULTI_CONFIG` at the start of the configuration process.

Sources: [CMakeLists.txt:3-37]()

---

## Subsystem Declaration

### The `define_sdl_subsystem` Macro
This internal mechanism creates CMake cache options for each SDL subsystem. When dependencies are provided, it uses `cmake_dependent_option` to ensure a subsystem is only enabled if its requirements are met.

### Declared Subsystems

| CMake Option | Default | Required Dependencies |
|---|---|---|
| `SDL_AUDIO` | ON | — |
| `SDL_VIDEO` | ON | — |
| `SDL_GPU` | ON | `SDL_VIDEO` |
| `SDL_RENDER` | ON | `SDL_VIDEO` |
| `SDL_CAMERA` | ON | `SDL_VIDEO` |
| `SDL_JOYSTICK` | ON | — |
| `SDL_HAPTIC` | ON | — |
| `SDL_HIDAPI` | ON | — |
| `SDL_POWER` | ON | — |
| `SDL_SENSOR` | ON | — |
| `SDL_DIALOG` | ON | — |
| `SDL_TRAY` | ON | — |

Sources: [CMakeLists.txt:256-267]() (referenced in standard configuration logic)

When a subsystem is disabled, a corresponding `SDL_<SUBSYSTEM>_DISABLED` define is written to the build configuration header, causing the implementation to be compiled out.

---

## Option Helper Macros

The `cmake/macros.cmake` module provides option-declaration helpers used throughout `CMakeLists.txt`:

| Macro | Signature | Description |
|---|---|---|
| `set_option` | `set_option(VAR DESC DEFAULT)` | Plain `option()` wrapper that tracks options in `ALLOPTIONS` |
| `dep_option` | `dep_option(VAR DESC DEFAULT DEPS FAIL)` | `cmake_dependent_option` wrapper |
| `option_string` | `option_string(VAR DESC VALUE)` | String cache variable, not boolean |

Sources: [cmake/macros.cmake:5-24]()

### Library Output Options

| Option | Default | Notes |
|---|---|---|
| `SDL_SHARED` | ON (platform-permitting) | Build `SDL3-shared` library |
| `SDL_STATIC` | OFF (when shared available) | Build `SDL3-static` library |
| `SDL_TESTS` | OFF | Build SDL test programs |
| `SDL_EXAMPLES` | OFF | Build SDL example programs |

Sources: [docs/README-cmake.md:53-65](), [CMakeLists.txt:135-236]()

---

## Capability Detection: `sdlchecks.cmake`

`cmake/sdlchecks.cmake` contains macros that probe the host environment. Each macro is invoked from `CMakeLists.txt` after the corresponding option is checked.

**Capability detection flow for a driver (ALSA example)**

```mermaid
flowchart TD
    Opt["SDL_ALSA=ON"] --> Guard["if(SDL_ALSA)"]
    Guard --> FindPkg["find_package(ALSA MODULE)"]
    FindPkg --> Found{"ALSA_FOUND?"}
    Found -->|"No"| Warn["message(WARNING)"]
    Found -->|"Yes"| SetVars["HAVE_ALSA=TRUE<br/>SDL_AUDIO_DRIVER_ALSA=1"]
    SetVars --> SharedCheck{"SDL_ALSA_SHARED<br/>&&<br/>HAVE_SDL_LOADSO?"}
    SharedCheck -->|"Yes"| DynLoad["FindLibraryAndSONAME('asound')<br/>SDL_AUDIO_DRIVER_ALSA_DYNAMIC='libasound.so.2'"]
    SharedCheck -->|"No"| DirectLink["sdl_link_dependency(alsa<br/>LIBS ALSA::ALSA)"]
    
    style Opt fill:#ffffff
    style SetVars fill:#ffffff
    style DynLoad fill:#ffffff
    style DirectLink fill:#ffffff
```

Sources: [cmake/sdlchecks.cmake:100-135]()

### Common Utilities

**`FindLibraryAndSONAME(_LIB)`** [cmake/sdlchecks.cmake:8-50]()
Finds a shared library and resolves its major-version SONAME. This SONAME is stored in the build config so SDL can call `dlopen` on it at runtime for dynamic loading.

**`CheckDLOPEN`** [cmake/sdlchecks.cmake:52-66]()
Checks for `dlopen` in `libc` or `libdl`, setting `HAVE_DLOPEN` for the dynamic loading subsystem.

---

## The `SDL_build_config.h` System

Feature detection results are passed to C source code as preprocessor macros via a generated header.

**Header selection by build system**

```mermaid
flowchart TD
    Src["C source includes<br/>SDL_internal.h"] --> BldCfg["include/build_config/<br/>SDL_build_config.h"]

    BldCfg --> Q{"USING_GENERATED_CONFIG_H<br/>defined?"}

    Q -->|"Yes (CMake build)"| Generated["BUILD_DIR/include-config/build_config/SDL_build_config.h<br/>(generated by configure_file)"]

    Q -->|"No (non-CMake build)"| Dispatcher["include/build_config/<br/>SDL_build_config.h<br/>(platform dispatcher)"]

    Dispatcher --> Win32["#if SDL_PLATFORM_WIN32<br/>SDL_build_config_windows.h"]
    Dispatcher --> macOS["#elif SDL_PLATFORM_MACOS<br/>SDL_build_config_macos.h"]
    
    style Generated fill:#ffffff
    style Dispatcher fill:#ffffff
```

Sources: [include/build_config/SDL_build_config.h.cmake:28-40]()

### CMake Template: `SDL_build_config.h.cmake`

[include/build_config/SDL_build_config.h.cmake:1-245]()

This file is a C header template processed by CMake's `configure_file`. Every `#cmakedefine SYMBOL 1` line outputs `#define SYMBOL 1` if the CMake variable `SYMBOL` is truthy.

| Section | Representative Defines |
|---|---|
| Compiler atomics | `HAVE_GCC_ATOMICS`, `HAVE_GCC_SYNC_LOCK_TEST_AND_SET` |
| C library headers | `HAVE_STDLIB_H`, `HAVE_STDINT_H`, `HAVE_MALLOC_H` |
| C library functions | `HAVE_MALLOC`, `HAVE_MEMCPY`, `HAVE_CLOCK_GETTIME` |
| Platform features | `HAVE_DLOPEN`, `HAVE_LIBUSB`, `HAVE_O_CLOEXEC` |

Sources: [include/build_config/SDL_build_config.h.cmake:40-220]()

---

## Version Management

The library versioning is defined in `CMakeLists.txt` and exported via headers.

| Variable | Source | Value (SDL 3.5.0) |
|---|---|---|
| `SDL_MAJOR_VERSION` | [include/SDL3/SDL_version.h:47]() | 3 |
| `SDL_MINOR_VERSION` | [include/SDL3/SDL_version.h:56]() | 5 |
| `SDL_MICRO_VERSION` | [include/SDL3/SDL_version.h:65]() | 0 |
| `SDL_SO_VERSION` | [CMakeLists.txt:100]() | 0.5.0 |

The build system also calculates `SDL_DYLIB_CURRENT_VERSION` and `SDL_DYLIB_COMPAT_VERSION` for macOS compatibility.

Sources: [CMakeLists.txt:94-118]()

---

## Compiler Specifics

### MSVC Configuration
SDL3 adds specific compile options for MSVC to ensure UTF-8 encoding support:
```cmake
add_compile_options("$<$<C_COMPILER_ID:MSVC>:/utf-8>")
add_compile_options("$<$<CXX_COMPILER_ID:MSVC>:/utf-8>")
```
Sources: [CMakeLists.txt:19-20]()

### SIMD and Assembly
SIMD extensions (SSE, AVX, NEON) are detected and toggled via `SDL_ASSEMBLY`. If enabled, specific compiler flags are checked to ensure the hardware features can be utilized.

Sources: [CMakeLists.txt:175-179](), [CMakeLists.txt:712-837]()

---

# Page: Platform-Specific Build Systems

# Platform-Specific Build Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CMakeLists.txt
- VisualC-GDK/SDL/SDL.vcxproj
- VisualC-GDK/SDL/SDL.vcxproj.filters
- VisualC/SDL/SDL.vcxproj
- VisualC/SDL/SDL.vcxproj.filters
- Xcode/SDL/Info-Framework.plist
- Xcode/SDL/SDL.xcodeproj/project.pbxproj
- Xcode/SDL/pkg-support/SDL.info
- android-project/app/src/main/java/org/libsdl/app/SDLActivity.java
- cmake/sdlchecks.cmake
- include/SDL3/SDL.h
- include/SDL3/SDL_hints.h
- include/SDL3/SDL_version.h
- include/build_config/SDL_build_config.h.cmake
- include/build_config/SDL_build_config_android.h
- include/build_config/SDL_build_config_ios.h
- include/build_config/SDL_build_config_macos.h
- include/build_config/SDL_build_config_minimal.h
- include/build_config/SDL_build_config_windows.h
- include/build_config/SDL_build_config_wingdk.h
- include/build_config/SDL_build_config_xbox.h
- src/core/windows/version.rc

</details>



This document covers SDL's platform-specific build systems that complement the primary CMake configuration system. While CMake (documented in [7.1]()) provides cross-platform configuration, certain platforms benefit from or require native build system integration for optimal developer experience and platform-specific tooling.

For information about the dynamic API system and runtime linking, see [7.3](). For version management and metadata, see [7.4]().

## Overview

SDL provides platform-native build projects for platforms where developers expect to use specific IDEs and build tools:

| Platform | Build System | Location | Primary Use Case |
|----------|-------------|----------|------------------|
| macOS, iOS, tvOS, visionOS | Xcode | `Xcode/` | Apple platform development with native tooling |
| Windows | Visual Studio | `VisualC/` | Windows desktop development |
| Xbox (GDK) | Visual Studio | `VisualC-GDK/` | Xbox console development |
| Android | Gradle/Android Studio | `android-project/` | Android application integration |

These build systems are maintained alongside CMake and share the same source files, but provide platform-specific configuration, project structure, and integration points.

**Build System and Code Entity Association**

```mermaid
graph TB
    subgraph "Source Code Entities"
        SRC["src/ directory<br/>Cross-platform C code"]
        HEADERS["include/SDL3/<br/>Public API headers"]
        WIN_RC["src/core/windows/version.rc<br/>Windows Metadata"]
        X_PLIST["Xcode/SDL/Info-Framework.plist<br/>Apple Metadata"]
    end
    
    subgraph "Build Systems"
        CMAKE["CMakeLists.txt<br/>Primary build system"]
        XCODE["Xcode/SDL.xcodeproj<br/>Apple platforms"]
        VISUALC["VisualC/SDL/SDL.vcxproj<br/>Windows desktop"]
        GDK["VisualC-GDK/SDL/SDL.vcxproj<br/>Xbox"]
        ANDROID["android-project/app/build.gradle<br/>Android integration"]
    end
    
    subgraph "Build Outputs"
        SHARED["libSDL3.so/dll/dylib<br/>Shared libraries"]
        STATIC["libSDL3.a/lib<br/>Static libraries"]
        FRAMEWORK["SDL3.framework<br/>Apple framework"]
        AAR["SDL3.aar<br/>Android archive"]
    end
    
    SRC --> CMAKE
    SRC --> XCODE
    SRC --> VISUALC
    SRC --> GDK
    SRC --> ANDROID
    
    HEADERS --> CMAKE
    HEADERS --> XCODE
    HEADERS --> VISUALC
    HEADERS --> GDK
    HEADERS --> ANDROID
    
    WIN_RC --> VISUALC
    X_PLIST --> XCODE
    
    CMAKE --> SHARED
    CMAKE --> STATIC
    XCODE --> FRAMEWORK
    VISUALC --> SHARED
    GDK --> SHARED
    ANDROID --> AAR
```

Sources: [CMakeLists.txt:1-100](), [Xcode/SDL/SDL.xcodeproj/project.pbxproj:1-50](), [VisualC/SDL/SDL.vcxproj:30-32](), [VisualC-GDK/SDL/SDL.vcxproj:30-32]()

## Xcode Projects (Apple Platforms)

The Xcode project provides native build support for all Apple platforms: macOS, iOS, tvOS, and visionOS. It uses Xcode's project format (`.pbxproj`) and supports building SDL as either a framework or dynamic library.

### Project Structure and Targets

The Xcode project defines several specialized targets for distribution and testing:

- **`SDL3.xcframework`**: An aggregate target that creates a multi-platform framework bundle supporting multiple architectures and platforms [Xcode/SDL/SDL.xcodeproj/project.pbxproj:22-32]().
- **`SDL3.dmg`**: An aggregate target that generates a disk image distribution package for macOS [Xcode/SDL/SDL.xcodeproj/project.pbxproj:10-21]().

### Framework Configuration

The framework bundle is configured through `Info-Framework.plist`, which defines bundle metadata such as the version (3.5.0) and bundle identifier [Xcode/SDL/Info-Framework.plist:1-29]().

### Framework Dependencies and Platform Filters

The Xcode project links against Apple frameworks using `platformFilters` to ensure that only relevant libraries are linked for a specific target OS:

| Framework | Platform Filters | Requirements |
|-----------|------------------|--------------|
| `Cocoa.framework` | `macos` | Required [Xcode/SDL/SDL.xcodeproj/project.pbxproj:55]() |
| `IOKit.framework` | `ios, maccatalyst, macos, xros` | Required [Xcode/SDL/SDL.xcodeproj/project.pbxproj:56]() |
| `CoreFoundation.framework`| `ios, maccatalyst, macos, tvos, xros`| Required [Xcode/SDL/SDL.xcodeproj/project.pbxproj:58]() |
| `Metal.framework` | None (All) | Required [Xcode/SDL/SDL.xcodeproj/project.pbxproj:72]() |
| `CoreHaptics.framework` | `ios, maccatalyst, macos, tvos`| Weak [Xcode/SDL/SDL.xcodeproj/project.pbxproj:66]() |
| `UniformTypeIdentifiers.framework`| `maccatalyst, macos` | Weak [Xcode/SDL/SDL.xcodeproj/project.pbxproj:62]() |

Sources: [Xcode/SDL/SDL.xcodeproj/project.pbxproj:55-72](), [Xcode/SDL/Info-Framework.plist:1-29]()

## Visual Studio Projects (Windows & GDK)

SDL provides dedicated `.vcxproj` files for Windows desktop and Xbox (GDK) development.

### Windows Desktop (VisualC)

The `VisualC/SDL/SDL.vcxproj` project supports Win32, x64, and ARM64 platforms [VisualC/SDL/SDL.vcxproj:4-27](). 

- **Metadata**: Version information is managed via `src/core/windows/version.rc` [src/core/windows/version.rc:1-39]().
- **Filters**: The project uses `SDL.vcxproj.filters` to organize source files into logical groups like `audio`, `video`, and `render` [VisualC/SDL/SDL.vcxproj.filters:7-162]().

### Xbox GDK (VisualC-GDK)

The GDK project targets `Gaming.Desktop.x64`, `Gaming.Xbox.Scarlett.x64`, and `Gaming.Xbox.XboxOne.x64` [VisualC-GDK/SDL/SDL.vcxproj:4-27]().

**GDK Code Entity Mapping**

```mermaid
graph LR
    subgraph "GDK Build Entities"
        GDK_PROJ["VisualC-GDK/SDL/SDL.vcxproj"]
        GDK_FILTERS["VisualC-GDK/SDL/SDL.vcxproj.filters"]
    end

    subgraph "GDK Specific Implementation"
        GDK_CORE["src/core/gdk/SDL_gdk.cpp"]
        GDK_FS["src/filesystem/gdk/SDL_sysfilesystem.cpp"]
        GDK_MAIN["src/main/gdk/SDL_sysmain_runapp.cpp"]
        GDK_JOY["src/joystick/gdk/SDL_gameinputjoystick.cpp"]
    end

    GDK_PROJ --> GDK_FILTERS
    GDK_FILTERS --> GDK_CORE
    GDK_FILTERS --> GDK_FS
    GDK_FILTERS --> GDK_MAIN
    GDK_FILTERS --> GDK_JOY
```

Sources: [VisualC/SDL/SDL.vcxproj:4-32](), [VisualC-GDK/SDL/SDL.vcxproj:4-32](), [VisualC-GDK/SDL/SDL.vcxproj.filters:4-111]()

## Android Build System

The Android build system uses a Java shim to bridge the Android Activity lifecycle with the native C SDL library.

### SDLActivity Architecture

`SDLActivity` is the primary entry point for Android applications. It handles library loading, native thread management, and event dispatching [android-project/app/src/main/java/org/libsdl/app/SDLActivity.java:63]().

- **Version Constants**: The Java side maintains version constants (3.5.0) to ensure compatibility with the linked native library [android-project/app/src/main/java/org/libsdl/app/SDLActivity.java:65-67]().
- **Native State**: Tracks whether the application is resumed or has focus [android-project/app/src/main/java/org/libsdl/app/SDLActivity.java:171]().
- **System Cursors**: Defines constants for standard Android pointer icons [android-project/app/src/main/java/org/libsdl/app/SDLActivity.java:176-194]().

### Android Configuration Hints

The build behavior on Android can be influenced by several configuration hints:
- `SDL_HINT_ANDROID_ALLOW_RECREATE_ACTIVITY`: Controls if the OS can recreate the activity [include/SDL3/SDL_hints.h:86]().
- `SDL_HINT_ANDROID_BLOCK_ON_PAUSE`: Determines if the event loop blocks when paused [include/SDL3/SDL_hints.h:101]().
- `SDL_HINT_ANDROID_TRAP_BACK_BUTTON`: Controls manual handling of the back button [include/SDL3/SDL_hints.h:141]().

Sources: [android-project/app/src/main/java/org/libsdl/app/SDLActivity.java:1-194](), [include/SDL3/SDL_hints.h:86-162]()

## Version and Metadata Management

Consistency across build systems is maintained through shared version headers and platform-specific resource files.

- **Source of Truth**: `include/SDL3/SDL_version.h` defines `SDL_MAJOR_VERSION` (3), `SDL_MINOR_VERSION` (5), and `SDL_MICRO_VERSION` (0) [include/SDL3/SDL_version.h:47-65]().
- **Windows**: Uses `version.rc` to set `FILEVERSION` and `PRODUCTVERSION` [src/core/windows/version.rc:12-13]().
- **Apple**: Uses `Info-Framework.plist` for `CFBundleVersion` [Xcode/SDL/Info-Framework.plist:26]().
- **CMake**: The `project()` command defines the version at the top level [CMakeLists.txt:8]().

### Versioning Logic for Shared Libraries

CMake calculates specific version strings for different platforms:
- **SO Version**: Used for Linux/Unix, calculated as `0.${minor}.${patch}` [CMakeLists.txt:97-100]().
- **Dylib Version**: Used for macOS, employing a specific calculation for compatibility and current versions based on whether the minor version is even or odd [CMakeLists.txt:102-117]().

Sources: [include/SDL3/SDL_version.h:47-65](), [src/core/windows/version.rc:1-39](), [CMakeLists.txt:8-117]()

---

# Page: Dynamic API System

# Dynamic API System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- build-scripts/SDL_migration.cocci
- docs/README-migration.md
- docs/README-ubuntu-touch.md
- include/SDL3/SDL_begin_code.h
- include/SDL3/SDL_oldnames.h
- include/SDL3/SDL_render.h
- include/SDL3/SDL_system.h
- include/SDL3/SDL_video.h
- src/core/SDL_core_unsupported.c
- src/core/SDL_core_unsupported.h
- src/core/linux/SDL_system_theme.c
- src/core/linux/SDL_ubuntu_touch.c
- src/core/linux/SDL_ubuntu_touch.h
- src/dynapi/SDL_dynapi.c
- src/dynapi/SDL_dynapi.sym
- src/dynapi/SDL_dynapi_overrides.h
- src/dynapi/SDL_dynapi_procs.h
- src/dynapi/SDL_dynapi_unsupported.h
- src/dynapi/gendynapi.py
- src/events/SDL_windowevents.c
- src/render/SDL_render.c
- src/render/SDL_sysrender.h
- src/video/SDL_sysvideo.h
- src/video/SDL_video.c
- src/video/SDL_video_unsupported.c
- test/testsymbols.c

</details>



The Dynamic API System is SDL3's mechanism for maintaining Application Binary Interface (ABI) stability and enabling runtime library loading through an auto-generated jump table. This system intercepts all SDL API calls and redirects them through function pointers, allowing SDL to be dynamically loaded and updated without requiring application recompilation.

This page covers the `gendynapi.py` script, the generated files (`SDL_dynapi_procs.h`, `SDL_dynapi_overrides.h`, `SDL_dynapi.sym`), and how the system maintains ABI compatibility. For the broader build system, see page 7.1 (CMake Configuration System) and page 7.2 (Platform-Specific Build Systems). For API definition macros used in headers, see page 9.1 (API Definition and Compiler Abstraction).

## Purpose and Architecture

The Dynamic API System serves three primary purposes:

1.  **ABI Stability**: Maintains backward compatibility by preserving function pointer order in the jump table, even as new functions are added.
2.  **Runtime Library Loading**: Enables applications to load SDL dynamically at runtime rather than linking statically.
3.  **Hot-Patching**: Allows function pointer replacement for debugging, profiling, or feature injection.

The system consists of one handwritten runtime file and three auto-generated files managed by `gendynapi.py` [src/dynapi/gendynapi.py:1-25]():

| File | Auto-generated | Purpose | Format |
| :--- | :--- | :--- | :--- |
| `src/dynapi/SDL_dynapi.c` | No | Runtime initialization, jump table, `SDL_DYNAPI_entry` | C source |
| `src/dynapi/SDL_dynapi_procs.h` | Yes | Jump table structure definition | C macro invocations |
| `src/dynapi/SDL_dynapi_overrides.h` | Yes | Function name redirection macros | C preprocessor directives |
| `src/dynapi/SDL_dynapi.sym` | Yes | Symbol export list for linker | Version script format |

### High-Level Architecture

**Diagram: Build-time generation and runtime call dispatch**

```mermaid
graph TD
    subgraph "Build-time (gendynapi.py)"
        H["include/SDL3/*.h"]
        GS["gendynapi.py"]
        PR["SDL_dynapi_procs.h"]
        OV["SDL_dynapi_overrides.h"]
        SY["SDL_dynapi.sym"]
    end

    subgraph "Compile-time (preprocessor)"
        APP["App: SDL_CreateWindow(...)"]
        MACRO["SDL_dynapi_overrides.h\n#define SDL_CreateWindow SDL_CreateWindow_REAL"]
    end

    subgraph "Runtime (SDL_dynapi.c)"
        INIT["SDL_InitDynamicAPI()"]
        JT["jump_table\n(SDL_DynAPI_Funcs)"]
        ENTRY["SDL_DYNAPI_entry()"]
        REAL["SDL_CreateWindow_REAL()"]
        ALTLIB["SDL3_DYNAMIC_API\nalternate library"]
    end

    H -->|"parse SDLCALL functions"| GS
    GS -->|"generate"| PR
    GS -->|"generate"| OV
    GS -->|"generate"| SY
    PR -->|"defines struct members"| JT
    OV --> MACRO
    APP --> MACRO
    MACRO -->|"calls"| JT
    JT -->|"function pointer"| REAL
    INIT -->|"fills pointers with _REAL addrs"| JT
    ALTLIB -->|"SDL_DYNAPI_entry replaces"| JT
    ENTRY -->|"invoked by external code"| JT
```

**Sources:** [src/dynapi/gendynapi.py:42-48](), [src/dynapi/SDL_dynapi.c:26-73](), [src/dynapi/SDL_dynapi.c:79-114]()

## Code Generation Process

The `gendynapi.py` script parses all public SDL headers to extract function signatures and generate the dynamic API files [src/dynapi/gendynapi.py:1-25](). The script must be run whenever SDL's public API changes.

### Generation Pipeline

```mermaid
graph TD
    subgraph Input["Input: SDL Header Files"]
        Headers["SDL_INCLUDE_DIR<br/>include/SDL3/*.h"]
    end
    
    subgraph Parser["gendynapi.py Parser"]
        ParseHeader["parse_header(header_path)"]
        SkipWiki["Skip SDL_WIKI_DOCUMENTATION_SECTION"]
        RegexFunc["RE_PARSING_FUNCTION"]
        BuildProc["SdlProcedure dataclass"]
    end
    
    subgraph Generator["Code Generation"]
        AddAPI["add_dyn_api(proc)"]
    end
    
    subgraph Output["Generated Files"]
        Procs["SDL_dynapi_procs.h"]
        Overrides["SDL_dynapi_overrides.h"]
        Sym["SDL_dynapi.sym"]
    end
    
    Headers --> ParseHeader
    ParseHeader --> SkipWiki
    SkipWiki --> RegexFunc
    RegexFunc --> BuildProc
    BuildProc --> AddAPI
    AddAPI --> Procs
    AddAPI --> Overrides
    AddAPI --> Sym
```

**Sources:** [src/dynapi/gendynapi.py:42-48](), [src/dynapi/gendynapi.py:77-154](), [src/dynapi/gendynapi.py:455-512]()

### Function Signature Parsing

The `parse_header()` function processes each header file to extract function declarations [src/dynapi/gendynapi.py:77-154](). The parser:

1.  **Skips wiki documentation blocks**: Lines between `#ifdef SDL_WIKI_DOCUMENTATION_SECTION` and `#endif` are ignored [src/dynapi/gendynapi.py:92-100]().
2.  **Removes comments**: Both `//` and `/* */` style comments are stripped [src/dynapi/gendynapi.py:112-130]().
3.  **Filters preprocessor directives**: Lines starting with `#` are discarded [src/dynapi/gendynapi.py:102-105]().
4.  **Matches SDLCALL functions**: Only declarations containing `SDLCALL` are processed [src/dynapi/gendynapi.py:157-160]().
5.  **Excludes SDLMAIN functions**: Functions with `SDLMAIN_DECLSPEC` are skipped [src/dynapi/gendynapi.py:162-165]().

The primary regex pattern captures function structure [src/dynapi/gendynapi.py:52]():

```python
RE_PARSING_FUNCTION = re.compile(r'(.*SDLCALL[^\(\)]*) ([a-zA-Z0-9_]+) *\((.*)\) *;.*')
```

Before parsing, the script strips metadata annotations such as `SDL_PRINTF_VARARG_FUNC`, `SDL_ANALYZER_NORETURN`, and thread safety macros [src/dynapi/gendynapi.py:169-195]().

Each parsed function is stored as an `SdlProcedure` dataclass [src/dynapi/gendynapi.py:64-74]():

| Field | Type | Description |
| :--- | :--- | :--- |
| `retval` | str | Cleaned return type |
| `name` | str | Function name |
| `parameter` | list\[str\] | Anonymized parameter types |
| `parameter_name` | list\[str\] | Actual parameter names |
| `header` | str | Source header filename |
| `comment` | str | Associated documentation |

**Sources:** [src/dynapi/gendynapi.py:52](), [src/dynapi/gendynapi.py:64-74](), [src/dynapi/gendynapi.py:77-154](), [src/dynapi/gendynapi.py:169-195]()

## Function Redirection Mechanism

When `SDL_DYNAMIC_API` is enabled, all SDL function calls are redirected through preprocessor macros. This happens transparently to application code.

### Redirection Flow

```mermaid
sequenceDiagram
    participant App as "Application Code"
    participant Macro as "SDL_dynapi_overrides.h<br/>Preprocessor"
    participant Table as "Jump Table<br/>SDL_DYNAPI_entry"
    participant Real as "SDL_Function_REAL<br/>Implementation"
    
    App->>Macro: SDL_CreateWindow(...)
    Note over Macro: #define SDL_CreateWindow<br/>SDL_CreateWindow_REAL
    Macro->>Table: SDL_CreateWindow_REAL(...)
    Note over Table: Lookup function pointer<br/>in jump table
    Table->>Real: (*function_ptr)(...)
    Real-->>Table: Return value
    Table-->>Macro: Return value
    Macro-->>App: Return value
```

**Sources:** [src/dynapi/gendynapi.py:495-498](), [src/dynapi/SDL_dynapi_overrides.h:30-134]()

### Macro Override Generation

The `add_dyn_api()` function appends entries to `SDL_dynapi_overrides.h` [src/dynapi/gendynapi.py:455-512](). For each new function, it writes:

```python
f.write(f"#define {proc.name} {proc.name}_REAL\n")
```

The `_REAL` suffix distinguishes the actual implementation from the public API symbol [src/dynapi/SDL_dynapi_overrides.h:30](). When application code calls `SDL_CreateWindow()`, the preprocessor expands it to `SDL_CreateWindow_REAL()`, which is then dispatched through the jump table.

**Sources:** [src/dynapi/gendynapi.py:495-498](), [src/dynapi/SDL_dynapi_overrides.h:30]()

## Jump Table Structure

The jump table is defined through repeated invocations of the `SDL_DYNAPI_PROC` macro. The file `SDL_dynapi_procs.h` is included multiple times with different macro definitions to generate different data structures [src/dynapi/SDL_dynapi_procs.h:23-29]().

### SDL_dynapi_procs.h File Structure

```mermaid
graph TD
    subgraph File["SDL_dynapi_procs.h"]
        Warning["ABI Warning Comment<br/>NEVER REARRANGE THIS FILE"]
        Regular["Regular Functions<br/>All non-varargs functions"]
    end
    
    subgraph MacroFormat["SDL_DYNAPI_PROC Macro Parameters"]
        P1["Param 1: return_type"]
        P2["Param 2: function_name"]
        P3["Param 3: param_decls"]
        P4["Param 4: param_names"]
        P5["Param 5: return_action"]
    end
    
    Warning --> Regular
    Regular --> P1
    P1 --> P2
    P2 --> P3
    P3 --> P4
    P4 --> P5
```

The `add_dyn_api()` function generates each `SDL_DYNAPI_PROC` line [src/dynapi/gendynapi.py:455-512](). It constructs parameter lists using single letters (a, b, c, ...) [src/dynapi/gendynapi.py:461-478]().

### Varargs Function Handling

Functions with variable arguments (detected via `...` in parameters [src/dynapi/gendynapi.py:73-74]()) are wrapped in `#ifndef SDL_DYNAPI_PROC_NO_VARARGS` guards [src/dynapi/SDL_dynapi_procs.h:32-48]().

These functions often require manual implementation in `SDL_dynapi.c` using macros like `SDL_DYNAPI_VARARGS` or `SDL_DYNAPI_VARARGS_LOGFN` to correctly forward `va_list` arguments to the underlying implementation [src/dynapi/SDL_dynapi.c:81-114]().

**Sources:** [src/dynapi/gendynapi.py:455-512](), [src/dynapi/SDL_dynapi.c:81-114](), [src/dynapi/SDL_dynapi_procs.h:32-48]()

## ABI Stability Contract

The Dynamic API System enforces strict ABI stability through ordering constraints.

### ABI Stability Rules

```mermaid
graph TD
    Rule1["Rule 1: Never Reorder<br/>Existing Entries"]
    Rule2["Rule 2: Always Append<br/>New Functions"]
    Rule3["Rule 3: Never Remove<br/>Functions Until Major Version"]
    Rule4["Rule 4: Version Bumps<br/>SDL_DYNAPI_VERSION"]
    
    OldApp["Old Application<br/>Built Against SDL 3.0"]
    NewLib["New SDL Library<br/>Version 3.x"]
    JumpTable["Jump Table<br/>Preserved Order"]
    
    Rule1 --> JumpTable
    Rule2 --> JumpTable
    Rule3 --> JumpTable
    Rule4 --> JumpTable
    
    OldApp -->|"Uses Index N"| JumpTable
    JumpTable -->|"Index N Always Same Function"| NewLib
```

### Adding New API Functions

The workflow for adding new API functions is documented in the generator script [src/dynapi/gendynapi.py:22-30]():

1.  **Add function to header**: Declare the new function in the appropriate `include/SDL3/*.h` file with proper `SDLCALL`.
2.  **Run generator**: Execute `gendynapi.py` to update the jump table and overrides.
3.  **Platform guards**: For platform-specific APIs, manually add `#ifdef` guards around the function in `SDL_dynapi_procs.h` [src/dynapi/gendynapi.py:27-29]().

The script detects new functions by comparing against existing entries [src/dynapi/gendynapi.py:424-436]().

**Sources:** [src/dynapi/gendynapi.py:22-30](), [src/dynapi/gendynapi.py:424-436](), [src/dynapi/SDL_dynapi_procs.h:23-29]()

## Runtime Initialization and Library Loading

The runtime side of the Dynamic API lives in `SDL_dynapi.c` [src/dynapi/SDL_dynapi.c:26-73]().

### Initialization Flow

**Diagram: SDL_InitDynamicAPI and SDL_DYNAPI_entry call flow**

```mermaid
sequenceDiagram
    participant "App" as "Application"
    participant "trampoline" as "Public trampoline\n(SDL_dynapi.c)"
    participant "init" as "SDL_InitDynamicAPI()"
    participant "env" as "SDL3_DYNAMIC_API\nenv variable"
    participant "altlib" as "Alternate SDL library\n(dlopen)"
    participant "jt" as "jump_table\n(SDL_DynAPI_Funcs)"
    participant "real" as "SDL_Function_REAL()"

    "App"->>trampoline: "First SDL call"
    trampoline->>init: "SDL_InitDynamicAPI()"
    init->>env: "getenv(SDL3_DYNAMIC_API)"
    alt "env var is set"
        env-->>init: "path to alternate library"
        init->>altlib: "dlopen() / LoadLibrary()"
        altlib-->>init: "SDL_DYNAPI_entry symbol"
        init->>jt: "SDL_DYNAPI_entry(version, &jump_table, sizeof)"
    else "env var not set"
        init->>jt: "Fill with local _REAL addresses"
    end
    trampoline->>jt: "Dispatch via pointer"
    jt->>real: "Actual implementation"
```

### SDL_DYNAPI_entry

`SDL_DYNAPI_entry` is the single exported entry point for dynamic library interaction [src/dynapi/SDL_dynapi.sym:4](). External code calls this function to populate its function table with the current library's implementation [src/dynapi/SDL_dynapi.c:134-142]().

### SDL_DYNAPI_VERSION

The version constant is used to ensure the jump table layout is compatible between the application and the loaded library [src/dynapi/SDL_dynapi.c:58-67]().

### Environment Variable

The environment variable `SDL3_DYNAMIC_API` allows users to override the SDL implementation at runtime without recompiling the application [src/dynapi/SDL_dynapi.c:28]().

**Sources:** [src/dynapi/SDL_dynapi.c:26-73](), [src/dynapi/SDL_dynapi.c:134-142](), [src/dynapi/SDL_dynapi.c:58-67](), [src/dynapi/SDL_dynapi.sym:4]()

## Symbol Export Configuration

The `SDL_dynapi.sym` file controls symbol visibility in SDL shared libraries using linker version script syntax [src/dynapi/SDL_dynapi.sym:1-2]().

The generator inserts new symbols into the `global:` section of the version script [src/dynapi/gendynapi.py:503-512](). This ensures all SDL functions are exported for linking while hiding internal implementation details using the `local: *;` directive.

**Sources:** [src/dynapi/gendynapi.py:503-512](), [src/dynapi/SDL_dynapi.sym:1-100]()

---

# Page: Version Management and Metadata

# Version Management and Metadata

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .wikiheaders-options
- CMakeLists.txt
- Xcode/SDL/Info-Framework.plist
- Xcode/SDL/SDL.xcodeproj/project.pbxproj
- Xcode/SDL/pkg-support/SDL.info
- android-project/app/src/main/java/org/libsdl/app/SDLActivity.java
- build-scripts/wikiheaders.pl
- cmake/sdlchecks.cmake
- include/SDL3/SDL.h
- include/SDL3/SDL_bits.h
- include/SDL3/SDL_endian.h
- include/SDL3/SDL_notification.h
- include/SDL3/SDL_rect.h
- include/SDL3/SDL_version.h
- include/build_config/SDL_build_config.h.cmake
- src/core/windows/version.rc

</details>



This document covers SDL's version management system, including compile-time version macros, runtime version queries, application metadata, shared library versioning for binary compatibility, and Git revision tracking. For information about the Dynamic API system that helps maintain ABI compatibility across library versions, see page 7.3.

## Version Numbering Scheme

SDL uses semantic versioning with three components:
- **Major version**: Incremented for incompatible API changes (currently 3). [include/SDL3/SDL_version.h:47-47]()
- **Minor version**: Incremented for backward-compatible functionality additions (currently 5). [include/SDL3/SDL_version.h:56-56]()
- **Micro (patch) version**: Incremented for backward-compatible bug fixes (currently 0). [include/SDL3/SDL_version.h:65-65]()

The version is defined as the authoritative source in `CMakeLists.txt` at line 8 using CMake's `project()` command. This single definition feeds into various build system calculations and version embedding mechanisms. [CMakeLists.txt:8-8]()

Sources: [CMakeLists.txt:8-8](), [include/SDL3/SDL_version.h:47-65]()

## Compile-Time Version Macros

**Compile-Time Version Macro Hierarchy**

```mermaid
graph TB
    ["SDL_version.h"] -- "Defines" --> ["MAJOR_MACRO"]
    ["SDL_version.h"] -- "Defines" --> ["MINOR_MACRO"]
    ["SDL_version.h"] -- "Defines" --> ["MICRO_MACRO"]

    subgraph "Code Entity Space: include/SDL3/SDL_version.h"
        ["MAJOR_MACRO"] [["SDL_MAJOR_VERSION (Line 47)"]]
        ["MINOR_MACRO"] [["SDL_MINOR_VERSION (Line 56)"]]
        ["MICRO_MACRO"] [["SDL_MICRO_VERSION (Line 65)"]]
        ["VERSION_CALC"] [["SDL_VERSIONNUM(major, minor, patch) (Line 78)"]]
        ["ATLEAST_MACRO"] [["SDL_VERSION_ATLEAST(X, Y, Z) (Line 139)"]]
    end

    ["MAJOR_MACRO"] --> ["VERSION_CALC"]
    ["MINOR_MACRO"] --> ["VERSION_CALC"]
    ["MICRO_MACRO"] --> ["VERSION_CALC"]
    ["VERSION_CALC"] --> ["ATLEAST_MACRO"]
```

The `include/SDL3/SDL_version.h` header provides preprocessor macros enabling applications to determine the SDL version at compile time. These macros are constants evaluated during preprocessing, not runtime. [include/SDL3/SDL_version.h:23-27]()

### Version Component Macros

Three preprocessor constants define the version components:
- `SDL_MAJOR_VERSION` - Currently 3 [include/SDL3/SDL_version.h:47-47]()
- `SDL_MINOR_VERSION` - Currently 5 [include/SDL3/SDL_version.h:56-56]()
- `SDL_MICRO_VERSION` - Currently 0 [include/SDL3/SDL_version.h:65-65]()

These are simple integer definitions available at compile time for preprocessor conditionals.

Sources: [include/SDL3/SDL_version.h:47-65]()

### Version Encoding Macro

The `SDL_VERSIONNUM(major, minor, patch)` macro encodes three version components into a single integer. [include/SDL3/SDL_version.h:78-79]() This encoding scheme means version 3.5.0 becomes 3005000. The scheme allows for up to 999 minor versions and 999 patch versions per major version.

Sources: [include/SDL3/SDL_version.h:78-79]()

### Version Extraction Macros

Three macros reverse the encoding to extract individual components:
- `SDL_VERSIONNUM_MAJOR(version)` - Divides by 1000000. [include/SDL3/SDL_version.h:92-92]()
- `SDL_VERSIONNUM_MINOR(version)` - Divides by 1000, then modulo 1000. [include/SDL3/SDL_version.h:105-105]()
- `SDL_VERSIONNUM_MICRO(version)` - Modulo 1000. [include/SDL3/SDL_version.h:118-118]()

Sources: [include/SDL3/SDL_version.h:92-118]()

### Version Comparison

The `SDL_VERSION` macro combines the three component macros into an encoded version number representing the headers being compiled against. [include/SDL3/SDL_version.h:129-130]() The `SDL_VERSION_ATLEAST(X, Y, Z)` macro allows checking minimum version requirements. [include/SDL3/SDL_version.h:139-140]()

Sources: [include/SDL3/SDL_version.h:129-140]()

## Runtime Version Queries

While compile-time macros indicate which SDL headers were used during compilation, runtime queries determine which library version is actually loaded.

### SDL_GetVersion Function

`SDL_GetVersion()` returns an integer containing the encoded version number of the linked SDL library. [include/SDL3/SDL_version.h:160-160]() Applications decode this using the `SDL_VERSIONNUM_*` extraction macros to check for version mismatches or capability requirements.

Sources: [include/SDL3/SDL_version.h:160-160]()

### SDL_GetRevision Function

`SDL_GetRevision()` returns a string identifying the exact source code revision the library was built from. [include/SDL3/SDL_version.h:189-189]() If SDL wasn't built from a git repository with the appropriate tools, this will return an empty string. [include/SDL3/SDL_version.h:175-178]()

Sources: [include/SDL3/SDL_version.h:189-189]()

### Version Mismatch Detection (Android)

The Android Java binding in `SDLActivity.java` implements strict version checking. The Java code defines version constants that must match the native library:

```java
private static final int SDL_MAJOR_VERSION = 3;
private static final int SDL_MINOR_VERSION = 5;
private static final int SDL_MICRO_VERSION = 0;
```
[android-project/app/src/main/java/org/libsdl/app/SDLActivity.java:65-67]()

During initialization, `SDLActivity` compares these against the native library version. If a mismatch is detected, it prevents the application from starting to avoid JNI signature crashes.

Sources: [android-project/app/src/main/java/org/libsdl/app/SDLActivity.java:65-67]()

## Shared Library Versioning

**Platform-Specific Shared Library Versioning**

```mermaid
graph TB
    ["CMakeLists.txt"] -- "Calculates" --> ["SO_VER"]
    ["CMakeLists.txt"] -- "Calculates" --> ["DYLIB_VER"]

    subgraph "Natural Language Space: Versioning Concepts"
        ["Linux_SO"] ["Linux Shared Object Versioning"]
        ["Apple_Dylib"] ["macOS Dynamic Library Compatibility"]
    end

    subgraph "Code Entity Space: CMakeLists.txt"
        ["SO_VER"] [["SDL_SO_VERSION (Line 100)"]]
        ["DYLIB_VER"] [["SDL_DYLIB_CURRENT_VERSION (Line 116)"]]
        ["MAJOR_SO"] [["SDL_SO_VERSION_MAJOR (Line 97)"]]
    end

    ["Linux_SO"] -.-> ["MAJOR_SO"]
    ["Apple_Dylib"] -.-> ["DYLIB_VER"]
```

### SO Version (Linux/Unix)

On Linux and Unix systems, SDL uses libtool-style SO versioning:
- `SDL_SO_VERSION_MAJOR` = 0 (incremented only for incompatible ABI changes). [CMakeLists.txt:97-97]()
- `SDL_SO_VERSION_MINOR` = `PROJECT_VERSION_MINOR` (5). [CMakeLists.txt:98-98]()
- `SDL_SO_VERSION_PATCH` = `PROJECT_VERSION_PATCH` (0). [CMakeLists.txt:99-99]()

Sources: [CMakeLists.txt:97-100]()

### Dylib Versioning (macOS)

macOS uses compatibility and current version numbers. SDL calculates these differently based on whether the minor version is even or odd. For odd minor versions (like 3.5.0):
- `SDL_DYLIB_COMPAT_VERSION_MAJOR` = `100 * 5 + 0 + 1 = 501`. [CMakeLists.txt:108-108]()
- `SDL_DYLIB_CURRENT_VERSION_MAJOR` = `501`. [CMakeLists.txt:110-110]()

Sources: [CMakeLists.txt:102-117]()

## Metadata and Platform Resources

### Windows Version Resource

Windows DLLs embed version information in a structured `VERSIONINFO` resource defined in `src/core/windows/version.rc`. This file contains the `FILEVERSION` and `PRODUCTVERSION` fields.

Sources: [src/core/windows/version.rc:12-13]()

### macOS Framework Info.plist

macOS frameworks embed version information in their `Info.plist` file. [Xcode/SDL/Info-Framework.plist:22-26]()

| Key | Value |
|-----|-------|
| `CFBundleShortVersionString` | `3.5.0` |
| `CFBundleVersion` | `3.5.0` |

Sources: [Xcode/SDL/Info-Framework.plist:22-26]()

### Git Revision Build-Time Tracking

SDL uses a Perl script `build-scripts/wikiheaders.pl` and Python scripts to manage documentation and versioning metadata. [build-scripts/wikiheaders.pl:36-39]()

The script `build-scripts/wikiheaders.pl` uses regex to extract version information from `include/SDL3/SDL_version.h` to keep documentation in sync. [build-scripts/wikiheaders.pl:37-39]()

Sources: [build-scripts/wikiheaders.pl:36-39](), [.wikiheaders-options:8-11]()

## Version Consistency Management

SDL's version is authoritatively defined in `CMakeLists.txt:8`. Multiple files contain hardcoded version numbers requiring manual synchronization:

| File | Location | Symbols/Fields |
|------|----------|----------------|
| Version header | `include/SDL3/SDL_version.h` | `SDL_MAJOR_VERSION`, `SDL_MINOR_VERSION`, `SDL_MICRO_VERSION` |
| Android Java | `SDLActivity.java` | `SDL_MAJOR_VERSION`, `SDL_MINOR_VERSION`, `SDL_MICRO_VERSION` |
| macOS plist | `Info-Framework.plist` | `CFBundleShortVersionString`, `CFBundleVersion` |

Sources: [CMakeLists.txt:8-8](), [include/SDL3/SDL_version.h:47-65](), [android-project/app/src/main/java/org/libsdl/app/SDLActivity.java:65-67](), [Xcode/SDL/Info-Framework.plist:22-26]()

---

# Page: Event System

# Event System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- include/SDL3/SDL_events.h
- include/SDL3/SDL_test_common.h
- src/SDL.c
- src/events/SDL_events.c
- src/test/SDL_test_common.c

</details>



The Event System is SDL's central mechanism for gathering and dispatching input, window, and system events to applications. It provides a thread-safe event queue, filtering capabilities, and integration with all SDL subsystems that generate events (video, audio, input devices, etc.). This page covers the queue architecture, event processing lifecycle, filtering, and memory management.

For information about specific event sources, see [Input Systems](#5), [Video Subsystem](#2), and [Audio Subsystem](#4).

## Event Queue Architecture

SDL maintains a single global event queue (`SDL_EventQ`) that all subsystems write to and applications read from. The queue is implemented as a doubly-linked list with mutex protection for thread-safe operation.

For details, see [Event Queue Architecture](#8.1).

### Core Data Structures

The event queue uses three primary structures:

**SDL_EventQ** - Global queue state containing:
- `lock`: Mutex protecting queue access.
- `active`: Boolean indicating if event system is running.
- `count`: Atomic counter of events in queue.
- `head`/`tail`: Pointers to first and last event entries.
- `free`: Free list of reusable entries to reduce allocations.

**SDL_EventEntry** - Individual queue node containing:
- `event`: The `SDL_Event` data.
- `memory`: Linked list of temporary memory associated with this event.
- `prev`/`next`: Doubly-linked list pointers.

**SDL_Event** - Union of all event types, allowing storage of any event structure while maintaining a common header with type and timestamp fields.

Sources: [src/events/SDL_events.c:152-161](), [src/events/SDL_events.c:144-150](), [include/SDL3/SDL_events.h:1016-1072]()

### Code Entity Space: Queue Structure
```mermaid
graph TB
    subgraph "Global Event Queue State [src/events/SDL_events.c]"
        EventQ["SDL_EventQ<br/>(Static Global)"]
        Lock["SDL_Mutex* lock"]
        Active["bool active"]
        Count["SDL_AtomicInt count"]
    end
    
    subgraph "Event Entry List [src/events/SDL_events.c]"
        Head["SDL_EventEntry* head"]
        Entry1["SDL_EventEntry"]
        Entry2["SDL_EventEntry"]
        Tail["SDL_EventEntry* tail"]
    end
    
    subgraph "Free Entry List [src/events/SDL_events.c]"
        Free["SDL_EventEntry* free"]
        FreeEntry1["SDL_EventEntry<br/>(reusable)"]
    end
    
    subgraph "Event Entry Contents [src/events/SDL_events.c]"
        Event["SDL_Event event"]
        Memory["SDL_TemporaryMemory* memory"]
        Prev["SDL_EventEntry* prev"]
        Next["SDL_EventEntry* next"]
    end
    
    EventQ --> Lock
    EventQ --> Active
    EventQ --> Count
    EventQ --> Head
    EventQ --> Tail
    EventQ --> Free
    
    Head --> Entry1
    Entry1 --> Entry2
    Entry2 --> Tail
    
    Free --> FreeEntry1
    
    Entry1 -.contains.-> Event
    Entry1 -.contains.-> Memory
    Entry1 -.contains.-> Prev
    Entry1 -.contains.-> Next
```
Sources: [src/events/SDL_events.c:144-161]()

### Queue Operations

Events are added and removed from the queue using these internal functions:

| Function | Location | Purpose |
|----------|----------|---------|
| `SDL_AddEvent` | [src/events/SDL_events.c:1043-1096]() | Adds event to tail of queue, allocates or reuses entry |
| `SDL_CutEvent` | [src/events/SDL_events.c:1099-1127]() | Removes event from queue, returns entry to free list |
| `SDL_PeepEventsInternal` | [src/events/SDL_events.c:1148-1217]() | Low-level queue access for add/peek/get operations |

The queue enforces a maximum of `SDL_MAX_QUEUED_EVENTS` (65,535) events to prevent unbounded growth [src/events/SDL_events.c:54](). When the limit is reached, `SDL_AddEvent` returns an error [src/events/SDL_events.c:1062-1065]().

Sources: [src/events/SDL_events.c:1043-1127](), [src/events/SDL_events.c:54]()

## Event Types and Structures

SDL defines over 70 event types organized into logical categories. All events share a common header structure but contain type-specific data in the remaining fields.

### Event Type Categories

The `SDL_EventType` enum groups events into these ranges:

| Range | Category | Examples |
|-------|----------|----------|
| 0x100-0x11F | Application | `SDL_EVENT_QUIT`, `SDL_EVENT_TERMINATING`, `SDL_EVENT_LOW_MEMORY` |
| 0x150-0x158 | Display | `SDL_EVENT_DISPLAY_ADDED`, `SDL_EVENT_DISPLAY_REMOVED` |
| 0x202-0x218 | Window | `SDL_EVENT_WINDOW_SHOWN`, `SDL_EVENT_WINDOW_RESIZED` |
| 0x300-0x309 | Keyboard | `SDL_EVENT_KEY_DOWN`, `SDL_EVENT_TEXT_INPUT` |
| 0x400-0x408 | Mouse | `SDL_EVENT_MOUSE_MOTION`, `SDL_EVENT_MOUSE_BUTTON_DOWN` |
| 0x600-0x608 | Joystick | `SDL_EVENT_JOYSTICK_AXIS_MOTION`, `SDL_EVENT_JOYSTICK_ADDED` |
| 0x650-0x65D | Gamepad | `SDL_EVENT_GAMEPAD_BUTTON_DOWN`, `SDL_EVENT_GAMEPAD_ADDED` |
| 0x700-0x703 | Touch | `SDL_EVENT_FINGER_DOWN`, `SDL_EVENT_FINGER_MOTION` |
| 0x1100-0x1102 | Audio Device | `SDL_EVENT_AUDIO_DEVICE_ADDED`, `SDL_EVENT_AUDIO_DEVICE_REMOVED` |
| 0x8000-0xFFFF | User Events | Application-defined events via `SDL_RegisterEvents` |

Sources: [include/SDL3/SDL_events.h:84-289]()

### SDL_Event Union Structure

The `SDL_Event` union allows any event type to be stored in a fixed-size structure (128 bytes).

```mermaid
graph LR
    subgraph "SDL_Event Union [include/SDL3/SDL_events.h]"
        Type["Uint32 type"]
        Common["SDL_CommonEvent common"]
        Window["SDL_WindowEvent window"]
        Key["SDL_KeyboardEvent key"]
        Motion["SDL_MouseMotionEvent motion"]
        Button["SDL_MouseButtonEvent button"]
        JAxis["SDL_JoyAxisEvent jaxis"]
        GButton["SDL_GamepadButtonEvent gbutton"]
        Touch["SDL_TouchFingerEvent tfinger"]
        User["SDL_UserEvent user"]
        Padding["Uint8 padding[128]"]
    end
    
    Type -.shares memory.-> Common
    Common -.shares memory.-> Window
    Window -.shares memory.-> Key
    Key -.shares memory.-> Motion
    Motion -.shares memory.-> Button
    Button -.shares memory.-> JAxis
    JAxis -.shares memory.-> GButton
    GButton -.shares memory.-> Touch
    Touch -.shares memory.-> User
    User -.shares memory.-> Padding
```
Sources: [include/SDL3/SDL_events.h:1016-1072]()

## Event Processing Lifecycle

The event processing cycle involves gathering events from platform sources, filtering them, adding them to the queue, and retrieving them for application processing.

For details, see [Event Processing Lifecycle](#8.3).

### Event Flow Pipeline
```mermaid
graph TB
    subgraph "Event Sources [src/events/SDL_events.c]"
        Platform["Platform Events<br/>(Video Driver)"]
        Joystick["SDL_UpdateJoysticks()"]
        Audio["SDL_UpdateAudio()"]
    end
    
    subgraph "Event Pumping [src/events/SDL_events.c]"
        PumpEvents["SDL_PumpEvents()"]
        TempMemory["SDL_FreeTemporaryMemory()"]
    end
    
    subgraph "Filtering [src/events/SDL_events.c]"
        EventFilter["SDL_EventFilter Callback"]
        DisabledCheck["SDL_disabled_events Check"]
    end
    
    subgraph "Queue Retrieval [src/events/SDL_events.c]"
        PollEvent["SDL_PollEvent()"]
        WaitEvent["SDL_WaitEvent()"]
    end
    
    Platform --> PumpEvents
    Joystick --> PumpEvents
    Audio --> PumpEvents
    
    TempMemory --> PumpEvents
    PumpEvents --> EventFilter
    
    EventFilter -->|"accept"| DisabledCheck
    DisabledCheck -->|"enabled"| AddEvent["SDL_AddEvent()"]
    
    AddEvent --> PollEvent
    AddEvent --> WaitEvent
```
Sources: [src/events/SDL_events.c:1497-1541](), [src/events/SDL_events.c:1043-1096]()

### Key Functions
- **SDL_PumpEvents**: Gathers new events from all subsystems. Must be called on the main thread [src/events/SDL_events.c:1497-1541]().
- **SDL_PollEvent**: Retrieves the next event from the queue without blocking. Implicitly calls `SDL_PumpEvents` [src/events/SDL_events.c:1550-1553]().
- **SDL_WaitEvent**: Blocks indefinitely until an event arrives [src/events/SDL_events.c:1663-1678]().

## Event Filtering and Watching

SDL provides mechanisms for intercepting events before they reach the application queue.

For details, see [Event Filtering and Watching](#8.2).

### Event Filter
A single global event filter can be set with `SDL_SetEventFilter()`. If the filter returns `false`, the event is discarded and never reaches the queue [src/events/SDL_events.c:1820-1843]().

### Event Watchers
Multiple event watchers can be registered with `SDL_AddEventWatch()`. Watchers are called for every event but cannot prevent the event from being queued [src/events/SDL_events.c:1864-1872]().

### Event Enable/Disable
Individual event types can be disabled with `SDL_SetEventEnabled()`. Disabled events are tracked in a bitmask array `SDL_disabled_events[256]` [src/events/SDL_events.c:1889-1947]().

## Temporary Memory Management

Many events (like text input or file drops) contain pointers to dynamically allocated data. SDL tracks this "temporary memory" and automatically frees it when events are processed or discarded.

- **SDL_TemporaryMemoryState**: Maintained in thread-local storage (`SDL_temporary_memory`) [src/events/SDL_events.c:136-142]().
- **Lifecycle**: Memory is allocated via `SDL_AllocateTemporaryMemory()`, linked to an event entry, and eventually freed during the next `SDL_PumpEvents()` cycle [src/events/SDL_events.c:279-309](), [src/events/SDL_events.c:181-187]().

Sources: [src/events/SDL_events.c:129-142](), [src/events/SDL_events.c:249-277]()

## Main Thread Integration

SDL provides mechanisms to execute operations on the main thread, which is required for many platform-specific video operations.

- **SDL_MainThreadCallbackEntry**: Represents a queued callback with optional semaphore for waiting [src/events/SDL_events.c:1294-1301]().
- **Execution**: Callbacks are executed during `SDL_PumpEvents()` via `SDL_RunMainThreadCallbacks()` [src/events/SDL_events.c:1405-1457]().

Sources: [src/events/SDL_events.c:1303-1310](), [src/events/SDL_events.c:1405-1457]()

---

# Page: Event Queue Architecture

# Event Queue Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- include/SDL3/SDL_events.h
- include/SDL3/SDL_test_common.h
- src/SDL.c
- src/events/SDL_events.c
- src/test/SDL_test_common.c

</details>



## Purpose and Scope

This document details the internal architecture of SDL's event queue system, focusing on the `SDL_EventQ` structure, event entry lifecycle, temporary memory management, and core queue operations. This covers the low-level implementation details of how events are stored, managed, and retrieved from the queue.

For information about event filtering and watching mechanisms, see Event Filtering and Watching. For the higher-level event polling and processing cycle, see Event Processing Lifecycle.

---

## Core Data Structures

### Global Event Queue State

The event queue is implemented as a global singleton structure `SDL_EventQ` that maintains all queued events and manages queue state:

[src/events/SDL_events.c:152-161]()

```c
static struct
{
    SDL_Mutex *lock;
    bool active;
    SDL_AtomicInt count;
    int max_events_seen;
    SDL_EventEntry *head;
    SDL_EventEntry *tail;
    SDL_EventEntry *free;
} SDL_EventQ = { NULL, false, { 0 }, 0, NULL, NULL, NULL };
```

| Field | Purpose |
|-------|---------|
| `lock` | Mutex protecting queue operations for thread safety |
| `active` | Flag indicating whether event system is initialized |
| `count` | Atomic counter tracking current number of queued events |
| `max_events_seen` | Peak event count, used for statistics reporting |
| `head` | First event entry in the active queue |
| `tail` | Last event entry in the active queue |
| `free` | Head of free list for recycling event entries |

The queue enforces a hard limit of `SDL_MAX_QUEUED_EVENTS` (65,535 events) to prevent unbounded memory growth [src/events/SDL_events.c:54]().

**Sources:** [src/events/SDL_events.c:152-161](), [src/events/SDL_events.c:54]()

### Event Entry Structure

Each event in the queue is wrapped in an `SDL_EventEntry` structure that forms a doubly-linked list:

[src/events/SDL_events.c:144-150]()

```c
typedef struct SDL_EventEntry
{
    SDL_Event event;
    SDL_TemporaryMemory *memory;
    struct SDL_EventEntry *prev;
    struct SDL_EventEntry *next;
} SDL_EventEntry;
```

The `event` field contains the actual `SDL_Event` union, while `memory` points to a linked list of temporary memory allocations associated with the event (used for dynamically allocated event data like text strings). The `prev` and `next` pointers maintain the doubly-linked list structure.

**Sources:** [src/events/SDL_events.c:144-150]()

### Temporary Memory Management

Events containing dynamically allocated data (text input, drop file paths, etc.) require special memory management to ensure proper cleanup. SDL uses a thread-local temporary memory system:

[src/events/SDL_events.c:129-140]()

```c
typedef struct SDL_TemporaryMemory
{
    void *memory;
    struct SDL_TemporaryMemory *prev;
    struct SDL_TemporaryMemory *next;
} SDL_TemporaryMemory;

typedef struct SDL_TemporaryMemoryState
{
    SDL_TemporaryMemory *head;
    SDL_TemporaryMemory *tail;
} SDL_TemporaryMemoryState;
```

Each thread maintains its own temporary memory state via thread-local storage (`SDL_TLSID SDL_temporary_memory`). When events with allocated data are pushed onto the queue, their memory is transferred from the thread-local list to the event entry's `memory` list.

**Sources:** [src/events/SDL_events.c:129-143]()

---

## Event Queue Architecture Diagram

**Title: Event Queue Structure and Memory Association**
```mermaid
graph TB
    subgraph "Global_Event_Queue_SDL_EventQ"
        Lock["SDL_Mutex *lock<br/>Thread safety"]
        Active["bool active<br/>System state"]
        Count["SDL_AtomicInt count<br/>Event counter"]
        Stats["int max_events_seen<br/>Peak statistics"]
    end
    
    subgraph "Active_Queue_Doubly_Linked_List"
        Head["SDL_EventEntry *head"]
        Entry1["SDL_EventEntry<br/>SDL_Event event<br/>SDL_TemporaryMemory *memory"]
        Entry2["SDL_EventEntry<br/>SDL_Event event<br/>SDL_TemporaryMemory *memory"]
        Entry3["SDL_EventEntry<br/>SDL_Event event<br/>SDL_TemporaryMemory *memory"]
        Tail["SDL_EventEntry *tail"]
        
        Head --> Entry1
        Entry1 --> Entry2
        Entry2 --> Entry3
        Entry3 --> Tail
        Entry3 -.next.-> Tail
        Entry3 -.prev.-> Entry2
        Entry2 -.prev.-> Entry1
    end
    
    subgraph "Free_List_Recycled_Entries"
        Free["SDL_EventEntry *free"]
        FreeEntry1["SDL_EventEntry<br/>(recycled)"]
        FreeEntry2["SDL_EventEntry<br/>(recycled)"]
        
        Free --> FreeEntry1
        FreeEntry1 --> FreeEntry2
    end
    
    subgraph "Temporary_Memory_Per_Event"
        TempMem1["SDL_TemporaryMemory<br/>void *memory<br/>(event data)"]
        TempMem2["SDL_TemporaryMemory<br/>void *memory<br/>(event data)"]
        
        Entry1 --> TempMem1
        TempMem1 --> TempMem2
    end
    
    Lock -.protects.-> Head
    Lock -.protects.-> Tail
    Lock -.protects.-> Free
```

**Sources:** [src/events/SDL_events.c:152-161](), [src/events/SDL_events.c:144-150](), [src/events/SDL_events.c:129-134]()

---

## Queue Operations

### Adding Events to the Queue

Events are added to the queue via `SDL_AddEvent()`, which is called internally by `SDL_PushEvent()` and `SDL_PeepEvents()`:

**Title: SDL_AddEvent Logic Flow**
```mermaid
flowchart TD
    Start["SDL_AddEvent(SDL_Event *event)"]
    CheckLimit{"Queue count >= SDL_MAX_QUEUED_EVENTS<br/>(65535)?"}
    GetEntry{"SDL_EventQ.free<br/>!= NULL?"}
    AllocNew["Allocate new SDL_EventEntry<br/>SDL_malloc(sizeof(*entry))"]
    ReuseEntry["Reuse entry from free list<br/>entry = SDL_EventQ.free<br/>SDL_EventQ.free = entry->next"]
    
    CopyEvent["Copy event data<br/>SDL_copyp(&entry->event, event)"]
    TransferMem["Transfer temporary memory<br/>SDL_TransferTemporaryMemoryToEvent(entry)"]
    
    CheckTail{"SDL_EventQ.tail<br/>!= NULL?"}
    AppendToTail["Append to tail<br/>SDL_EventQ.tail->next = entry<br/>entry->prev = SDL_EventQ.tail<br/>SDL_EventQ.tail = entry"]
    CreateQueue["Initialize queue<br/>SDL_EventQ.head = entry<br/>SDL_EventQ.tail = entry<br/>entry->prev = NULL"]
    
    IncrementCount["Increment atomic count<br/>SDL_AddAtomicInt(&SDL_EventQ.count, 1)"]
    UpdateStats["Update max_events_seen if needed"]
    IncrementID["++SDL_last_event_id"]
    Return["Return 1 (success)"]
    
    Error["SDL_SetError('Event queue is full')<br/>Return 0"]
    
    Start --> CheckLimit
    CheckLimit -->|Yes| Error
    CheckLimit -->|No| GetEntry
    GetEntry -->|Yes| ReuseEntry
    GetEntry -->|No| AllocNew
    
    ReuseEntry --> CopyEvent
    AllocNew --> CopyEvent
    CopyEvent --> TransferMem
    TransferMem --> CheckTail
    
    CheckTail -->|Yes| AppendToTail
    CheckTail -->|No| CreateQueue
    
    AppendToTail --> IncrementCount
    CreateQueue --> IncrementCount
    IncrementCount --> UpdateStats
    UpdateStats --> IncrementID
    IncrementID --> Return
```

The function follows these steps:
1. Check if queue is full (65,535 events limit) [src/events/SDL_events.c:1043-1048]()
2. Acquire an event entry (reuse from free list or allocate new) [src/events/SDL_events.c:1050-1061]()
3. Copy event data and transfer temporary memory [src/events/SDL_events.c:1063-1064]()
4. Link entry to tail of queue [src/events/SDL_events.c:1066-1077]()
5. Update atomic counter and statistics [src/events/SDL_events.c:1079-1084]()
6. Increment global event ID [src/events/SDL_events.c:1086]()

**Sources:** [src/events/SDL_events.c:1043-1096]()

### Removing Events from the Queue

Events are removed via `SDL_CutEvent()`, which handles unlinking and cleanup:

[src/events/SDL_events.c:1099-1127]()

The removal process:
1. Transfers temporary memory back to thread-local storage [src/events/SDL_events.c:1102]()
2. Unlinks entry from doubly-linked list by updating `prev` and `next` pointers [src/events/SDL_events.c:1104-1114]()
3. Updates `head` and `tail` pointers if needed [src/events/SDL_events.c:1106-1113]()
4. Handles sentinel event tracking (`SDL_EVENT_POLL_SENTINEL`) [src/events/SDL_events.c:1116-1118]()
5. Adds entry to free list for reuse [src/events/SDL_events.c:1123-1124]()
6. Decrements atomic event counter [src/events/SDL_events.c:1126]()

**Sources:** [src/events/SDL_events.c:1099-1127]()

### Peeking at Events

The `SDL_PeepEventsInternal()` function provides the core queue inspection logic with three modes:

| Mode | Action | Description |
|------|--------|-------------|
| `SDL_ADDEVENT` | Add | Adds events to back of queue |
| `SDL_PEEKEVENT` | Peek | Returns events without removing them |
| `SDL_GETEVENT` | Get | Returns and removes events from queue |

[src/events/SDL_events.c:1148-1217]()

The function iterates through the queue, matching events against a type range (`minType` to `maxType`), and optionally includes or excludes sentinel events based on the `include_sentinel` parameter [src/events/SDL_events.c:1164-1191]().

**Sources:** [src/events/SDL_events.c:1148-1217](), [src/events/SDL_events.c:1218-1222]()

---

## Queue Operation Flow Diagram

**Title: Event Lifecycle and Thread Synchronization**
```mermaid
sequenceDiagram
    participant App as Application Thread
    participant Queue as SDL_EventQ
    participant Lock as SDL_Mutex
    participant Free as Free List
    participant TLS as Thread-Local Memory
    
    App->>Lock: SDL_LockMutex(SDL_EventQ.lock)
    Lock-->>App: Acquired
    
    App->>Queue: SDL_AddEvent(event)
    Queue->>Queue: Check count < SDL_MAX_QUEUED_EVENTS
    
    alt Free list has entries
        Queue->>Free: entry = SDL_EventQ.free
        Free-->>Queue: Reused entry
    else Free list empty
        Queue->>Queue: entry = SDL_malloc(sizeof(*entry))
    end
    
    Queue->>Queue: SDL_copyp(&entry->event, event)
    Queue->>TLS: SDL_TransferTemporaryMemoryToEvent(entry)
    TLS-->>Queue: Memory transferred to entry->memory
    
    Queue->>Queue: Link to tail (doubly-linked list)
    Queue->>Queue: SDL_AddAtomicInt(&count, 1)
    Queue->>Queue: ++SDL_last_event_id
    
    App->>Lock: SDL_UnlockMutex(SDL_EventQ.lock)
    
    Note over App,TLS: Later: Retrieve Event
    
    App->>Lock: SDL_LockMutex(SDL_EventQ.lock)
    App->>Queue: SDL_PeepEvents(SDL_GETEVENT)
    Queue->>Queue: Find matching event
    Queue->>Queue: SDL_copyp(output, &entry->event)
    Queue->>TLS: SDL_TransferTemporaryMemoryFromEvent(entry)
    TLS-->>Queue: Memory transferred to thread-local
    Queue->>Queue: SDL_CutEvent(entry)
    Queue->>Queue: Unlink from doubly-linked list
    Queue->>Free: entry->next = SDL_EventQ.free
    Queue->>Queue: SDL_AddAtomicInt(&count, -1)
    App->>Lock: SDL_UnlockMutex(SDL_EventQ.lock)
```

**Sources:** [src/events/SDL_events.c:1043-1096](), [src/events/SDL_events.c:1099-1127](), [src/events/SDL_events.c:1148-1217]()

---

## Thread Safety

All queue operations are protected by `SDL_EventQ.lock` to ensure thread-safe access. The mutex is acquired at the start of operations and released before returning:

- **SDL_PeepEventsInternal()**: Locks queue for the entire operation [src/events/SDL_events.c:1156]()
- **SDL_FlushEvents()**: Locks queue while iterating and removing events [src/events/SDL_events.c:1269]()
- **SDL_HasEvents()**: Locks queue while searching [src/events/SDL_events.c:1233]()

The atomic counter `SDL_EventQ.count` provides lock-free event count queries but is always updated within the mutex-protected region to maintain consistency.

Additionally, a separate sentinel tracking counter `SDL_sentinel_pending` uses atomic operations to track poll sentinels without requiring the main lock:

[src/events/SDL_events.c:118]()

```c
static SDL_AtomicInt SDL_sentinel_pending;
```

**Sources:** [src/events/SDL_events.c:1156](), [src/events/SDL_events.c:1269](), [src/events/SDL_events.c:1233](), [src/events/SDL_events.c:118]()

---

## Temporary Memory Management

### Memory Lifecycle

Events containing dynamically allocated data require careful memory management to prevent leaks and use-after-free errors. SDL implements a temporary memory system that transfers ownership between thread-local storage and event entries:

**Title: Temporary Memory State Transitions**
```mermaid
stateDiagram-v2
    [*] --> ThreadLocal: SDL_AllocateTemporaryMemory()
    ThreadLocal: Thread-Local Memory List<br/>SDL_TemporaryMemoryState
    
    ThreadLocal --> EventEntry: SDL_TransferTemporaryMemoryToEvent()
    EventEntry: Event Entry Memory List<br/>SDL_EventEntry->memory
    
    EventEntry --> ThreadLocal: SDL_TransferTemporaryMemoryFromEvent()
    
    ThreadLocal --> Freed: SDL_FreeTemporaryMemory()
    EventEntry --> Freed: SDL_CutEvent() cleanup
    
    Freed --> [*]
    
    note right of ThreadLocal
        Created per-thread via TLS
        SDL_temporary_memory
    end note
    
    note right of EventEntry
        Attached to SDL_EventEntry
        Transferred on queue add
    end note
```

**Sources:** [src/events/SDL_events.c:129-143](), [src/events/SDL_events.c:278-309](), [src/events/SDL_events.c:312-331]()

### Memory Transfer Operations

When events with allocated data are pushed to the queue, the memory is transferred from thread-local storage to the event entry:

[src/events/SDL_events.c:278-309]()

The transfer process identifies which event fields contain allocated memory based on event type:

| Event Type | Allocated Fields |
|------------|-----------------|
| `SDL_EVENT_TEXT_EDITING` | `event.edit.text` |
| `SDL_EVENT_TEXT_EDITING_CANDIDATES` | `event.edit_candidates.candidates` |
| `SDL_EVENT_TEXT_INPUT` | `event.text.text` |
| `SDL_EVENT_DROP_*` | `event.drop.source`, `event.drop.data` |
| `SDL_EVENT_CLIPBOARD_UPDATE` | `event.clipboard.mime_types` |

When events are retrieved from the queue, memory is transferred back to thread-local storage, where it persists until `SDL_FreeTemporaryMemory()` is called (typically at the start of each frame in `SDL_PumpEventsInternal()`) [src/events/SDL_events.c:1503]().

**Sources:** [src/events/SDL_events.c:278-309](), [src/events/SDL_events.c:312-331](), [src/events/SDL_events.c:1503]()

### Allocation and Claiming API

Applications can allocate temporary memory that will be automatically cleaned up:

```c
void *SDL_AllocateTemporaryMemory(size_t size);      // Allocate temporary memory
const char *SDL_CreateTemporaryString(const char *); // Duplicate string as temporary
void *SDL_ClaimTemporaryMemory(const void *mem);     // Claim ownership (prevent auto-free)
void SDL_FreeTemporaryMemory(void);                  // Free all unclaimed memory
```

[src/events/SDL_events.c:361-405]()

**Sources:** [src/events/SDL_events.c:361-405]()

---

## Event Entry Lifecycle

### Complete Lifecycle Diagram

**Title: SDL_EventEntry Object Lifecycle**
```mermaid
stateDiagram-v2
    [*] --> Allocated: SDL_malloc() or<br/>reuse from free list
    
    Allocated --> Initialized: Copy SDL_Event<br/>Transfer temp memory
    
    Initialized --> Queued: Link to tail<br/>Increment count
    
    Queued --> Queued: SDL_PeepEvents(SDL_PEEKEVENT)
    
    Queued --> Retrieved: SDL_PeepEvents(SDL_GETEVENT)
    
    Retrieved --> Recycled: SDL_CutEvent()<br/>Add to free list
    
    Recycled --> Allocated: Reused in<br/>SDL_AddEvent()
    
    Recycled --> Freed: SDL_StopEventLoop()<br/>SDL_free()
    
    Freed --> [*]
    
    note right of Allocated
        Either new allocation or
        reused from SDL_EventQ.free
    end note
    
    note right of Queued
        In active queue
        SDL_EventQ.head/tail
    end note
    
    note right of Recycled
        In free list
        SDL_EventQ.free
    end note
```

**Sources:** [src/events/SDL_events.c:1043-1096](), [src/events/SDL_events.c:1099-1127](), [src/events/SDL_events.c:966-983]()

### Initialization and Shutdown

The event queue is initialized by `SDL_StartEventLoop()` and torn down by `SDL_StopEventLoop()`:

**Initialization** [src/events/SDL_events.c:1008-1040]():
1. Creates `SDL_EventQ.lock` mutex [src/events/SDL_events.c:1015]()
2. Initializes event watcher system [src/events/SDL_events.c:1022]()
3. Sets `SDL_EventQ.active = true` [src/events/SDL_events.c:1037]()

**Shutdown** [src/events/SDL_events.c:950-1005]():
1. Sets `SDL_EventQ.active = false` [src/events/SDL_events.c:953]()
2. Iterates through active queue, transferring memory and freeing entries [src/events/SDL_events.c:966-976]()
3. Iterates through free list, freeing all recycled entries [src/events/SDL_events.c:978-983]()
4. Clears disabled event state arrays [src/events/SDL_events.c:985-992]()
5. Destroys event watchers and mutex [src/events/SDL_events.c:1001-1004]()

During shutdown, if `SDL_EVENT_QUEUE_STATISTICS` hint is set, the system reports `SDL_EventQ.max_events_seen` [src/events/SDL_events.c:960-963]().

**Sources:** [src/events/SDL_events.c:1008-1040](), [src/events/SDL_events.c:950-1005]()

---

## Sentinel Events and Poll Cycles

SDL uses a special `SDL_EVENT_POLL_SENTINEL` event type to mark the boundaries of event polling cycles. This allows applications to detect when they've processed all events from a given frame.

The sentinel system maintains an atomic counter `SDL_sentinel_pending` that tracks how many sentinels are currently in the queue [src/events/SDL_events.c:118](). When `SDL_PumpEventsInternal()` is called with `push_sentinel=true`, it:

1. Removes any existing sentinel from the queue [src/events/SDL_events.c:1532]()
2. Adds a new sentinel to the end of the queue [src/events/SDL_events.c:1534]()
3. Increments `SDL_sentinel_pending` [src/events/SDL_events.c:1535]()

When events are retrieved, special handling ensures only one sentinel is returned per poll cycle [src/events/SDL_events.c:1191-1204]().

**Sources:** [src/events/SDL_events.c:118](), [src/events/SDL_events.c:1529-1540](), [src/events/SDL_events.c:1191-1204]()

---

## Disabled Events System

SDL maintains a bitmap to track which event types are disabled. This allows efficient filtering without iterating the queue:

[src/events/SDL_events.c:121-126]()

```c
typedef struct
{
    Uint32 bits[8];
} SDL_DisabledEventBlock;

static SDL_DisabledEventBlock *SDL_disabled_events[256];
```

The event type (32-bit) is split into high byte (256 blocks) and low 3 bytes (256 bits per block). Events are enabled/disabled via `SDL_SetEventEnabled()` [src/events/SDL_events.c:1889-1947](), which also flushes matching events from the queue when disabling [src/events/SDL_events.c:1924]().

**Sources:** [src/events/SDL_events.c:121-126](), [src/events/SDL_events.c:1889-1947]()

---

# Page: Event Filtering and Watching

# Event Filtering and Watching

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- include/SDL3/SDL_clipboard.h
- include/SDL3/SDL_events.h
- include/SDL3/SDL_test_common.h
- src/SDL.c
- src/events/SDL_clipboardevents.c
- src/events/SDL_clipboardevents_c.h
- src/events/SDL_events.c
- src/test/SDL_test_common.c
- src/video/SDL_clipboard.c
- src/video/SDL_clipboard_c.h
- src/video/cocoa/SDL_cocoaclipboard.h
- src/video/cocoa/SDL_cocoaclipboard.m
- src/video/wayland/SDL_waylandclipboard.c
- src/video/wayland/SDL_waylandclipboard.h
- src/video/wayland/SDL_waylanddatamanager.c
- src/video/wayland/SDL_waylanddatamanager.h
- src/video/windows/SDL_windowsclipboard.c
- src/video/windows/SDL_windowsclipboard.h
- src/video/x11/SDL_x11clipboard.c
- src/video/x11/SDL_x11clipboard.h
- test/testautomation_clipboard.c
- test/testautomation_events.c

</details>



This document describes SDL3's event filtering and watching mechanisms, which allow applications to intercept, observe, and selectively process events before or as they are added to the event queue. For information about the event queue itself and event polling, see Event Queue Architecture. For information about the overall event processing lifecycle, see Event Processing Lifecycle.

## Overview

SDL3 provides three complementary mechanisms for controlling which events reach the application and how they are handled:

1.  **Event Filters**: Pre-queue callbacks that can prevent events from being added to the queue.
2.  **Event Watchers**: Observers that see events as they are added but cannot block them.
3.  **Event Type Enabling/Disable**: System-level controls to completely suppress specific event types.

These mechanisms operate at different points in the event pipeline and serve different purposes.

## Event Pipeline Flow

The following diagram shows how events flow through SDL3's filtering and watching system. The system is managed by a global structure `SDL_event_watchers` defined in [src/events/SDL_events.c:117]().

### Diagram: Event Filtering and Watching Logic
```mermaid
graph TB
    Input["Input Sources<br/>(Platform Events)"]
    PumpEvents["SDL_PumpEvents()<br/>Collects Platform Events"]
    Disabled["Event Type<br/>Enabled Check<br/>(SDL_disabled_events)"]
    Filter["SDL_EventFilter<br/>(SDL_event_watchers.filter)"]
    Watchers["SDL_EventWatchList<br/>(SDL_event_watchers.head/tail)"]
    Queue["SDL_EventQ<br/>Event Queue"]
    PollEvent["SDL_PollEvent()<br/>SDL_WaitEvent()"]
    
    Input --> PumpEvents
    PumpEvents --> |"SDL_PushEvent()"| Disabled
    Disabled --> |"Disabled"| Drop1["Event Dropped"]
    Disabled --> |"Enabled"| Filter
    Filter --> |"Returns false"| Drop2["Event Dropped<br/>State Updated"]
    Filter --> |"Returns true"| Watchers
    Watchers --> |"All watchers called"| Queue
    Queue --> PollEvent
```

**Event Flow Order:**
1.  Events enter via `SDL_PushEvent()` or platform event pumping [src/events/SDL_events.c:1774-1785]().
2.  Disabled event check via `SDL_disabled_events` array [src/events/SDL_events.c:1793-1800]().
3.  Event filter callback (if set) via `SDL_event_watchers.filter` [src/events/SDL_events.c:1802-1818]().
4.  Event watcher callbacks via `SDL_event_watchers` list [src/events/SDL_events.c:1810-1813]().
5.  Event added to queue via `SDL_AddEvent()` [src/events/SDL_events.c:1816]().

Sources: [src/events/SDL_events.c:117](), [src/events/SDL_events.c:1774-1818]()

## Event Filter System

The event filter is a single callback that processes every event before it enters the queue. It can selectively allow or reject events based on application-specific criteria.

### Setting and Querying the Event Filter

| Function | Purpose |
| :--- | :--- |
| `SDL_SetEventFilter()` | Set the global event filter callback [src/events/SDL_events.c:1820-1843]() |
| `SDL_GetEventFilter()` | Query the current filter callback and userdata [src/events/SDL_events.c:1845-1856]() |

**Key Characteristics:**
*   Only one filter can be active at a time [src/events/SDL_events.c:1820]().
*   Filter callback signature: `bool (SDLCALL *SDL_EventFilter)(void *userdata, SDL_Event *event)` [include/SDL3/SDL_events.h:1422]().
*   Return `true` to allow event into queue, `false` to drop it [include/SDL3/SDL_events.h:1425]().
*   When `SDL_SetEventFilter()` is called, it immediately applies the filter to all events already in the queue, removing any that don't pass [src/events/SDL_events.c:1838-1840]().

### Event Filter Internal Dispatch
The event filter is stored in the `filter` member of the `SDL_event_watchers` global variable [src/events/SDL_events.c:117](). It is invoked via `SDL_CallEventWatchers` during `SDL_PushEvent` [src/events/SDL_events.c:1793-1818]().

Sources: [include/SDL3/SDL_events.h:1415-1457](), [src/events/SDL_events.c:1820-1856]()

## Event Watchers

Event watchers are callbacks that observe events as they are added to the queue but cannot prevent them from being queued. Multiple watchers can be registered simultaneously.

### Event Watcher Functions

| Function | Purpose |
| :--- | :--- |
| `SDL_AddEventWatch()` | Register a new event watcher callback [src/events/SDL_events.c:1858-1864]() |
| `SDL_RemoveEventWatch()` | Unregister an event watcher [src/events/SDL_events.c:1866-1872]() |

**Event Watcher Characteristics:**
*   Multiple watchers can be active simultaneously [src/events/SDL_events.c:117]().
*   Watchers see events even if they're later filtered out [src/events/SDL_events.c:1810-1813]().
*   Watcher return value is ignored [include/SDL3/SDL_events.h:1480]().
*   Critical for handling lifecycle events on mobile platforms like `SDL_EVENT_TERMINATING` [include/SDL3/SDL_events.h:92-115]().

### Watcher List Management
Watchers are stored in a linked list starting at `SDL_event_watchers.head`.

```mermaid
graph TB
    subgraph "SDL_event_watchers (Global)"
        Filter["filter (SDL_EventWatcher)"]
        Head["head (SDL_EventWatcher*)"]
        Tail["tail (SDL_EventWatcher*)"]
    end
    
    subgraph "Watcher List (src/events/SDL_eventwatch_c.h)"
        W1["SDL_EventWatcher<br/>callback1 + userdata1"]
        W2["SDL_EventWatcher<br/>callback2 + userdata2"]
        
        W1 --> W2
    end
    
    Head --> W1
    Tail --> W2
```

Sources: [src/events/SDL_events.c:117](), [src/events/SDL_eventwatch_c.h:23-32]()

## Event Type Enable/Disable System

SDL3 allows completely disabling specific event types at the system level. This is checked at the very beginning of `SDL_PushEvent` [src/events/SDL_events.c:1793]().

### Enable/Disable Functions

| Function | Purpose |
| :--- | :--- |
| `SDL_SetEventEnabled()` | Enable or disable a specific event type [src/events/SDL_events.c:1889-1947]() |
| `SDL_EventEnabled()` | Query whether an event type is currently enabled [src/events/SDL_events.c:1949-1964]() |

### Implementation: Disabled Event Bitmask
The system uses a sparse array of bitmasks to track disabled events.

```mermaid
graph LR
    Type["SDL_EventType (Uint32)"]
    Hi["hi = (type >> 8) & 0xFF"]
    Lo["lo = type & 0xFF"]
    Array["SDL_disabled_events[256]"]
    Block["SDL_DisabledEventBlock<br/>bits[8] (Uint32)"]
    Bit["(1 << (lo & 31))"]

    Type --> Hi
    Type --> Lo
    Hi --> Array
    Array --> |"index hi"| Block
    Lo --> Bit
    Block --> |"bit lo"| Bit
```

The event type is split into a high byte (selecting one of 256 blocks) and a low byte (selecting a bit within that block's 256 bits). Blocks are allocated lazily via `SDL_calloc` [src/events/SDL_events.c:1898-1903]().

Sources: [src/events/SDL_events.c:121-127](), [src/events/SDL_events.c:1889-1964]()

## Runtime Event Queue Filtering

The `SDL_FilterEvents()` function performs a one-time filtering pass over the current event queue without changing the global filter state.

```mermaid
graph TB
    FilterEvents["SDL_FilterEvents(filter, userdata)"]
    LockQueue["SDL_LockMutex(SDL_EventQ.lock)"]
    Loop["Loop through SDL_EventQ.head"]
    CallFilter["filter(userdata, &entry->event)"]
    KeepEvent{"Returns<br/>true?"}
    CutEvent["SDL_CutEvent(entry)"]
    UnlockQueue["SDL_UnlockMutex(SDL_EventQ.lock)"]
    
    FilterEvents --> LockQueue
    LockQueue --> Loop
    Loop --> CallFilter
    CallFilter --> KeepEvent
    KeepEvent --> |"No"| CutEvent
    KeepEvent --> |"Yes"| Loop
    CutEvent --> Loop
    Loop --> |"Done"| UnlockQueue
```

This function is useful for clearing out specific stale events (e.g., clearing mouse clicks when a menu opens) [include/SDL3/SDL_events.h:1527-1545]().

Sources: [include/SDL3/SDL_events.h:1527-1545](), [src/events/SDL_events.c:1874-1887]()

## Threading Considerations

### Callback Threading
Event filter and watcher callbacks may be called from different threads depending on where events originate:
*   Platform window events may trigger callbacks on the main thread or a dedicated window thread [include/SDL3/SDL_events.h:1427-1431]().
*   `SDL_PushEvent()` from any thread will call watchers on that thread [src/events/SDL_events.c:1774-1818]().
*   The `SDL_EVENT_WINDOW_EXPOSED` event is specifically allowed to be handled directly from event watchers to allow immediate redraws [include/SDL3/SDL_events.h:139-140]().

### Thread Safety
The `SDL_event_watchers` structure is protected by an internal mutex [src/events/SDL_eventwatch_c.h:23-32](). Adding or removing watchers is thread-safe.

Sources: [include/SDL3/SDL_events.h:139-140](), [include/SDL3/SDL_events.h:1427-1431](), [src/events/SDL_events.c:117](), [src/events/SDL_eventwatch_c.h:23-32]()

---

# Page: Event Processing Lifecycle

# Event Processing Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- include/SDL3/SDL_error.h
- include/SDL3/SDL_events.h
- include/SDL3/SDL_log.h
- include/SDL3/SDL_test_common.h
- include/SDL3/SDL_timer.h
- src/SDL.c
- src/SDL_log.c
- src/events/SDL_events.c
- src/test/SDL_test_common.c
- src/timer/SDL_timer.c
- test/testautomation_log.c
- test/testautomation_timer.c
- test/testtimer.c

</details>



## Purpose and Scope

This document describes the complete lifecycle of event processing in SDL3, from event generation through retrieval by the application. It covers the three primary event retrieval functions (`SDL_PumpEvents`, `SDL_PollEvent`, `SDL_WaitEvent`), the poll sentinel mechanism, and the interaction between platform-specific event sources and the event queue.

For details on the event queue data structures and memory management, see [Event Queue Architecture](#8.1). For information on event filtering and watchers, see [Event Filtering and Watching](#8.2).

## The Event Polling Cycle

SDL's event processing follows a pump-and-poll model where applications periodically gather events from input sources and process them. Almost all useful information about interactions with the real world flows through this queue [include/SDL3/SDL_events.h:27-30]().

Title: High-Level Event Flow
```mermaid
graph TB
    App["Application Main Loop"]
    Pump["SDL_PumpEvents()<br/>Poll platform sources"]
    Queue["Event Queue<br/>(SDL_EventQ)"]
    Poll["SDL_PollEvent()<br/>Retrieve events"]
    Process["Application Event Handler"]
    
    App --> Pump
    Pump --> Queue
    Queue --> Poll
    Poll --> Process
    Process --> App
    
    Platform["Platform Event Sources<br/>• Video Driver PumpEvents()<br/>• Joystick/Sensor Updates<br/>• Audio/Camera Updates<br/>• DBus Events (Linux)"]
    Platform -.generates.-> Pump
    
    Subsystems["Subsystem State Updates<br/>• SDL_UpdateJoysticks()<br/>• SDL_UpdateSensors()<br/>• SDL_UpdateAudio()<br/>• SDL_UpdateCamera()"]
    Pump --> Subsystems
```

**Sources:** [src/events/SDL_events.c:1497-1546](), [include/SDL3/SDL_events.h:27-40]()

## SDL_PumpEvents - Event Generation

`SDL_PumpEvents()` is the core function responsible for gathering events from all platform sources and updating subsystem state. It must be called on the main thread [src/events/SDL_events.c:1543-1546]().

### Pump Execution Flow

The internal implementation, `SDL_PumpEventsInternal`, performs several maintenance tasks including cleaning up temporary memory and updating input devices.

Title: SDL_PumpEvents Internal Execution
```mermaid
graph TB
    Start["SDL_PumpEvents()"]
    Internal["SDL_PumpEventsInternal(false)"]
    
    FreeTemp["SDL_FreeTemporaryMemory()<br/>Clean up old event data"]
    ReleaseKeys["SDL_ReleaseAutoReleaseKeys()"]
    MainCallbacks["SDL_RunMainThreadCallbacks()"]
    
    DBus["SDL_DBus_PumpEvents()<br/>(Linux only)"]
    
    Platform{{"Platform-specific"}}
    Android["Android_PumpEvents(0)"]
    Video["_this->PumpEvents(_this)<br/>Video driver pump"]
    
    Maintenance["SDL_PumpEventMaintenance()"]
    
    Joysticks["SDL_UpdateJoysticks()"]
    Sensors["SDL_UpdateSensors()"]
    Audio["SDL_UpdateAudio()"]
    Camera["SDL_UpdateCamera()"]
    Pen["SDL_SendPendingPenProximity()"]
    Cursor["SDL_UpdateCursorAnimation()"]
    Tray["SDL_UpdateTrays()"]
    Signals["SDL_SendPendingSignalEvents()"]
    
    Start --> Internal
    Internal --> FreeTemp
    FreeTemp --> ReleaseKeys
    ReleaseKeys --> MainCallbacks
    MainCallbacks --> DBus
    DBus --> Platform
    
    Platform -->|Android| Android
    Platform -->|Other| Video
    
    Android --> Maintenance
    Video --> Maintenance
    
    Maintenance --> Joysticks
    Joysticks --> Sensors
    Sensors --> Audio
    Audio --> Camera
    Camera --> Pen
    Pen --> Cursor
    Cursor --> Tray
    Tray --> Signals
```

**Sources:** [src/events/SDL_events.c:1543-1546](), [src/events/SDL_events.c:1497-1541](), [src/events/SDL_events.c:1459-1494]()

### Platform Event Sources

The video driver's `PumpEvents` method is the primary source of platform window and input events. This bridges high-level SDL calls to driver-specific implementations.

Title: Platform-to-Code Mapping for Event Pumping
| Platform | Video Device Entity | Driver Source Entity | Implementation Hook |
|----------|---------------------|----------------------|---------------------|
| Windows | `WINDOWS_bootstrap` | `src/video/windows/SDL_windowsvideo.c` | `WIN_PumpEvents()` |
| Wayland | `Wayland_bootstrap` | `src/video/wayland/SDL_waylandvideo.c` | `Wayland_PumpEvents()` |
| X11 | `X11_bootstrap` | `src/video/x11/SDL_x11video.c` | `X11_PumpEvents()` |
| macOS | `COCOA_bootstrap` | `src/video/cocoa/SDL_cocoavideo.c` | `Cocoa_PumpEvents()` |
| Android | `Android_bootstrap` | `src/core/android/SDL_android.c`| `Android_PumpEvents()` |

**Sources:** [src/video/SDL_video.c:82-159](), [src/events/SDL_events.c:1497-1541](), [src/events/SDL_events.c:42-47]()

### Subsystem Updates During Pump

`SDL_PumpEventMaintenance()` updates various subsystems that may generate events. This is called automatically by the pump mechanism [src/events/SDL_events.c:1459-1494]().

*   **Joysticks:** `SDL_UpdateJoysticks()` polls joystick state and generates axis/button events [src/events/SDL_events.c:1471]().
*   **Sensors:** `SDL_UpdateSensors()` reads sensor data [src/events/SDL_events.c:1474]().
*   **Audio/Camera:** Processes device hotplug and state changes [src/events/SDL_events.c:1477-1480]().
*   **Polling Intervals:** Subsystems like Joysticks or DBus have specific intervals defined, such as `ENUMERATION_POLL_INTERVAL_NS` (3 seconds) or `EVENT_POLL_INTERVAL_NS` (1ms) [src/events/SDL_events.c:56-66]().

**Sources:** [src/events/SDL_events.c:1459-1494](), [src/events/SDL_events.c:56-66]()

## SDL_PollEvent - Non-blocking Event Retrieval

`SDL_PollEvent()` is the standard non-blocking method for retrieving events. It returns `true` if an event was removed from the queue and `false` if none were available [include/SDL3/SDL_events.h:1164-1175](). It implicitly calls `SDL_PumpEvents()` via the sentinel mechanism to ensure the queue is fresh.

Title: SDL_PollEvent Decision Logic
```mermaid
graph TB
    PollEvent["SDL_PollEvent(event)"]
    WaitTimeout["SDL_WaitEventTimeoutNS(event, 0)"]
    
    CheckSentinel{"Sentinel pending?"}
    Pump["SDL_PumpEventsInternal(true)<br/>Add sentinel"]
    
    Peep["SDL_PeepEventsInternal()<br/>include_sentinel=true"]
    
    GetEvent{"Got event?"}
    IsSentinel{"Is sentinel?"}
    ReturnFalse["return false<br/>(no events)"]
    ReturnTrue["return true<br/>(event retrieved)"]
    
    PollEvent --> WaitTimeout
    WaitTimeout --> CheckSentinel
    
    CheckSentinel -->|No| Pump
    CheckSentinel -->|Yes| Peep
    Pump --> Peep
    
    Peep --> GetEvent
    GetEvent -->|No| ReturnFalse
    GetEvent -->|Yes| IsSentinel
    
    IsSentinel -->|Yes| ReturnFalse
    IsSentinel -->|No| ReturnTrue
```

**Sources:** [src/events/SDL_events.c:1550-1553](), [src/events/SDL_events.c:1680-1791]()

## SDL_WaitEvent - Blocking Event Retrieval

For applications that don't need continuous rendering, `SDL_WaitEvent()` blocks the calling thread until an event is available [include/SDL3/SDL_events.h:1191-1193]().

Title: SDL_WaitEvent Implementation Path
```mermaid
graph TB
    Wait["SDL_WaitEventTimeout(event, timeout)"]
    WaitNS["SDL_WaitEventTimeoutNS(event, timeoutNS)"]
    
    CheckSentinel{"Sentinel pending?"}
    Pump1["SDL_PumpEventsInternal(true)"]
    
    PeepFirst["SDL_PeepEventsInternal()<br/>Check for existing events"]
    
    HasEvents{"Has events?"}
    Return["Return event"]
    
    CheckTimeout{"timeout == 0?"}
    ReturnFalse["return false"]
    
    Platform{{"Platform-specific waiting"}}
    AndroidWait["Android_PumpEvents(delay)"]
    VideoWait["_this->WaitEventTimeout(_this, delay)"]
    Fallback["SDL_DelayNS(delay)<br/>Polling fallback"]
    
    LoopPump["SDL_PumpEventsInternal(true)"]
    LoopPeep["SDL_PeepEvents(event, 1, ...)"]
    
    CheckExpiry{"Timeout expired?"}
    
    Wait --> WaitNS
    WaitNS --> CheckSentinel
    CheckSentinel -->|No| Pump1
    CheckSentinel -->|Yes| PeepFirst
    Pump1 --> PeepFirst
    
    PeepFirst --> HasEvents
    HasEvents -->|Yes| Return
    HasEvents -->|No| CheckTimeout
    
    CheckTimeout -->|Yes| ReturnFalse
    CheckTimeout -->|No| Platform
    
    Platform -->|Android| AndroidWait
    Platform -->|Has WaitEventTimeout| VideoWait
    Platform -->|Fallback| Fallback
    
    AndroidWait --> LoopPump
    VideoWait --> LoopPump
    Fallback --> LoopPump
    
    LoopPump --> LoopPeep
    LoopPeep --> HasEvents
    LoopPeep --> CheckExpiry
    CheckExpiry -->|No| Platform
    CheckExpiry -->|Yes| ReturnFalse
```

**Sources:** [src/events/SDL_events.c:1663-1791](), [include/SDL3/SDL_events.h:1191-1224]()

### Platform Wait Implementations

When available, SDL uses platform-specific mechanisms to efficiently wait for events, avoiding busy-waiting [src/events/SDL_events.c:1754-1770]().

| Platform | Wait Mechanism | Implementation Hook |
|----------|----------------|----------------|
| Android | `Android_PumpEvents(delay)` | `src/core/android/SDL_android.c` |
| Windows | `MsgWaitForMultipleObjectsEx()` | `WIN_WaitEventTimeout()` |
| Wayland | `wl_display_dispatch_queue_pending()` | `Wayland_WaitEventTimeout()` |
| X11 | `select()` on X connection | `X11_WaitEventTimeout()` |

**Sources:** [src/events/SDL_events.c:1594-1648](), [src/events/SDL_events.c:1754-1770]()

## Poll Sentinels

The `SDL_EVENT_POLL_SENTINEL` event type marks the end of an event poll cycle [include/SDL3/SDL_events.h:274](). This allows the application to know exactly when it has finished processing all events that were present at the start of the `SDL_PollEvent()` loop.

Title: Poll Sentinel Cycle
```mermaid
graph TB
    subgraph "Cycle Initialization"
        Poll1["SDL_PollEvent()"]
        NoSentinel1["No sentinel pending"]
        Pump1["SDL_PumpEvents()<br/>Generate events"]
        AddSentinel["Add SDL_EVENT_POLL_SENTINEL"]
    end
    
    subgraph "Cycle Retrieval"
        Poll2["SDL_PollEvent()"]
        HasSentinel["Sentinel pending"]
        ReturnEvent["Return Event"]
        HitSentinel["Hit Sentinel"]
        ReturnFalse["Return false"]
    end
    
    Poll1 --> NoSentinel1
    NoSentinel1 --> Pump1
    Pump1 --> AddSentinel
    AddSentinel --> ReturnEvent
    
    ReturnEvent --> Poll2
    Poll2 --> HasSentinel
    HasSentinel --> ReturnEvent
    HasSentinel --> HitSentinel
    HitSentinel --> ReturnFalse
```

**Sources:** [include/SDL3/SDL_events.h:274](), [src/events/SDL_events.c:1529-1540](), [src/events/SDL_events.c:1693-1721]()

## Temporary Memory Management

Many events (like `SDL_EVENT_TEXT_INPUT`) contain pointers to strings or other data. To ensure thread safety and simplify application code, SDL uses a temporary memory system [src/events/SDL_events.c:129-143]().

Title: Event Temporary Memory Lifecycle
```mermaid
graph LR
    Alloc["SDL_AllocateTemporaryMemory()"]
    TLS["SDL_TemporaryMemoryState (TLS)"]
    Entry["SDL_EventEntry"]
    Queue["SDL_EventQ"]
    
    Alloc --> TLS
    TLS -->|Link| Entry
    Entry -->|Push| Queue
    Queue -->|Pop| TLS
    TLS -->|Free| Pump["SDL_PumpEvents()"]
```

**Sources:** [src/events/SDL_events.c:129-143](), [src/events/SDL_events.c:249-276](), [src/events/SDL_events.c:407-422]()

### Ownership Transfer
1.  **Allocation:** When a driver generates an event with data, it calls `SDL_AllocateTemporaryMemory()` [src/events/SDL_events.c:311-331]().
2.  **Queuing:** `SDL_PushEvent()` identifies the temporary memory and links it to the `SDL_EventEntry` [src/events/SDL_events.c:812-824]().
3.  **Retrieval:** When the application calls `SDL_PollEvent()`, the memory is unlinked from the queue and returned to the thread-local `SDL_TemporaryMemoryState` [src/events/SDL_events.c:1033-1045]().
4.  **Cleanup:** The next call to `SDL_PumpEvents()` calls `SDL_FreeTemporaryMemory()`, which releases all memory that has been retrieved and processed by the application [src/events/SDL_events.c:407-422]().

**Sources:** [src/events/SDL_events.c:311-331](), [src/events/SDL_events.c:812-824](), [src/events/SDL_events.c:1033-1045](), [src/events/SDL_events.c:407-422]()

---

# Page: Core Utilities and API Infrastructure

# Core Utilities and API Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- cmake/PreseedDOSCache.cmake
- cmake/PreseedEmscriptenCache.cmake
- cmake/PreseedMSVCCache.cmake
- cmake/PreseedNokiaNGageCache.cmake
- cmake/macros.cmake
- include/SDL3/SDL_assert.h
- include/SDL3/SDL_atomic.h
- include/SDL3/SDL_cpuinfo.h
- include/SDL3/SDL_loadso.h
- include/SDL3/SDL_stdinc.h
- include/SDL3/SDL_time.h
- src/cpuinfo/SDL_cpuinfo.c
- src/stdlib/SDL_string.c
- test/testautomation_stdlib.c
- test/testfile.c
- test/testplatform.c
- test/testresample.c

</details>



This page documents SDL3's foundational utilities, type definitions, cross-platform abstractions, and supplementary subsystems. These components form the base layer upon which all other SDL subsystems (video, audio, input) are built, ensuring a consistent and portable environment across all supported platforms.

## Purpose and Scope

The core utilities layer provides essential services that abstract away platform and compiler differences:

- **API Definition and Types**: Standardized fixed-width integer types and compiler-specific macros for symbol visibility and calling conventions.
- **Standard Library Abstractions**: Portable implementations of string manipulation, memory management, and mathematical functions.
- **Object Lifecycle and Validation**: Infrastructure for tracking SDL handles and detecting memory leaks or invalid usage.
- **I/O and Storage**: Unified interfaces for synchronous and asynchronous file access, as well as platform-specific storage locations.
- **Supplementary Subsystems**: High-level APIs for cameras, system dialogs, and tray icons.

## Infrastructure Architecture Overview

```mermaid
graph TB
    subgraph "Foundational Layer"
        STDINC["SDL_stdinc.h<br/>Types & Macros"]
        ASSERT["SDL_assert.h<br/>Runtime Checks"]
        ATOMIC["SDL_atomic.h<br/>Memory Barriers"]
    end
    
    subgraph "Utility Services"
        STDLIB["SDL_string.c<br/>Unicode & Strings"]
        CPUINFO["SDL_cpuinfo.c<br/>Feature Detection"]
        TIME["SDL_time.h<br/>Clocks & Dates"]
    end
    
    subgraph "Data & I/O Abstractions"
        IOSTREAM["SDL_iostream.h<br/>Sync I/O"]
        ASYNCIO["SDL_asyncio.h<br/>Async I/O"]
        STORAGE["SDL_storage.h<br/>Abstract Storage"]
    end
    
    subgraph "Subsystem Support"
        CAMERA["SDL_camera.h"]
        DIALOG["SDL_dialog.h"]
        PROCESS["SDL_process.h"]
    end

    STDINC --> STDLIB
    STDINC --> ATOMIC
    STDLIB --> IOSTREAM
    ATOMIC --> ASYNCIO
    IOSTREAM --> STORAGE
    TIME --> ASYNCIO
```

**Sources**: [include/SDL3/SDL_stdinc.h:22-44](), [include/SDL3/SDL_atomic.h:23-48](), [include/SDL3/SDL_time.h:26-37]()

## API Definition and Compiler Abstraction
SDL provides its own set of standard include definitions to ensure that applications have access to common C functionality without depending on a specific C runtime. This includes fixed-width types (e.g., `int8_t`, `uint64_t`) and compiler-agnostic macros for symbol visibility (`SDL_DECLSPEC`) and calling conventions (`SDLCALL`).

For details, see [API Definition and Compiler Abstraction](#9.1).

**Key Entities**:
- `SDL_stdinc.h`: Central header for types and compiler macros. [include/SDL3/SDL_stdinc.h:46-81]()
- `SDL_COMPILE_TIME_ASSERT`: Macro for build-time validation. [include/SDL3/SDL_stdinc.h:189-209]()
- `SDL_TriggerBreakpoint()`: Platform-specific debugger break. [include/SDL3/SDL_assert.h:107-161]()
- `SDL_SpinLock`: Low-level atomic spinlock. [include/SDL3/SDL_atomic.h:82-82]()

**Sources**: [include/SDL3/SDL_stdinc.h:1-209](), [include/SDL3/SDL_assert.h:1-161](), [include/SDL3/SDL_atomic.h:63-136]()

## Standard Library and String Utilities
SDL implements a portable version of the C standard library to avoid inconsistencies between platforms, such as `snprintf` behaving differently on Windows vs. Linux. It also includes robust Unicode handling for UTF-8 and UTF-32 conversions, and case-folding logic for internationalization.

For details, see [Standard Library and String Utilities](#9.2).

**Key Entities**:
- `SDL_UCS4ToUTF8`: Unicode conversion utility. [src/stdlib/SDL_string.c:47-80]()
- `SDL_CaseFoldUnicode`: Implementation of Unicode case folding for case-insensitive comparisons. [src/stdlib/SDL_string.c:84-156]()
- `SDL_strlcpy`: Safer form of `strcpy` that ensures null-termination. [include/SDL3/SDL_stdinc.h:43-43]()
- `SDL_snprintf`: Portable formatted string output. [test/testautomation_stdlib.c:136-173]()

**Sources**: [src/stdlib/SDL_string.c:1-156](), [test/testautomation_stdlib.c:1-173](), [include/SDL3/SDL_stdinc.h:22-44]()

## Object Validation and Memory Management
To improve stability, SDL uses an internal object tracking and validation framework. This system ensures that pointers passed to API functions (like `SDL_Window*` or `SDL_Renderer*`) are valid, initialized SDL objects and haven't been previously freed. Memory management is abstracted through `SDL_malloc`, `SDL_calloc`, and `SDL_free`, which can be hooked by the application for custom tracking.

For details, see [Object Validation and Memory Management](#9.3).

**Sources**: [include/SDL3/SDL_stdinc.h:25-44](), [test/testautomation_stdlib.c:40-59]()

## I/O Streams and Async I/O
SDL abstracts data access through `SDL_IOStream`. This interface allows the same code to read from files, memory buffers, or custom application-defined streams. For high-performance requirements, `SDL_AsyncIO` provides non-blocking operations, often utilizing platform-specific backends like `io_uring`.

For details, see [I/O Streams and Async I/O](#9.4).

### I/O Abstraction Mapping
```mermaid
graph LR
    subgraph "Natural Language"
        FILE["Physical File"]
        MEM["Memory Buffer"]
        NET["Network Stream"]
    end

    subgraph "Code Entity Space"
        IO_S["SDL_IOStream"]
        IO_INTF["SDL_IOStreamInterface"]
        IO_FF["SDL_IOFromFile"]
        IO_FM["SDL_IOFromMem"]
    end

    FILE -- "Opened by" --> IO_FF
    MEM -- "Wrapped by" --> IO_FM
    NET -- "Implements" --> IO_INTF
    IO_FF --> IO_S
    IO_FM --> IO_S
    IO_INTF --> IO_S
```

**Sources**: [include/SDL3/SDL_iostream.h:92-214](), [src/io/SDL_iostream.c:48-54]()

## Filesystem, Storage, and Process APIs
SDL provides utilities to locate standard directories (base path, pref path) and a high-level `SDL_Storage` API for handling save data. Additionally, the `SDL_Process` API allows for cross-platform subprocess management, including I/O redirection.

For details, see [Filesystem, Storage, and Process APIs](#9.5).

**Sources**: [include/SDL3/SDL_stdinc.h:22-33](), [cmake/macros.cmake:103-111]()

## Camera, Dialog, Tray, and Supplementary APIs
SDL3 includes several high-level "supplementary" APIs to handle modern OS features:
- **Camera**: Access to webcams and capture devices.
- **Dialog**: Native file open/save and message box dialogs.
- **Tray**: System tray/menu bar integration.
- **Time**: Real-time clock and calendar date routines using `SDL_Time` (nanoseconds since epoch) and `SDL_DateTime`. [include/SDL3/SDL_time.h:26-65]()
- **CPU Info**: Runtime detection of CPU features like SSE, AVX, and NEON. [src/cpuinfo/SDL_cpuinfo.c:98-113]()

For details, see [Camera, Dialog, Tray, and Supplementary APIs](#9.6).

**Key Entities**:
- `SDL_DateTime`: Broken-down calendar components. [include/SDL3/SDL_time.h:54-65]()
- `SDL_GetCurrentTime`: Get system clock in nanoseconds since 1970. [include/SDL3/SDL_time.h:127-127]()
- `SDL_HasSSE2`: CPU feature check function. [src/cpuinfo/SDL_cpuinfo.c:101-101]()

**Sources**: [include/SDL3/SDL_time.h:1-162](), [src/cpuinfo/SDL_cpuinfo.c:1-113](), [include/SDL3/SDL_stdinc.h:1-209]()

---

# Page: API Definition and Compiler Abstraction

# API Definition and Compiler Abstraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- cmake/PreseedDOSCache.cmake
- cmake/PreseedEmscriptenCache.cmake
- cmake/PreseedMSVCCache.cmake
- cmake/PreseedNokiaNGageCache.cmake
- cmake/macros.cmake
- include/SDL3/SDL_assert.h
- include/SDL3/SDL_atomic.h
- include/SDL3/SDL_cpuinfo.h
- include/SDL3/SDL_intrin.h
- include/SDL3/SDL_loadso.h
- include/SDL3/SDL_stdinc.h
- include/SDL3/SDL_time.h
- src/cpuinfo/SDL_cpuinfo.c
- src/stdlib/SDL_string.c
- src/video/arm/SDL_sve2_blit_A.c
- src/video/arm/SDL_sve2_blit_A.h
- src/video/arm/SDL_sve2_blit_N.c
- src/video/arm/SDL_sve2_blit_N.h
- src/video/arm/SDL_sve2_extension.h
- src/video/arm/SDL_sve2_swizzle.h
- test/testautomation_intrinsics.c
- test/testautomation_main.c
- test/testautomation_stdlib.c
- test/testfile.c
- test/testplatform.c
- test/testresample.c

</details>



This page documents the portable type system, compiler abstraction macros, and annotation utilities that form the foundation of SDL3's public API surface. These constructs are defined primarily in [include/SDL3/SDL_stdinc.h]() and ensure consistent behavior across compilers, platforms, and C/C++ language modes.

For the portable standard library functions built on top of these types, see [Standard Library and String Utilities](#9.2). For the dynamic dispatch mechanism that controls how SDL functions are called across shared library boundaries, see [Dynamic API System](#7.3). For platform detection macros such as `SDL_PLATFORM_WINDOWS`, see [CMake Configuration System](#7.1).

---

## Overview

SDL3 defines its own layer of primitive types and compiler macros instead of relying directly on platform C runtimes. This serves three goals:

1.  **Portability** — identical behavior across Windows, Linux, macOS, Android, iOS, and more exotic targets.
2.  **Safety** — compile-time verification of type sizes and structured buffer annotations for static analysis tools.
3.  **C/C++ compatibility** — correct behavior whether compiled as C or C++ without generating warnings.

The diagram below maps the major concerns to their corresponding code entities.

---

**SDL3 API Infrastructure — Concept to Code Entity Map**

```mermaid
graph TD
    A["Fixed-width integers"] --> B["Sint8 / Uint8 / Sint16 / Uint16\nSint32 / Uint32 / Sint64 / Uint64"]
    C["Boolean portability"] --> D["bool / SDL_INCLUDE_STDBOOL_H"]
    E["Compile-time assertion"] --> F["SDL_COMPILE_TIME_ASSERT(name, x)"]
    G["C/C++ cast safety"] --> H["SDL_static_cast / SDL_reinterpret_cast / SDL_const_cast"]
    I["Printf format specifiers"] --> J["SDL_PRIs64 / SDL_PRIu64 / SDL_PRIx64 / SDL_PRIX64\nSDL_PRIs32 / SDL_PRIu32 / SDL_PRIx32 / SDL_PRIX32"]
    K["Buffer annotations (SAL)"] --> L["SDL_IN_BYTECAP / SDL_OUT_BYTECAP\nSDL_OUT_Z_CAP / SDL_INOUT_Z_CAP\nSDL_PRINTF_FORMAT_STRING"]
    M["Vararg format checking"] --> N["SDL_PRINTF_VARARG_FUNC / SDL_PRINTF_VARARG_FUNCV\nSDL_SCANF_VARARG_FUNC / SDL_WPRINTF_VARARG_FUNC"]
    O["Integer literal suffixes"] --> P["SDL_SINT64_C / SDL_UINT64_C"]
    Q["Utility macros"] --> R["SDL_arraysize / SDL_FOURCC\nSDL_STRINGIFY_ARG / SDL_SIZE_MAX"]
    S["Calling conventions"] --> T["SDLCALL / SDL_DECLSPEC\n(SDL_begin_code.h)"]
```

Sources: [include/SDL3/SDL_stdinc.h:22-44](), [include/SDL3/SDL_stdinc.h:189-215](), [include/SDL3/SDL_stdinc.h:271-349]()

---

## Fixed-Width Integer Types

SDL defines its own fixed-width integer aliases on top of `<stdint.h>`. For compilers older than MSVC 2010 (before `stdint.h` was widely available), SDL provides the underlying `int8_t`/`uint8_t`/etc. typedefs directly using `__int8`, `__int16`, etc. [include/SDL3/SDL_stdinc.h:58-81]().

The public SDL integer types are then declared as:

| SDL Type | Underlying C type | Width | Min constant | Max constant |
| :--- | :--- | :--- | :--- | :--- |
| `Sint8` | `int8_t` | 8-bit signed | `SDL_MIN_SINT8` (-128) | `SDL_MAX_SINT8` (127) |
| `Uint8` | `uint8_t` | 8-bit unsigned | `SDL_MIN_UINT8` (0) | `SDL_MAX_UINT8` (255) |
| `Sint16` | `int16_t` | 16-bit signed | `SDL_MIN_SINT16` (-32768) | `SDL_MAX_SINT16` (32767) |
| `Uint16` | `uint16_t` | 16-bit unsigned | `SDL_MIN_UINT16` (0) | `SDL_MAX_UINT16` (65535) |
| `Sint32` | `int32_t` | 32-bit signed | `SDL_MIN_SINT32` | `SDL_MAX_SINT32` |
| `Uint32` | `uint32_t` | 32-bit unsigned | `SDL_MIN_UINT32` | `SDL_MAX_UINT32` |
| `Sint64` | `int64_t` | 64-bit signed | `SDL_MIN_SINT64` | `SDL_MAX_SINT64` |
| `Uint64` | `uint64_t` | 64-bit unsigned | `SDL_MIN_UINT64` | `SDL_MAX_UINT64` |

**Runtime size verification** — SDL uses `SDL_COMPILE_TIME_ASSERT` to verify type sizes during build. This is tested in the test suite to ensure platform compliance [test/testplatform.c:51-80]().

Sources: [include/SDL3/SDL_stdinc.h:58-83](), [test/testplatform.c:27-45](), [test/testplatform.c:51-80]()

---

## Boolean Type Portability

SDL handles `bool` differently depending on whether the translation unit is compiled as C or C++.

*   **C++** — `bool` is a language keyword; no action needed [include/SDL3/SDL_stdinc.h:90]().
*   **C99 or later / MSVC 2017+** — `#include <stdbool.h>` is included automatically if available [include/SDL3/SDL_stdinc.h:91-99]().
*   **Older C compilers** — SDL falls back to defining `bool`, `true`, and `false` directly [include/SDL3/SDL_stdinc.h:100-105]():

```c
#define bool  unsigned char
#define false 0
#define true  1
```

Sources: [include/SDL3/SDL_stdinc.h:90-106]()

---

## Compile-Time Assertions

`SDL_COMPILE_TIME_ASSERT(name, x)` evaluates a constant boolean expression `x` at compile time and halts compilation if it is false. It accepts a unique C identifier `name` to avoid symbol collisions [include/SDL3/SDL_stdinc.h:189-215]().

**Resolution order:**

```mermaid
flowchart TD
    A["SDL_COMPILE_TIME_ASSERT invoked"] --> B{"C++11 or later?"}
    B -- "Yes" --> C["static_assert(x, #x)"]
    B -- "No" --> D{"C23 or later?"}
    D -- "Yes" --> E["static_assert(x, #x)"]
    D -- "No" --> F{"C11 or later?"}
    F -- "Yes" --> G["_Static_assert(x, #x)"]
    F -- "No" --> H["typedef int SDL_compile_time_assert_name[(x)*2-1]"]
```

Examples from the SDL codebase:

*   `SDL_COMPILE_TIME_ASSERT(sizeof_wchar_t, sizeof(wchar_t) == SDL_SIZEOF_WCHAR_T)` — [src/stdlib/SDL_string.c:44]()
*   `SDL_COMPILE_TIME_ASSERT(SDL_MAX_UINT8, SDL_MAX_UINT8 == 255)` — [test/testplatform.c:29]()

Sources: [include/SDL3/SDL_stdinc.h:189-215](), [src/stdlib/SDL_string.c:44](), [test/testplatform.c:27-45]()

---

## C/C++ Cast Macros

When compiling as C++, old-style C casts can generate warnings. SDL wraps casts in macros that expand to the appropriate C++ cast operator or a plain C cast [include/SDL3/SDL_stdinc.h:271-349]().

| Macro | C expansion | C++ expansion |
| :--- | :--- | :--- |
| `SDL_reinterpret_cast(type, expr)` | `((type)(expr))` | `reinterpret_cast<type>(expr)` |
| `SDL_static_cast(type, expr)` | `((type)(expr))` | `static_cast<type>(expr)` |
| `SDL_const_cast(type, expr)` | `((type)(expr))` | `const_cast<type>(expr)` |

Sources: [include/SDL3/SDL_stdinc.h:271-349]()

---

## Printf Format Specifier Macros

`printf` format specifiers for SDL integer types vary across platforms. SDL provides macros that resolve at compile time to the correct platform string [include/SDL3/SDL_stdinc.h:549-821]().

**64-bit specifiers:**

| Macro | Typical expansion | Purpose |
| :--- | :--- | :--- |
| `SDL_PRIs64` | `"lld"` or `"I64d"` | Signed 64-bit |
| `SDL_PRIu64` | `"llu"` or `"I64u"` | Unsigned 64-bit |
| `SDL_PRIx64` | `"llx"` or `"I64x"` | Unsigned 64-bit, lower-case hex |
| `SDL_PRIX64` | `"llX"` or `"I64X"` | Unsigned 64-bit, upper-case hex |

Usage pattern in tests:
```c
SDLTest_AssertCheck(dest[i] != expected, "%" SDL_PRIs32 " + %" SDL_PRIs32 " = %" SDL_PRIs32, a[i], b[i], dest[i]);
```
[test/testautomation_intrinsics.c:100-101]()

Sources: [include/SDL3/SDL_stdinc.h:549-821](), [test/testautomation_intrinsics.c:100-101]()

---

## SIMD and Alignment Abstraction

SDL provides a system for detecting and using CPU-specific compiler intrinsics.

### Compiler Intrinsics Support
[include/SDL3/SDL_intrin.h]() performs preprocessor checks to define macros if the compiler supports specific instruction sets. If defined, the header automatically includes the required system headers (e.g., `<immintrin.h>` for AVX).

*   `SDL_NEON_INTRINSICS`: ARM NEON [include/SDL3/SDL_intrin.h:79-86]().
*   `SDL_SSE2_INTRINSICS`: Intel SSE2 [include/SDL3/SDL_intrin.h:137-148]().
*   `SDL_AVX2_INTRINSICS`: Intel AVX2 [include/SDL3/SDL_intrin.h:205-214]().

### Runtime Detection
While the macros tell you if the compiler *can* generate SIMD code, runtime checks are required before execution.
*   `SDL_HasSSE()` or `SDL_HasNEON()` check the actual CPU features at runtime [src/cpuinfo/SDL_cpuinfo.c:98-112]().

Sources: [include/SDL3/SDL_intrin.h:24-47](), [include/SDL3/SDL_intrin.h:79-214](), [src/cpuinfo/SDL_cpuinfo.c:98-112]()

---

## Calling Conventions: `SDLCALL` and `SDL_DECLSPEC`

SDL functions are decorated with `SDLCALL` and `SDL_DECLSPEC` (often wrapped in `SDL_begin_code.h`).

*   **`SDLCALL`** ensures consistent calling conventions (e.g., `__cdecl` on Win32) [include/SDL3/SDL_atomic.h:100]().
*   **`SDL_DECLSPEC`** handles symbol visibility and export/import attributes [include/SDL3/SDL_atomic.h:100]().

**Diagram: Macro layering for a public SDL function**

```mermaid
graph LR
    subgraph "Calling Convention and Visibility"
        DECLSPEC["SDL_DECLSPEC\n(Export/Visibility)"]
        SDLCALL_node["SDLCALL\n(Calling Convention)"]
    end
    subgraph "Portable Types"
        Uint32_node["Uint32"]
        bool_node["bool"]
    end
    subgraph "Public API example"
        func["SDL_DECLSPEC bool SDLCALL\nSDL_TryLockSpinlock(SDL_SpinLock *lock)"]
    end
    DECLSPEC --> func
    SDLCALL_node --> func
    Uint32_node --> func
    bool_node --> func
```

Sources: [include/SDL3/SDL_atomic.h:100](), [include/SDL3/SDL_stdinc.h:55]()

---

## Atomic Operations and Barriers

SDL provides atomic primitives and compiler barriers for lock-free programming.

*   **`SDL_CompilerBarrier()`**: Prevents the compiler from reordering reads/writes across the barrier. Implementation varies from `__atomic_signal_fence` to MSVC's `_ReadWriteBarrier` [include/SDL3/SDL_atomic.h:159-174]().
*   **`SDL_SpinLock`**: A low-level integer-based spinlock [include/SDL3/SDL_atomic.h:82]().

Sources: [include/SDL3/SDL_atomic.h:82](), [include/SDL3/SDL_atomic.h:159-174]()

---

# Page: Standard Library and String Utilities

# Standard Library and String Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- cmake/3rdparty.cmake
- cmake/PreseedDOSCache.cmake
- cmake/PreseedEmscriptenCache.cmake
- cmake/PreseedMSVCCache.cmake
- cmake/PreseedNokiaNGageCache.cmake
- cmake/macros.cmake
- cmake/sdlplatform.cmake
- include/SDL3/SDL_platform_defines.h
- include/SDL3/SDL_stdinc.h
- src/SDL_utils.c
- src/SDL_utils_c.h
- src/core/linux/SDL_dbus.c
- src/core/linux/SDL_dbus.h
- src/core/linux/SDL_fcitx.c
- src/core/linux/SDL_ibus.c
- src/core/unix/SDL_appid.c
- src/core/unix/SDL_appid.h
- src/stdlib/SDL_string.c
- test/testautomation_stdlib.c

</details>



## Purpose and Scope

SDL provides its own implementations of essential C runtime functions to ensure consistent, portable behavior across all platforms. These implementations avoid platform-specific quirks (such as `snprintf()` differences between Windows and Linux) and eliminate dependencies on specific C runtime libraries. This document covers SDL's type definitions, memory allocation, string manipulation, Unicode handling, character encoding conversion, and utility functions.

For information about platform-specific API definitions and compiler abstractions, see [9.1 API Definition and Compiler Abstraction](). For object validation and memory tracking, see [9.3 Object Validation and Memory Management]().

Sources: [include/SDL3/SDL_stdinc.h:22-44]()

---

## Type System and Basic Definitions

### Integer Types

SDL defines fixed-width integer types that work consistently across all compilers and platforms. While modern compilers typically provide `<stdint.h>`, SDL includes fallbacks for older environments like Visual Studio 2008.

| SDL Type | Size | C99 Equivalent | Min Value | Max Value |
|----------|------|----------------|-----------|-----------|
| `Sint8` | 8-bit signed | `int8_t` | -128 | 127 |
| `Uint8` | 8-bit unsigned | `uint8_t` | 0 | 255 |
| `Sint16` | 16-bit signed | `int16_t` | -32768 | 32767 |
| `Uint16` | 16-bit unsigned | `uint16_t` | 0 | 65535 |
| `Sint32` | 32-bit signed | `int32_t` | -2147483648 | 2147483647 |
| `Uint32` | 32-bit unsigned | `uint32_t` | 0 | 4294967295 |
| `Sint64` | 64-bit signed | `int64_t` | ~9.2×10¹⁸ | ~9.2×10¹⁸ |
| `Uint64` | 64-bit unsigned | `uint64_t` | 0 | ~1.8×10¹⁹ |

Sources: [include/SDL3/SDL_stdinc.h:55-81]()

### Compiler Abstraction Macros

SDL provides macros for portable type casting and code annotations:

- `SDL_reinterpret_cast(type, expr)` - C++/C compatible reinterpret cast.
- `SDL_static_cast(type, expr)` - C++/C compatible static cast.
- `SDL_COMPILE_TIME_ASSERT(name, condition)` - Compile-time assertion used to verify data type sizes or constants [include/SDL3/SDL_stdinc.h:189-216]().
- `SDL_arraysize(array)` - Safely calculates the number of elements in a static array [include/SDL3/SDL_stdinc.h:432-442]().

Sources: [include/SDL3/SDL_stdinc.h:189-216](), [include/SDL3/SDL_stdinc.h:432-525]()

---

## Memory Allocation Functions

SDL provides a complete set of memory allocation functions. These can be globally redirected via `SDL_SetMemoryFunctions()` to allow for custom allocators or memory tracking.

### Allocation Logic Flow

```mermaid
graph TB
    App["Application Code"]
    
    subgraph "SDL_Memory_API"
        Malloc["SDL_malloc()"]
        Calloc["SDL_calloc()"]
        Realloc["SDL_realloc()"]
        Free["SDL_free()"]
        Aligned["SDL_aligned_alloc()"]
    end
    
    subgraph "Internal_Dispatcher"
        Dispatch{"SDL_GetMemoryFunctions"}
        SystemMalloc["System malloc/free"]
        DLMalloc["dlmalloc (Fallback)"]
        CustomAlloc["User Custom Allocator"]
    end
    
    App --> Malloc
    App --> Calloc
    App --> Realloc
    App --> Free
    
    Malloc --> Dispatch
    Dispatch -- "Default" --> SystemMalloc
    Dispatch -- "Embedded/Fallback" --> DLMalloc
    Dispatch -- "Custom" --> CustomAlloc
```

**Stack Allocation Macros:**
SDL provides `SDL_stack_alloc(type, count)` and `SDL_stack_free(ptr)` macros. On most platforms, these map to `alloca()`, which allocates memory on the function's stack frame [include/SDL3/SDL_stdinc.h:108-137](). This is extremely fast but carries the risk of stack overflow for large allocations.

Sources: [include/SDL3/SDL_stdinc.h:108-137](), [src/stdlib/SDL_malloc.c:37-146]()

---

## String Manipulation Functions

### Basic String Functions

SDL provides portable replacements for standard C string functions. Functions like `SDL_strlcpy` are safer alternatives to `strcpy` as they ensure null-termination and prevent buffer overruns [include/SDL3/SDL_stdinc.h:43-44]().

| Category | Key Functions |
|----------|---------------|
| **Query** | `SDL_strlen`, `SDL_strnlen` [test/testautomation_stdlib.c:13-35]() |
| **Copy** | `SDL_strcpy`, `SDL_strlcpy`, `SDL_strdup`, `SDL_strndup` [test/testautomation_stdlib.c:40-59]() |
| **Search** | `SDL_strchr`, `SDL_strrchr`, `SDL_strstr`, `SDL_strnstr` [test/testautomation_stdlib.c:64-121]() |
| **Compare** | `SDL_strcmp`, `SDL_strncmp`, `SDL_strcasecmp`, `SDL_strncasecmp` |

Sources: [src/stdlib/SDL_string.c:23-44](), [test/testautomation_stdlib.c:13-121]()

### String-to-Number Conversion

SDL provides locale-independent parsing. This is critical for configuration files (like CSVs or XMLs) where a period should always be the decimal separator regardless of the user's OS language settings.

- `SDL_atoi`: String to integer.
- `SDL_atof`: String to float.
- `SDL_strtoll`: String to 64-bit signed integer.

Sources: [src/stdlib/SDL_string.c:355-432]()

---

## Unicode and UTF-8 Handling

### UTF Encoding Conversion

SDL uses UTF-8 as its primary string encoding. It provides utilities to convert between UTF-8, UTF-16, and UTF-32 (UCS-4).

```mermaid
graph LR
    UTF8["UTF-8 (char*)"]
    UTF16["UTF-16 (Uint16*)"]
    UTF32["UTF-32 (Uint32*)"]
    
    UTF8 -- "StepUTF8" --> UTF32
    UTF32 -- "SDL_UCS4ToUTF8" --> UTF8
    UTF16 -- "StepUTF16" --> UTF32
```

**UTF-8 Validation:**
The `StepUTF8` function validates sequences against RFC 3629 [src/stdlib/SDL_string.c:192-200](). It rejects:
- Overlong encodings.
- Surrogate pairs (illegal in UTF-8) [src/stdlib/SDL_string.c:53-55]().
- Codepoints beyond 0x10FFFF [src/stdlib/SDL_string.c:51-52]().

Sources: [src/stdlib/SDL_string.c:47-80](), [src/stdlib/SDL_string.c:192-257]()

### Unicode Case Folding

For case-insensitive comparisons of non-ASCII characters, SDL implements Unicode Case Folding. This is more robust than simple "lowercase" conversion because some characters expand into multiple codepoints when folded (e.g., the German "ß" folds to "ss") [src/stdlib/SDL_string.c:111-123]().

The function `SDL_CaseFoldUnicode` uses a multi-tiered hash table to look up mappings:
- `case_fold_hash1_16`: Single-to-single BMP mappings [src/stdlib/SDL_string.c:100-109]().
- `case_fold_hash2_16`: Single-to-double BMP mappings [src/stdlib/SDL_string.c:112-123]().
- `case_fold_hash3_16`: Single-to-triple BMP mappings [src/stdlib/SDL_string.c:126-138]().

Sources: [src/stdlib/SDL_string.c:84-156](), [src/stdlib/SDL_casefolding.h:1-50]()

---

## Character Encoding Conversion (iconv)

SDL provides a portable `iconv` implementation. On platforms without a native `iconv` library, SDL uses an internal implementation supporting common encodings like UTF-8, UTF-16, and ISO-8859-1.

**Core API:**
- `SDL_iconv_open`: Initialize conversion descriptor.
- `SDL_iconv`: Perform conversion on a buffer.
- `SDL_iconv_close`: Clean up descriptor.

Sources: [src/stdlib/SDL_iconv.c:1-159]()

---

## Utility Functions

### Math and Logic Utilities

SDL includes several common mathematical helpers used throughout the engine:

- `SDL_powerof2(int x)`: Returns the smallest power of 2 greater than or equal to `x` [src/SDL_utils.c:40-63]().
- `SDL_CalculateGCD(Uint32 a, Uint32 b)`: Calculates the Greatest Common Divisor, useful for aspect ratio calculations [src/SDL_utils.c:65-71]().
- `SDL_CalculateFraction(float x, int *n, int *d)`: Approximates a float as a rational fraction [src/SDL_utils.c:75-110]().

Sources: [src/SDL_utils.c:40-110]()

### URI and String Helpers

- `SDL_startswith` / `SDL_endswith`: Check string prefixes/suffixes [src/SDL_utils.c:112-132]().
- `SDL_URIToLocal`: Decodes "file://" URIs into local filesystem paths, handling percent-encoding [src/SDL_utils_c.h:49]().

Sources: [src/SDL_utils.c:112-132](), [src/SDL_utils_c.h:35-52]()

---

## Object Validation System

SDL implements an internal object tracking system to validate pointers passed to API functions.

```mermaid
graph LR
    subgraph "SDL_Entity_Space"
        HT["SDL_objects (SDL_HashTable*)"]
        ID["SDL_GetNextObjectID"]
        VAL["SDL_object_validation (bool)"]
    end
    
    subgraph "API_Validation_Logic"
        SetValid["SDL_SetObjectValid"]
        FindObj["SDL_FindObject"]
        CheckValid["SDL_ObjectValid"]
    end
    
    SetValid -- "Insert" --> HT
    CheckValid -- "Lookup" --> FindObj
    FindObj -- "Verify" --> HT
```

- `SDL_SetObjectValid`: Marks a pointer as a valid SDL object of a specific `SDL_ObjectType` [src/SDL_utils.c:184-203]().
- `SDL_ObjectValid`: Inline helper that checks the `SDL_object_validation` hint before performing a lookup [src/SDL_utils_c.h:79-90]().
- `SDL_GetObjects`: Iterates over the object hash table to retrieve all active objects of a specific type [src/SDL_utils.c:236-241]().

Sources: [src/SDL_utils.c:148-241](), [src/SDL_utils_c.h:54-90]()

---

## Time and Delay Functions

SDL provides high-resolution timing utilities:

- `SDL_GetTicks()`: Milliseconds since SDL initialization.
- `SDL_GetTicksNS()`: Nanoseconds since SDL initialization.
- `SDL_GetPerformanceCounter()`: High-resolution platform-specific counter for profiling.
- `SDL_Delay(ms)`: Suspends the current thread for a specified duration.

Sources: [include/SDL3/SDL_timer.h:187-232]()

---

## Testing Infrastructure

The standard library utilities are validated via the `testautomation_stdlib.c` suite, which tests:
- `SDL_snprintf` format specifier correctness (e.g., `%f`, `%lld`, `%zu`) [test/testautomation_stdlib.c:136-180]().
- String search accuracy (`SDL_strstr`, `SDL_strnstr`) [test/testautomation_stdlib.c:64-121]().
- Memory allocation consistency.

Sources: [test/testautomation_stdlib.c:1-121](), [src/test/SDL_test_memory.c:49-79]()

---

# Page: Object Validation and Memory Management

# Object Validation and Memory Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- include/SDL3/SDL_properties.h
- include/SDL3/SDL_test_memory.h
- src/SDL_hashtable.c
- src/SDL_hashtable.h
- src/SDL_properties.c
- src/SDL_properties_c.h
- src/dynapi/SDL_dynapi.exports
- src/hidapi/hidapi/hidapi.h
- src/hidapi/windows/hidapi_descriptor_reconstruct.c
- src/hidapi/windows/pp_data_dump/pp_data_dump.c
- src/libm/e_sqrt.c
- src/libm/k_rem_pio2.c
- src/stdlib/SDL_getenv.c
- src/stdlib/SDL_getenv_c.h
- src/stdlib/SDL_malloc.c
- src/test/SDL_test_memory.c
- src/video/miniz.h
- src/video/x11/edid-parse.c
- src/video/x11/edid.h
- test/testautomation_properties.c

</details>



## Purpose and Scope

This document describes SDL's internal object tracking system, validation framework, and memory management utilities. These mechanisms protect against invalid pointer usage, detect memory leaks, and provide runtime verification of SDL object handles.

For general memory allocation functions and string utilities, see Standard Library and String Utilities. For type definitions and compiler abstractions, see API Definition and Compiler Abstraction.

---

## Overview

SDL maintains a global registry of all allocated objects (windows, renderers, joysticks, etc.) to validate API calls and detect resource leaks. This system uses hash tables to track object lifetimes and provides configurable validation checks that can be disabled for performance-critical builds.

```mermaid
graph TB
    subgraph "Object Creation"
        Create["Object Allocation<br/>(e.g., SDL_CreateWindow)"]
        GenerateID["SDL_GetNextObjectID()"]
        Register["SDL_SetObjectValid(ptr, type, true)"]
    end
    
    subgraph "Validation Registry"
        HashTable["SDL_objects<br/>HashTable"]
        ObjectTypes["SDL_ObjectType enum<br/>WINDOW, RENDERER, TEXTURE, etc."]
    end
    
    subgraph "API Call Validation"
        APICall["SDL API Function"]
        Validate["SDL_ObjectValid(ptr, type)"]
        Find["SDL_FindObject()"]
    end
    
    subgraph "Object Destruction"
        Destroy["Object Cleanup"]
        Unregister["SDL_SetObjectValid(ptr, type, false)"]
    end
    
    subgraph "Shutdown"
        Quit["SDL_Quit()"]
        LeakCheck["SDL_SetObjectsInvalid()"]
        LogLeaks["LogOneLeakedObject()"]
    end
    
    Create --> GenerateID
    GenerateID --> Register
    Register --> HashTable
    
    APICall --> Validate
    Validate --> Find
    Find --> HashTable
    
    Destroy --> Unregister
    Unregister --> HashTable
    
    Quit --> LeakCheck
    LeakCheck --> LogLeaks
    LeakCheck --> HashTable
    
    ObjectTypes -.defines types.-> HashTable
```

**Diagram: Object Lifecycle and Validation Framework**

Sources: [src/SDL_utils.c:133-275](), [src/SDL_utils_c.h:54-90]()

---

## Object Type Registry

SDL tracks objects by categorizing them into enumerated types. Each object pointer is stored in a hash table along with its type information.

### Tracked Object Types

| Type Constant | SDL Type | Use Case |
|---------------|----------|----------|
| `SDL_OBJECT_TYPE_WINDOW` | `SDL_Window*` | Window handles |
| `SDL_OBJECT_TYPE_RENDERER` | `SDL_Renderer*` | 2D rendering contexts |
| `SDL_OBJECT_TYPE_TEXTURE` | `SDL_Texture*` | Texture resources |
| `SDL_OBJECT_TYPE_JOYSTICK` | `SDL_Joystick*` | Joystick devices |
| `SDL_OBJECT_TYPE_GAMEPAD` | `SDL_Gamepad*` | Gamepad devices |
| `SDL_OBJECT_TYPE_HAPTIC` | `SDL_Haptic*` | Haptic devices |
| `SDL_OBJECT_TYPE_SENSOR` | `SDL_Sensor*` | Sensor devices |
| `SDL_OBJECT_TYPE_HIDAPI_DEVICE` | Internal | HIDAPI device handles |
| `SDL_OBJECT_TYPE_HIDAPI_JOYSTICK` | Internal | HIDAPI joystick handles |
| `SDL_OBJECT_TYPE_THREAD` | `SDL_Thread*` | Thread handles |
| `SDL_OBJECT_TYPE_TRAY` | `SDL_Tray*` | System tray items |

Sources: [src/SDL_utils_c.h:54-69](), [src/SDL_utils.c:242-261]()

---

## Object Registration and Validation

### Registration Process

When SDL creates an object, it registers the pointer in the global hash table:

```mermaid
sequenceDiagram
    participant Subsystem as "SDL Subsystem"
    participant Utils as "SDL_utils"
    participant Hash as "SDL_objects HashTable"
    participant Atomic as "Atomic Counter"
    
    Subsystem->>Utils: SDL_GetNextObjectID()
    Utils->>Atomic: SDL_AtomicIncRef()
    Atomic-->>Utils: unique_id
    
    Subsystem->>Subsystem: Allocate object structure
    
    Subsystem->>Utils: SDL_SetObjectValid(ptr, type, true)
    Utils->>Hash: SDL_InsertIntoHashTable(ptr, type)
    Hash-->>Utils: success
```

**Diagram: Object Registration Sequence**

Sources: [src/SDL_utils.c:136-145](), [src/SDL_utils.c:184-203]()

### Validation Implementation

The validation check is implemented as an inline function for performance:

```mermaid
graph LR
    APIEntry["API Function Entry"]
    Check["SDL_ObjectValid(ptr, type)"]
    NullCheck{"ptr == NULL?"}
    FlagCheck{"SDL_object_validation?"}
    HashLookup["SDL_FindObject(ptr, type)"]
    Success["Continue Execution"]
    Fail["Return Error"]
    
    APIEntry --> Check
    Check --> NullCheck
    NullCheck -->|Yes| Fail
    NullCheck -->|No| FlagCheck
    FlagCheck -->|Disabled| Success
    FlagCheck -->|Enabled| HashLookup
    HashLookup -->|Found & Type Match| Success
    HashLookup -->|Not Found| Fail
```

**Diagram: Validation Decision Flow**

The inline validation function [src/SDL_utils_c.h:79-90]():
- Returns `false` immediately if pointer is NULL.
- Skips hash lookup if `SDL_object_validation` is disabled.
- Calls `SDL_FindObject()` to verify object exists with correct type.

Sources: [src/SDL_utils_c.h:79-90](), [src/SDL_utils.c:205-213]()

---

## Hash Table Implementation

The object registry uses a hash table with pointer addresses as keys. The underlying implementation uses open addressing and Robin Hood hashing to reduce clustering [src/SDL_hashtable.c:191-210]().

| Component | Implementation |
|-----------|----------------|
| **Key** | Object pointer (void*) |
| **Value** | `SDL_ObjectType` enum (stored as uintptr_t) |
| **Hash Function** | `SDL_HashObject()` - casts pointer to Uint32 |
| **Key Comparison** | `SDL_KeyMatchObject()` - pointer equality |
| **Thread Safety** | Internal `SDL_RWLock` in `SDL_HashTable` [src/SDL_hashtable.c:42-51]() |

```mermaid
graph TB
    subgraph "SDL_HashTable [src/SDL_hashtable.c]"
        Lock["lock (SDL_RWLock)"]
        TableArray["table (SDL_HashItem array)"]
        Mask["hash_mask"]
    end
    
    subgraph "SDL_HashItem [src/SDL_hashtable.c]"
        Key["key (void*)"]
        Val["value (void*)"]
        HashVal["hash (Uint32)"]
        Probe["probe_len"]
        Live["live (bit)"]
    end
    
    TableArray --> Key
    TableArray --> Val
```

**Diagram: Hash Table Code Entity Space**

Sources: [src/SDL_hashtable.c:23-51](), [src/SDL_hashtable.c:184-210](), [src/SDL_hashtable.h:62-69]()

---

## Properties and Generic Object Metadata

SDL3 introduces a property system (`SDL_PropertiesID`) that allows associating arbitrary data with objects. This is built on top of the same `SDL_HashTable` infrastructure [src/SDL_properties.c:48-50]().

```mermaid
graph TB
    subgraph "SDL_Properties [src/SDL_properties.c]"
        PropHash["props (SDL_HashTable*)"]
        PropLock["lock (SDL_Mutex*)"]
    end
    
    subgraph "SDL_Property [src/SDL_properties.c]"
        PropType["type (SDL_PropertyType)"]
        PropUnion["value (union)"]
        PropCleanup["cleanup (callback)"]
    end
    
    PropHash -.contains.-> SDL_Property
```

**Diagram: Properties System Code Entity Space**

The property system supports several types:
- **Pointers**: `SDL_PROPERTY_TYPE_POINTER` [include/SDL3/SDL_properties.h:76]()
- **Strings**: `SDL_PROPERTY_TYPE_STRING` [include/SDL3/SDL_properties.h:77]()
- **Numbers**: `SDL_PROPERTY_TYPE_NUMBER` [include/SDL3/SDL_properties.h:78]()
- **Floats**: `SDL_PROPERTY_TYPE_FLOAT` [include/SDL3/SDL_properties.h:79]()
- **Booleans**: `SDL_PROPERTY_TYPE_BOOLEAN` [include/SDL3/SDL_properties.h:80]()

Sources: [src/SDL_properties.c:28-50](), [include/SDL3/SDL_properties.h:73-81]()

---

## Memory Leak Detection and Testing

### SDL_test Memory Tracker

For automated testing, SDL provides a specialized tracking allocator in `SDL_test_memory.c`. It replaces standard allocation functions with versions that record stack traces [src/test/SDL_test_memory.c:49-54]().

```mermaid
graph LR
    subgraph "Tracking Allocator [src/test/SDL_test_memory.c]"
        Track["SDL_TrackAllocation()"]
        Untrack["SDL_UntrackAllocation()"]
        Stack["CaptureStackBackTrace()"]
    end
    
    subgraph "Data Structure"
        TrackedAlloc["SDL_tracked_allocation"]
        MemPtr["mem (void*)"]
        Size["size (size_t)"]
        StackTrace["stack (Uint64 array)"]
    end
    
    Track --> TrackedAlloc
    TrackedAlloc --> StackTrace
```

**Diagram: SDL_test Memory Tracking**

Sources: [src/test/SDL_test_memory.c:58-67](), [src/test/SDL_test_memory.c:130-198]()

### Leak Logging at Shutdown

During `SDL_Quit()`, the core system iterates all remaining objects in the validation registry and logs them as leaks [src/SDL_utils.c:243-275]().

Sources: [src/SDL_utils.c:266-275]()

---

## Persistent String Storage

SDL provides thread-local persistent string storage for short-lived API return values that may outlive their source objects.

### Use Case

When SDL needs to return a string pointer that:
1. Must remain valid after the source object is destroyed.
2. Doesn't change frequently (e.g., device names).
3. Should be automatically freed when the thread exits.

The `SDL_GetPersistentString()` function [src/SDL_utils.c:399-430]() maintains one copy of each unique string per thread using a thread-local `SDL_HashTable`.

Sources: [src/SDL_utils.c:391-430]()

---

## Integration with SDL Subsystems

Typical subsystem usage pattern involves registering the object during creation and unregistering during destruction.

```mermaid
graph TB
    Create["Subsystem Create Function"]
    Allocate["SDL_calloc object"]
    Register["SDL_SetObjectValid(ptr, type, true)"]
    
    Destroy["Subsystem Destroy Function"]
    Validate["SDL_ObjectValid(ptr, type)"]
    Unregister["SDL_SetObjectValid(ptr, type, false)"]
    Free["SDL_free object"]
    
    Create --> Allocate --> Register
    Destroy --> Validate --> Unregister --> Free
```

**Diagram: Typical Object Lifecycle**

Sources: [src/SDL_utils.c:184-203](), [src/SDL_utils_c.h:79-90](), [src/tray/SDL_tray_utils.c:29-40]()

---

# Page: I/O Streams and Async I/O

# I/O Streams and Async I/O

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- include/SDL3/SDL_iostream.h
- src/io/SDL_iostream.c
- test/testautomation_iostream.c

</details>



This page documents the SDL3 architecture for data stream abstraction and non-blocking file operations. SDL3 provides two primary categories for I/O: **SDL_IOStream** for synchronous, abstract stream access and **SDL_AsyncIO** for high-performance, non-blocking operations utilizing modern platform backends like `io_uring` on Linux and `IoRing` on Windows.

## 1. SDL_IOStream: Synchronous Abstraction

`SDL_IOStream` provides a common interface for reading and writing data regardless of the underlying storage (files, memory buffers, or custom app-defined streams) [include/SDL3/SDL_iostream.h:25-33]().

### 1.1 Interface Architecture
The system is driven by the `SDL_IOStreamInterface` structure, which defines the function pointers for core I/O operations [include/SDL3/SDL_iostream.h:92-160]().

| Function Pointer | Purpose |
| :--- | :--- |
| `size` | Returns the total number of bytes in the stream. |
| `seek` | Changes the current position within the stream. |
| `read` | Reads up to a specified number of bytes into a buffer. |
| `write` | Writes a specified number of bytes from a buffer. |
| `flush` | Ensures buffered data is written to the underlying medium. |
| `close` | Cleans up resources and destroys the stream. |

The internal `SDL_IOStream` structure tracks the interface, the underlying `userdata`, the current `SDL_IOStatus`, and an `SDL_PropertiesID` for metadata [src/io/SDL_iostream.c:54-61]().

**Sources:** [include/SDL3/SDL_iostream.h:92-160](), [src/io/SDL_iostream.c:48-61]()

### 1.2 Stream Data Flow
The following diagram illustrates how `SDL_IOStream` abstracts platform-specific file handles and memory buffers.

**Diagram: SDL_IOStream Data Flow**
```mermaid
graph TD
    subgraph "Application Space"
        APP["Application Code"]
    end

    subgraph "SDL3 I/O Subsystem"
        IO["SDL_IOStream (Opaque Handle)"]
        IFACE["SDL_IOStreamInterface (VTable)"]
    end

    subgraph "Platform Backends"
        WIN["Win32 HANDLE (CreateFileW)"]
        POSIX["POSIX fd (open/read)"]
        MEM["Memory Buffer (SDL_IOFromMem)"]
        ANDROID["Android Asset Manager"]
    end

    APP -->|SDL_ReadIO / SDL_WriteIO| IO
    IO --> IFACE
    IFACE -->|"windows_file_read"| WIN
    IFACE -->|"posix_file_read"| POSIX
    IFACE -->|"mem_read"| MEM
    IFACE -->|"android_asset_read"| ANDROID
```
**Sources:** [src/io/SDL_iostream.c:54-61](), [src/io/SDL_iostream.c:88-162](), [include/SDL3/SDL_iostream.h:182-200]()

---

## 2. SDL_AsyncIO: Non-Blocking I/O

`SDL_AsyncIO` is designed for high-throughput scenarios where the main thread must not block on disk I/O. It uses a task-queue model where operations are submitted to the OS and results are retrieved via a result queue.

### 2.1 Key Components
*   **SDL_AsyncIO**: The handle representing an open asynchronous file.
*   **SDL_AsyncIOQueue**: A synchronization primitive that holds completed I/O tasks.
*   **SDL_AsyncIOOutcome**: A structure containing the result of a finished operation (buffer, size, status).

### 2.2 Async Operation Lifecycle
1.  **Open**: Create a handle via `SDL_AsyncIOFromFile`.
2.  **Submit**: Call `SDL_ReadAsyncIO` or `SDL_WriteAsyncIO`, providing an `SDL_AsyncIOQueue`.
3.  **Wait/Poll**: Call `SDL_WaitAsyncIOResult` or `SDL_GetAsyncIOResult` on the queue.
4.  **Process**: Inspect the `SDL_AsyncIOOutcome` for success or failure.

---

## 3. Storage and Filesystem Integration

SDL3 differentiates between raw filesystem access and "Storage" containers. While `CategoryFilesystem` handles path manipulation and directory enumeration, `CategoryStorage` provides a restricted, portable API for title (read-only) and user (read-write) data.

### 3.1 Storage Backend Selection
The storage system uses a bootstrap pattern to select the appropriate driver at runtime, such as Steam Remote Storage or generic filesystem wrappers.

**Diagram: Storage Subsystem Mapping**
```mermaid
graph LR
    subgraph "API Layer"
        S_USER["SDL_OpenUserStorage"]
        S_TITLE["SDL_OpenTitleStorage"]
    end

    subgraph "Driver Management"
        BOOT["TitleStorageBootStrap"]
        UBOOT["UserStorageBootStrap"]
    end

    subgraph "Implementations"
        STEAM["SDL_steamstorage.c"]
        GENERIC["SDL_genericstorage.c"]
        WIN_FS["SDL_sysfsops.c (Windows)"]
        POSIX_FS["SDL_sysfsops.c (POSIX)"]
    end

    S_USER --> UBOOT
    S_TITLE --> BOOT
    UBOOT --> STEAM
    UBOOT --> GENERIC
    BOOT --> GENERIC
    GENERIC --> WIN_FS
    GENERIC --> POSIX_FS
```

---

## 4. Platform-Specific Implementations

### 4.1 Windows (Win32)
The Windows implementation of `SDL_IOStream` uses `CreateFileW` and `HANDLE` objects [src/io/SDL_iostream.c:136-143](). It includes internal buffering (`READAHEAD_BUFFER_SIZE` and `WRITEBEHIND_BUFFER_SIZE`) to optimize small read/write calls [src/io/SDL_iostream.c:93-94]().

**Key Windows Internal Functions:**
*   `windows_file_open`: Handles mode string translation to Win32 flags like `GENERIC_READ` and `CREATE_ALWAYS` [src/io/SDL_iostream.c:96-162]().
*   `windows_flush_write_buffer`: Commits the `WRITEBEHIND_BUFFER_SIZE` buffer to disk using `WriteFile` [src/io/SDL_iostream.c:164-197]().
*   `windows_file_seek`: Translates `SDL_IOWhence` to `FILE_BEGIN`, `FILE_CURRENT`, or `FILE_END` and uses `SetFilePointerEx` [src/io/SDL_iostream.c:211-255]().

### 4.2 POSIX / Unix
On Unix-like systems, SDL uses standard `open`, `read`, `write`, and `lseek` calls. The `SDL_IOStream` logic for files often defaults to `stdio` wrappers if available, utilizing `fopen`, `fread`, and `fwrite`.

### 4.3 Automated Testing
The I/O subsystem is verified using the `testautomation_iostream.c` suite, which validates:
*   File creation and handle validity [test/testautomation_iostream.c:48-52]().
*   Seeking logic (`SDL_SeekIO`) across `SDL_IO_SEEK_SET`, `CUR`, and `END` [test/testautomation_iostream.c:109-111]().
*   Buffer matching via `SDL_memcmp` after `SDL_ReadIO` [test/testautomation_iostream.c:140-142]().

**Sources:** [src/io/SDL_iostream.c:74-85](), [src/io/SDL_iostream.c:136-143](), [test/testautomation_iostream.c:48-52](), [test/testautomation_iostream.c:109-111]()

---

# Page: Filesystem, Storage, and Process APIs

# Filesystem, Storage, and Process APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- include/SDL3/SDL_filesystem.h
- include/SDL3/SDL_process.h
- include/SDL3/SDL_storage.h
- src/filesystem/SDL_filesystem.c
- src/filesystem/SDL_sysfilesystem.h
- src/filesystem/android/SDL_sysfilesystem.c
- src/filesystem/cocoa/SDL_sysfilesystem.m
- src/filesystem/dummy/SDL_sysfilesystem.c
- src/filesystem/dummy/SDL_sysfsops.c
- src/filesystem/emscripten/SDL_sysfilesystem.c
- src/filesystem/haiku/SDL_sysfilesystem.cc
- src/filesystem/n3ds/SDL_sysfilesystem.c
- src/filesystem/posix/SDL_sysfsops.c
- src/filesystem/ps2/SDL_sysfilesystem.c
- src/filesystem/psp/SDL_sysfilesystem.c
- src/filesystem/riscos/SDL_sysfilesystem.c
- src/filesystem/unix/SDL_sysfilesystem.c
- src/filesystem/vita/SDL_sysfilesystem.c
- src/filesystem/windows/SDL_sysfilesystem.c
- src/filesystem/windows/SDL_sysfsops.c
- src/misc/unix/SDL_sysurl.c
- src/process/SDL_process.c
- src/process/posix/SDL_posixprocess.c
- src/process/windows/SDL_windowsprocess.c
- src/storage/SDL_storage.c
- src/storage/SDL_sysstorage.h
- src/storage/generic/SDL_genericstorage.c
- src/storage/steam/SDL_steamstorage.c
- src/storage/steam/SDL_steamstorage_proc.h
- test/childprocess.c
- test/testfilesystem.c
- test/testprocess.c

</details>



SDL3 provides a suite of APIs to handle system interaction beyond windowing and graphics. This includes utilities for locating application paths, a high-level abstraction for save data called `SDL_Storage`, and a cross-platform process management system.

## Filesystem Utilities

The Filesystem API provides functions for path discovery and directory manipulation. Unlike `SDL_IOStream`, which handles file content, this category focuses on the filesystem structure itself [include/SDL3/SDL_filesystem.h:25-28]().

### Path Discovery
SDL provides primary functions to locate important system directories:
1.  `SDL_GetBasePath()`: Returns the directory where the application executable is located [include/SDL3/SDL_filesystem.h:101](). On macOS/iOS, this typically points to the Resource directory within the `.app` bundle [include/SDL3/SDL_filesystem.h:63-65](). On Android, it returns `./` to facilitate asset access [include/SDL3/SDL_filesystem.h:80-82]().
2.  `SDL_GetPrefPath()`: Returns a writeable directory unique to the user and application, intended for save games and preferences [include/SDL3/SDL_filesystem.h:164](). SDL ensures this directory exists before returning [include/SDL3/SDL_filesystem.h:110-112]().
3.  `SDL_GetUserFolder()`: Retrieves standard OS folders like Desktop, Documents, or Downloads using `SDL_Folder` constants [include/SDL3/SDL_filesystem.h:234]().

### Directory Manipulation
The API supports standard operations such as `SDL_CreateDirectory`, `SDL_RemovePath`, `SDL_RenamePath`, and `SDL_CopyFile` [src/filesystem/SDL_filesystem.c:28-64](). `SDL_EnumerateDirectory` allows non-recursive listing of folder contents via an `SDL_EnumerateDirectoryCallback` [src/filesystem/SDL_filesystem.c:119-128](). `SDL_GlobDirectory` is also available for wildcard-based searches [include/SDL3/SDL_filesystem.h:37]().

### Internal Filesystem Flow
The filesystem operations follow a "System Abstraction" pattern where the public API calls internal `SDL_SYS_*` functions implemented for specific platforms.

| Feature | Windows Implementation | POSIX/Unix Implementation |
| :--- | :--- | :--- |
| **Base Path** | `WIN_GetModulePath` [src/filesystem/windows/SDL_sysfilesystem.c:48]() | `readlink("/proc/self/exe")` or `sysctl` [src/filesystem/unix/SDL_sysfilesystem.c:133-210]() |
| **Pref Path** | `SHGetFolderPathW` (AppData) [src/filesystem/windows/SDL_sysfilesystem.c:94]() | `$XDG_DATA_HOME` or `~/.local/share` [src/filesystem/unix/SDL_sysfilesystem.c:380-410]() |
| **Enumeration** | `FindFirstFileExW` / `FindNextFileW` [src/filesystem/windows/SDL_sysfsops.c:76-99]() | `opendir` / `readdir` [src/filesystem/posix/SDL_sysfsops.c:99-114]() |

**Sources:** [include/SDL3/SDL_filesystem.h:22-42](), [src/filesystem/SDL_filesystem.c:28-143](), [src/filesystem/windows/SDL_sysfilesystem.c:46-171](), [src/filesystem/unix/SDL_sysfilesystem.c:125-222](), [src/filesystem/posix/SDL_sysfsops.c:43-127]()

## SDL_Storage Abstraction

`SDL_Storage` is a high-level abstraction designed to handle the "Where, How, and When" of data access, particularly for game consoles and sandboxed environments where storage is not monolithic [include/SDL3/SDL_storage.h:23-47](). It separates data into two logical types:
*   **Title Storage**: Read-only assets shipped with the game [include/SDL3/SDL_storage.h:200]().
*   **User Storage**: Writable save data and preferences [include/SDL3/SDL_storage.h:203]().

### Storage Architecture
The system uses a "Bootstrap" pattern to select the best available driver (e.g., Steam Remote Storage vs. Generic Filesystem). Drivers are registered in `titlebootstrap` and `userbootstrap` arrays [src/storage/SDL_storage.c:28-43]().

**Entity Mapping: Storage Subsystem**
```mermaid
graph TD
    subgraph "Application Layer"
        APP["App Code"]
    end

    subgraph "SDL_Storage Interface"
        API_USER["SDL_OpenUserStorage()"]
        API_TITLE["SDL_OpenTitleStorage()"]
        API_FILE["SDL_OpenFileStorage()"]
        IFACE["SDL_StorageInterface"]
    end

    subgraph "Backend Drivers"
        GEN["GENERIC_userbootstrap"]
        STEAM["STEAM_userbootstrap"]
    end

    APP --> API_USER
    APP --> API_TITLE
    API_USER --> STEAM
    API_USER --> GEN
    STEAM --> IFACE
    GEN --> IFACE
    IFACE --> OPS["GENERIC_EnumerateStorageDirectory()"]
```
**Sources:** [src/storage/SDL_storage.c:27-43](), [src/storage/SDL_storage.c:133-175](), [include/SDL3/SDL_storage.h:24-150](), [src/storage/generic/SDL_genericstorage.c:86-102]()

### Storage Drivers
*   **Generic**: Maps `SDL_Storage` calls directly to the local filesystem using `SDL_GetPrefPath` or a provided base path [src/storage/generic/SDL_genericstorage.c:27-43](). It uses `GENERIC_INTERNAL_CreateFullPath` to resolve relative paths within the storage container [src/storage/generic/SDL_genericstorage.c:27-43]().
*   **Steam**: Integrates with the Steamworks API (`ISteamRemoteStorage`) to provide cloud-synced user data [src/storage/SDL_storage.c:35-37]().

**Sources:** [src/storage/generic/SDL_genericstorage.c:86-140](), [src/storage/SDL_storage.c:89-180]()

## Process Management

`SDL_Process` provides a cross-platform interface for spawning subprocesses, managing their lifecycle, and redirecting standard I/O streams [include/SDL3/SDL_process.h:23-41]().

### Process Creation and I/O
Processes are created using `SDL_CreateProcess` or `SDL_CreateProcessWithProperties` [include/SDL3/SDL_process.h:106-159](). I/O can be configured via `SDL_ProcessIO` modes:
*   `SDL_PROCESS_STDIO_INHERITED`: Use the parent's stdin/out/err [include/SDL3/SDL_process.h:152]().
*   `SDL_PROCESS_STDIO_NULL`: Connect to `/dev/null` or `NUL` [include/SDL3/SDL_process.h:153]().
*   `SDL_PROCESS_STDIO_APP`: Create an `SDL_IOStream` for the application to read/write [include/SDL3/SDL_process.h:154]().
*   `SDL_PROCESS_STDIO_REDIRECT`: Use an existing `SDL_IOStream` [include/SDL3/SDL_process.h:155]().

### Implementation Details
The process system handles platform-specific complexities like argument escaping and environment block formatting. On Windows, `join_arguments` handles escaping for both standard executables and batch files [src/process/windows/SDL_windowsprocess.c:98-211]().

**Data Flow: Process Spawning (Windows)**
```mermaid
sequenceDiagram
    participant App as "Application"
    participant SDL as "SDL_CreateProcess"
    participant Win as "Win32 API"

    App->>SDL: args[] {"cmd", "arg1"}
    Note over SDL: join_arguments() escapes quotes/backslashes
    SDL->>SDL: join_env() converts SDL_Environment to UTF-16
    SDL->>Win: CreateProcessW(lpCommandLine, lpEnvironment, ...)
    Win-->>SDL: PROCESS_INFORMATION
    SDL-->>App: SDL_Process*
```
**Sources:** [src/process/windows/SDL_windowsprocess.c:98-211](), [src/process/windows/SDL_windowsprocess.c:32-34]()

### Key Process Functions
| Function | Description |
| :--- | :--- |
| `SDL_WaitProcess` | Blocks until the process exits and retrieves the exit code [include/SDL3/SDL_process.h:352](). |
| `SDL_KillProcess` | Terminates the process (gracefully or forcefully) [include/SDL3/SDL_process.h:331](). |
| `SDL_GetProcessOutput` | Retrieves the `SDL_IOStream` for reading stdout if `SDL_PROCESS_STDIO_APP` was used [include/SDL3/SDL_process.h:300](). |
| `SDL_ReadProcess` | A convenience function to read all output from a process into a single buffer [include/SDL3/SDL_process.h:258](). |

**Sources:** [include/SDL3/SDL_process.h:57-106](), [src/process/windows/SDL_windowsprocess.c:44-85](), [test/testprocess.c:108-110]()

---

# Page: Camera, Dialog, Tray, and Supplementary APIs

# Camera, Dialog, Tray, and Supplementary APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitignore
- VisualC/tests/testtray/testtray.vcxproj
- Xcode/SDLTest/SDLTest.xcodeproj/project.pbxproj
- include/SDL3/SDL_camera.h
- include/SDL3/SDL_clipboard.h
- include/SDL3/SDL_dialog.h
- include/SDL3/SDL_tray.h
- src/SDL_list.c
- src/SDL_list.h
- src/SDL_menu.h
- src/camera/SDL_camera.c
- src/camera/SDL_syscamera.h
- src/camera/android/SDL_camera_android.c
- src/camera/coremedia/SDL_camera_coremedia.m
- src/camera/dummy/SDL_camera_dummy.c
- src/camera/emscripten/SDL_camera_emscripten.c
- src/camera/mediafoundation/SDL_camera_mediafoundation.c
- src/camera/pipewire/SDL_camera_pipewire.c
- src/camera/v4l2/SDL_camera_v4l2.c
- src/dialog/SDL_dialog.c
- src/dialog/SDL_dialog_utils.c
- src/dialog/SDL_dialog_utils.h
- src/dialog/android/SDL_androiddialog.c
- src/dialog/cocoa/SDL_cocoadialog.m
- src/dialog/dummy/SDL_dummydialog.c
- src/dialog/haiku/SDL_haikudialog.cc
- src/dialog/unix/SDL_portaldialog.c
- src/dialog/unix/SDL_portaldialog.h
- src/dialog/unix/SDL_unixdialog.c
- src/dialog/unix/SDL_zenitydialog.c
- src/dialog/unix/SDL_zenitydialog.h
- src/dialog/windows/SDL_windowsdialog.c
- src/events/SDL_clipboardevents.c
- src/events/SDL_clipboardevents_c.h
- src/notification/SDL_notification_c.h
- src/notification/cocoa/SDL_cocoanotification.m
- src/notification/dummy/SDL_dummynotification.c
- src/notification/unix/SDL_dbusnotification.c
- src/notification/windows/SDL_windowsnotification.c
- src/tray/SDL_tray_utils.c
- src/tray/SDL_tray_utils.h
- src/tray/cocoa/SDL_tray.m
- src/tray/dummy/SDL_tray.c
- src/tray/unix/SDL_tray.c
- src/tray/windows/SDL_tray.c
- src/video/SDL_clipboard.c
- src/video/SDL_clipboard_c.h
- src/video/cocoa/SDL_cocoaclipboard.h
- src/video/cocoa/SDL_cocoaclipboard.m
- src/video/cocoa/SDL_cocoaevents.m
- src/video/cocoa/SDL_cocoamouse.h
- src/video/wayland/SDL_waylandclipboard.c
- src/video/wayland/SDL_waylandclipboard.h
- src/video/wayland/SDL_waylanddatamanager.c
- src/video/wayland/SDL_waylanddatamanager.h
- src/video/wayland/SDL_waylandutil.c
- src/video/wayland/SDL_waylandutil.h
- src/video/windows/SDL_windowsclipboard.c
- src/video/windows/SDL_windowsclipboard.h
- src/video/x11/SDL_x11clipboard.c
- src/video/x11/SDL_x11clipboard.h
- test/testautomation_clipboard.c
- test/testautomation_events.c
- test/testcamera.c
- test/testdialog.c
- test/testnotification.c
- test/testtray.c
- test/testurl.c

</details>



This section documents the high-level system integration APIs in SDL3, including video capture, native file dialogs, system tray interaction, and clipboard management. These subsystems provide cross-platform abstractions for OS-level features that sit outside the core rendering and input pipelines.

## 1. Camera Capture API

The SDL Camera API provides access to video capture devices (webcams). Unlike the Video subsystem which handles output, the Camera subsystem manages input frames as `SDL_Surface` objects [include/SDL3/SDL_camera.h:27-30]().

### 1.1 Architecture and Driver Model
The subsystem follows the standard SDL bootstrap pattern. Multiple backends are supported, including V4L2 (Linux), MediaFoundation (Windows), CoreMedia (macOS/iOS), PipeWire, and Android [src/camera/SDL_camera.c:34-60]().

| Component | Responsibility |
| :--- | :--- |
| `SDL_CameraID` | Unique identifier for a connected camera [include/SDL3/SDL_camera.h:95](). |
| `SDL_Camera` | Opaque handle for an opened camera device [include/SDL3/SDL_camera.h:102](). |
| `SDL_CameraSpec` | Defines pixel format, resolution, and framerate [include/SDL3/SDL_camera.h:115-123](). |
| `CameraBootStrap` | Driver registration and initialization interface [src/camera/SDL_camera.c:34](). |

### 1.2 Data Flow: Frame Acquisition
Frames are acquired asynchronously from the hardware. If a device is disconnected or fails, SDL transitions it to a "zombie" state. Apps that ignore loss notifications will receive black frames via `ZombieAcquireFrame` to maintain stability [src/camera/SDL_camera.c:119-121](), [src/camera/SDL_camera.c:153-154]().

**Camera Data Flow Diagram**
```mermaid
graph TD
    subgraph "Hardware Layer"
        HW["Camera Hardware"]
    end

    subgraph "Driver Layer (SDL_CameraDriver)"
        V4L2["V4L2 / MediaFoundation"]
        ZOM["Zombie Device Logic"]
    end

    subgraph "API Layer"
        OP["SDL_OpenCamera()"]
        ACQ["SDL_AcquireCameraFrame()"]
        REL["SDL_ReleaseCameraFrame()"]
    end

    HW --> V4L2
    V4L2 --> OP
    V4L2 -- "On Disconnect" --> ZOM
    OP --> ACQ
    ACQ --> |"Returns SDL_Surface"| APP["Application"]
    APP --> REL
    REL --> |"Recycles Buffer"| V4L2
```
Sources: [src/camera/SDL_camera.c:34-60](), [src/camera/SDL_camera.c:121-129](), [src/camera/SDL_camera.c:153-154](), [include/SDL3/SDL_camera.h:27-30]()

## 2. Native Dialog API

The Dialog API provides non-blocking access to native system file pickers (Open, Save, and Folder selection).

### 2.1 Asynchronous Execution
Dialogs in SDL3 are asynchronous. The function `SDL_ShowOpenFileDialog` returns immediately, and results are delivered via `SDL_DialogFileCallback` [include/SDL3/SDL_dialog.h:113-120](). On Linux, this often utilizes XDG Portals via DBus or Zenity [include/SDL3/SDL_dialog.h:131-133]().

### 2.2 Platform Implementation Mapping
The implementation varies significantly by platform to ensure native look and feel.

| Platform | Implementation Detail | Source |
| :--- | :--- | :--- |
| **Windows** | Uses `IFileOpenDialog` and `IFileSaveDialog` COM interfaces | [src/dialog/windows/SDL_windowsdialog.c:70-72]() |
| **Linux** | Portals (`SDL_portaldialog.c`) or Zenity fallback | [src/dialog/unix/SDL_portaldialog.c:1-10]() |
| **macOS** | Uses `NSOpenPanel` and `NSSavePanel` (Cocoa) | [src/dialog/cocoa/SDL_cocoadialog.m:1-10]() |

Sources: [include/SDL3/SDL_dialog.h:113-114](), [src/dialog/windows/SDL_windowsdialog.c:70-72]()

## 3. System Tray API

The Tray API allows applications to place icons in the system notification area.

### 3.1 Object Hierarchy
Trays are composed of three primary opaque objects:
1.  `SDL_Tray`: The top-level icon in the OS tray [include/SDL3/SDL_tray.h:52]().
2.  `SDL_TrayMenu`: A container for menu entries [include/SDL3/SDL_tray.h:59]().
3.  `SDL_TrayEntry`: Individual items (Buttons, Checkboxes, or Submenus) [include/SDL3/SDL_tray.h:66]().

### 3.2 System Interaction
On Windows, the tray is managed via `Shell_NotifyIconW` and a hidden window that processes `WM_TRAYICON` messages [src/tray/windows/SDL_tray.c:121-126](). It supports left, right, and middle click callbacks [src/tray/windows/SDL_tray.c:131-152](). On Unix, SDL can use DBus drivers [src/tray/unix/SDL_tray.c:70]().

**Tray Entity Mapping**
```mermaid
graph LR
    subgraph "Code Entity Space"
        API_Create["SDL_CreateTray()"]
        API_Entry["SDL_InsertTrayEntryAt()"]
        CB_Click["SDL_TrayCallback"]
        STR_Tray["struct SDL_Tray"]
        STR_Entry["struct SDL_TrayEntry"]
    end

    subgraph "Platform Implementation (Windows)"
        WIN_HWND["TrayWindowProc"]
        WIN_NID["NOTIFYICONDATAW"]
        WIN_MSG["WM_TRAYICON"]
    end

    API_Create --> STR_Tray
    API_Entry --> STR_Entry
    STR_Tray --> WIN_NID
    WIN_HWND -- "Dispatches" --> CB_Click
    WIN_MSG --> WIN_HWND
```
Sources: [include/SDL3/SDL_tray.h:139](), [src/tray/windows/SDL_tray.c:60-70](), [src/tray/windows/SDL_tray.c:108-115](), [src/tray/unix/SDL_tray.c:68-72]()

## 4. Clipboard and Data Exchange

SDL3 supports both text and arbitrary MIME-type data for the system clipboard.

### 4.1 Primary Selection vs. Clipboard
On X11 and Wayland, SDL distinguishes between the standard **Clipboard** (explicit copy/paste) and the **Primary Selection** (middle-click paste of highlighted text) [include/SDL3/SDL_clipboard.h:65-68]().

### 4.2 Callback-Based "Copy"
To support large data sets or multiple formats without immediate memory overhead, `SDL_SetClipboardData` uses a callback mechanism. The data is only generated when another application requests a specific MIME type [include/SDL3/SDL_clipboard.h:53-57]().

| Function | Purpose |
| :--- | :--- |
| `SDL_SetClipboardText` | Stores UTF-8 text in the system clipboard [include/SDL3/SDL_clipboard.h:104](). |
| `SDL_GetClipboardData` | Retrieves arbitrary data by MIME type [include/SDL3/SDL_clipboard.h:45-46](). |
| `SDL_HasClipboardData` | Checks for existence of specific formats [include/SDL3/SDL_clipboard.h:47](). |

Sources: [include/SDL3/SDL_clipboard.h:32-35](), [include/SDL3/SDL_clipboard.h:45-52]()

## 5. Supplementary Utilities

### 5.1 Internal Object Validation
SDL3 maintains an internal tracking system for object validation. Functions like `SDL_ObjectValid` check if a pointer corresponds to a live object of the expected `SDL_ObjectType` (e.g., `SDL_OBJECT_TYPE_TRAY`) [src/tray/unix/SDL_tray.c:50]().

**Object Validation Logic**
```mermaid
sequenceDiagram
    participant App as Application
    participant API as SDL Public API
    participant Val as SDL_ObjectValid
    participant Internal as SDL Object Tracker

    App->>API: SDL_SetTrayIcon(tray, icon)
    API->>Val: Is valid SDL_OBJECT_TYPE_TRAY?
    Val->>Internal: Lookup pointer in registration table
    Internal-->>Val: Return Object Info
    Val-->>API: bool (Valid/Invalid)
    alt Valid
        API->>API: Execute Driver Logic
    else Invalid
        API->>App: SDL_InvalidParamError("tray")
    end
```
Sources: [src/tray/unix/SDL_tray.c:113-118](), [src/tray/unix/SDL_tray.c:46-50]()

---

# Page: Testing Infrastructure

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- VisualC-GDK/SDL_test/SDL_test.vcxproj
- VisualC/SDL_test/SDL_test.vcxproj
- VisualC/SDL_test/SDL_test.vcxproj.filters
- include/SDL3/SDL_test_assert.h
- include/SDL3/SDL_test_crc32.h
- include/SDL3/SDL_test_fuzzer.h
- include/SDL3/SDL_test_harness.h
- include/SDL3/SDL_test_log.h
- include/SDL3/SDL_test_md5.h
- src/test/SDL_test_assert.c
- src/test/SDL_test_fuzzer.c
- src/test/SDL_test_harness.c
- src/test/SDL_test_internal.h
- src/test/SDL_test_log.c
- test/CMakeLists.txt
- test/testautomation_sdltest.c
- test/testffmpeg.c
- test/testffmpeg_vulkan.c
- test/testffmpeg_vulkan.h
- test/testpopup.c
- test/testqsort.c
- test/testshape.c
- test/testvulkan.c
- test/win32/sdlprocdump.c

</details>



The SDL testing infrastructure provides a multi-layered approach to ensuring library stability across dozens of platforms. It consists of a dedicated test support library (`SDL_test`), an extensive automated test suite (`testautomation`), and a collection of example programs that serve as both functional tests and developer documentation.

## SDL Test Framework
The `SDL_test` library is a separate static library designed to support SDL-based test applications. It provides a specialized test harness, reproducible fuzzing utilities, and common assertions.

*   **Test Harness**: Manages the execution of test suites and individual cases, supporting features like test filtering, iterations, and execution keys for fuzzer reproducibility [src/test/SDL_test_harness.c:42-54]().
*   **Fuzzer and Randomness**: Provides data generators for fuzzing test data in a reproducible way using an execution key to seed the internal random state [src/test/SDL_test_fuzzer.c:46-50]().
*   **Assertions and Logging**: Offers specialized functions for verifying SDL-specific states, logging messages with priorities, and tracking test results [src/test/SDL_test_harness.c:29-40]().
*   **Common Utilities**: Includes memory tracking, CRC32 calculation, MD5 hashing, and image comparison tools [include/SDL3/SDL_test_harness.h:101-110]().

For details, see [SDL Test Framework](#10.1).

### Test Harness Architecture
The following diagram illustrates the relationship between the test harness and the execution of test suites.

**Test Execution Model**
```mermaid
graph TD
    subgraph "Harness Space"
        RUNNER["SDLTest_TestSuiteRunner"]
        HARNESS_C["SDL_test_harness.c"]
    end

    subgraph "Test Suite Definition"
        TS_REF["SDLTest_TestSuiteReference"]
        TC_REF["SDLTest_TestCaseReference"]
    end

    subgraph "Execution Flow"
        SETUP["SDLTest_TestCaseSetUpFp"]
        TEST_FN["SDLTest_TestCaseFp"]
        TEARDOWN["SDLTest_TestCaseTearDownFp"]
    end

    RUNNER -->|executes| TS_REF
    TS_REF -->|contains| TC_REF
    TC_REF -->|calls| SETUP
    SETUP -->|then| TEST_FN
    TEST_FN -->|finally| TEARDOWN
    HARNESS_C -->|manages| RUNNER
```
Sources: [include/SDL3/SDL_test_harness.h:75-98](), [src/test/SDL_test_harness.c:212-240]()

## Automated Test Suites and CI
SDL uses a comprehensive CI/CD pipeline primarily driven by GitHub Actions to validate commits across Windows, Linux, macOS, Android, iOS, and various console/embedded platforms.

*   **Test Automation Suite**: A large collection of non-interactive tests located in the `test/` directory (e.g., `testautomation_sdltest.c`) that utilize the `SDL_test` framework [test/testautomation_sdltest.c:1-10]().
*   **CI Configuration**: Workflows are defined to handle cross-platform builds, including specialized environments like Emscripten which utilizes a custom Python-based server for test delivery [test/CMakeLists.txt:78-89]().
*   **Platform-Specific Tooling**: Includes `sdlprocdump` for Windows minidump generation and GDB batch mode integration for Unix-like systems [test/CMakeLists.txt:61-76]().

For details, see [Automated Test Suites and CI](#10.2).

## Example Programs and Demos
The `test/` directory contains numerous standalone applications that demonstrate specific SDL features. These serve as "interactive tests" and reference implementations for users.

*   **Functional Demos**: Programs like `testffmpeg.c` demonstrate complex subsystem integration (Video, Audio, and GPU) with external libraries like FFmpeg and Vulkan [test/testffmpeg.c:108-176](), [test/testffmpeg_vulkan.c:85-123]().
*   **Standard Library Tests**: Utilities like `testqsort.c` verify SDL's internal implementations of standard functions against system defaults [test/testqsort.c:83-99]().
*   **Feature-Specific Tests**: Dedicated programs for testing transparency and window shaping (`testshape.c`) or modern graphics APIs (`testvulkan.c`) [test/testshape.c:82-112](), [test/testvulkan.c:149-169]().

For details, see [Example Programs and Demos](#10.3).

### Test Infrastructure Components
This diagram maps the high-level testing concepts to their specific code entities.

**Testing Entity Map**
```mermaid
graph LR
    subgraph "Natural Language"
        Harness["Test Harness"]
        Fuzzer["Reproducible Fuzzer"]
        Suite["Test Suite"]
        Utils["Test Utilities"]
    end

    subgraph "Code Entity Space"
        Harness --- H_CODE["SDLTest_ExecuteTestSuiteRunner()"]
        Fuzzer --- F_CODE["SDLTest_FuzzerInit(execKey)"]
        Suite --- S_CODE["SDLTest_TestSuiteReference"]
        Utils --- U_CODE["sdltests_utils"]
    end

    H_CODE --- H_FILE["SDL_test_harness.c"]
    F_CODE --- F_FILE["SDL_test_fuzzer.c"]
    S_CODE --- S_FILE["SDL_test_harness.h"]
    U_CODE --- U_FILE["testutils.c"]
```
Sources: [src/test/SDL_test_harness.c:111-168](), [src/test/SDL_test_fuzzer.c:46-55](), [include/SDL3/SDL_test_harness.h:89-98](), [test/CMakeLists.txt:52-54]()

## Build System Integration
The testing infrastructure is integrated directly into the CMake build system. Users can configure the build to include tests, link against shared or static SDL libraries, and include resource files.

| Feature | CMake Variable / Target | Description |
| :--- | :--- | :--- |
| Build Tests | `add_sdl_test_executable` | Function to define test targets with dependencies [test/CMakeLists.txt:155-165]() |
| Resource Handling | `copy-sdl-test-resources` | Custom target to deploy assets like `.png` and `.wav` to the bin directory [test/CMakeLists.txt:109-134]() |
| Memory Tracking | `SDLTEST_TRACKMEM` | Option to run tests with internal memory tracking [test/CMakeLists.txt:59]() |
| Windows Minidumps | `SDLTEST_PROCDUMP` | Enables `sdlprocdump` for crash analysis [test/CMakeLists.txt:62-65]() |
| Browser Testing | `SDLTEST_BROWSER` | Specifies the browser for Emscripten-based unit tests [test/CMakeLists.txt:79]() |

Sources: [test/CMakeLists.txt:52-175]()

---

# Page: SDL Test Framework

# SDL Test Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- VisualC-GDK/SDL_test/SDL_test.vcxproj
- VisualC/SDL_test/SDL_test.vcxproj
- VisualC/SDL_test/SDL_test.vcxproj.filters
- examples/renderer/18-debug-text/README.txt
- include/SDL3/SDL_test_assert.h
- include/SDL3/SDL_test_compare.h
- include/SDL3/SDL_test_crc32.h
- include/SDL3/SDL_test_font.h
- include/SDL3/SDL_test_fuzzer.h
- include/SDL3/SDL_test_harness.h
- include/SDL3/SDL_test_log.h
- include/SDL3/SDL_test_md5.h
- include/SDL3/SDL_test_memory.h
- src/hidapi/hidapi/hidapi.h
- src/hidapi/windows/hidapi_descriptor_reconstruct.c
- src/hidapi/windows/pp_data_dump/pp_data_dump.c
- src/libm/e_sqrt.c
- src/libm/k_rem_pio2.c
- src/render/SDL_render_debug_font.h
- src/stdlib/SDL_malloc.c
- src/test/SDL_test_assert.c
- src/test/SDL_test_compare.c
- src/test/SDL_test_font.c
- src/test/SDL_test_fuzzer.c
- src/test/SDL_test_harness.c
- src/test/SDL_test_internal.h
- src/test/SDL_test_log.c
- src/test/SDL_test_memory.c
- src/video/miniz.h
- src/video/x11/edid-parse.c
- src/video/x11/edid.h
- test/testautomation_sdltest.c
- test/testqsort.c

</details>



The SDL Test Framework (the `SDL_test` library) provides a comprehensive set of utilities for developing and executing automated test suites for the SDL library. It includes a test harness for managing test execution, a fuzzer for randomized testing, memory tracking to detect leaks, and specialized comparison utilities for validating rendering output.

## System Architecture

The framework is organized into several distinct modules that support the test lifecycle, from initialization and argument parsing to assertion checking and final reporting.

### Framework Component Mapping
The following diagram maps the high-level framework concepts to their corresponding code entities within the `src/test/` directory.

**Harness to Code Entity Space**
```mermaid
graph TD
    subgraph "Execution Control"
        Runner["SDLTest_TestSuiteRunner"]
        Harness["SDL_test_harness.c"]
    end

    subgraph "Validation & Tracking"
        Assert["SDL_test_assert.c"]
        Memory["SDL_test_memory.c"]
        Compare["SDL_test_compare.c"]
    end

    subgraph "Data Generation"
        Fuzzer["SDL_test_fuzzer.c"]
        CRC32["SDL_test_crc32.c"]
    end

    Runner -->|Uses| Harness
    Harness -->|Calls| Assert
    Harness -->|Tracks| Memory
    Assert -->|Invokes| Compare
    Fuzzer -->|Feeds| Runner
```
Sources: [include/SDL3/SDL_test_harness.h:115-127](), [src/test/SDL_test_harness.c:42-54](), [src/test/SDL_test_memory.c:58-67]()

## Test Harness and Execution

The test harness is the core engine that manages the execution of test suites. It handles command-line arguments, manages test seeds for reproducibility, and enforces timeouts.

### Test Structures
Tests are organized into a hierarchy of suites and cases:
*   **`SDLTest_TestCaseReference`**: Defines a single test function (`testCase`), its name, description, and whether it is enabled (`TEST_ENABLED`) [include/SDL3/SDL_test_harness.h:75-84]().
*   **`SDLTest_TestSuiteReference`**: Groups related test cases and provides optional `testSetUp` and `testTearDown` functions that run before and after every test case in the suite [include/SDL3/SDL_test_harness.h:89-98]().

### Execution Flow
The harness uses a `SDLTest_TestSuiteRunner` to manage the state of a test run [src/test/SDL_test_harness.c:42-54]().

1.  **Initialization**: `SDLTest_CreateTestSuiteRunner` prepares the runner and registers common harness CLI arguments like `--iterations`, `--seed`, and `--filter` [src/test/SDL_test_harness.c:59-66](), [include/SDL3/SDL_test_harness.h:126]().
2.  **Seed Generation**: If no seed is provided, `SDLTest_GenerateRunSeed` generates a random alphanumeric string using `SDL_GetPerformanceCounter` [src/test/SDL_test_harness.c:68-98]().
3.  **Execution Key**: For every iteration of every test, a unique 64-bit execution key is generated via `SDLTest_GenerateExecKey` using an MD5 hash of the seed, suite name, test name, and iteration count [src/test/SDL_test_harness.c:111-168]().
4.  **Timeout Management**: A timer is set for each test case (defaulting to `SDLTest_TestCaseTimeout` = 3600s) via `SDL_AddTimer`. If the timer expires, `SDLTest_BailOut` calls `exit(TEST_ABORTED)` [src/test/SDL_test_harness.c:57-211]().

Sources: [src/test/SDL_test_harness.c:1-211](), [include/SDL3/SDL_test_harness.h:47-98]()

## Memory Tracking

The framework includes a tracking allocator that intercepts SDL's memory operations to detect leaks and provide diagnostic stack traces.

### Implementation Details
The tracker works by overriding the standard SDL memory functions (`SDL_malloc`, `SDL_free`, etc.) using `SDL_SetMemoryFunctions` [src/test/SDL_test_memory.c:70-73]().

*   **Tracking Entry**: Each allocation is stored in a `SDL_tracked_allocation` structure containing the memory pointer, size, and a stack trace [src/test/SDL_test_memory.c:58-67]().
*   **Hash Map**: Tracked allocations are stored in a hash map (`s_tracked_allocations`) with 256 buckets. The bucket index is derived from the memory address using `SDLTest_Crc32Calc` [src/test/SDL_test_memory.c:76-96]().
*   **Stack Traces**:
    *   On **Windows**: Uses `CaptureStackBackTrace` (aliased to `RtlCaptureStackBackTrace`) [src/test/SDL_test_memory.c:44-45](), [src/test/SDL_test_memory.c:180-192]().
    *   On **Unix-like**: Uses `libunwind` if `HAVE_LIBUNWIND_H` is defined [src/test/SDL_test_memory.c:148-179]().
*   **Integrity**: When `s_randfill_allocations` is enabled, memory is filled with random data via `rand_fill_memory` to catch uninitialized memory usage [src/test/SDL_test_memory.c:77](), [src/test/SDL_test_memory.c:220-222]().

**Memory Tracking Data Flow**
```mermaid
sequenceDiagram
    participant App as Test Case
    participant Track as SDL_test_memory
    participant SDL as SDL_malloc_orig

    App->>Track: SDL_malloc(size)
    Track->>SDL: SDL_malloc_orig(size)
    SDL-->>Track: ptr
    Track->>Track: CaptureStackBackTrace()
    Track->>Track: SDL_TrackAllocation(ptr, size)
    Track-->>App: ptr
    
    Note over Track: On Shutdown
    Track->>Track: SDLTest_LogAllocations()
    Note right of Track: Reports leaked pointers + stack traces
```
Sources: [src/test/SDL_test_memory.c:58-198](), [src/test/SDL_test_memory.c:130-147]()

## Surface Comparison and Validation

For graphics-related tests, the framework provides utilities to compare `SDL_Surface` objects against reference images to ensure rendering correctness.

### Comparison Functions
*   **`SDLTest_CompareSurfaces`**: Performs a pixel-by-pixel comparison using `SDL_ReadSurfacePixel`. It calculates the squared RGB difference (`dist`) and fails if it exceeds the `allowable_error` [src/test/SDL_test_compare.c:37-140]().
*   **`SDLTest_CompareSurfacesIgnoreTransparentPixels`**: Similar to the above but ignores pixels where the alpha channel is 0 in the reference surface [src/test/SDL_test_compare.c:142-180]().
*   **`SDLTest_CompareMemory`**: A generic utility for comparing two memory blocks [include/SDL3/SDL_test_compare.h:69]().

### Failure Diagnostics
When a surface comparison fails, the framework automatically:
1.  Logs the coordinates of the first failing pixel and the squared difference [src/test/SDL_test_compare.c:129]().
2.  Logs the RGBA values of both the reference and actual pixels [src/test/SDL_test_compare.c:130-131]().
3.  Saves the failing output as `CompareSurfacesXXXX_TestOutput.bmp` and the reference as `CompareSurfacesXXXX_Reference.bmp` using `SDL_SaveBMP` [src/test/SDL_test_compare.c:132-137]().

Sources: [src/test/SDL_test_compare.c:31-140](), [include/SDL3/SDL_test_compare.h:45-70]()

## Assertions and Logging

The framework provides specialized assertion macros and logging functions that integrate with the harness to track pass/fail statistics.

*   **`SDLTest_AssertCheck`**: Evaluates a condition. If false, it logs an error and increments the failure count [src/test/SDL_test_assert.c:1-50]().
*   **`SDLTest_AssertPass`**: Logs a message indicating that a specific test milestone was reached successfully [include/SDL3/SDL_test_assert.h:1-30]().
*   **Logging**: `SDLTest_LogMessage` handles formatted output with support for ANSI colors (e.g., `COLOR_RED` for errors, `COLOR_GREEN` for success) [src/test/SDL_test_harness.c:31-40](), [src/test/SDL_test_log.c:1-60]().

Sources: [src/test/SDL_test_assert.c:1-50](), [src/test/SDL_test_harness.c:29-40]()

## Fuzzer and Utilities

The framework includes auxiliary tools for randomized data generation and debug visualization.

*   **Fuzzer**: `SDL_test_fuzzer.c` provides functions for generating reproducible random values (e.g., `SDLTest_RandomUint8`, `SDLTest_RandomSint32`, `SDLTest_RandomUnitFloat`) based on a shared `rndContext` initialized by the test's execution key [src/test/SDL_test_fuzzer.c:46-130]().
*   **Boundary Values**: `SDLTest_RandomUint8BoundaryValue` and similar functions generate values at the edges of a range (e.g., `min`, `min+1`, `max-1`, `max`) to test edge cases [src/test/SDL_test_fuzzer.c:177-255]().
*   **Debug Font**: `SDL_test_font.c` provides `SDLTest_DrawString` and `SDLTest_DrawCharacter`, which utilize `SDL_RenderDebugText` to draw text on a renderer without requiring external assets [src/test/SDL_test_font.c:27-38]().
*   **Text Window**: `SDLTest_TextWindow` provides a virtual window for managing and displaying multiple lines of text, useful for on-screen logging [src/test/SDL_test_font.c:40-155]().

Sources: [src/test/SDL_test_fuzzer.c:1-152](), [src/test/SDL_test_font.c:21-155](), [include/SDL3/SDL_test_fuzzer.h:1-50]()

---

# Page: Automated Test Suites and CI

# Automated Test Suites and CI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/build.yml
- .github/workflows/create-test-plan.py
- .github/workflows/generic.yml
- .github/workflows/release.yml
- VisualC/tests/testautomation/testautomation.vcxproj
- build-scripts/build-release.py
- build-scripts/create-android-project.py
- build-scripts/download-gameinput-sdk.py
- build-scripts/pkg-support/android/INSTALL.md.in
- build-scripts/pkg-support/mingw/INSTALL.md.in
- build-scripts/pkg-support/mingw/Makefile
- build-scripts/pkg-support/mingw/cmake/SDL3Config.cmake
- build-scripts/pkg-support/msvc/INSTALL.md.in
- build-scripts/release-info.json
- cmake/sdlcommands.cmake
- docs/README-android.md
- docs/README-contributing.md
- docs/README-dynapi.md
- docs/README-ios.md
- test/CMakeLists.txt
- test/emscripten/driver.py
- test/emscripten/pre.js
- test/testautomation.c
- test/testautomation_blit.c
- test/testautomation_images.c
- test/testautomation_images.h
- test/testautomation_subsystems.c
- test/testautomation_suites.h
- test/testffmpeg.c
- test/testffmpeg_vulkan.c
- test/testffmpeg_vulkan.h
- test/testpopup.c
- test/testshape.c
- test/testvulkan.c
- test/win32/sdlprocdump.c

</details>



The SDL3 codebase utilizes a multi-tiered automated testing strategy designed to ensure cross-platform stability across dozens of operating systems and architectures. This infrastructure consists of a comprehensive C-based test suite (`testautomation`), a dynamic CI/CD pipeline driven by GitHub Actions, and specialized tooling for platform-specific validation (e.g., Emscripten, Windows minidumps).

## CI/CD Workflow Architecture

SDL3 employs a sophisticated "Test Plan" generation system to manage the high volume of target platforms. Instead of static workflow files, the CI environment dynamically calculates which jobs to run based on the commit context.

### Test Plan Generation
The `controller` job in `.github/workflows/build.yml` executes a Python-based orchestrator `create-test-plan.py`. This script categorizes build targets into `priority` (critical platforms) and others.

*   **Job Specification**: Defined via the `JobSpec` dataclass [.github/workflows/create-test-plan.py:85-110]().
*   **Platform Enumeration**: Supports a vast array of targets including `SdlPlatform.Linux`, `SdlPlatform.Msvc`, `SdlPlatform.Android`, `SdlPlatform.Emscripten`, and console platforms like `SdlPlatform.Vita` [.github/workflows/create-test-plan.py:41-65]().
*   **Filtering**: Users can limit CI runs using commit message tags like `[sdl-ci-filter GLOB]` which are processed to reduce the job matrix [.github/workflows/generic.yml:42]().

### Workflow Execution Flow
The CI is divided into levels to provide faster feedback on primary platforms before exhaustive testing on niche environments.

```mermaid
graph TD
    A["Push / PR Event"] --> B["controller Job (.github/workflows/build.yml)"]
    B --> C["create-test-plan.py"]
    C --> D["Priority Platforms (Windows MSVC, Ubuntu, macOS)"]
    C --> E["Secondary Platforms (Cygwin, Haiku, RISC OS, etc.)"]
    D --> F["generic.yml (Reusable Workflow)"]
    E --> G["generic.yml (Reusable Workflow)"]
    F --> H["ctest / SDLTest_ExecuteTestSuiteRunner"]
    G --> I["ctest / SDLTest_ExecuteTestSuiteRunner"]
```
*Sources: [.github/workflows/build.yml:1-49](), [.github/workflows/create-test-plan.py:112-135](), [.github/workflows/generic.yml:1-24]()*

## Test Suite Structure

The `test/` directory contains both the `testautomation` suite and various functional test applications. The build system is managed via `test/CMakeLists.txt`.

### Core Components
1.  **SDL3_test Library**: A specialized library providing a test harness, fuzzer, and assertions. It is linked into test executables via `target_link_libraries` [.test/CMakeLists.txt:175-185]().
2.  **testautomation**: The primary non-interactive suite defined in `testautomation.c`. It aggregates multiple test suites (e.g., `audioTestSuite`, `videoTestSuite`, `renderTestSuite`) [.test/testautomation.c:25-53]().
3.  **Functional Tests**: Programs like `testffmpeg` used for manual or semi-automated verification of complex features like hardware decoding with Vulkan, D3D11, or EGL [.test/testffmpeg.c:108-171]().

### Build Configuration
The CMake configuration for tests allows for specialized execution modes:
*   **Memory Tracking**: Enabled via `SDLTEST_TRACKMEM` to monitor allocations [.test/CMakeLists.txt:59]().
*   **Interactive vs Non-interactive**: Tests are tagged with `SDL_NONINTERACTIVE` properties to facilitate automated execution via `ctest` [.test/CMakeLists.txt:136-138]().
*   **Resource Management**: Custom commands copy necessary assets (PNGs, WAVs) to the build directory [.test/CMakeLists.txt:109-134]().

| Feature | CMake Option | Description |
| :--- | :--- | :--- |
| Shared Linking | `SDL_TESTS_LINK_SHARED` | Links tests against the shared SDL3 library [.test/CMakeLists.txt:31-36](). |
| Minidumps | `SDLTEST_PROCDUMP` | Uses `sdlprocdump` on Windows to capture crashes [.test/CMakeLists.txt:62-69](). |
| GDB Integration | `SDLTEST_GDB` | Runs tests under a headless GDB instance on Unix [.test/CMakeLists.txt:71-76](). |

*Sources: [.test/CMakeLists.txt:31-76](), [.test/testautomation.c:83-137]()*

## Platform-Specific Test Execution

### Windows: Minidump Generation
For Windows targets, SDL provides `sdlprocdump.c`, a utility that acts as a debugger for the test process. It monitors for exceptions and writes minidumps to a `minidumps/` folder using `MiniDumpWriteDump` from `dbghelp.dll`.
*   **Supported Exceptions**: Tracks `EXCEPTION_ACCESS_VIOLATION`, `STATUS_HEAP_CORRUPTION`, `EXCEPTION_STACK_OVERFLOW`, etc. [.test/win32/sdlprocdump.c:156-180]().
*   **Dynamic Loading**: Loads `dbghelp.dll` at runtime to access symbol and dump functions [.test/win32/sdlprocdump.c:121-146]().

### Emscripten (Web)
Web-based tests require a specialized environment:
*   **Server**: A Python-based server (`server.py`) serves the WASM/HTML files [.test/CMakeLists.txt:83-89]().
*   **Browser Driver**: Tests are launched in browsers specified by `SDLTEST_BROWSER` (chrome or firefox) [.test/CMakeLists.txt:79-81]().

### Android
Android tests are built as shared libraries and packaged into APKs using a Java shim (`SDLActivity.java`) [.docs/README-android.md:25-38](). The `create-android-project.py` script automates the aggregation of source files for testing [.build-scripts/create-android-project.py:43-56]().

## Code Entity to System Mapping

The following diagram maps the logical CI/Test components to their physical implementation in the codebase.

```mermaid
classDiagram
    class CI_Orchestrator {
        <<Python>>
        create-test-plan.py
        JobSpec
        SdlPlatform
        MsvcArch
    }
    class Build_System {
        <<CMake>>
        test/CMakeLists.txt
        add_sdl_test_executable()
        copy-sdl-test-resources
    }
    class Windows_Crash_Handler {
        <<C>>
        test/win32/sdlprocdump.c
        dyn_dbghelp
        load_dbghelp()
        pMiniDumpWriteDump()
    }
    class Test_Runner {
        <<C>>
        test/testautomation.c
        SDLTest_TestSuiteRunner
        SDLTest_ExecuteTestSuiteRunner()
    }

    CI_Orchestrator --> Build_System : Generates matrix for
    Build_System --> Test_Runner : Compiles and Links
    Build_System --> Windows_Crash_Handler : Configures CMAKE_TEST_LAUNCHER
```
*Sources: [.github/workflows/create-test-plan.py:85-110](), [.test/CMakeLists.txt:62-69, 155](), [.test/win32/sdlprocdump.c:121-146](), [.test/testautomation.c:22, 83, 137]()*

## Release Verification
The `release.yml` workflow performs a final verification of the library's integrity before distribution:
1.  **Source Comparison**: Ensures consistency between `.zip` and `.tar.gz` archives [.github/workflows/release.yml:81-83]().
2.  **Version Consistency**: Runs `test-versioning.sh` to check that headers and build scripts match the target version [.github/workflows/release.yml:84-87]().
3.  **Build Verification**: Performs a full CMake configure and build, including tests and examples, on clean source trees [.github/workflows/release.yml:96-101]().
4.  **Revision Check**: Verifies that the compiled binary contains a valid `SDL_REVISION` string [.github/workflows/release.yml:102-108]().

*Sources: [.github/workflows/release.yml:81-108](), [.build-scripts/build-release.py:1-33](), [.build-scripts/release-info.json:10-15]()*

---

# Page: Example Programs and Demos

# Example Programs and Demos

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- VisualC/SDL.sln
- VisualC/examples/storage/01-user/01-user.vcxproj
- VisualC/tests/testdialog/testdialog.vcxproj
- VisualC/tests/testsoftwaretransparent/testsoftwaretransparent.vcxproj
- build-scripts/build-web-examples.pl
- docs/README-documentation-rules.md
- docs/README-gdk.md
- docs/README-ps2.md
- examples/CMakeLists.txt
- examples/audio/01-simple-playback/README.txt
- examples/audio/01-simple-playback/simple-playback.c
- examples/audio/02-simple-playback-callback/README.txt
- examples/audio/02-simple-playback-callback/simple-playback-callback.c
- examples/audio/03-load-wav/README.txt
- examples/audio/03-load-wav/load-wav.c
- examples/audio/04-multiple-streams/README.txt
- examples/audio/04-multiple-streams/multiple-streams.c
- examples/camera/01-read-and-draw/README.txt
- examples/camera/01-read-and-draw/read-and-draw.c
- examples/demo/01-snake/README.txt
- examples/demo/01-snake/snake.c
- examples/demo/02-woodeneye-008/README.txt
- examples/demo/02-woodeneye-008/woodeneye-008.c
- examples/demo/03-infinite-monkeys/README.txt
- examples/demo/03-infinite-monkeys/infinite-monkeys.c
- examples/demo/04-bytepusher/README.txt
- examples/demo/04-bytepusher/bytepusher.c
- examples/renderer/01-clear/README.txt
- examples/renderer/01-clear/clear.c
- examples/renderer/02-primitives/README.txt
- examples/renderer/02-primitives/primitives.c
- examples/renderer/03-lines/lines.c
- examples/renderer/04-points/README.txt
- examples/renderer/04-points/points.c
- examples/renderer/05-rectangles/rectangles.c
- examples/renderer/06-textures/textures.c
- examples/renderer/07-streaming-textures/streaming-textures.c
- examples/renderer/08-rotating-textures/rotating-textures.c
- examples/renderer/09-scaling-textures/README.txt
- examples/renderer/09-scaling-textures/scaling-textures.c
- examples/renderer/18-debug-text/debug-text.c
- examples/storage/01-user/user.c
- examples/template-category.html
- examples/template-homepage.html
- examples/template-placeholder.png
- examples/template.c
- examples/template.css
- examples/template.html
- src/core/gdk/SDL_gdk.cpp
- src/core/gdk/SDL_gdk.h
- src/gpu/xr/SDL_gpu_openxr.h
- src/main/SDL_main_callbacks.c
- src/main/SDL_main_callbacks.h
- src/main/SDL_runapp.c
- src/main/emscripten/SDL_sysmain_callbacks.c
- src/main/emscripten/SDL_sysmain_runapp.c
- src/main/gdk/SDL_sysmain_runapp.cpp
- src/main/generic/SDL_sysmain_callbacks.c
- src/main/ios/SDL_sysmain_callbacks.m
- src/main/n3ds/SDL_sysmain_runapp.c
- src/main/ps2/SDL_sysmain_runapp.c
- src/main/psp/SDL_sysmain_runapp.c
- src/main/windows/SDL_sysmain_runapp.c
- src/video/emscripten/SDL_emscriptenopengles.c
- src/video/uikit/SDL_uikitappdelegate.m
- src/video/uikit/SDL_uikitevents.h
- src/video/windows/SDL_windowsframebuffer.c
- test/LICENSE.txt
- test/sword.wav
- test/testsoftwaretransparent.c

</details>



The SDL3 codebase includes a comprehensive suite of example programs designed to demonstrate the library's capabilities across various subsystems, including rendering, audio, camera, and input. Unlike traditional standalone examples, SDL3 examples primarily utilize a **callback-based execution model** that ensures cross-platform compatibility, particularly for environments like Emscripten (Web) and iOS.

## Examples Directory Structure

The `examples/` directory is organized by subsystem and complexity, providing a clear path for developers to learn specific features.

| Directory | Purpose |
| :--- | :--- |
| `renderer/` | Demonstrates 2D rendering, textures, geometry, and viewport management [examples/CMakeLists.txt:129-144](). |
| `audio/` | Covers simple playback, wav loading, and multiple stream mixing [examples/CMakeLists.txt:145-148](). |
| `camera/` | Demonstrates camera capture and frame processing [examples/CMakeLists.txt:150](). |
| `demo/` | Complete small-scale applications like "Snake", "Woodeneye-008", and "BytePusher" [examples/demo/01-snake/snake.c:1](), [examples/demo/04-bytepusher/bytepusher.c:3](). |
| `storage/` | Demonstrates the SDL_Storage API for user data persistence [examples/storage/01-user/user.c:1](). |

### Resource Management
Examples often require external assets (e.g., `sample.png`, `sample.wav`). The build system automatically copies these from the `test/` directory to the executable's output directory to ensure they are available at runtime [examples/CMakeLists.txt:34-50](). For specialized platforms like Emscripten, these are embedded using `--embed-file` [examples/CMakeLists.txt:82]().

**Sources:** [examples/CMakeLists.txt:1-50](), [examples/demo/01-snake/snake.c:1-20]()

---

## The Main Callback Model

The preferred way to write SDL3 applications is using the **Main Callback System**. This model abstracts the application's entry point and main loop, allowing SDL to manage the execution flow according to platform-specific requirements (e.g., the browser's requestAnimationFrame or mobile lifecycle events) [src/main/SDL_main_callbacks.c:97-120]().

### Configuration
To enable this mode, a source file must define `SDL_MAIN_USE_CALLBACKS` before including `SDL_main.h` [examples/demo/01-snake/snake.c:8-10]().

### Core Callback Functions
Applications implement the following functions which are invoked by the platform's main loop handler:

| Function | Role | Return Behavior |
| :--- | :--- | :--- |
| `SDL_AppInit` | One-time setup. Allocates `appstate`. | `SDL_APP_CONTINUE` to start; `SDL_APP_FAILURE` to abort [src/main/SDL_main_callbacks.c:104-105](). |
| `SDL_AppIterate` | The "heart" of the app. Runs every frame. | `SDL_APP_CONTINUE` to keep running [src/main/SDL_main_callbacks.c:121-136](). |
| `SDL_AppEvent` | Handles individual `SDL_Event` items. | Called by SDL as events arrive via `SDL_PumpEvents` [src/main/SDL_main_callbacks.c:47-52](). |
| `SDL_AppQuit` | Cleanup before the process terminates. | Runs once at shutdown [src/main/SDL_main_callbacks.c:138-148](). |

### Data Flow: Callback Architecture
The following diagram illustrates how the generic main loop manages the application lifecycle and state.

**Title: SDL3 Callback Execution Flow**
```mermaid
graph TD
    subgraph "SDL_EnterAppMainCallbacks"
        START["SDL_InitMainCallbacks"] --> INIT_CALL["SDL_AppInit(void **appstate, ...)"]
        INIT_CALL -- "SDL_APP_CONTINUE" --> LOOP["while (GenericIterateMainCallbacks)"]
    end

    subgraph "Application Logic Space"
        INIT_CALL -- "Allocates State" --> STATE[("AppState Struct")]
        STATE --> ITERATE["SDL_AppIterate(void *appstate)"]
        STATE --> EVENT_CALL["SDL_AppEvent(void *appstate, SDL_Event *event)"]
    end

    subgraph "SDL_IterateMainCallbacks"
        LOOP --> PUMP["SDL_PumpEvents"]
        PUMP --> WATCHER["SDL_MainCallbackEventWatcher"]
        WATCHER -- "Dispatch" --> EVENT_CALL
        EVENT_CALL --> ITERATE
        ITERATE -- "SDL_APP_SUCCESS/FAILURE" --> QUIT["SDL_QuitMainCallbacks"]
    end

    QUIT --> END["SDL_AppQuit"]
```
**Sources:** [src/main/SDL_main_callbacks.c:72-148](), [src/main/generic/SDL_sysmain_callbacks.c:68-108](), [examples/demo/01-snake/snake.c:57-63]()

---

## Implementation Example: Audio Playback

The audio examples demonstrate the transition from manual queueing to callback-driven audio generation.

### Procedural Audio (Iterative)
In `audio/01-simple-playback/simple-playback.c`, the `SDL_AppIterate` function checks the amount of data queued in the `SDL_AudioStream` using `SDL_GetAudioStreamQueued` and replenishes it if it falls below a threshold [examples/audio/01-simple-playback/simple-playback.c:72-90]().

### Procedural Audio (Callback)
In `audio/02-simple-playback-callback/simple-playback-callback.c`, the application provides a callback `FeedTheAudioStreamMore`. This is registered during `SDL_OpenAudioDeviceStream` and is called by SDL (often on a background thread) when the device needs more data [examples/audio/02-simple-playback-callback/simple-playback-callback.c:23-51]().

**Sources:** [examples/audio/01-simple-playback/simple-playback.c:66-97](), [examples/audio/02-simple-playback-callback/simple-playback-callback.c:23-88]()

---

## Building and Running Examples

### Native Compilation (CMake)
The examples are integrated into the main SDL build system using the `add_sdl_example_executable` macro [examples/CMakeLists.txt:52]().
1. Enable examples: `cmake -DSDL_EXAMPLES=ON ..`
2. Build: `cmake --build .`
3. The build system handles platform-specific metadata, such as `MACOSX_BUNDLE` for Apple platforms [examples/CMakeLists.txt:93]() or `CETCOMPAT` for Windows [examples/CMakeLists.txt:102]().

### Web Compilation (Emscripten)
SDL provides a dedicated script `build-scripts/build-web-examples.pl` to compile examples into WebAssembly/HTML.
*   **Process:** It uses `emcmake` to configure and `ninja` to build [build-scripts/build-web-examples.pl:68]().
*   **Template:** Uses `examples/template.html` to generate the shell for the example, providing a canvas and a console output area [examples/template.html:57-121]().
*   **Highlighting:** The script uses a `highlight` tool with a custom Lua plugin to generate syntax-highlighted source code for the web view [build-scripts/build-web-examples.pl:201-203]().

### System Mapping: Build to Output
The following diagram maps the code entities involved in the build process to the resulting artifacts.

**Title: Example Build Entity Mapping**
```mermaid
graph LR
    subgraph "Source Entities"
        SNAKE_C["snake.c"]
        CMAKE_MACRO["add_sdl_example_executable"]
        HINT_RATE["SDL_HINT_MAIN_CALLBACK_RATE"]
    end

    subgraph "Build System (CMake/Perl)"
        CMAKE_MACRO -- "Links" --> SDL_LIB["SDL3::SDL3-shared"]
        SNAKE_C -- "emcc" --> WASM_OUT["snake.wasm"]
        HINT_RATE -- "Controls" --> GENERIC_ITERATE["GenericIterateMainCallbacks"]
    end

    subgraph "Output Artifacts"
        WASM_OUT --> HTML["snake.html"]
        SDL_LIB --> EXE["renderer-clear.exe"]
        GENERIC_ITERATE -- "Throttles" --> APP_LOOP["SDL_AppIterate"]
    end
```
**Sources:** [examples/CMakeLists.txt:52-106](), [build-scripts/build-web-examples.pl:151-167](), [src/main/generic/SDL_sysmain_callbacks.c:32-46]()

---

## Advanced Demo: BytePusher VM
The `demo/04-bytepusher/bytepusher.c` example serves as a stress test for multiple subsystems:
*   **Video:** Uses `SDL_PIXELFORMAT_INDEX8` with a custom `SDL_Palette` for 8-bit color emulation [examples/demo/04-bytepusher/bytepusher.c:184-200]().
*   **Audio:** Manages an `SDL_AudioStream` with specific gain settings and procedural generation [examples/demo/04-bytepusher/bytepusher.c:210-216]().
*   **I/O:** Implements custom file loading via `SDL_IOStream` and `SDL_IOFromFile` [examples/demo/04-bytepusher/bytepusher.c:74-121]().
*   **Logic:** Implements the `SDL_AppIterate` callback to run the VM's CPU cycles based on the high-resolution timer `SDL_GetTicksNS` [examples/demo/04-bytepusher/bytepusher.c:229-250]().

**Sources:** [examples/demo/04-bytepusher/bytepusher.c:1-250]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CMakeLists.txt
- VisualC-GDK/SDL/SDL.vcxproj
- VisualC-GDK/SDL/SDL.vcxproj.filters
- VisualC/SDL/SDL.vcxproj
- VisualC/SDL/SDL.vcxproj.filters
- Xcode/SDL/Info-Framework.plist
- Xcode/SDL/SDL.xcodeproj/project.pbxproj
- Xcode/SDL/pkg-support/SDL.info
- android-project/app/src/main/java/org/libsdl/app/SDLActivity.java
- build-scripts/SDL_migration.cocci
- cmake/PreseedDOSCache.cmake
- cmake/PreseedEmscriptenCache.cmake
- cmake/PreseedMSVCCache.cmake
- cmake/PreseedNokiaNGageCache.cmake
- cmake/macros.cmake
- cmake/sdlchecks.cmake
- docs/README-migration.md
- docs/README-wayland.md
- include/SDL3/SDL.h
- include/SDL3/SDL_audio.h
- include/SDL3/SDL_events.h
- include/SDL3/SDL_gpu.h
- include/SDL3/SDL_hints.h
- include/SDL3/SDL_oldnames.h
- include/SDL3/SDL_render.h
- include/SDL3/SDL_stdinc.h
- include/SDL3/SDL_test_common.h
- include/SDL3/SDL_version.h
- include/SDL3/SDL_video.h
- include/build_config/SDL_build_config.h.cmake
- src/SDL.c
- src/audio/SDL_audio.c
- src/audio/SDL_audiocvt.c
- src/audio/SDL_sysaudio.h
- src/audio/SDL_wave.c
- src/audio/disk/SDL_diskaudio.c
- src/audio/pipewire/SDL_pipewire.c
- src/audio/pipewire/SDL_pipewire.h
- src/audio/pulseaudio/SDL_pulseaudio.c
- src/audio/pulseaudio/SDL_pulseaudio.h
- src/core/windows/SDL_hid.c
- src/core/windows/SDL_hid.h
- src/core/windows/version.rc
- src/dynapi/SDL_dynapi.c
- src/dynapi/SDL_dynapi.sym
- src/dynapi/SDL_dynapi_overrides.h
- src/dynapi/SDL_dynapi_procs.h
- src/events/SDL_events.c
- src/events/SDL_mouse.c
- src/events/SDL_mouse_c.h
- src/events/SDL_windowevents.c
- src/gpu/SDL_gpu.c
- src/gpu/SDL_sysgpu.h
- src/gpu/d3d12/SDL_gpu_d3d12.c
- src/gpu/metal/SDL_gpu_metal.m
- src/gpu/vulkan/SDL_gpu_vulkan.c
- src/joystick/SDL_gamepad.c
- src/joystick/SDL_joystick.c
- src/joystick/SDL_joystick_c.h
- src/joystick/SDL_sysjoystick.h
- src/joystick/controller_list.h
- src/joystick/controller_type.c
- src/joystick/controller_type.h
- src/joystick/hidapi/SDL_hidapi_8bitdo.c
- src/joystick/hidapi/SDL_hidapijoystick.c
- src/joystick/hidapi/SDL_hidapijoystick_c.h
- src/joystick/usb_ids.h
- src/render/SDL_render.c
- src/render/SDL_sysrender.h
- src/stdlib/SDL_string.c
- src/test/SDL_test_common.c
- src/video/SDL_sysvideo.h
- src/video/SDL_video.c
- src/video/wayland/SDL_waylandevents.c
- src/video/wayland/SDL_waylandevents_c.h
- src/video/wayland/SDL_waylandmouse.c
- src/video/wayland/SDL_waylandvideo.c
- src/video/wayland/SDL_waylandvideo.h
- src/video/wayland/SDL_waylandwindow.c
- src/video/wayland/SDL_waylandwindow.h
- src/video/windows/SDL_windowsevents.c
- src/video/windows/SDL_windowsevents.h
- src/video/windows/SDL_windowsrawinput.c
- src/video/windows/SDL_windowsrawinput.h
- src/video/windows/SDL_windowsvideo.c
- src/video/windows/SDL_windowsvideo.h
- src/video/windows/SDL_windowswindow.c
- src/video/windows/SDL_windowswindow.h
- test/loopwave.c
- test/testautomation_stdlib.c
- test/testgpu_simple_clear.c
- test/testgpu_spinning_cube.c
- wayland-protocols/xdg-session-management-v1.xml

</details>



This page defines codebase-specific terminology, architectural patterns, and domain concepts used throughout the SDL3 repository.

## Core System Concepts

### Subsystem
A logical module of SDL (e.g., Video, Audio, Joystick) that must be initialized before use. Subsystems are often abstracted behind a driver-based architecture.
*   **Code Pointers:** `SDL_Init` in [src/SDL.c:134-210](), `SDL_INIT_VIDEO`, `SDL_INIT_AUDIO` in [include/SDL3/SDL.h]().

### Driver / Backend
A platform-specific implementation of a generic subsystem interface. Drivers are selected at runtime based on availability and priority.
*   **Video Driver:** Implementations like `WINDOWS_bootstrap` [src/video/SDL_video.c:102]() or `Wayland_bootstrap` [src/video/SDL_video.c:96]().
*   **Audio Driver:** Implementations like `WASAPI_bootstrap` [src/audio/SDL_audio.c:51]() or `PULSEAUDIO_bootstrap` [src/audio/SDL_audio.c:36]().

### Hint
A configuration variable used to provide runtime suggestions to SDL subsystems or drivers. Hints are essentially environment variable overrides that can be set programmatically.
*   **Code Pointers:** `SDL_HINT_APP_NAME` [include/SDL3/SDL_hints.h:196](), `SDL_HINT_RENDER_DRIVER` [include/SDL3/SDL_hints.h:1795]().

---

## Video and Graphics Terminology

### SDL_Window
An opaque handle representing a native window on the target platform.
*   **Implementation:** `struct SDL_Window` defined in [src/video/SDL_sysvideo.h]().
*   **Creation:** `SDL_CreateWindow` [src/video/SDL_video.c:2150]().

### SDL_VideoDevice
The internal structure representing the video driver's state and function table. It contains pointers to platform-specific implementations for window management, GL context creation, and display enumeration.
*   **Implementation:** `struct SDL_VideoDevice` in [src/video/SDL_sysvideo.h]().

### SDL_Renderer (2D API)
A high-level 2D graphics API that abstracts different hardware backends (D3D11, OpenGL, Metal, etc.). It supports command batching and automatic vertex allocation.
*   **Backends:** `render_drivers` array in [src/render/SDL_render.c:110-154]().
*   **Command Queue:** Uses `SDL_RenderCommand` to defer draw calls [src/render/SDL_sysrender.h]().

### SDL_GPU (Modern GPU API)
A low-level, explicit graphics API modeled after Vulkan/Metal/D3D12. It uses command buffers, render passes, and explicit pipeline state objects (PSOs).
*   **Device:** `SDL_GPUDevice` created via `SDL_CreateGPUDevice` [src/gpu/SDL_gpu.c:130]().
*   **Command Buffer:** `SDL_GPUCommandBuffer` acquired for recording instructions [include/SDL3/SDL_gpu.h:50-55]().

### Logical Presentation
A feature of `SDL_Renderer` that allows the application to render to a fixed "logical" resolution, which is then automatically scaled (letterboxed, stretched, etc.) to fit the actual window size.
*   **Code Pointers:** `SDL_RendererLogicalPresentation` enum [include/SDL3/SDL_render.h:132-139]().

### Surface vs Texture
*   **SDL_Surface:** A collection of pixels stored in CPU memory, often used for software blitting [include/SDL3/SDL_surface.h]().
*   **SDL_Texture:** An efficient, driver-specific representation of pixel data stored in GPU memory, managed by a renderer [include/SDL3/SDL_render.h:160-167]().

---

## Audio Terminology

### Physical vs Logical Device
*   **Physical Device:** Represents actual hardware (e.g., "Realtek High Definition Audio"). Identified by an `SDL_AudioDeviceID`.
*   **Logical Device:** An application-side instance of an opened physical device. Multiple logical devices can be opened on one physical device, allowing independent streams and volume control.
*   **Code Pointers:** `struct SDL_AudioDevice` (physical) and `struct SDL_LogicalAudioDevice` in [src/audio/SDL_sysaudio.h]().

### Audio Stream
The primary way to handle audio in SDL3. It manages format conversion, resampling, and buffering between the application and the hardware.
*   **Implementation:** `SDL_AudioStream` in [src/audio/SDL_audio_c.h]().
*   **Binding:** Streams are bound to devices via `SDL_BindAudioStream` [src/audio/SDL_audio.c:69]().

---

## Input Terminology

### Scancode vs Keycode
*   **Scancode:** A physical representation of a key on the keyboard based on its position, regardless of layout (e.g., `SDL_SCANCODE_A`).
*   **Keycode:** A virtual representation of a key based on the current keyboard layout and modifiers (e.g., `SDL_K_A`).
*   **Code Pointers:** `SDL_Scancode` and `SDL_Keycode` in [include/SDL3/SDL_keyboard.h]().

### Gamepad Mapping
A string format used to map raw joystick axes and buttons to a standardized layout (e.g., "a:b0,b:b1,x:b2,y:b3").
*   **Code Pointers:** `SDL_GamepadBinding` in [src/joystick/SDL_gamepad.c]().

---

## Infrastructure and Utilities

### Dynamic API (DynAPI)
A mechanism that allows SDL to jump through a function pointer table for every API call. This enables replacing the SDL shared library at runtime without recompiling the application.
*   **Jump Table:** Defined in [src/dynapi/SDL_dynapi_procs.h]().
*   **Symbol Overrides:** Handled in [src/dynapi/SDL_dynapi_overrides.h]().

### Properties
A generic dictionary-like system used to attach metadata or platform-specific handles to SDL objects.
*   **Code Pointers:** `SDL_PropertiesID` and functions in [include/SDL3/SDL_properties.h]().

---

## Diagrams

### Video Subsystem Component Mapping
This diagram bridges the natural language "Video System" to the specific code entities that implement it.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Window Management"]
        B["Graphics Backend"]
        C["Hardware Display"]
    end

    subgraph "Code Entity Space"
        A --> Window["SDL_Window (src/video/SDL_sysvideo.h)"]
        B --> Device["SDL_VideoDevice (src/video/SDL_sysvideo.h)"]
        B --> Driver["WINDOWS_bootstrap (src/video/SDL_video.c:102)"]
        C --> Display["SDL_VideoDisplay (src/video/SDL_sysvideo.h)"]
        
        Window -- "Uses" --> Device
        Device -- "Dispatches to" --> Driver
        Device -- "Manages" --> Display
    end
```
**Sources:** [src/video/SDL_sysvideo.h:1-100](), [src/video/SDL_video.c:82-159]()

### Audio Data Flow
This diagram illustrates how data moves from application code to the hardware via the `SDL_AudioStream` abstraction.

```mermaid
graph LR
    subgraph "Application Space"
        App["App Buffer"]
    end

    subgraph "SDL3 Audio Pipeline"
        Stream["SDL_AudioStream (src/audio/SDL_audio_c.h)"]
        Cvt["SDL_AudioCVT (src/audio/SDL_audiocvt.c)"]
        Logical["SDL_LogicalAudioDevice (src/audio/SDL_sysaudio.h)"]
    end

    subgraph "Driver Space"
        Phys["SDL_AudioDevice (src/audio/SDL_sysaudio.h)"]
        Backend["WASAPI/ALSA/PulseAudio Driver"]
    end

    App -- "SDL_PutAudioStreamData" --> Stream
    Stream -- "Resample/Convert" --> Cvt
    Cvt -- "Mix" --> Logical
    Logical -- "Callback/Thread" --> Phys
    Phys -- "DMA" --> Backend
```
**Sources:** [src/audio/SDL_audio.c:188-240](), [src/audio/SDL_sysaudio.h:1-150](), [src/audio/SDL_audiocvt.c:1-50]()

### Rendering API Hierarchy
Comparison of the 2D Renderer and the modern GPU API layers.

| Concept | SDL_Renderer (2D) | SDL_GPU (Modern) |
| :--- | :--- | :--- |
| **Abstraction Level** | High (Task-based) | Low (Resource-based) |
| **Primary Entity** | `SDL_Renderer` [src/render/SDL_render.c:157]() | `SDL_GPUDevice` [src/gpu/SDL_gpu.c:130]() |
| **Command Execution** | Immediate/Batched [src/render/SDL_sysrender.h]() | Explicit Command Buffers [include/SDL3/SDL_gpu.h:50]() |
| **Resource Management** | Automatic (Textures) | Manual (Buffers/Pipelines) |
| **Backend Drivers** | `D3D11_RenderDriver`, `GL_RenderDriver` [src/render/SDL_render.c:110]() | `Vulkan_DeviceFunctions`, `D3D12_DeviceFunctions` [src/gpu/SDL_sysgpu.h]() |

**Sources:** [src/render/SDL_render.c:110-154](), [include/SDL3/SDL_gpu.h:24-129](), [src/gpu/SDL_sysgpu.h:1-100]()