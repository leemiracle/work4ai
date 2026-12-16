<!-- source: DeepWiki mcp.deepwiki.com · repo amethyst/amethyst · page 2 Core Architecture · fetched 2026-11-12 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- amethyst_core/src/lib.rs
- book/src/SUMMARY.md
- book/src/appendices/b_migration_notes.md
- book/src/appendices/b_migration_notes/specs_migration.md
- book/src/appendices/b_migration_notes/transform_api_changes.md
- book/src/appendices/c_feature_gates.md
- book/src/getting-started.md
- book/src/intro.md
- book/src/prefabs.md
- src/app.rs
- src/game_data.rs
- src/lib.rs
- src/prelude.rs
- src/state.rs

</details>



This document explains the foundational architecture of the Amethyst game engine. It covers how the engine is structured at its core, including the central application, state management, Entity Component System (ECS), and the game loop. For specific subsystems like rendering, asset management, or input handling, please refer to their respective sections in the documentation.

## Overview

Amethyst is built on a data-driven, data-oriented architecture that emphasizes parallelism and clean separation of concerns. At its core, Amethyst uses an Entity Component System (ECS) pattern for game logic and a state-based system for managing game states and transitions.

```mermaid
flowchart TD
    A["Application"] --> B["State Machine"]
    A --> C["World/ECS"]
    C --> D["Resources"]
    C --> E["Entities"]
    C --> F["Components"]
    C --> G["Systems"]
    H["Dispatcher"] --> G
    A --> I["Game Loop"]
    I --> J["Input Handling"]
    I --> K["Update"]
    I --> L["Fixed Update"]
    I --> M["Rendering"]
    N["Data Initialization"] --> A
```

Sources: [src/app.rs:34-121](), [src/lib.rs:34-64](), [amethyst_core/src/lib.rs:44-54]()

## Application

The `CoreApplication` is the central object in Amethyst. It serves as the root of the engine, binding together all the core components including the state machine, world, resources, and the main game loop.

```mermaid
classDiagram
    class CoreApplication {
        -world: World
        -resources: Resources
        -states: StateMachine
        -events: Vec~E~
        -data: T
        +new()
        +run()
        -initialize()
        -advance_frame()
        -shutdown()
    }
    
    class ApplicationBuilder {
        +world: World
        +resources: Resources
        +new()
        +with_resource()
        +with_frame_limit()
        +build()
    }
    
    ApplicationBuilder --> CoreApplication: builds
```

### Application Lifecycle

```mermaid
stateDiagram-v2
    [*] --> Initialization: new()
    Initialization --> Running: run()
    Running --> GameLoop
    
    state GameLoop {
        [*] --> AdvanceFrame
        AdvanceFrame --> HandleEvents: read input
        HandleEvents --> UpdateState: state.handle_event()
        UpdateState --> FixedUpdate: state.fixed_update()
        FixedUpdate --> Update: state.update()
        Update --> FrameLimiter: apply frame rate limit
        FrameLimiter --> AdvanceFrame
    }
    
    Running --> Shutdown: when states done
    Shutdown --> [*]
```

The application lifecycle has three main phases:

1. **Initialization**: Creates the world, resources, and state machine
2. **Running**: Executes the game loop 
3. **Shutdown**: Cleans up resources when the application exits

### Game Loop

The game loop in Amethyst is managed by the `CoreApplication` and consists of several steps:

1. **Handle Events**: Process input events from the window system
2. **State Updates**: Forward events to the current state for handling
3. **Fixed Update**: Run physics and other fixed-timestep logic (typically at 60 Hz)
4. **Update**: Run the main game update logic at the current frame rate
5. **Frame Limiter**: Control the frame rate to prevent excessive CPU usage

Sources: [src/app.rs:227-256](), [src/app.rs:306-375]()

## State Management

Amethyst uses a stack-based state machine for managing different game states (like menus, gameplay, loading screens). States can be pushed, popped, switched or replaced.

```mermaid
flowchart TD
    subgraph "State Machine"
        Stack["State Stack"] --- CurrentState["Current State"]
        Stack --- PausedState1["Paused State"]
        Stack --- PausedState2["Paused State"]
    end
    
    App["Application"] --> StateMachine["State Machine"]
    
    subgraph "State Lifecycle"
        Start["on_start()"] --> Update["update()"]
        Update --> FixedUpdate["fixed_update()"]
        FixedUpdate --> HandleEvent["handle_event()"]
        HandleEvent --> Trans["Trans (transition)"]
        Trans --> |"Pop"| Stop["on_stop()"]
        Trans --> |"Push"| Pause["on_pause()"]
        Trans --> |"None"| Update
        Stop --> |"Resume previous"| Resume["on_resume()"]
    end

    StateMachine --> CurrentState
```

