<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/DirectXTK · extra page GamePad Input · fetched 2026-11-12 -->

# GamePad Input

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Inc/GamePad.h
- Inc/Keyboard.h
- Inc/Mouse.h
- Src/GamePad.cpp
- Src/Keyboard.cpp
- Src/Mouse.cpp
- Src/pch.h

</details>



The GamePad Input system provides a unified interface for accessing Xbox-compatible controller input across multiple Windows platforms and APIs. This system abstracts the underlying platform differences (XInput, GameInput, Windows.Gaming.Input, Xbox XDK) and presents a consistent API for reading controller state, capabilities, and managing vibration.

For keyboard input handling, see [Keyboard Input](#2.1.2). For mouse input handling, see [Mouse Input](#2.1.3).

## Architecture Overview

The GamePad system uses conditional compilation to select the appropriate underlying input API based on the target platform and available APIs. The implementation automatically chooses the best available API at compile time.

### Platform API Selection

```mermaid
flowchart TD
    Start["Platform Detection"] --> GameFamily{"WINAPI_FAMILY == WINAPI_FAMILY_GAMES"}
    Start --> GamingDesktop{"_GAMING_DESKTOP && _GRDK_EDITION >= 220600"}
    Start --> Win10{"_WIN32_WINNT >= 0x0A00 && !_GAMING_DESKTOP"}
    Start --> XboxOne{"_XBOX_ONE"}
    
    GameFamily -->|Yes| GameInput["GameInput API<br/>Modern Xbox/PC"]
    GamingDesktop -->|Yes| GameInput
    Win10 -->|Yes| WGI["Windows.Gaming.Input<br/>Windows 10+"]
    XboxOne -->|Yes| XboxXDK["Windows::Xbox::Input<br/>Xbox One XDK"]
    
    GameFamily -->|No| CheckOthers["Check Other Conditions"]
    GamingDesktop -->|No| CheckOthers
    Win10 -->|No| XInput["XInput API<br/>Legacy Win32"]
    XboxOne -->|No| XInput
    CheckOthers --> XInput
```

**Sources:** [Inc/GamePad.h:13-27](), [Src/GamePad.cpp:84-133]()

### Core Class Structure

```mermaid
classDiagram
    class GamePad {
        +GetState(player, deadZoneMode) State
        +GetCapabilities(player) Capabilities
        +SetVibration(player, motors) bool
        +Suspend() void
        +Resume() void
        +RegisterEvents() void
        +GetDevice(player) IGameInputDevice*
        -pImpl unique_ptr~Impl~
    }
    
    class State {
        +connected bool
        +packet uint64_t
        +buttons Buttons
        +dpad DPad
        +thumbSticks ThumbSticks
        +triggers Triggers
        +IsAPressed() bool
        +IsConnected() bool
    }
    
    class Buttons {
        +a bool
        +b bool
        +x bool
        +y bool
        +leftShoulder bool
        +rightShoulder bool
        +leftStick bool
        +rightStick bool
        +back/view bool
        +start/menu bool
    }
    
    class ButtonStateTracker {
        +Update(state) void
        +Reset() void
        +GetLastState() State
        -lastState State
    }
    
    class Capabilities {
        +connected bool
        +gamepadType Type
        +id platform_specific
        +vid uint16_t
        +pid uint16_t
    }
    
    GamePad --> State
    GamePad --> Capabilities
    State --> Buttons
    State --> DPad
    State --> ThumbSticks
    State --> Triggers
```

**Sources:** [Inc/GamePad.h:84-355](), [Src/GamePad.cpp:95-418]()

## Core API

### Singleton Access

The GamePad class follows the singleton pattern and is accessed through the static `Get()` method:

```cpp
GamePad& gamePad = GamePad::Get();
```

### Player Management

The system supports multiple controllers with platform-dependent limits:

| Platform | Max Controllers | Constant |
|----------|----------------|----------|
| XInput | 4 | `MAX_PLAYER_COUNT = 4` |
| GameInput, WGI, Xbox XDK | 8 | `MAX_PLAYER_COUNT = 8` |

Special player index values:
- `c_MostRecent = -1`: Access the most recently active controller
- `c_MergedInput = -2`: GameInput only, merges input from all controllers

**Sources:** [Inc/GamePad.h:97-107](), [Src/GamePad.cpp:178-191]()

### State Retrieval

```cpp
auto state = gamePad.GetState(player, deadZoneMode);
if (state.connected) {
    // Process controller input
    if (state.buttons.a) { /* A button pressed */ }
    float leftX = state.thumbSticks.leftX;  // -1.0 to 1.0
    float rightTrigger = state.triggers.right;  // 0.0 to 1.0
}
```

### Dead Zone Processing

The system provides three dead zone modes for analog stick input:

| Mode | Description |
|------|-------------|
| `DEAD_ZONE_INDEPENDENT_AXES` | Process X and Y axes independently |
| `DEAD_ZONE_CIRCULAR` | Use circular dead zone calculation |
| `DEAD_ZONE_NONE` | No dead zone processing |

The default Xbox One controller dead zone is `0.24f` as defined in `c_XboxOneThumbDeadZone`.

**Sources:** [Inc/GamePad.h:109-114](), [Src/GamePad.cpp:22-80]()

## Platform-Specific Implementations

### GameInput Implementation

Used on modern Xbox and PC platforms with GameInput service:

```mermaid
flowchart LR
    subgraph "GameInput Layer"
        GI["IGameInput Interface"]
        Device["IGameInputDevice"]
        Reading["IGameInputReading"]
        Callback["OnGameInputDevice"]
    end
    
    subgraph "GamePad::Impl"
        Token["mDeviceToken"]
        Devices["mInputDevices[MAX_PLAYER_COUNT]"]
        Recent["mMostRecentGamepad"]
    end
    
    GI --> Device
    Device --> Reading
    Reading --> State["GameInputGamepadState"]
    Callback --> Devices
    Token --> Callback
    Devices --> Recent
```

Key features:
- Automatic device enumeration and hotplug support
- Supports trigger vibration (impulse triggers)
- Uses `GameInputGamepadState` for raw input data
- Connection status tracked via device callbacks

**Sources:** [Src/GamePad.cpp:85-432]()

### Windows.Gaming.Input Implementation

Used on Windows 10+ UWP and desktop applications:

```mermaid
flowchart LR
    subgraph "WinRT Layer"
        Statics["IGamepadStatics"]
        WGIPad["IGamepad"]
        Events["GamepadAdded/Removed Events"]
        Controller["IGameController"]
    end
    
    subgraph "GamePad::Impl"
        Pads["mGamePad[MAX_PLAYER_COUNT]"]
        Tokens["mAddedToken/mRemovedToken"]
        Changed["mChanged Event"]
    end
    
    Statics --> WGIPad
    WGIPad --> Controller
    Events --> Tokens
    Tokens --> Changed
    Changed --> Pads
```

Key features:
- Event-driven device management
- User association support for multi-user scenarios
- Hardware vendor/product ID detection (Windows 10 Creators Update+)
- Integration with Windows user accounts

**Sources:** [Src/GamePad.cpp:434-858]()

### XInput Implementation

Traditional Win32 implementation using XInput API:

```mermaid
flowchart LR
    subgraph "XInput API"
        GetState["XInputGetState"]
        SetState["XInputSetState"]
        GetCaps["XInputGetCapabilities"]
    end
    
    subgraph "GamePad::Impl"
        Connected["mConnected[MAX_PLAYER_COUNT]"]
        LastPacket["mLastPacket[MAX_PLAYER_COUNT]"]
    end
    
    GetState --> Connected
    GetState --> LastPacket
    SetState --> Vibration["Vibration Control"]
    GetCaps --> Capabilities["Device Capabilities"]
```

Key features:
- Polling-based input (no automatic device detection)
- 4 controller maximum
- Basic vibration support (no trigger impulse)
- Packet-based change detection

**Sources:** [Src/GamePad.cpp:1291-1510]()

## Connection Management and Events

### Device Connection Tracking

Each implementation handles device connection differently:

```mermaid
stateDiagram-v2
    [*] --> Disconnected
    Disconnected --> Connected: Device plugged in
    Connected --> Disconnected: Device unplugged
    Connected --> Connected: Input received
    
    state Connected {
        [*] --> Reading
        Reading --> Processing: Valid packet
        Processing --> Reading: Next frame
        Processing --> MostRecent: Set as recent
    }
```

### Event Registration

For applications that need immediate notification of controller changes:

```cpp
// GameInput
HANDLE ctrlChanged = CreateEvent(nullptr, FALSE, FALSE, nullptr);
gamePad.RegisterEvents(ctrlChanged);

// Windows.Gaming.Input
HANDLE ctrlChanged = CreateEvent(nullptr, FALSE, FALSE, nullptr);
HANDLE userChanged = CreateEvent(nullptr, FALSE, FALSE, nullptr);
gamePad.RegisterEvents(ctrlChanged, userChanged);
```

**Sources:** [Src/GamePad.cpp:422-425](), [Src/GamePad.cpp:853-857]()

## Vibration and Haptic Feedback

The system supports controller vibration with platform-dependent capabilities:

| Platform | Left Motor | Right Motor | Left Trigger | Right Trigger |
|----------|------------|-------------|--------------|---------------|
| GameInput | ✓ | ✓ | ✓ | ✓ |
| WGI | ✓ | ✓ | ✓ | ✓ |
| XInput | ✓ | ✓ | ✗ | ✗ |
| Xbox XDK | ✓ | ✓ | ✓ | ✓ |

```cpp
// Set vibration (values 0.0 to 1.0)
bool success = gamePad.SetVibration(player, 
    0.5f,  // left motor
    0.3f,  // right motor  
    0.1f,  // left trigger (if supported)
    0.1f   // right trigger (if supported)
);
```

**Sources:** [Src/GamePad.cpp:271-295](), [Src/GamePad.cpp:662-686]()

## State Tracking and Input Handling

### Button State Tracking

The `ButtonStateTracker` class provides frame-to-frame button state change detection:

```cpp
GamePad::ButtonStateTracker tracker;

// Each frame:
auto state = gamePad.GetState(0);
tracker.Update(state);

// Check for button press events
if (tracker.a == GamePad::ButtonStateTracker::PRESSED) {
    // A button was just pressed this frame
}
```

The tracker supports four button states:
- `UP`: Button is not pressed
- `HELD`: Button is currently pressed and was pressed last frame
- `RELEASED`: Button was just released this frame
- `PRESSED`: Button was just pressed this frame

**Sources:** [Inc/GamePad.h:241-310](), [Src/GamePad.cpp:1567-1652]()

### Suspend and Resume Operations

For application lifecycle management:

```cpp
// On application suspend
gamePad.Suspend();  // Stops all vibration

// On application resume  
gamePad.Resume();   // Re-validates device connections
```

**Sources:** [Src/GamePad.cpp:297-322](), [Src/GamePad.cpp:688-700]()

---

