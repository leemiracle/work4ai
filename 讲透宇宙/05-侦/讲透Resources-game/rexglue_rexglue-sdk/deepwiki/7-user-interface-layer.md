<!-- source: DeepWiki mcp.deepwiki.com · repo rexglue/rexglue-sdk · page 7 User Interface Layer · fetched 2026-11-16 -->

# User Interface Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/_build-platform.yaml](.github/workflows/_build-platform.yaml)
- [include/rex/ui/flags.h](include/rex/ui/flags.h)
- [include/rex/ui/sdl_virtual_key.h](include/rex/ui/sdl_virtual_key.h)
- [include/rex/ui/surface.h](include/rex/ui/surface.h)
- [include/rex/ui/surface_gnulinux.h](include/rex/ui/surface_gnulinux.h)
- [include/rex/ui/vulkan/api.h](include/rex/ui/vulkan/api.h)
- [include/rex/ui/vulkan/functions/instance_khr_wayland_surface.inc](include/rex/ui/vulkan/functions/instance_khr_wayland_surface.inc)
- [include/rex/ui/vulkan/instance.h](include/rex/ui/vulkan/instance.h)
- [include/rex/ui/window_listener.h](include/rex/ui/window_listener.h)
- [include/rex/ui/windowed_app_context_sdl.h](include/rex/ui/windowed_app_context_sdl.h)
- [src/ui/CMakeLists.txt](src/ui/CMakeLists.txt)
- [src/ui/sdl_virtual_key.cpp](src/ui/sdl_virtual_key.cpp)
- [src/ui/surface_gnulinux.cpp](src/ui/surface_gnulinux.cpp)
- [src/ui/vulkan/vulkan_instance.cpp](src/ui/vulkan/vulkan_instance.cpp)
- [src/ui/vulkan/vulkan_presenter.cpp](src/ui/vulkan/vulkan_presenter.cpp)
- [src/ui/window.cpp](src/ui/window.cpp)
- [src/ui/windowed_app_context_sdl.cpp](src/ui/windowed_app_context_sdl.cpp)
- [src/ui/windowed_app_main_sdl.cpp](src/ui/windowed_app_main_sdl.cpp)

</details>



The User Interface Layer provides the application framework, windowing system, and user interaction components for ReXGlue applications. This includes the `ReXApp` base class that consumer projects inherit from, ImGui-based overlay dialogs for debugging and configuration, and a runtime-configurable keybind system backed by CVARs.

