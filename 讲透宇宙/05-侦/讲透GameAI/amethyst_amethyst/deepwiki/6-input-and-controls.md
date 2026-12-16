<!-- source: DeepWiki mcp.deepwiki.com · repo amethyst/amethyst · page 6 Input and Controls · fetched 2026-11-12 -->

# Input and Controls

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- amethyst_assets/src/json.rs
- amethyst_config/examples/main.rs
- amethyst_config/src/lib.rs
- amethyst_controls/src/bundles.rs
- amethyst_controls/src/components.rs
- amethyst_controls/src/lib.rs
- amethyst_controls/src/systems.rs
- amethyst_core/src/event.rs
- amethyst_input/src/axis.rs
- amethyst_input/src/bindings.rs
- amethyst_input/src/bundle.rs
- amethyst_input/src/button.rs
- amethyst_input/src/controller.rs
- amethyst_input/src/event.rs
- amethyst_input/src/input_handler.rs
- amethyst_input/src/lib.rs
- amethyst_input/src/scroll_direction.rs
- amethyst_input/src/sdl_events_system.rs
- amethyst_input/src/system.rs
- amethyst_input/src/util.rs
- amethyst_locale/src/lib.rs
- amethyst_ui/src/format.rs
- amethyst_utils/src/lib.rs
- examples/locale/main.rs
- src/state_event.rs

</details>



This page documents the input and controls system in Amethyst, explaining how player input is processed, how input bindings work, and how the built-in camera control systems function. The input system converts low-level device events into game-specific actions, while the controls system provides ready-to-use components for common gameplay camera behaviors.

