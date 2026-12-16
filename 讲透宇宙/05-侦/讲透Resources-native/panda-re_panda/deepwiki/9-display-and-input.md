<!-- source: DeepWiki mcp.deepwiki.com · repo panda-re/panda · page 9 Display and Input · fetched 2026-11-16 -->

# Display and Input

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backends/baum.c](backends/baum.c)
- [backends/msmouse.c](backends/msmouse.c)
- [backends/testdev.c](backends/testdev.c)
- [hw/bt/hci-csr.c](hw/bt/hci-csr.c)
- [include/sysemu/char.h](include/sysemu/char.h)
- [include/ui/console.h](include/ui/console.h)
- [spice-qemu-char.c](spice-qemu-char.c)
- [ui/cocoa.m](ui/cocoa.m)
- [ui/console.c](ui/console.c)
- [ui/curses.c](ui/curses.c)
- [ui/curses_keys.h](ui/curses_keys.h)
- [ui/gtk.c](ui/gtk.c)
- [ui/sdl.c](ui/sdl.c)
- [ui/x_keymap.h](ui/x_keymap.h)

</details>



This page documents the display and input subsystems in PANDA/QEMU, which handle graphical output rendering and user input processing. These components create the interface between the emulated system and the host user, facilitating visual output from the guest and enabling user interaction via keyboard, mouse, and other input methods.