For detailed coverage of the keybind system and CVAR integration, see [Keybind System & CVARs](#7.1). For implementation details of the debug, settings, and console overlays, see [ImGui Overlays](#7.2).

---

## Application Framework

### ReXApp and WindowedApp Framework

ReXGlue applications are built upon a windowed framework that abstracts platform-specific message loops. The `WindowedApp` interface and its SDL implementation coordinate the application lifecycle, including initialization, the main loop, and shutdown.

**Key components:**
- **WindowedAppContext**: An abstraction for the UI thread's event loop. The `SDLWindowedAppContext` implementation uses SDL3 to handle platform events, wakeups, and paint requests [src/ui/windowed_app_context_sdl.cpp:40-72]().
- **Main Loop**: The application enters `RunMainMessageLoop`, which waits for and dispatches events until a quit request is processed [src/ui/windowed_app_context_sdl.cpp:87-97]().
- **Thread Safety**: The framework provides `NotifyUILoopOfPendingFunctions` to allow non-UI threads to safely queue work for execution on the UI thread [src/ui/windowed_app_context_sdl.cpp:74-79]().

**Code Entity Mapping: Application Lifecycle**
```mermaid
graph TB
    subgraph "Framework Entry [src/ui/windowed_app_main_sdl.cpp]"
        Entry["WindowedAppMain"]
    end
    
    subgraph "Context Management [src/ui/windowed_app_context_sdl.cpp]"
        Ctx["SDLWindowedAppContext"]
        Init["Initialize()"]
        Loop["RunMainMessageLoop()"]
        Process["ProcessEvent()"]
    end
    
    subgraph "Event Handling"
        Quit["ProcessQuitRequest()"]
        Wake["ExecutePendingFunctionsFromUIThread()"]
        WinEv["WindowSDL::HandleWindowEvent()"]
    end
    
    Entry --> Init
    Entry --> Loop
    Loop --> Process
    Process --> Quit
    Process --> Wake
    Process --> WinEv
```

**Sources:** [src/ui/windowed_app_context_sdl.cpp:28-181](), [src/ui/windowed_app.cpp:18-21](), [src/ui/CMakeLists.txt:18-20]()

---

## Windowing and Input Dispatch

The `ui::Window` class manages the application's surface and coordinates input event distribution through a listener pattern. The system is built on SDL3, providing platform independence for Win32, Linux (Wayland/X11), and macOS [src/ui/CMakeLists.txt:66-79]().

### Window Configuration & CVARs
Window properties are runtime-configurable via CVARs, allowing users to persist settings like resolution and fullscreen state:
- `window_width` / `window_height`: Startup dimensions [src/ui/window.cpp:24-32]().
- `fullscreen`: Toggle for fullscreen mode [src/ui/window.cpp:37]().
- `video_driver`: Manual override for SDL drivers (e.g., "wayland" or "x11") [src/ui/window.cpp:45-48]().

### Input Listeners
Windows support multiple layers of input handling via `WindowInputListener`. Listeners are managed with a Z-order priority system [src/ui/window.cpp:131-162](). This allows ImGui overlays to capture input (keyboard, mouse, text input) before it reaches the guest application logic.

**Sources:** [src/ui/window.cpp:24-162](), [include/rex/ui/flags.h:29-33](), [src/ui/windowed_app_context_sdl.cpp:140-171]()

---

## Graphics Presentation

### Presenter Abstraction
ReXGlue utilizes a `Presenter` abstraction to bridge the gap between guest framebuffers and host UI. The system supports multiple backends:
- **Vulkan**: `VulkanPresenter` manages swapchains, semaphores, and command pools for Vulkan-based rendering [src/ui/vulkan/vulkan_presenter.cpp:140-180]().
- **D3D12**: `D3D12Presenter` provides the equivalent implementation for DirectX 12 environments [src/ui/CMakeLists.txt:58]().

### Surface Management
The `Surface` class represents the platform-specific handle (HWND, Wayland Surface, etc.) that the `Presenter` draws to [include/rex/ui/surface.h:23-47](). It provides physical pixel dimensions to ensure 1:1 aspect ratio rendering [include/rex/ui/surface.h:55-74]().

**Code Entity Mapping: UI Presentation**
```mermaid
graph LR
    subgraph "Surface Layer [include/rex/ui/surface.h]"
        Surface["Surface (Base)"]
        XcbSurf["XcbWindowSurface"]
        WaySurf["WaylandSurface"]
    end

    subgraph "Presentation Layer [src/ui/presenter.cpp]"
        Presenter["Presenter (Base)"]
        VkPres["VulkanPresenter [src/ui/vulkan/vulkan_presenter.cpp]"]
        D3D12Pres["D3D12Presenter [src/ui/d3d12/d3d12_presenter.cpp]"]
    end

    subgraph "Vulkan Infrastructure [src/ui/vulkan/]"
        VkInst["VulkanInstance"]
        VkDev["VulkanDevice"]
        VkSub["Submission"]
    end

    Surface --> Presenter
    Presenter --> VkPres
    Presenter --> D3D12Pres
    VkPres --> VkInst
    VkPres --> VkDev
    VkPres --> VkSub
```

For detailed implementation coverage, see [ImGui Overlays](#7.2).

**Sources:** [include/rex/ui/surface.h:23-82](), [src/ui/vulkan/vulkan_presenter.cpp:140-180](), [src/ui/vulkan/vulkan_instance.cpp:34-175](), [src/ui/surface_gnulinux.cpp:21-41]()

---

## Keybind System & CVARs

The UI layer features a global keybind registry and a CVAR system for runtime configuration and persistence.

- **Keybinds**: Managed via `keybinds.cpp`, allowing mapping of physical keys (SDL virtual keys) to application actions [src/ui/CMakeLists.txt:11-15]().
- **CVARs**: Defined using macros like `REXCVAR_DEFINE_INT32` and `REXCVAR_DEFINE_BOOL`. They include metadata for ranges and lifecycle (e.g., `kRequiresRestart`) [src/ui/window.cpp:24-66]().
- **FidelityFX Integration**: The presenter supports advanced upscaling and sharpening (FSR/CAS) which are toggled via CVARs [include/rex/ui/flags.h:21-25](), [src/ui/vulkan/vulkan_presenter.cpp:112-120]().

For full details on the keybind system architecture, see [Keybind System & CVARs](#7.1).

**Sources:** [src/ui/window.cpp:24-66](), [include/rex/ui/flags.h:17-65](), [src/ui/vulkan/vulkan_presenter.cpp:49-59]()

---

## Summary

The User Interface Layer provides the essential framework for host-guest interaction:

- **Windowing**: Platform-agnostic window creation and management via SDL3.
- **Overlays**: A robust ImGui-based system for debugging, logging, and settings.
- **Graphics**: High-performance presentation using Vulkan and D3D12 backends with FidelityFX support.
- **Configuration**: A unified CVAR system for managing windowing, graphics, and input settings.

For keybind implementation details and CVAR integration, see [Keybind System & CVARs](#7.1).  
For overlay dialog implementations and ImGui usage patterns, see [ImGui Overlays](#7.2).

**Sources:** [src/ui/windowed_app_context_sdl.cpp](), [src/ui/window.cpp](), [src/ui/vulkan/vulkan_presenter.cpp](), [include/rex/ui/surface.h]()

---

