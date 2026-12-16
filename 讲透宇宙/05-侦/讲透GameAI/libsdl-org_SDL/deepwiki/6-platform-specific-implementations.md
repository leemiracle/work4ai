<!-- source: DeepWiki mcp.deepwiki.com · repo libsdl-org/SDL · page 6 Platform-Specific Implementations · fetched 2026-11-12 -->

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

