<!-- source: DeepWiki mcp.deepwiki.com · repo libsdl-org/SDL · extra page Wayland Window Management and Protocols · fetched 2026-11-12 -->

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

