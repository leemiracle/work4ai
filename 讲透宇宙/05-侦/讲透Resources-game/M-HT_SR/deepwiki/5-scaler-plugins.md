<!-- source: DeepWiki mcp.deepwiki.com · repo M-HT/SR · page 5 Scaler Plugins · fetched 2026-11-16 -->

# Scaler Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SR/SConstruct](SR/SConstruct)
- [SRW/SConstruct](SRW/SConstruct)
- [SRW/container_helpers.cpp](SRW/container_helpers.cpp)
- [scaler-plugins/komp-arm.sh](scaler-plugins/komp-arm.sh)
- [scaler-plugins/komp-x64-windows-MSVC.cmd](scaler-plugins/komp-x64-windows-MSVC.cmd)
- [scaler-plugins/komp-x64-windows.cmd](scaler-plugins/komp-x64-windows.cmd)
- [scaler-plugins/komp-x64.sh](scaler-plugins/komp-x64.sh)
- [scaler-plugins/komp-x86-windows-MSVC.cmd](scaler-plugins/komp-x86-windows-MSVC.cmd)
- [scaler-plugins/komp-x86-windows.cmd](scaler-plugins/komp-x86-windows.cmd)
- [scaler-plugins/komp-x86.sh](scaler-plugins/komp-x86.sh)
- [scaler-plugins/scaler-hqx.c](scaler-plugins/scaler-hqx.c)
- [scaler-plugins/scaler-xbrz.cpp](scaler-plugins/scaler-xbrz.cpp)
- [scaler-plugins/xbrz/Changelog.txt](scaler-plugins/xbrz/Changelog.txt)
- [scaler-plugins/xbrz/xbrz.cpp](scaler-plugins/xbrz/xbrz.cpp)
- [scaler-plugins/xbrz/xbrz.h](scaler-plugins/xbrz/xbrz.h)
- [scaler-plugins/xbrz/xbrz_config.h](scaler-plugins/xbrz/xbrz_config.h)
- [scaler-plugins/xbrz/xbrz_tools.h](scaler-plugins/xbrz/xbrz_tools.h)

</details>



The Scaler Plugin system provides a modular interface for visual enhancement in recompiled DOS games. These plugins allow the runtime to upscale low-resolution game frames (typically 320x200 or 640x480) using sophisticated edge-detection and interpolation algorithms before they are presented via SDL2.

## Plugin Interface

All scaler plugins must implement the interface defined in `scaler-plugins.h`. This C-based interface allows the game runtime to dynamically load plugins as shared libraries (`.dll` or `.so`) and invoke them without knowing the underlying algorithm details.

### The `scaler_plugin_functions` Structure
The primary handshake between the game and the plugin occurs via the `initialize_scaler_plugin` entry point, which populates a structure of function pointers.

| Function Pointer | Description |
| :--- | :--- |
| `scale` | The core routine that performs the upscaling of a source buffer to a destination buffer. |
| `get_maximum_scale_factor` | Returns the highest multiplier supported by the plugin (e.g., 4 for hqx, 6 for xBRZ). |
| `shutdown_plugin` | Cleans up any allocated resources or threads before the plugin is unloaded. |

### System Architecture Diagram
The following diagram illustrates the relationship between the Game Runtime, the Plugin Wrapper, and the specialized Scaling Engines.

**Scaler System Architecture**
```mermaid
graph TD
    subgraph "Game Runtime Space"
        A["Game_FrameBuffer"] -- "Invokes" --> B["scaler_plugin_functions"]
    end

    subgraph "Plugin Library (DLL/SO)"
        B -- "points to" --> C["initialize_scaler_plugin"]
        C -- "wraps" --> D["scale()"]
        
        subgraph "Scaling Engines"
            D -- "calls" --> E["hqx Engine (C/ASM)"]
            D -- "calls" --> F["xBRZ Engine (C++)"]
        end
    end

    style A stroke-width:2px
    style B stroke-dasharray: 5 5
```
**Sources:** [scaler-plugins/scaler-xbrz.cpp:52-68](), [scaler-plugins/scaler-xbrz.cpp:36-48]()

## Available Scalers

The project currently supports two major scaling algorithms, each optimized for different visual styles and performance profiles.

### hqx Scaler Plugin
The **hqx** (High Quality Magnification) plugin implements the hq2x, hq3x, and hq4x algorithms. It is highly optimized for performance, featuring platform-specific interpolation headers and a dedicated ARM NEON assembly path for handheld devices.

*   **Capabilities:** 2x, 3x, and 4x scaling.
*   **Implementation:** Written in C with assembly optimizations.
*   **Key Files:** `scaler-hqx.c`, `hqx-common.c`.
*   **For details, see [hqx Scaler Plugin](#5.1).**

### xBRZ Scaler Plugin
The **xBRZ** plugin is a "Scale by rules" filter that improves upon the xBR algorithm. It is designed to preserve small image features and supports much higher scaling factors than hqx.

*   **Capabilities:** 2x up to 6x scaling.
*   **Implementation:** Written in C++ with support for multi-threaded scaling via image slicing.
*   **Key Files:** `scaler-xbrz.cpp`, `xbrz/xbrz.cpp`, `xbrz/xbrz_config.h`.
*   **For details, see [xBRZ Scaler Plugin](#5.2).**

**Code-to-Entity Mapping**
```mermaid
classDiagram
    class scaler_plugin_functions {
        +scale_func scale
        +get_max_factor_func get_maximum_scale_factor
        +shutdown_func shutdown_plugin
    }
    class xbrz_engine {
        +xbrz::scale()
        +xbrz::SCALE_FACTOR_MAX
    }
    class hqx_engine {
        +hq2x_32()
        +hq3x_32()
        +hq4x_32()
    }
    scaler_plugin_functions ..> xbrz_engine : "wraps in scaler-xbrz.cpp"
    scaler_plugin_functions ..> hqx_engine : "wraps in scaler-hqx.c"
```
**Sources:** [scaler-plugins/scaler-xbrz.cpp:36-68](), [scaler-plugins/xbrz/xbrz.h:48-64]()

## Build and Deployment

Plugins are built separately from the main game executables using platform-specific scripts. These scripts handle the complexity of selecting the correct C++ standard (up to C++23 for xBRZ) and architecture-specific flags (SSE2 for x86/x64, NEON for ARM).

### Build Scripts
The project uses a variety of `komp-*` scripts to ensure compatibility across Windows, Linux, and macOS:
*   **Windows (MSVC):** `komp-x86-windows-MSVC.cmd`, `komp-x64-windows-MSVC.cmd` [scaler-plugins/komp-x86-windows-MSVC.cmd:1-34]()
*   **Windows (GCC/MinGW):** `komp-x86-windows.cmd`, `komp-x64-windows.cmd` [scaler-plugins/komp-x86-windows.cmd:1-40]()
*   **Linux/Unix:** `komp-x86.sh`, `komp-x64.sh`, `komp-arm.sh` [scaler-plugins/komp-arm.sh:1-41]()

### Runtime Configuration
The scaler is selected at runtime via the game's `.cfg` file under the `[Display]` section. The recompiled runtime loads the specified `.dll` or `.so` and initializes it before the main game loop starts.

**Sources:** [scaler-plugins/komp-x86-windows.cmd:12-35](), [scaler-plugins/komp-arm.sh:10-36]()

---