For information about UI event handling, see [User Interface](#5).

## Architecture Overview

The input system in Amethyst is designed to transform low-level hardware inputs (keyboard, mouse, controllers) into higher-level game concepts through a flexible binding system. This abstraction allows game logic to respond to player intent rather than specific hardware inputs.

```mermaid
flowchart TD
    A["Winit Event System"] --> B["InputSystem"]
    B --> C["InputHandler"]
    C --> D["Internal State\n(pressed keys, mouse position, etc.)"]
    C --> E["InputEvents Channel"]
    F["Input Bindings"] <--> C
    E --> G["Game Systems"]
    H["SDL Controller Events"] --> I["SdlEventsSystem"]
    I --> C
    
    subgraph "Higher-level Controls"
        J["FlyControlBundle"]
        K["ArcBallControlBundle"]
    end
    
    G --> J
    G --> K
    J --> L["FlyMovementSystem"]
    J --> M["FreeRotationSystem"]
    K --> N["ArcBallRotationSystem"]
    K --> M
```

Sources: 
- [amethyst_input/src/lib.rs]()
- [amethyst_input/src/input_handler.rs]()
- [amethyst_input/src/system.rs]()
- [amethyst_controls/src/bundles.rs]()

## Input Components

### InputHandler

The `InputHandler` is the core component of the input system. It maintains the state of all input devices and processes raw events from the window system (winit) and controllers (SDL).

Key responsibilities:
- Tracks the state of pressed keys, mouse buttons, and controller buttons
- Records mouse position and movement
- Processes raw input events and generates `InputEvent`s
- Maps hardware inputs to game actions and axes via `Bindings`
- Provides methods to query the current input state

```mermaid
classDiagram
    class InputHandler {
        +Bindings bindings
        +KeyboardModifiersState modifiers
        +pressed_keys: SmallVec[(VirtualKeyCode, u32)]
        +pressed_mouse_buttons: SmallVec[MouseButton]
        +pressed_controller_buttons: SmallVec[(u32, ControllerButton)]
        +controller_axes: SmallVec[(u32, ControllerAxis, f32)]
        +mouse_position: Option~(f32, f32)~
        +send_event(event, event_handler)
        +send_controller_event(event, event_handler)
        +key_is_down(key) bool
        +mouse_button_is_down(button) bool
        +button_is_down(button) bool
        +axis_value(id) Option~f32~
        +action_is_down(action) Option~bool~
    }
    
    class Bindings {
        +axes: HashMap~String, Axis~
        +actions: HashMap~String, Button[][]~
        +insert_axis(id, axis)
        +insert_action_binding(id, binding)
        +remove_action_binding(id, binding)
        +axis_value(id)
        +action_is_down(id)
    }
    
    InputHandler --> Bindings
```

Sources:
- [amethyst_input/src/input_handler.rs]()
- [amethyst_input/src/bindings.rs]()

### InputSystem

The `InputSystem` is an ECS system that reads window events, sends them to the `InputHandler`, and manages event channels. It's automatically set up by the `InputBundle`.

Sources:
- [amethyst_input/src/system.rs]()
- [amethyst_input/src/bundle.rs]()

### Input Events

Amethyst defines various input events through the `InputEvent` enum:

| Event Type | Description |
|------------|-------------|
| `KeyPressed`/`KeyReleased` | Keyboard key press/release events |
| `KeyTyped` | Character input events |
| `MouseButtonPressed`/`MouseButtonReleased` | Mouse button events |
| `ButtonPressed`/`ButtonReleased` | Generic button events |
| `CursorMoved`/`MouseMoved` | Mouse movement events |
| `MouseWheelMoved` | Mouse wheel scroll events |
| `AxisMoved` | Game axis value change events |
| `ControllerAxisMoved` | Controller analog stick/trigger events |
| `ControllerButtonPressed`/`ControllerButtonReleased` | Controller button events |
| `ActionPressed`/`ActionReleased` | Game action events |

Sources:
- [amethyst_input/src/event.rs]()

## Input Bindings

The bindings system maps low-level inputs to game-specific actions and axes. This abstraction allows players to reconfigure controls and lets game code respond to logical actions rather than specific hardware inputs.

### Actions vs Axes

- **Actions**: Boolean on/off states triggered by buttons (e.g., "jump", "shoot")
- **Axes**: Continuous values ranging from -1.0 to 1.0 (e.g., "move_horizontal", "camera_rotate")

### Configuring Bindings

Bindings can be defined in code or loaded from configuration files:

```ron
(
    axes: {
        "move_horizontal": Emulated(
            pos: Key(D),
            neg: Key(A)
        ),
        "move_vertical": Multiple([
            Emulated(
                pos: Key(W),
                neg: Key(S)
            ),
            Emulated(
                pos: Key(Up),
                neg: Key(Down)
            )
        ])
    },
    actions: {
        "jump": [ [Key(Space)] ],
        "shoot": [ [Mouse(Left)], [Key(LControl)] ],  // Multiple ways to trigger
        "quit": [ [Key(Escape)], [Key(LControl), Key(Q)] ]  // Button combinations
    }
)
```

Bindings can be loaded from a file:

```rust
let input_bundle = InputBundle::new()
    .with_bindings_from_file("config/bindings.ron")?;
```

Sources:
- [amethyst_input/src/bindings.rs]()
- [amethyst_input/src/bundle.rs]()
- [amethyst_config/src/lib.rs]()

### Button Types

The `Button` enum represents different input methods:

| Button Type | Description |
|-------------|-------------|
| `Key(VirtualKeyCode)` | Keyboard key identified by meaning |
| `ScanCode(u32)` | Keyboard key identified by position |
| `Mouse(MouseButton)` | Mouse button (Left, Right, Middle, etc.) |
| `MouseWheel(ScrollDirection)` | Mouse wheel scroll direction |
| `Controller(u32, ControllerButton)` | Controller button with controller ID |

Sources:
- [amethyst_input/src/button.rs]()
- [amethyst_input/src/scroll_direction.rs]()

### Axis Types

The `Axis` enum defines different types of analog inputs:

| Axis Type | Description |
|-----------|-------------|
| `Emulated` | Digital buttons simulating an analog axis (e.g., W/S keys) |
| `Controller` | Physical analog input from a controller |
| `Mouse` | Mouse movement as an analog input |
| `MouseWheel` | Mouse wheel as an analog input |
| `Multiple` | Multiple alternative inputs for the same axis |

Sources:
- [amethyst_input/src/axis.rs]()

## Using Input in Game Systems

### Reading Input State

To check if a key is pressed:

```rust
// In a system's run method
let input = data.world.read_resource::<InputHandler>();
if input.key_is_down(VirtualKeyCode::Space) {
    // Handle space key press
}
```

To read an axis value:

```rust
if let Some(movement) = input.axis_value("move_horizontal") {
    // Use movement value (-1.0 to 1.0)
}
```

To check if an action is triggered:

```rust
if let Some(true) = input.action_is_down("jump") {
    // Handle jump action
}
```

### Reading Input Events

```rust
let mut reader_id = event_channel.register_reader();
// In system update
for event in event_channel.read(&mut reader_id) {
    match event {
        InputEvent::ActionPressed(ref action) if action == "jump" => {
            // Handle jump press
        },
        InputEvent::AxisMoved { ref axis, value } if axis == "move_horizontal" => {
            // Handle horizontal movement
        },
        _ => {},
    }
}
```

Sources:
- [amethyst_input/src/input_handler.rs]()
- [amethyst_input/src/util.rs]()

## Controller Support

Amethyst supports game controllers through SDL2 integration.

### SDL Controller Events

The `SdlEventsSystem` processes SDL controller events and forwards them to the `InputHandler`:

```mermaid
flowchart TD
    A["SDL Controller Events"] --> B["SdlEventsSystem"]
    B --> C["InputHandler"]
    C --> D["InputEvent Channel"]
    E["Game Systems"] --> D
    
    subgraph "Controller Events"
        F["ControllerAxisMoved"]
        G["ControllerButtonPressed"]
        H["ControllerButtonReleased"]
        I["ControllerConnected"]
        J["ControllerDisconnected"]
    end
    
    F --> B
    G --> B
    H --> B
    I --> B
    J --> B
```

To enable controller support, add controller mappings:

```rust
let input_bundle = InputBundle::new()
    .with_sdl_controller_mappings_from_file("config/gamecontrollerdb.txt");
```

Sources:
- [amethyst_input/src/sdl_events_system.rs]()
- [amethyst_input/src/controller.rs]()
- [amethyst_input/src/bundle.rs]()

## Camera Control Systems

Amethyst provides pre-built camera control systems for common gameplay scenarios.

### Fly Camera

The fly camera system allows first-person-style movement with keyboard and mouse controls.

```mermaid
flowchart TD
    A["InputHandler"] --> B["horizontal_axis"]
    A --> C["vertical_axis"]
    A --> D["longitudinal_axis"]
    A --> E["mouse_movement"]
    
    B --> F["FlyMovementSystem"]
    C --> F
    D --> F
    E --> G["FreeRotationSystem"]
    
    F --> H["Entity with\nFlyControl + Transform"]
    G --> H
```

To add a fly camera:

```rust
// Add the bundle to your game data
let game_data = GameDataBuilder::default()
    .with_bundle(FlyControlBundle::new(
        Some("move_x".into()), 
        Some("move_y".into()), 
        Some("move_z".into())
    ))?;

// Create the camera entity
world.create_entity()
    .with(Camera::standard_3d(WIDTH, HEIGHT))
    .with(Transform::default())
    .with(FlyControl)
    .build();
```

Sources:
- [amethyst_controls/src/systems.rs]()
- [amethyst_controls/src/bundles.rs]()
- [amethyst_controls/src/components.rs]()

### Arc Ball Camera

The arc ball camera system orbits around a target entity, useful for third-person games.

```mermaid
flowchart TD
    A["InputHandler"] --> B["mouse_movement"]
    B --> C["FreeRotationSystem"]
    D["Target Entity Position"] --> E["ArcBallRotationSystem"]
    
    C --> F["Entity with\nArcBallControl + Transform"]
    E --> F
    
    F -- "orbits" --> D
```

To add an arc ball camera:

```rust
// Add the bundle to your game data
let game_data = GameDataBuilder::default()
    .with_bundle(ArcBallControlBundle::new())?;

// Create the target entity
let target = world.create_entity()
    .with(Transform::default())
    .build();

// Create the camera entity
world.create_entity()
    .with(Camera::standard_3d(WIDTH, HEIGHT))
    .with(Transform::default())
    .with(ArcBallControl::new(target, 5.0)) // Target entity and distance
    .build();
```

Sources:
- [amethyst_controls/src/systems.rs]()
- [amethyst_controls/src/bundles.rs]()
- [amethyst_controls/src/components.rs]()

## Example: Complete Input Setup

Here's a complete example of setting up and using the input system:

1. Create a bindings configuration file (`config/bindings.ron`):
```ron
(
    axes: {
        "move_x": Emulated(
            pos: Key(D),
            neg: Key(A)
        ),
        "move_y": Emulated(
            pos: Key(W),
            neg: Key(S)
        ),
        "look_x": Mouse(
            axis: X,
            over_extendable: false,
            radius: 100.0
        ),
        "look_y": Mouse(
            axis: Y,
            over_extendable: false,
            radius: 100.0
        )
    },
    actions: {
        "jump": [ [Key(Space)] ],
        "shoot": [ [Mouse(Left)] ],
        "pause": [ [Key(Escape)] ]
    }
)
```

2. Set up the input bundle and camera controls in your game:
```rust
let input_bundle = InputBundle::new()
    .with_bindings_from_file("config/bindings.ron")?;

let game_data = GameDataBuilder::default()
    .with_bundle(input_bundle)?
    .with_bundle(FlyControlBundle::new(
        Some("move_x".into()),
        Some("move_y".into()),
        None
    ))?;
```

3. Add a system that uses the input for game logic:
```rust
#[derive(SystemDesc)]
struct PlayerSystem;

impl<'s> System<'s> for PlayerSystem {
    type SystemData = (
        ReadExpect<'s, InputHandler>,
        WriteStorage<'s, Transform>,
        ReadStorage<'s, Player>,
    );

    fn run(&mut self, (input, mut transforms, players): Self::SystemData) {
        for (transform, _player) in (&mut transforms, &players).join() {
            if let Some(true) = input.action_is_down("jump") {
                // Handle jump
            }
            
            if let Some(movement) = input.axis_value("move_x") {
                // Handle horizontal movement
            }
        }
    }
}
```

Sources:
- [amethyst_input/src/bundle.rs]()
- [amethyst_input/src/input_handler.rs]()
- [amethyst_controls/src/bundles.rs]()

## Internationalization Support

For text input and localization, Amethyst provides language and locale support.

```mermaid
flowchart TD
    A["Input Events"] --> B["KeyTyped Events"]
    B --> C["Text Processing"]
    C --> D["Locale System"]
    D --> E["FluentBundle"]
    F[".ftl Locale Files"] --> E
```

Sources:
- [amethyst_locale/src/lib.rs]()
- [examples/locale/main.rs]()

## Best Practices

1. **Abstraction**: Always use action and axis bindings rather than direct key checks to make your game more flexible and configurable.

2. **Configuration**: Store bindings in external files to allow for runtime reconfiguration.

3. **Input Feedback**: Provide immediate visual feedback for player inputs to improve the feel of controls.

4. **Multiple Input Methods**: Support keyboard/mouse, controllers, and touch where appropriate.

5. **Rebinding**: Allow players to rebind controls to accommodate different preferences and accessibility needs.

6. **Dead Zones**: Use appropriate dead zones for controller axes to avoid drift and jitter.

7. **Event vs. State**: Use event-based input for discrete actions (like jumping) and state-based input for continuous actions (like movement).

---

