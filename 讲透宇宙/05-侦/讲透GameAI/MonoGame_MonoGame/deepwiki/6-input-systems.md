<!-- source: DeepWiki mcp.deepwiki.com · repo MonoGame/MonoGame · page 6 Input Systems · fetched 2026-11-12 -->

# Input Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- MonoGame.Framework/Input/GamePadButtons.cs
- MonoGame.Framework/Input/GamePadDPad.cs
- MonoGame.Framework/Input/GamePadDeadZone.cs
- MonoGame.Framework/Input/GamePadState.cs
- MonoGame.Framework/Input/GamePadThumbSticks.cs
- MonoGame.Framework/Input/GamePadTriggers.cs
- MonoGame.Framework/Input/KeyboardInput.cs
- MonoGame.Framework/Input/MessageBox.cs
- MonoGame.Framework/Input/MouseCursor.cs
- MonoGame.Framework/Input/Touch/TouchPanelCapabilities.cs
- Tests/Framework/Input/GamePadTest.cs

</details>



## Purpose and Scope

The MonoGame input subsystem provides a unified, cross-platform abstraction layer for handling hardware inputs—including mice, keyboards, touch panels, gamepads, and raw joysticks. The framework normalizes device data into consistent, immutable snapshot structures (`GamePadState`, `MouseState`, `KeyboardState`, `TouchCollection`) that are polled each frame during the game loop.

Because this is a parent overview page, it outlines the architectural patterns and relationships between input devices. For deep platform implementation details, backend bindings, and comprehensive API usage, refer to the child pages:
- For mouse handling, `MouseCursor`, text input events, and asynchronous `MessageBox` / `KeyboardInput` dialogs, see [Mouse and Keyboard](#6.1).
- For touch tracking, multi-touch collections, and gesture recognition, see [Touch Input](#6.2).
- For controller state parsing, dead zone modes (`GamePadDeadZone`), XInput/SDL backends, and triggers/thumbsticks, see [GamePad Input](#6.3).
- For raw joystick polling and platform implementations, see [Joystick Support](#6.4).

Sources: [MonoGame.Framework/Input/GamePadState.cs:5-15](), [MonoGame.Framework/Input/GamePadThumbSticks.cs:5-10](), [MonoGame.Framework/Input/Touch/TouchPanelCapabilities.cs:14-20]()

---

## Input Architecture and Polling Model

MonoGame follows a polling-based input model. Rather than relying solely on event-driven notifications (though window-level events are available), game logic queries the static device managers (`Mouse`, `Keyboard`, `TouchPanel`, `GamePad`, `Joystick`) during updates to retrieve immutable value types representing the current hardware state.

```mermaid
graph TD
    subgraph "Polling API Layer"
        MouseAPI["Microsoft.Xna.Framework.Input.Mouse"]
        KeyboardAPI["Microsoft.Xna.Framework.Input.Keyboard"]
        TouchPanelAPI["Microsoft.Xna.Framework.Input.Touch.TouchPanel"]
        GamePadAPI["Microsoft.Xna.Framework.Input.GamePad"]
        JoystickAPI["Microsoft.Xna.Framework.Input.Joystick"]
    end

    subgraph "Immutable State Structures"
        MouseState["MouseState"]
        KeyboardState["KeyboardState"]
        TouchCollection["TouchCollection"]
        GamePadState["GamePadState"]
        JoystickState["JoystickState"]
    end

    subgraph "Platform Backends & Events"
        SDLBackend["SDL2 / XInput / Native APIs"]
        GameWindow["GameWindow Events"]
    end

    MouseAPI --> MouseState
    KeyboardAPI --> KeyboardState
    TouchPanelAPI --> TouchCollection
    GamePadAPI --> GamePadState
    JoystickAPI --> JoystickState

    SDLBackend -.-> MouseAPI
    SDLBackend -.-> GamePadAPI
    GameWindow -.-> KeyboardAPI
    GameWindow -.-> TouchPanelAPI
```

Sources: [MonoGame.Framework/Input/GamePadState.cs:14-32](), [MonoGame.Framework/Input/Touch/TouchPanelCapabilities.cs:19-25]()

---

## Sub-System Overviews

### Mouse and Keyboard
Mouse input tracks pointer coordinates, scroll wheels (`MouseState`), and custom hardware cursors via `MouseCursor` loaded from `Texture2D` instances [MonoGame.Framework/Input/MouseCursor.cs:81-87](). Keyboard input evaluates key states (`KeyboardState`), while `KeyboardInput` and `MessageBox` provide asynchronous task-based system UI dialogs [MonoGame.Framework/Input/KeyboardInput.cs:30-42](), [MonoGame.Framework/Input/MessageBox.cs:31-47]().

For complete details, see [Mouse and Keyboard](#6.1).

Sources: [MonoGame.Framework/Input/MouseCursor.cs:13-115](), [MonoGame.Framework/Input/KeyboardInput.cs:9-63](), [MonoGame.Framework/Input/MessageBox.cs:11-68]()

### Touch Input
The touch subsystem tracks multi-touch contacts using `TouchCollection` and `TouchLocation` structures, while `TouchPanelCapabilities` detects hardware constraints such as maximum touch counts and pressure support [MonoGame.Framework/Input/Touch/TouchPanelCapabilities.cs:19-61](). It also integrates gesture recognition (`GestureType`) for taps, drags, and pinches.

For complete details, see [Touch Input](#6.2).

Sources: [MonoGame.Framework/Input/Touch/TouchPanelCapabilities.cs:14-102]()

### GamePad Input
Gamepads are queried via `GamePad.GetState(PlayerIndex)`, returning a `GamePadState` composed of sub-structures: `GamePadButtons`, `GamePadDPad`, `GamePadThumbSticks`, and `GamePadTriggers` [MonoGame.Framework/Input/GamePadState.cs:33-55](). Thumbsticks support multiple dead-zone processing algorithms (`GamePadDeadZone.IndependentAxes`, `GamePadDeadZone.Circular`, `GamePadDeadZone.None`) [MonoGame.Framework/Input/GamePadThumbSticks.cs:93-103](), [MonoGame.Framework/Input/GamePadDeadZone.cs:8-30](). Backends range from Windows XInput (SharpDX) to SDL2 across desktop and mobile platforms.

For complete details, see [GamePad Input](#6.3).

Sources: [MonoGame.Framework/Input/GamePadState.cs:14-129](), [MonoGame.Framework/Input/GamePadThumbSticks.cs:10-142](), [MonoGame.Framework/Input/GamePadDeadZone.cs:8-30]()

### Joystick Support
The raw Joystick API allows developers to query unmapped game controllers, flight sticks, and alternative USB input devices by index, retrieving raw axis positions and button arrays through platform-specific SDL or web implementations.

For complete details, see [Joystick Support](#6.4).

Sources: [MonoGame.Framework/Input/GamePadState.cs:5-15]()

---

