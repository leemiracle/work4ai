<!-- source: DeepWiki mcp.deepwiki.com · repo libsdl-org/SDL · page 5 Input Systems · fetched 2026-11-12 -->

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

