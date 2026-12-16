<!-- source: DeepWiki mcp.deepwiki.com · repo phaserjs/phaser · page 8 Input System · fetched 2026-11-12 -->

# Input System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/input/CreateInteractiveObject.js
- src/input/InputManager.js
- src/input/InputPlugin.js
- src/input/gamepad/Axis.js
- src/input/gamepad/Button.js
- src/input/gamepad/Gamepad.js
- src/input/keyboard/KeyboardManager.js
- src/input/keyboard/KeyboardPlugin.js
- src/input/keyboard/combo/KeyCombo.js
- src/input/keyboard/index.js
- src/input/keyboard/keys/Key.js
- src/input/mouse/MouseManager.js
- src/input/touch/TouchManager.js
- src/input/typedefs/InteractiveObject.js

</details>



The Phaser Input System is responsible for handling all user input in a Phaser game, including mouse, touch, keyboard, and gamepad interactions. It provides a centralized way to capture input events, process them, and distribute them to the appropriate game objects. This document covers the architecture and core components of the input system, how events flow through the system, and how to work with different input types.

For specific details about pointer input (mouse and touch), see [Pointer Input](#8.1). For information about keyboard input, see [Keyboard Input](#8.2). For gamepad input, see [Gamepad Input](#8.3).

## System Architecture

The Input System follows a hierarchical structure with several key components working together:

### Architecture Overview

```mermaid
graph TD
    subgraph "Game Level (Global)"
        A["Phaser.Game"] --> B["Phaser.Input.InputManager"]
        B --> C["Phaser.Input.Mouse.MouseManager"]
        B --> D["Phaser.Input.Touch.TouchManager"]
        B --> E["Phaser.Input.Keyboard.KeyboardManager"]
        B --> F["Phaser.Input.Pointer[]"]
        F --> G["Phaser.Input.Pointer (mousePointer)"]
        F --> H["Phaser.Input.Pointer (touch pointers)"]
        B --> I["Phaser.Input.Pointer (activePointer)"]
    end
    
    subgraph "Scene Level (Plugin)"
        J["Phaser.Scene"] --> K["Phaser.Input.InputPlugin"]
        K --> L["Phaser.Types.Input.InteractiveObject[]"]
        K --> M["_draggable[]"]
        K --> N["_list[]"]
    end
    
    B -.-> K
```

Sources: [src/input/InputManager.js:41-201](), [src/input/InputPlugin.js:74-300]()

### Key Components:

1.  **InputManager**: The central manager for all input handling across the entire game instance [src/input/InputManager.js:41-45]().
2.  **InputPlugin**: Each scene has its own `InputPlugin` (accessed via `this.input`) that handles input for that scene's objects [src/input/InputPlugin.js:30-33]().
3.  **Pointer**: Objects that represent mouse or touch inputs. The first entry in the `pointers` array is reserved for the mouse pointer, while subsequent entries handle multi-touch [src/input/InputManager.js:155-165]().
4.  **Specialized Managers**: Separate managers for keyboard, mouse, and touch input are owned by the `InputManager` [src/input/InputManager.js:128-153]().

## Input Manager

The `InputManager` (`Phaser.Input.InputManager`) is the core component that oversees all input handling in a Phaser game. It's created during game initialization and maintains specialized managers for different input types, along with a collection of pointers.

### InputManager Class Structure

```mermaid
classDiagram
    class InputManager {
        +game: Phaser.Game
        +enabled: boolean
        +events: Phaser.Events.EventEmitter
        +mouse: Phaser.Input.Mouse.MouseManager
        +touch: Phaser.Input.Touch.TouchManager
        +keyboard: Phaser.Input.Keyboard.KeyboardManager
        +pointers: Phaser.Input.Pointer[]
        +activePointer: Phaser.Input.Pointer
        +mousePointer: Phaser.Input.Pointer
        +canvas: HTMLCanvasElement
        +addPointer(quantity)
        +setDefaultCursor(cursor)
    }
```

Sources: [src/input/InputManager.js:41-201]()

The `InputManager`:
-   Creates and manages input devices based on the game configuration [src/input/InputManager.js:128-153]().
-   Maintains `Pointer` objects for tracking mouse/touch input [src/input/InputManager.js:180-187]().
-   The `mousePointer` is always the first pointer in the array if enabled [src/input/InputManager.js:198]().

## Input Plugin

Every Scene in Phaser has its own `InputPlugin` (`Phaser.Input.InputPlugin`), which handles input specifically for that scene. The `InputPlugin` maintains lists of interactive objects and processes input events for them.

### InputPlugin Class Structure

```mermaid
classDiagram
    class InputPlugin {
        +scene: Phaser.Scene
        +manager: Phaser.Input.InputManager
        +enabled: boolean
        +topOnly: boolean
        +pollRate: number
        +_list: Phaser.GameObjects.GameObject[]
        +_draggable: Phaser.GameObjects.GameObject[]
        +setInteractive(gameObject, hitArea, callback)
        +setDraggable(gameObject, value)
        +hitTestPointer(pointer)
    }
```

Sources: [src/input/InputPlugin.js:74-274]()

Key features of the `InputPlugin`:
-   Maintains lists of interactive objects within the scene (`_list`, `_draggable`) [src/input/InputPlugin.js:272-274]().
-   Injects specialized plugins like `KeyboardPlugin` via `InputPluginCache` [src/input/InputPlugin.js:159]().
-   Processes pointer events and distributes them to game objects.

## Pointer System

The Pointer system provides a unified way to handle both mouse and touch input through a common interface. Pointers track position, button states, and movement.

For details, see [Pointer Input](#8.1).

## Interactive Objects

Game objects can be made interactive through the `InputPlugin`. When a game object is interactive, it can respond to pointer events like clicks, drags, and hovers.

### InteractiveObject Creation Flow

```mermaid
graph TD
    A["Phaser.GameObjects.GameObject"] --> B["gameObject.setInteractive()"]
    B --> C["Phaser.Input.InputPlugin.enable()"]
    C --> D["Phaser.Input.CreateInteractiveObject()"]
    D --> E["gameObject.input = InteractiveObject"]
    E --> F["Add to InputPlugin._list[]"]
```

Sources: [src/input/InputPlugin.js:43-50](), [src/input/CreateInteractiveObject.js:28-68]()

The `InteractiveObject` created contains:
-   References to the game object and hit area (`gameObject`, `hitArea`) [src/input/CreateInteractiveObject.js:32-43]().
-   Local coordinates for pointer interaction (`localX`, `localY`) [src/input/CreateInteractiveObject.js:50-51]().
-   Drag state and coordinates (`dragState`, `dragStartX`, `dragStartY`, etc.) [src/input/CreateInteractiveObject.js:56-65]().

## Event Flow

Understanding how events flow through the input system is crucial:

### Event Distribution Sequence

```mermaid
sequenceDiagram
    participant DOM as "DOM Events"
    participant MouseMgr as "Phaser.Input.Mouse.MouseManager"
    participant TouchMgr as "Phaser.Input.Touch.TouchManager"
    participant IM as "Phaser.Input.InputManager"
    participant IP as "Phaser.Input.InputPlugin"
    participant GO as "Phaser.GameObjects.GameObject"
    
    DOM->>MouseMgr: Mouse events (mousedown, etc.)
    DOM->>TouchMgr: Touch events (touchstart, etc.)
    MouseMgr->>IM: Update Pointer state
    TouchMgr->>IM: Update Pointer states
    IM->>IP: update()
    IP->>IP: hitTestPointer()
    IP->>GO: Emit events (pointerdown, etc.)
```

Sources: [src/input/mouse/MouseManager.js:18-20](), [src/input/touch/TouchManager.js:18-20](), [src/input/InputManager.js:21-31]()

## Polling System

The input system can poll for input state changes even when no DOM events occur. This is controlled through the `pollRate` property on the `InputPlugin`:

| `pollRate` value | Behavior |
| :--------------- | :------------------------------------ |
| -1 (default)     | Only poll on user movement            |
| 0                | Poll every frame (constant checking)  |
| > 0              | Poll every N milliseconds             |

Sources: [src/input/InputPlugin.js:202-212]()

## Drag and Drop System

The Input System provides a robust drag and drop capability. A drag operation moves through states: `0` (not dragged), `1` (being checked), and `2` (being dragged) [src/input/CreateInteractiveObject.js:53-56]().

Key drag properties on the `InputPlugin`:
-   `dragDistanceThreshold`: Distance in pixels a pointer must move to start a drag [src/input/InputPlugin.js:251]().
-   `dragTimeThreshold`: Time in ms a pointer must be held before dragging starts [src/input/InputPlugin.js:261]().

Sources: [src/input/InputPlugin.js:251-270](), [src/input/CreateInteractiveObject.js:53-65]()

## Child Pages

For more detailed information on specific input types, refer to the respective Wiki pages:

-   **[Pointer Input](#8.1)** — Working with mouse and touch input. Covers `Pointer` class, `MouseManager`, `TouchManager`, `InteractiveObject`, hit testing, and coordinate transformation.
-   **[Keyboard Input](#8.2)** — Handling keyboard input. Covers `KeyboardPlugin`, `KeyboardManager`, `Key` object, `KeyCodes`, and `KeyCombo`.
-   **[Gamepad Input](#8.3)** — Using gamepad/controller input. Covers the `Gamepad` class, `Button`, and `Axis`.

---

