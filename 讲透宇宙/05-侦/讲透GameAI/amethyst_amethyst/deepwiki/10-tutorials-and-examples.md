<!-- source: DeepWiki mcp.deepwiki.com · repo amethyst/amethyst · page 10 Tutorials and Examples · fetched 2026-11-12 -->

# Tutorials and Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- amethyst_rendy/src/error.rs
- amethyst_rendy/src/lib.rs
- amethyst_rendy/src/pass/flat2d.rs
- amethyst_rendy/src/pass/pbr.rs
- amethyst_rendy/src/pod.rs
- amethyst_rendy/src/sprite/mod.rs
- amethyst_rendy/src/system.rs
- book/src/concepts/event-channel.md
- book/src/concepts/system.md
- book/src/controlling_system_execution/custom_game_data.md
- book/src/controlling_system_execution/state-specific_dispatcher.md
- book/src/input/handling_input.md
- book/src/pong-tutorial/pong-tutorial-01.md
- book/src/pong-tutorial/pong-tutorial-02.md
- book/src/pong-tutorial/pong-tutorial-03.md
- book/src/pong-tutorial/pong-tutorial-04.md
- book/src/pong-tutorial/pong-tutorial-05.md
- book/src/pong-tutorial/pong-tutorial-06.md
- book/src/testing.md
- book/src/testing/test_examples.md
- book/src/ui/interacting.md
- examples/animation/main.rs
- examples/arc_ball_camera/main.rs
- examples/asset_loading/main.rs
- examples/custom_game_data/main.rs
- examples/custom_ui/main.rs
- examples/fly_camera/main.rs
- examples/material/main.rs
- examples/prefab/main.rs
- examples/renderable/main.rs
- examples/rendy/main.rs
- examples/sphere/main.rs
- examples/spotlights/main.rs

</details>



This page provides an overview of the tutorials and examples available in Amethyst. These resources are designed to help you learn the engine's features through practical implementations, from a complete game tutorial to targeted examples demonstrating specific functionality.

## Overview of Learning Resources

Amethyst offers two main categories of learning materials:

1. **The Pong Tutorial** - A comprehensive, step-by-step guide to building a complete Pong game
2. **Standalone Examples** - Focused examples demonstrating specific engine features

These resources serve different learning purposes. The Pong tutorial provides a structured introduction to Amethyst's core concepts, while the standalone examples offer deeper dives into specific subsystems of the engine.

## The Pong Tutorial Series

The Pong tutorial takes you through building a complete Pong game from scratch, introducing key Amethyst concepts progressively.

```mermaid
flowchart LR
    PT1["Pong-01\nProject Setup"] --> PT2["Pong-02\nDrawing Paddles"] --> PT3["Pong-03\nMoving Paddles"] --> PT4["Pong-04\nBall Physics"] --> PT5["Pong-05\nScoring"] --> PT6["Pong-06\nAudio"]
    
    PT1 ---|"Application\nState\nRenderingBundle"| C1["Core Setup"]
    PT2 ---|"Entity\nComponent\nTransform"| C2["ECS Basics"]
    PT3 ---|"System\nInputHandler\nJoin"| C3["Systems & Input"]
    PT4 ---|"Time\nCollision\nVelocity"| C4["Physics & Logic"]
    PT5 ---|"UiText\nScoreBoard\nResources"| C5["UI & Resources"]
    PT6 ---|"AudioBundle\nSourceHandle\nOutput"| C6["Audio Integration"]
```

### Part 1: Setting up the project

This part covers creating a new Amethyst project, starting the logger, opening a window, and preparing a rendering setup.

Key concepts:
- Creating an `Application` with a `GameData` structure
- Implementing a `SimpleState`
- Setting up a render pipeline with `RenderingBundle`
- Configuring display settings with RON files

Sources: [book/src/pong-tutorial/pong-tutorial-01.md]()

### Part 2: Drawing the paddles

This part introduces Amethyst's Entity Component System (ECS) and teaches you how to create entities with components and render them.

Key concepts:
- Understanding ECS architecture
- Creating a `Paddle` component
- Using `Transform` for positioning
- Loading sprite sheets
- Rendering sprites with `SpriteRender`

Sources: [book/src/pong-tutorial/pong-tutorial-02.md]()

### Part 3: Moving the paddles