### State Transitions

The `Trans` enum represents different state transitions:

```mermaid
classDiagram
    class Trans {
        None
        Pop
        Push(Box~State~)
        Switch(Box~State~)
        Replace(Box~State~)
        NewStack(Vec~Box~State~~)
        Sequence(Vec~Trans~)
        Quit
    }
    
    class State {
        +on_start(data: StateData)
        +on_stop(data: StateData)
        +on_pause(data: StateData)
        +on_resume(data: StateData)
        +handle_event(data: StateData, event: E) Trans
        +fixed_update(data: StateData) Trans
        +update(data: StateData) Trans
    }
```

When a state returns a transition, the `StateMachine` processes it according to its type:

- **None**: Continue with the current state
- **Pop**: Remove the current state and resume the previous one
- **Push**: Pause the current state and add a new one on top
- **Switch**: Replace the current state with a new one
- **Replace**: Clear all states and add a new one
- **NewStack**: Clear all states and add multiple new ones
- **Sequence**: Process multiple transitions in sequence
- **Quit**: Stop the application

Sources: [src/state.rs:59-94](), [src/state.rs:113-155](), [src/state.rs:365-731]()

## Entity Component System (ECS)

Amethyst uses the Legion ECS library as its core ECS implementation. This provides a highly parallel and efficient system for managing game entities and their behaviors.

```mermaid
flowchart LR
    World["World"] --> Entities["Entities"]
    World --> Components["Components"]
    World --> Resources["Resources"]
    
    subgraph "Systems"
        System1["System"]
        System2["System"]
        System3["System"]
    end
    
    Dispatcher["Dispatcher"] --> System1
    Dispatcher --> System2
    Dispatcher --> System3
    
    System1 --> World
    System2 --> World
    System3 --> World
```

### Core ECS Components

1. **World**: The container that holds entities, components, and resources
2. **Entities**: Game objects represented by unique identifiers
3. **Components**: Data attached to entities that define their characteristics
4. **Resources**: Global data accessible by systems
5. **Systems**: Logic that operates on entities with specific component types
6. **Dispatcher**: Orchestrates system execution with proper dependencies

Sources: [amethyst_core/src/lib.rs:44-54](), [src/game_data.rs:1-74]()

## Data Initialization and Disposal

Amethyst uses a builder pattern to construct and configure the application and its systems. The `ApplicationBuilder` provides a fluent interface for adding resources, configuring the frame rate, and setting up other aspects of the engine.

```mermaid
flowchart LR
    AppBuilder["ApplicationBuilder"] --> |"build()"| App["CoreApplication"]
    
    subgraph "Data Initialization"
        DataInit["DataInit"]
        DispatcherBuilder["DispatcherBuilder"]
        DispatcherBuilder --> |"build()"| GameData["GameData"]
    end
    
    DataInit --> App
```

The `DataInit` trait defines how game data is built and initialized:

```mermaid
classDiagram
    class DataInit {
        <<trait>>
        +build(world: &mut World, resources: &mut Resources) Result~T, Error~
    }
    
    class DispatcherBuilder {
        +build(...) Result~GameData, Error~
    }
    
    class DataDispose {
        <<trait>>
        +dispose(world: &mut World, resources: &mut Resources)
    }
    
    class GameData {
        -dispatcher: Option~Dispatcher~
        +update(world: &mut World, resources: &mut Resources)
        +dispose(world: &mut World, resources: &mut Resources)
    }
    
    DataInit <|.. DispatcherBuilder
    DataDispose <|.. GameData
```

The separation between data initialization and disposal allows for clean setup and teardown of game resources.

Sources: [src/game_data.rs:6-73](), [src/app.rs:401-848]()

## Thread Management and Parallelism

Amethyst is designed to take advantage of multi-core processors through its parallel architecture. The engine uses a thread pool to execute systems in parallel when possible.

```mermaid
flowchart TD
    App["Application"] --> ThreadPool["Thread Pool"]
    
    subgraph "Parallel Execution"
        ThreadPool --> Thread1["Thread"]
        ThreadPool --> Thread2["Thread"]
        ThreadPool --> Thread3["Thread"]
        Thread1 --> System1["System A"]
        Thread1 --> System2["System B"]
        Thread2 --> System3["System C"]
        Thread3 --> System4["System D"]
        Thread3 --> System5["System E"]
    end
```

