<!-- source: DeepWiki mcp.deepwiki.com · repo N64Recomp/N64ModernRuntime · page 4 Graphics and Renderer Integration · fetched 2026-11-16 -->

# Graphics and Renderer Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ultramodern/include/ultramodern/config.hpp](ultramodern/include/ultramodern/config.hpp)
- [ultramodern/include/ultramodern/renderer_context.hpp](ultramodern/include/ultramodern/renderer_context.hpp)
- [ultramodern/src/renderer_context.cpp](ultramodern/src/renderer_context.cpp)

</details>



The `ultramodern` library provides a hardware-agnostic abstraction layer for N64 graphics, allowing the recompiled game to interface with modern renderers (such as RT64). Rather than implementing a specific graphics API, `ultramodern` defines a contract through the `RendererContext` interface and a set of configuration structures that the host application must satisfy.

## Renderer Abstraction Model

Integration is achieved through a factory pattern. The host application registers a `callbacks_t` struct containing a `create_render_context` function pointer [ultramodern/include/ultramodern/renderer_context.hpp:98-113](). When the runtime initializes, it invokes this callback to obtain a concrete implementation of the `RendererContext` class.

This abstraction handles:
*   **Display Lists**: Passing `OSTask` structures to the renderer via `send_dl` [ultramodern/include/ultramodern/renderer_context.hpp:86-86]().
*   **Frame Presentation**: Managing screen updates and "instant present" modes for reduced latency [ultramodern/include/ultramodern/renderer_context.hpp:85-88]().
*   **Platform Interop**: Providing cross-platform `WindowHandle` variants for Win32 (`HWND`), Linux/Android (`SDL_Window*`), and macOS (Apple view) [ultramodern/include/ultramodern/renderer_context.hpp:49-65]().

### Code Entity Mapping: Renderer Integration

The following diagram illustrates how the `ultramodern::renderer` namespace bridges the runtime logic to the external renderer implementation.

```mermaid
graph TD
    subgraph "ultramodern Namespace"
        RCX["RendererContext (Abstract Class)"]
        CB["callbacks_t (Struct)"]
        CRC["create_render_context()"]
        VRG["ViRegs (Struct)"]
    end

    subgraph "External Renderer (e.g., RT64)"
        IMPL["Concrete Renderer Implementation"]
    end

    CB -- "contains" --> CRC
    CRC -- "returns unique_ptr" --> RCX
    IMPL -- "inherits from" --> RCX
    RCX -- "accesses" --> VRG
    
    style RCX stroke-dasharray: 5 5
```
Sources: [ultramodern/include/ultramodern/renderer_context.hpp:29-121](), [ultramodern/src/renderer_context.cpp:9-21]()

For detailed information on the interface methods and window handle types, see [RendererContext Abstraction](#4.1).

## VI Register Mapping

To maintain compatibility with libultra's Video Interface (VI) management, `ultramodern` provides a `ViRegs` structure [ultramodern/include/ultramodern/renderer_context.hpp:31-46](). This structure maps directly to the hardware registers found on an N64, including:
*   `VI_STATUS_REG`: Control and status.
*   `VI_ORIGIN_REG`: Framebuffer address in RDRAM.
*   `VI_WIDTH_REG`: Line width.
*   `VI_X_SCALE_REG` / `VI_Y_SCALE_REG`: Hardware scaling factors.

The renderer implementation uses `get_vi_regs()` [ultramodern/include/ultramodern/renderer_context.hpp:47-47]() to synchronize its internal state with the game's requested video mode.

Sources: [ultramodern/include/ultramodern/renderer_context.hpp:31-47]()

## Graphics Configuration

Graphics settings are managed via the `GraphicsConfig` class [ultramodern/include/ultramodern/config.hpp:66-83](). This structure encapsulates all modern enhancements and engine settings, such as MSAA levels, aspect ratio overrides, and internal resolution scaling.

The runtime provides thread-safe access to these settings through:
1.  `get_graphics_config()`: Retrieves the current state [ultramodern/src/renderer_context.cpp:51-54]().
2.  `set_graphics_config()`: Updates the state and triggers a config action via `ultramodern::trigger_config_action()` to notify the internal VI and GFX threads [ultramodern/src/renderer_context.cpp:45-49]().

### Code Entity Mapping: Configuration Flow

This diagram shows how configuration flows from JSON serialization to the active `RendererContext`.

```mermaid
graph LR
    JSON["nlohmann::json"]
    GC["GraphicsConfig (Struct)"]
    SGC["set_graphics_config()"]
    TCA["trigger_config_action()"]
    RCX_UC["RendererContext::update_config()"]

    JSON -- "NLOHMANN_JSON_SERIALIZE_ENUM" --> GC
    GC -- "passed to" --> SGC
    SGC -- "invokes" --> TCA
    TCA -- "signals renderer" --> RCX_UC
```
Sources: [ultramodern/include/ultramodern/config.hpp:88-136](), [ultramodern/src/renderer_context.cpp:45-54](), [ultramodern/include/ultramodern/renderer_context.hpp:83-83]()

For a full list of configuration options and serialization details, see [Graphics Configuration](#4.2).

## Sub-Pages
*   [RendererContext Abstraction](#4.1) — Detailed breakdown of the interface, `SetupResult` codes, and `WindowHandle` implementation.
*   [Graphics Configuration](#4.2) — Reference for `GraphicsConfig` enums and JSON serialization logic.

---