This part demonstrates how to build systems that process input and update component data.

Key concepts:
- Implementing the `System` trait
- Using `InputHandler` to capture keyboard input
- Processing input with `InputBundle`
- Using `Join` to iterate over components
- System dependencies with `with`

Sources: [book/src/pong-tutorial/pong-tutorial-03.md]()

### Part 4: Ball physics

This part adds a ball that moves and bounces around the screen.

Key concepts:
- Creating a ball entity with velocity
- Implementing movement with `MoveBallsSystem`
- Creating collision detection with `BounceSystem`
- Using `Time` for frame-independent movement
- State initialization with delays

Sources: [book/src/pong-tutorial/pong-tutorial-04.md]()

### Part 5: Winning rounds and keeping score

This part implements scoring, winning conditions, and UI elements to display the score.

Key concepts:
- Creating a `ScoreBoard` resource
- Implementing a `WinnerSystem` to detect scoring
- Using `UiText` and `UiTransform` for UI elements
- Updating UI based on game events
- Using `UiBundle` for rendering UI

Sources: [book/src/pong-tutorial/pong-tutorial-05.md]()

### Part 6: Adding audio

The final part adds sound effects and background music to the game.

Key concepts:
- Using `AudioBundle` for sound support
- Loading audio files with `OggFormat`
- Creating a `Sounds` resource to manage audio assets
- Playing sound effects on collisions and scoring
- Using `Output` for audio playback

Sources: [book/src/pong-tutorial/pong-tutorial-06.md]()

## Standalone Examples

Amethyst includes various standalone examples that demonstrate specific features of the engine. They are organized by functionality:

```mermaid
flowchart TD
    Root["Amethyst Examples"] --> Rendering["Rendering Examples"]
    Root --> Camera["Camera Examples"]
    Root --> Animation["Animation Examples"]
    Root --> Asset["Asset Management"]
    Root --> System["System Examples"]
    Root --> UI["UI Examples"]
    
    Rendering -->|"Basic 3D"| RE1["sphere.rs"]
    Rendering -->|"PBR Materials"| RE2["material.rs"]
    Rendering -->|"Model Loading"| RE3["renderable.rs"]
    Rendering -->|"Advanced"| RE4["rendy.rs"]
    
    Camera -->|"First-person"| CE1["fly_camera.rs"]
    Camera -->|"Orbiting"| CE2["arc_ball_camera.rs"]
    
    Animation -->|"Transform\nAnimation"| AE1["animation.rs"]
    
    Asset -->|"Custom Formats"| ASE1["asset_loading.rs"]
    Asset -->|"Entity Templates"| ASE2["prefab.rs"]
    
    System -->|"Multiple\nDispatchers"| SE1["custom_game_data.rs"]
    
    UI -->|"Custom UI"| UIE1["custom_ui.rs"]
```

### Rendering Examples

#### Sphere Example
A minimal example showing a shaded 3D sphere with lighting:
- Shape generation with `Shape::Sphere`
- Basic material setup
- Point light creation and positioning
- Camera configuration

Sources: [examples/sphere/main.rs]()

#### Material Example
Demonstrates physically-based rendering (PBR) materials:
- Creates spheres with varying metallic and roughness properties
- Sets up colored point lights
- Shows how to create and configure materials
- Illustrates material properties in a grid layout

```
Material Property Grid:
┌─────────────┬───────────────────────────┐
│ Property    │ Range Demonstrated        │
├─────────────┼───────────────────────────┤
│ Metallic    │ 0.0 to 1.0 (columns)      │
│ Roughness   │ 0.0 to 1.0 (rows)         │
│ Albedo      │ Consistent white          │
└─────────────┴───────────────────────────┘
```

Sources: [examples/material/main.rs]()

#### Renderable Example
Shows loading and rendering 3D models with different lighting methods:
- Uses prefabs to load models
- Implements switchable rendering modes (Flat, Shaded, PBR)
- Demonstrates different light types
- Shows UI integration with FPS counter

Sources: [examples/renderable/main.rs]()

#### Rendy Example
Advanced rendering using Rendy framework:
- Custom rendering pipelines
- Scene graph with multiple entities
- Animation integration
- Switchable rendering modes

Sources: [examples/rendy/main.rs]()

### Camera Examples

