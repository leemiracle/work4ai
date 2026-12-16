<!-- source: DeepWiki mcp.deepwiki.com · repo libretro/RetroArch · page 8 Platform-Specific Implementations · fetched 2026-11-12 -->

# Platform-Specific Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Makefile.ps2
- audio/drivers/ps2_audio.c
- audio/drivers/tinyalsa.c
- frontend/drivers/platform_ctr.c
- frontend/drivers/platform_darwin.m
- frontend/drivers/platform_gx.c
- frontend/drivers/platform_orbis.c
- frontend/drivers/platform_ps2.c
- frontend/drivers/platform_ps3.c
- frontend/drivers/platform_psp.c
- frontend/drivers/platform_qnx.c
- frontend/drivers/platform_switch.c
- frontend/drivers/platform_unix.c
- frontend/drivers/platform_unix.h
- frontend/drivers/platform_uwp.c
- frontend/drivers/platform_wiiu.c
- frontend/drivers/platform_win32.c
- frontend/drivers/platform_xdk.c
- frontend/frontend_driver.c
- frontend/frontend_driver.h
- gfx/display_servers/dispserv_android.c
- gfx/drivers/ps2_gfx.c
- gfx/drivers_context/android_vk_ctx.c
- pkg/android/phoenix-common/src/com/retroarch/browser/preferences/util/UserPreferences.java
- pkg/android/phoenix-common/src/com/retroarch/browser/retroactivity/RetroActivityCommon.java
- pkg/android/phoenix-jelly-bean/src/com/retroarch/browser/debug/CoreSideloadActivity.java
- pkg/android/phoenix-jelly-bean/src/com/retroarch/browser/retroactivity/RetroActivityFuture.java
- pkg/android/phoenix-legacy/src/com/retroarch/browser/debug/CoreSideloadActivity.java
- pkg/android/phoenix/src/com/retroarch/browser/debug/CoreSideloadActivity.java
- pkg/android/phoenix/src/com/retroarch/browser/retroactivity/RetroActivityFuture.java

</details>



This document provides an overview of RetroArch's platform-specific implementation architecture. It explains how RetroArch adapts to different operating systems, consoles, and hardware platforms while maintaining a consistent core experience. For information about the driver architecture itself, see [Driver Architecture](#4).

## Platform Architecture Overview

RetroArch supports a wide range of platforms through a modular architecture that separates core functionality from platform-specific implementations. This is primarily achieved through the `frontend_ctx_driver_t` interface, which abstracts system-level operations.

```mermaid
flowchart TD
    subgraph "RetroArch Core"
        A["Main Application Logic"]
    end
    
    subgraph "Frontend Driver Layer [frontend_ctx_driver_t]"
        B["frontend_ctx_drivers[]"]
        B --> C1["Windows (platform_win32.c)"]
        B --> C2["Apple (platform_darwin.m)"]
        B --> C3["3DS (platform_ctr.c)"]
        B --> C4["PSP/Vita (platform_psp.c)"]
        B --> C5["Wii U (platform_wiiu.c)"]
        B --> C6["PS2 (platform_ps2.c)"]
        B --> C7["Unix/Linux (platform_unix.c)"]
    end
    
    subgraph "Platform Specific Assets"
        D["g_defaults.dirs"]
        D --> E1["Default Paths (saves, states)"]
        D --> E2["Core Locations"]
    end
    
    A --> B
    B --> D
```

Sources:
- [frontend/frontend_driver.h:34-83]()
- [frontend/frontend_driver.c:79-136]()
- [frontend/drivers/platform_win32.c:1-60]()
- [frontend/drivers/platform_darwin.m:1-87]()

## Frontend Driver System

The frontend driver is the core abstraction layer that handles platform-specific initialization, environment setup, and system-level operations. Each supported platform implements a `frontend_ctx_driver_t` that conforms to the common interface.

```mermaid
classDiagram
    class frontend_ctx_driver_t {
        +init(void *data)
        +deinit(void *data)
        +environment_get(int *argc, char *argv[])
        +get_os(char *s, size_t len)
        +get_architecture()
        +get_powerstate()
        +parse_drive_list(void *data, bool load_content)
        +get_cpu_model_name()
    }

    class platform_implementations {
        +frontend_ctx_win32
        +frontend_ctx_darwin
        +frontend_ctx_ctr
        +frontend_ctx_ps2
        +frontend_ctx_unix
    }

    frontend_ctx_driver_t <|-- platform_implementations
```

### Frontend Driver Responsibilities

The frontend driver handles platform-specific operations such as:

1.  **Environment setup**: Setting up `g_defaults` paths for saves, system data, and configurations.
2.  **OS information**: Providing details via `get_os` and `get_architecture`.
3.  **Power state management**: Handling battery status and power saving modes.
4.  **Process control**: Managing process spawning and forking for core switching.
5.  **Path handling**: Parsing drive lists for the file browser.

Sources:
- [frontend/frontend_driver.h:41-77]()
- [frontend/drivers/platform_win32.c:451-484]()
- [frontend/drivers/platform_unix.c:1745-1774]()
- [frontend/drivers/platform_ps2.c:60-116]()

## Platform-Specific Implementations

### Apple Platforms (macOS, iOS, tvOS)
Apple platforms use Objective-C (`.m`) to interface with Cocoa and CocoaTouch. The driver handles differences between macOS (AppKit) and iOS (UIKit), such as directory structures (Documents vs. Application Support).

For details, see [Apple Platforms (macOS, iOS, tvOS)](#8.1).

Sources:
- [frontend/drivers/platform_darwin.m:153-169]()
- [frontend/drivers/platform_darwin.m:41-55]()

### Windows Platform
The Windows implementation handles version detection from legacy Windows to Windows 11 and manages features like DWM (Desktop Window Manager) composition and SAPI/NVDA for accessibility.

Sources:
- [frontend/drivers/platform_win32.c:275-375]()
- [frontend/drivers/platform_win32.c:111-116]()

### Unix and Android
The Unix driver covers Linux, BSD, and Android. On Android, it interfaces with the `android_app` state [frontend/drivers/platform_unix.c:126-127]() and handles specific storage permissions [frontend/drivers/platform_unix.c:125]() and sustained performance modes [frontend/drivers/platform_unix.c:97]().

Sources:
- [frontend/drivers/platform_unix.c:105-130]()
- [frontend/drivers/platform_unix.c:214-253]()

### Console Platforms (Nintendo, PlayStation)
Console drivers are highly specialized to handle restricted environments:
*   **3DS (CTR)**: Manages dual-screen framebuffers and homebrew (.3dsx) vs. CIA execution [frontend/drivers/platform_ctr.c:68-74]().
*   **Switch (libnx)**: Implements CPU overclocking profiles and applet hook callbacks for focus management [frontend/drivers/platform_switch.c:118-184]().
*   **PS2**: Handles Input/Output Processor (IOP) resets [frontend/drivers/platform_ps2.c:118-130]() and specific HDD partition mounting via `getMountInfo` [frontend/drivers/platform_ps2.c:141-173]().
*   **Wii U**: Configures default directories relative to the SD card path [frontend/drivers/platform_wiiu.c:66]() and manages environment settings via `frontend_wiiu_get_env_settings` [frontend/drivers/platform_wiiu.c:103]().

## Graphics Context by Platform

Each platform requires a specific graphics context implementation (`gfx_ctx_driver_t`) to interface with the underlying hardware (e.g., WGL for Windows, Cocoa GL for macOS, EGL for Android). For the PS2, this involves direct `gsKit` integration [gfx/drivers/ps2_gfx.c:22-25]().

For details, see [Graphics Context by Platform](#8.2).

Sources:
- [gfx/drivers_context/wgl_ctx.c:1-50]()
- [gfx/drivers/ps2_gfx.c:114-125]()

## Build Configuration by Platform

RetroArch uses a modular build system where platform-specific Makefiles define `HAVE_` macros to enable or disable features based on platform capabilities.

For details, see [Build Configuration by Platform](#8.3).

| Platform | Makefile | Key Defines |
| :--- | :--- | :--- |
| Wii U | `Makefile.wiiu` | `WIIU`, `__WUT__`, `HAVE_GX2` |
| Emscripten | `Makefile.emscripten` | `EMSCRIPTEN`, `HAVE_RWEBAUDIO` |
| PS2 | `Makefile.ps2` | `PS2`, `HAVE_GSKIT`, `HAVE_RGUI` [Makefile.ps2:40-61]() |
| Vita | `Makefile.vita` | `VITA`, `HAVE_VITAGLES` |

Sources:
- [Makefile.wiiu:188-191]()
- [Makefile.ps2:1-80]()
- [frontend/frontend_driver.c:178-221]()

## Summary

RetroArch's platform-specific implementations provide a comprehensive abstraction layer that enables consistent functionality across a wide range of platforms while leveraging platform-specific features and optimizations. The modular architecture separates core functionality from platform-specific code, allowing RetroArch to be ported to new platforms by implementing the required interfaces.

---