For information about record and replay of these interactions, see [PANDA Extensions](#11).

## Architecture Overview

The display and input architecture in PANDA/QEMU follows a modular design with clearly separated components for display management, rendering, and input handling.

```mermaid
graph TD
    subgraph "Guest System"
        GuestOS["Guest OS"]
        GfxHardware["Emulated Graphics Hardware"]
        InputDevices["Emulated Input Devices"]
    end

    subgraph "QEMU/PANDA Core"
        DisplayState["DisplayState<br/>(Central Manager)"]
        QemuConsole["QemuConsole<br/>(Console Instances)"]
        DisplaySurface["DisplaySurface<br/>(Rendering Surface)"]
        InputHandler["Input Event System"]
    end

    subgraph "UI Backends"
        DCL["DisplayChangeListener<br/>(UI Backend Interface)"]
        GTK["GTK UI"]
        SDL["SDL UI"]
        Cocoa["Cocoa UI (macOS)"]
        Curses["Curses UI (text)"]
        VNC["VNC Server"]
    end

    GuestOS --> GfxHardware
    GuestOS --> InputDevices
    
    GfxHardware --> QemuConsole
    InputDevices <-- InputHandler
    
    DisplayState --> QemuConsole
    QemuConsole --> DisplaySurface
    
    DisplayState --> DCL
    
    DCL --> GTK
    DCL --> SDL
    DCL --> Cocoa
    DCL --> Curses
    DCL --> VNC
    
    GTK --> InputHandler
    SDL --> InputHandler
    Cocoa --> InputHandler
    Curses --> InputHandler
    VNC --> InputHandler
```

Sources:
- [ui/console.h:168-177]()
- [ui/console.c:117-166]()
- [ui/gtk.c:130-183]()

## Display Subsystem

The display subsystem is responsible for rendering the visual output of the emulated system to the host. It consists of several key components:

### DisplayState

The `DisplayState` is the central manager of the display subsystem. It maintains a list of display change listeners and handles display refreshing.

```c
struct DisplayState {
    QEMUTimer *gui_timer;
    uint64_t last_update;
    uint64_t update_interval;
    bool refreshing;
    bool have_gfx;
    bool have_text;
    QLIST_HEAD(, DisplayChangeListener) listeners;
};
```

The DisplayState manages refresh timers and coordinates updates across all consoles.

### QemuConsole

A `QemuConsole` represents a single display output from the emulated system. QEMU supports multiple console types:

- `GRAPHIC_CONSOLE`: For graphical output (framebuffer)
- `TEXT_CONSOLE`: For text-based consoles
- `TEXT_CONSOLE_FIXED_SIZE`: For text consoles with fixed dimensions

Each console has its own display surface and can be connected to a specific device (like a video card) in the emulated system.

### DisplaySurface

The `DisplaySurface` is the actual drawing surface where graphics are rendered. It wraps a pixman image, which handles the pixel data and format conversions.

```c
struct DisplaySurface {
    pixman_format_code_t format;
    pixman_image_t *image;
    uint8_t flags;
    /* Additional OpenGL-related fields may be present */
};
```

### Update Flow

The display update process follows a specific flow from guest graphics changes to host display:

```mermaid
sequenceDiagram
    participant GuestHW as "Guest Graphics Hardware"
    participant Console as "QemuConsole"
    participant Surface as "DisplaySurface"
    participant DCL as "DisplayChangeListener"
    participant UI as "UI Backend"
    
    GuestHW->>Console: graphic_hw_update()
    Console->>Surface: Update surface data
    Console->>DCL: dpy_gfx_update(x,y,w,h)
    DCL->>UI: Backend-specific rendering
    UI->>UI: Render to host window
```

Sources:
- [ui/console.c:257-265]()
- [ui/console.c:442-494]()
- [ui/console.h:126-144]()

## DisplayChangeListener Interface

The `DisplayChangeListener` (DCL) is the key interface that connects the QEMU core display system to various UI backends. Each backend (GTK, SDL, Cocoa, etc.) implements this interface to handle display updates.

```c
struct DisplayChangeListenerOps {
    const char *dpy_name;

    void (*dpy_refresh)(DisplayChangeListener *dcl);
    void (*dpy_gfx_update)(DisplayChangeListener *dcl, int x, int y, int w, int h);
    void (*dpy_gfx_switch)(DisplayChangeListener *dcl, DisplaySurface *new_surface);
    bool (*dpy_gfx_check_format)(DisplayChangeListener *dcl, pixman_format_code_t format);

    /* Text console support */
    void (*dpy_text_cursor)(DisplayChangeListener *dcl, int x, int y);
    void (*dpy_text_resize)(DisplayChangeListener *dcl, int w, int h);
    void (*dpy_text_update)(DisplayChangeListener *dcl, int x, int y, int w, int h);

    /* Mouse handling */
    void (*dpy_mouse_set)(DisplayChangeListener *dcl, int x, int y, int on);
    void (*dpy_cursor_define)(DisplayChangeListener *dcl, QEMUCursor *cursor);

    /* Optional OpenGL support */
    /* ... OpenGL-related functions ... */
};
```

This interface handles:
- Graphics updates and surface switching
- Text console rendering and cursor positioning
- Mouse cursor display and positioning
- Optional OpenGL acceleration for rendering

Sources:
- [ui/console.h:183-226]()
- [ui/gtk.c:642-650]()
- [ui/sdl.c:75-100]()

## Input Subsystem

The input subsystem handles keyboard, mouse, and other input devices, translating host input events into a format the guest can understand.

### Input Event Flow

```mermaid
flowchart LR
    subgraph "Host System"
        HostEvent["Host Input Event"]
    end
    
    subgraph "UI Backend"
        EventCapture["Event Capture<br/>(GTK/SDL/Cocoa)"]
        KeyMapping["Key Mapping"]
    end
    
    subgraph "QEMU Core"
        InputQueue["Input Event Queue"]
        EventProcessing["Event Processing"]
    end
    
    subgraph "Guest System"
        GuestDevice["Guest Input Device"]
        GuestOS["Guest OS"]
    end
    
    HostEvent --> EventCapture
    EventCapture --> KeyMapping
    KeyMapping --> InputQueue
    InputQueue --> EventProcessing
    EventProcessing --> GuestDevice
    GuestDevice --> GuestOS
```

### Keyboard Input Handling

Keyboard input is processed in several stages:

1. The UI backend (GTK, SDL, etc.) captures native key events
2. These are mapped to QEMU key codes using backend-specific mapping tables
3. QEMU key codes are translated to guest-specific key codes
4. Events are queued and sent to the appropriate guest device

Each UI backend has its own key mapping implementation:
- GTK uses a mapping function in `gtk.c`
- SDL implements mapping in `sdl.c`
- Cocoa defines a mapping table in `cocoa.m`
- Curses provides text-mode mapping in `curses_keys.h`

Sources:
- [ui/gtk.c:1102-1157]()
- [ui/sdl.c:312-359]()
- [ui/cocoa.m:79-211]()

### Mouse Input Handling

Mouse input handling depends on whether the guest expects absolute coordinates (like touchscreens) or relative movements:

- **Absolute mode**: Cursor positions are mapped directly to guest coordinates
- **Relative mode**: Mouse movements are translated to relative deltas

The system also supports pointer grabbing (capturing the mouse within the QEMU window) for relative mode.

#### Pointer Grabbing

Pointer grabbing is essential for relative mouse mode, as it allows capturing mouse movements even when the cursor would otherwise leave the window.

```mermaid
stateDiagram-v2
    [*] --> Ungrabbed
    Ungrabbed --> Grabbed: User clicks in window<br/>or explicit grab request
    Grabbed --> Ungrabbed: User presses<br/>host key combination
    
    state Grabbed {
        [*] --> RelativeMode
        [*] --> AbsoluteMode
        RelativeMode: Mouse movements sent as deltas
        AbsoluteMode: Mouse positions mapped to coordinates
    }
```

Each UI backend implements its own pointer grabbing mechanism:
- GTK: `gd_grab_pointer` and `gd_ungrab_pointer`
- SDL: `sdl_grab_start` and `sdl_grab_end`
- Cocoa: `grabMouse` and `ungrabMouse`

Sources:
- [ui/gtk.c:194-197]()
- [ui/gtk.c:877-985]()
- [ui/sdl.c:417-454]()
- [ui/cocoa.m:251-269]()

## UI Backends

PANDA/QEMU supports multiple UI backends, each providing a different user experience:

### GTK Backend

GTK provides a full-featured graphical interface with:
- Menu bar with VM controls
- Support for multiple tabs/windows
- Clipboard integration
- Scaling and zoom options
- Fullscreen mode

The GTK backend implements the DisplayChangeListener interface with functions like `gd_update`, `gd_refresh`, and `gd_mouse_set`.

### SDL Backend

SDL offers a lighter-weight alternative focused on performance:
- Direct hardware acceleration
- Fullscreen support
- Simple interface without many GUI elements
- Cross-platform compatibility

### Cocoa Backend (macOS)

The Cocoa backend provides native macOS integration:
- Native macOS look and feel
- macOS-specific keyboard handling
- Retina display support
- Native window management

### Curses Backend

Curses offers a text-based interface for terminal environments:
- Works in terminal-only environments
- Text-based display with limited graphics capabilities
- Keyboard-focused interface
- Low bandwidth requirements

### VNC Backend

QEMU can also export displays via VNC:
- Remote access to VM displays
- Password protection
- Multiple client connections
- Works headlessly (without a local display)

Sources:
- [ui/gtk.c]()
- [ui/sdl.c]()
- [ui/cocoa.m]()
- [ui/curses.c]()

## Display Console Management

QEMU can manage multiple consoles for different display outputs from the guest:

```mermaid
classDiagram
    class DisplayState {
        +QEMUTimer* gui_timer
        +QLIST_HEAD listeners
        +refresh()
        +update()
    }
    
    class QemuConsole {
        +int index
        +console_type_t type
        +DisplaySurface* surface
        +GraphicHwOps* hw_ops
        +update()
        +resize()
    }
    
    class DisplayChangeListener {
        +DisplayChangeListenerOps* ops
        +DisplayState* ds
        +QemuConsole* con
    }
    
    DisplayState "1" --> "*" QemuConsole: manages
    DisplayState "1" --> "*" DisplayChangeListener: notifies
    DisplayChangeListener "*" --> "1" QemuConsole: monitors
```

Key functions for console management:
- `qemu_console_lookup_by_index`: Find a console by its index
- `console_select`: Switch the active console
- `graphic_hw_update`: Trigger a display update
- `dpy_gfx_update`: Update a specific region of the display

Sources:
- [ui/console.c:181-191]()
- [ui/console.h:386-410]()

## Programmatic Interface

The display and input subsystems provide APIs for programmatic interaction:

### Display API

| Function | Purpose |
|----------|---------|
| `qemu_console_lookup_by_index` | Get a console by its index |
| `graphic_hw_update` | Update the display for a console |
| `graphic_hw_invalidate` | Mark the entire console as needing redraw |
| `dpy_gfx_update` | Update a specific region of the display |

### Input API

| Function | Purpose |
|----------|---------|
| `qemu_input_event_send_key_qcode` | Send a key event using QEMU key code |
| `qemu_input_queue_btn` | Queue a mouse button event |
| `qemu_input_queue_abs` | Queue an absolute mouse position event |
| `qemu_input_queue_rel` | Queue a relative mouse movement event |
| `qemu_input_event_sync` | Process all queued input events |

Sources:
- [ui/console.h:381-410]()
- [ui/input.h]()

## Special Character Devices

Special character devices provide additional input/output capabilities:

### Braille Device

The Baum Braille device allows connecting QEMU to braille displays using the BrlAPI:
- Provides accessibility for visually impaired users
- Translates screen content to braille cells
- Handles specialized braille input

### Microsoft Serial Mouse

The Microsoft Serial Mouse emulation allows guest systems to interact with a virtual serial mouse:
- Emulates a Microsoft serial mouse protocol device
- Translates host mouse input to the serial protocol
- Useful for older operating systems without modern mouse support

Sources:
- [backends/baum.c]()
- [backends/msmouse.c]()

## Conclusion

The display and input subsystems in PANDA/QEMU provide a flexible and extensible architecture for interaction with emulated systems. The modular design allows for multiple UI backends, each catering to different use cases and platforms.

These subsystems are critical for both normal QEMU usage and for PANDA's dynamic analysis capabilities, as they provide the primary interface for users to interact with and observe the behavior of emulated systems.

---