#### Fly Camera Example
Demonstrates first-person style camera movement:
- WASD keyboard movement
- Mouse look functionality
- Uses `FlyControlBundle` and `FlyControl` component
- Cursor capturing for seamless camera control

Sources: [examples/fly_camera/main.rs]()

#### Arc Ball Camera Example
Shows an orbiting camera around a target:
- Camera orbits around a selected entity
- Mouse controls for rotation
- Zoom functionality
- Uses `ArcBallControlBundle` and `ArcBallControl` component

Sources: [examples/arc_ball_camera/main.rs]()

### Animation Example

The animation example demonstrates Amethyst's animation system:
- Transform animations (position, rotation, scale)
- Animation control (play, pause, change rate)
- Animation sequencing with dependencies
- Using `AnimationBundle` and `AnimationSet`

Key components:
- `AnimationId` enum for referencing animations
- `AnimationSet` to store animations
- `AnimationControlSet` to control playback
- `DeferStartRelation` for sequencing animations

Sources: [examples/animation/main.rs]()

### Asset Management Examples

#### Asset Loading Example
Shows how to load and manage custom asset types:
- Implements a custom asset format loader
- Demonstrates the asset processing pipeline
- Shows texture and mesh loading
- Creates materials and applies them to models

Sources: [examples/asset_loading/main.rs]()

#### Prefab Example
Demonstrates the prefab system for entity templates:
- Creates prefab definitions using RON format
- Shows loading and instantiating prefabs
- Demonstrates component serialization/deserialization
- Uses the prefab entity creation pattern

Sources: [examples/prefab/main.rs]()

### System Configuration Examples

#### Custom Game Data Example
Shows advanced system configuration:
- Creates a custom `GameData` structure
- Implements multiple dispatchers (core and state-specific)
- Shows state-specific system execution
- Demonstrates resource management between states

This example is particularly useful for games with complex state management, such as separate dispatchers for gameplay, menus, and loading screens.

Sources: [examples/custom_game_data/main.rs]()

## Common Patterns in Examples

Most Amethyst examples follow similar structural patterns:

```mermaid
flowchart TD
    Main["main()"] --> Config["Configure Bundles\n(Rendering, Input, etc.)"]
    Config --> DispatcherBuilder["Create DispatcherBuilder\nwith Systems"]
    DispatcherBuilder --> Application["Build Application\nwith Initial State"]
    Application --> Run["Run application\nloop"]
    
    State["State Implementation"] --> OnStart["on_start()\nInitialize entities"]
    State --> HandleEvent["handle_event()\nProcess input"]
    State --> Update["update()\nLogic per frame"]
    
    System["System Implementation"] --> SystemData["Define SystemData\n(components and resources)"]
    System --> RunMethod["run()\nSystem logic"]
    System --> BuildMethod["build()\nCreate ParallelRunnable"]
```

### Main Function Pattern

Most examples include:
1. Logger initialization with `amethyst::start_logger`
2. Finding the application root with `application_root_dir`
3. Setting up configuration paths
4. Creating a `DispatcherBuilder` with bundles and systems
5. Building and running the `Application`

### State Implementation Pattern

Example states typically implement:
1. `on_start` to initialize entities and resources
2. `handle_event` to process input events
3. `update` for per-frame logic
4. Optional `on_stop` for cleanup

### System Implementation Pattern

Systems typically:
1. Define required components and resources as `SystemData`
2. Implement the `run` method with logic
3. Use `Join` to iterate over component combinations
4. Implement `build` to return a `ParallelRunnable`

## Running the Examples

To run any example, use the following Cargo command:

```bash
cargo run --example <example_name>
```

Examples:
- `cargo run --example pong` - Run the complete Pong game
- `cargo run --example sphere` - Run the sphere rendering example
- `cargo run --example animation` - Run the animation example

## Recommended Learning Path

For newcomers to Amethyst, a suggested learning progression would be:

1. Complete the Pong tutorial from Parts 1-6
2. Explore the sphere and material examples to understand 3D rendering
3. Try the camera control examples (fly_camera, arc_ball_camera)
4. Study the animation example
5. Explore asset loading and prefab examples
6. Investigate the more advanced custom_game_data example

This path introduces concepts gradually, starting with the fundamentals and progressing to more advanced features.

Sources: [book/src/pong-tutorial](), [examples]()

---

