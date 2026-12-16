<!-- source: DeepWiki mcp.deepwiki.com · repo libsdl-org/SDL · page 2 Video Subsystem · fetched 2026-11-12 -->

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

