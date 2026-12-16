<!-- source: DeepWiki mcp.deepwiki.com · repo libsdl-org/SDL · extra page Wayland Input Seat Architecture · fetched 2026-11-12 -->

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