The thread pool is configured during application initialization, and the number of threads can be controlled through environment variables or application settings.

Sources: [src/app.rs:505-532]()

## Timing and Frame Control

Amethyst provides mechanisms for controlling the application's frame rate and managing time-dependent operations.

```mermaid
flowchart TD
    Time["Time"] --> FixedTimeStep["Fixed Time Step"]
    Time --> DeltaTime["Delta Time"]
    
    App["Application"] --> FrameLimiter["Frame Limiter"]
    FrameLimiter --> |"limits"| FrameRate["Frame Rate"]
    
    Stopwatch["Stopwatch"] --> |"measures"| FrameTime["Frame Time"]
    
    App --> Time
    App --> Stopwatch
```

The engine supports several frame rate limiting strategies:

1. **Sleep**: Use sleep to limit the frame rate (efficient but less precise)
2. **Yield**: Use thread yielding for frame limiting (more CPU intensive but more precise)
3. **Uncapped**: Run at the maximum possible frame rate

Sources: [src/app.rs:237-253](), [src/app.rs:730-746]()

## Putting It All Together

Let's look at how these components interact in a complete application:

```mermaid
flowchart TD
    subgraph "Application Setup"
        Builder["ApplicationBuilder"] --> |"build()"| App["CoreApplication"]
        Builder --> |"adds"| Resources["Resources"]
        Builder --> |"configures"| World["World"]
    end
    
    subgraph "Game Loop"
        App --> |"runs"| GameLoop["Game Loop"]
        GameLoop --> Events["Handle Events"]
        Events --> StateUpdate["State Update"]
        StateUpdate --> FixedUpdate["Fixed Update"]
        FixedUpdate --> Update["Update"]
        Update --> FrameLimit["Frame Limiter"]
        FrameLimit --> Events
    end
    
    subgraph "State Management"
        App --> |"manages"| StateMachine["State Machine"]
        StateMachine --> |"contains"| States["State Stack"]
        States --> |"currently active"| CurrentState["Current State"]
        CurrentState --> |"returns"| Trans["Transition"]
        Trans --> |"processed by"| StateMachine
    end
    
    subgraph "ECS"
        App --> World
        World --> |"contains"| Entities["Entities"]
        World --> |"contains"| Components["Components"]
        App --> |"contains"| Resources
        GameLoop --> |"executes"| Dispatcher["Dispatcher"]
        Dispatcher --> |"schedules"| Systems["Systems"]
        Systems --> |"operate on"| World
    end
```

Sources: [src/app.rs:142-218](), [src/app.rs:227-256](), [src/app.rs:306-375](), [src/state.rs:365-731]()

## Integration with Other Systems

The core architecture connects with the engine's other subsystems:

```mermaid
flowchart TD
    Core["Core Architecture"] --> |"manages"| Rendering["Rendering System"]
    Core --> |"provides data for"| AssetManagement["Asset Management"]
    Core --> |"processes"| Input["Input System"]
    Core --> |"updates"| UI["UI System"]
    Core --> |"controls"| Audio["Audio System"]
    Core --> |"schedules"| Physics["Physics"]
    Core --> |"coordinates"| Animation["Animation"]
    
    subgraph "Core Components"
        Application["Application"]
        StateMachine["State Machine"]
        ECS["Entity Component System"]
        GameLoop["Game Loop"]
    end
    
    Core --> Application
    Core --> StateMachine
    Core --> ECS
    Core --> GameLoop
```

Each subsystem integrates with the core architecture through resources, systems, and components, maintaining a clear separation of concerns while allowing for efficient data flow.

Sources: [src/lib.rs:79-104](), [README.md:17-66]()

## Practical Usage

Creating an Amethyst application typically involves:

1. Creating an `ApplicationBuilder`
2. Adding necessary resources and configuration
3. Defining game states
4. Building and running the application

Here's a simplified example flow:

```mermaid
flowchart LR
    Start["Start"] --> Builder["Create ApplicationBuilder"]
    Builder --> AddResources["Add Resources"]
    AddResources --> ConfigFrameRate["Configure Frame Rate"]
    ConfigFrameRate --> SetupSystems["Setup Systems via DispatcherBuilder"]
    SetupSystems --> BuildApp["Build Application"]
    BuildApp --> RunApp["Run Application"]
    RunApp --> MainLoop["Main Game Loop"]
    MainLoop --> End["End"]
```

The core architecture provides a flexible foundation that can be extended and customized for different types of games and applications.

Sources: [README.md:59-83](), [src/lib.rs:14-63]()

---

