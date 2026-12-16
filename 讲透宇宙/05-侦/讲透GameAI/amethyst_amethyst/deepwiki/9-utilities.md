<!-- source: DeepWiki mcp.deepwiki.com · repo amethyst/amethyst · page 9 Utilities · fetched 2026-11-12 -->

# Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- amethyst_core/src/axis.rs
- amethyst_core/src/timing.rs
- amethyst_network/src/lib.rs
- amethyst_utils/src/auto_fov.rs
- amethyst_utils/src/fps_counter.rs
- amethyst_utils/src/ortho_camera.rs
- amethyst_utils/src/removal.rs
- amethyst_utils/src/tag.rs
- amethyst_utils/src/time_destroy.rs
- examples/auto_fov/main.rs
- examples/net_client/main.rs
- examples/net_server/main.rs

</details>



The Amethyst engine provides a collection of utility systems designed to simplify common game development tasks without directly fitting into the core engine architecture. These utilities enhance the engine's capabilities with additional functionality for performance monitoring, timing, camera control, entity management, and basic networking.

## Overview of Utilities

Amethyst's utilities are organized into several categories that support different aspects of game development:

```mermaid
graph TD
    A["Amethyst Utility Systems"] --> B["Performance Monitoring"]
    A --> C["Timing Utilities"]
    A --> D["Camera Utilities"]
    A --> E["Entity Management"]
    A --> F["Networking"]
    
    B --> B1["FpsCounter"]
    B --> B2["FpsCounterSystem"]
    
    C --> C1["Stopwatch"]
    
    D --> D1["CameraOrtho"]
    D --> D2["AutoFov"]
    
    E --> E1["Removal"]
    E --> E2["DestroyAtTime"]
    E --> E3["DestroyInTime"]
    E --> E4["Tag"]
    
    F --> F1["TcpNetworkBundle"]
    F --> F2["NetworkSimulationEvent"]
```

Sources: [amethyst_utils/src/fps_counter.rs](), [amethyst_core/src/timing.rs](), [amethyst_utils/src/ortho_camera.rs](), [amethyst_utils/src/auto_fov.rs](), [amethyst_utils/src/removal.rs](), [amethyst_utils/src/time_destroy.rs](), [amethyst_utils/src/tag.rs](), [amethyst_network/src/lib.rs]()

## Performance Monitoring

### FPS Counter

The FPS Counter provides a way to measure and display frame rate performance. It consists of these key components:

```mermaid
flowchart LR
    A["Time Resource"] --> B["FpsCounterSystem"]
    B --> C["FpsCounter Resource"]
    C --> D["frame_fps()"]
    C --> E["sampled_fps()"]
    F["Game Code"] --- D
    F --- E
```

The `FpsCounter` maintains a circular buffer of recent frame times and provides two methods for measuring performance:

- `frame_fps()`: Returns the FPS of just the last frame
- `sampled_fps()`: Returns the average FPS over several frames (configurable sample size)

#### Usage Example

```rust
// Add FPS counter with default sample size (20)
resources.insert(FpsCounter::default());

// Or use the bundle (recommended)
dispatcher_builder.add_bundle(FpsCounterBundle::new());
// OR with custom sample size
dispatcher_builder.add_bundle(FpsCounterBundle::sample_size(60));

// Reading FPS values
let fps = resources.get::<FpsCounter>().unwrap();
println!("Current FPS: {}", fps.frame_fps());
println!("Average FPS: {}", fps.sampled_fps());
```

Sources: [amethyst_utils/src/fps_counter.rs:15-148]()

## Timing Utilities

### Stopwatch

The `Stopwatch` utility provides precise timing functionality for gameplay logic, animations, and performance measurements.

```mermaid
stateDiagram-v2
    [*] --> "Waiting"
    
    "Waiting" --> "Started": start()
    "Started" --> "Ended": stop()
    "Started" --> "Started": elapsed()
    "Ended" --> "Started": start()
    
    "Started" --> "Waiting": reset()
    "Ended" --> "Waiting": reset()
    
    "Waiting" --> "Started": restart()
    "Started" --> "Started": restart()
    "Ended" --> "Started": restart()
```

The `Stopwatch` is implemented as a state machine with three states:

- `Waiting`: Initial state with zero elapsed time
- `Started`: Currently counting elapsed time (accumulated + current)
- `Ended`: Stopped with a fixed elapsed time

#### Usage Example

```rust
// Create a new stopwatch
let mut watch = Stopwatch::new();

// Start measuring time
watch.start();

// ... game logic ...

// Stop measuring time
watch.stop();

// Get elapsed time
let elapsed = watch.elapsed();

// Reset the stopwatch
watch.reset();

// Restart (reset and start)
watch.restart();
```

Sources: [amethyst_core/src/timing.rs:6-73]()

## Camera Utilities

### Ortho Camera

The `CameraOrtho` component automatically adjusts orthographic camera matrices based on screen dimensions.

```mermaid
flowchart TD
    A["ScreenDimensions"] --> B["build_camera_normalize_system()"]
    B --> C["CameraOrtho Component"]
    C --> D["Camera Component"]
    
    C --> E["mode: CameraNormalizeMode"]
    C --> F["world_coordinates: CameraOrthoWorldCoordinates"]
    
    E --> E1["Lossy"]
    E --> E2["Contain"]
    
    E1 --> G["Adjust camera matrix"]
    E2 --> G
```

The `CameraOrtho` system ensures consistent world coordinates regardless of screen size and provides two scaling modes:

- `Lossy`: Adjusts only one axis, potentially showing more or less content on the stretch direction
- `Contain`: Ensures all specified world coordinates are always visible

#### Usage Example

```rust
// Create a camera with normalized coordinates (0,0 to 1,1)
world.push((
    Transform::default(),
    Camera::standard_2d(1920.0, 1080.0),
    CameraOrtho::normalized(CameraNormalizeMode::Contain),
));

// Add the system to your dispatcher
dispatcher.add_system(build_camera_normalize_system());
```

Sources: [amethyst_utils/src/ortho_camera.rs:1-265]()

### Auto FOV

The `AutoFov` component automatically adjusts perspective camera field of view based on screen aspect ratio changes.

```mermaid
flowchart LR
    A["ScreenDimensions"] --> B["AutoFovSystem"]
    B --> C["AutoFov Component"]
    C --> D["Camera Component"]
    
    C --> C1["fov_y"]
    C --> C2["z_near"]
    
    B --> B1["Recalculate perspective matrix"]
    B1 --> D
```

The `AutoFov` system maintains consistent field of view when window size changes by automatically adjusting the horizontal FOV based on screen aspect ratio.

#### Usage Example

```rust
// Create a camera with auto FOV adjustment
world.push((
    Transform::default(),
    Camera::standard_3d(width, height),
    AutoFov::default(),
));

// Add the system to your dispatcher
dispatcher.add_system(AutoFovSystem);
```

Sources: [amethyst_utils/src/auto_fov.rs:1-86](), [examples/auto_fov/main.rs:227-232]()

## Entity Management Utilities

### Removal

The `Removal<I>` component marks entities for removal based on an ID of your choice.

```mermaid
flowchart TD
    A["Entity"] --> B["Removal<I> Component"]
    C["exec_removal(id)"] --> B
    C --> D["CommandBuffer"]
    D --> E["Entity removed"]
```

This utility provides type-safe batch removal of entities with the same ID.

#### Usage Example

```rust
// Define removal ID type
enum RemovalId {
    Enemy,
    Projectile,
}

// Mark entities for removal
world.push((Removal::new(RemovalId::Enemy),));
world.push((Removal::new(RemovalId::Projectile),));

// Add removal to existing entity
add_removal_to_entity(&mut world, entity, RemovalId::Enemy);

// Remove all entities with a specific removal ID
exec_removal(&mut commands, &mut world.into(), &RemovalId::Enemy);
```

Sources: [amethyst_utils/src/removal.rs:1-87]()

### Time Destroy

These components automatically destroy entities after a specified time:

```mermaid
flowchart TD
    A["Entity"] --> B["DestroyAtTime"]
    A --> C["DestroyInTime"]
    
    D["build_destroy_at_time_system()"] --> B
    E["build_destroy_in_time_system()"] --> C
    
    F["Time Resource"] --> D
    F --> E
    
    D --> G["CommandBuffer"]
    E --> G
    
    G --> H["Entity removed"]
```

Two components are provided:

- `DestroyAtTime`: Destroys at an absolute time (based on `Time::absolute_time_seconds`)
- `DestroyInTime`: Destroys after a time interval has elapsed

#### Usage Example

```rust
// Destroy at a specific time
world.push((
    DestroyAtTime { 
        time: time.absolute_time().as_secs_f64() + 10.0 
    },
));

// Destroy after 5 seconds
world.push((
    DestroyInTime { timer: 5.0 },
));

// Add the systems to your dispatcher
dispatcher.add_system(build_destroy_at_time_system());
dispatcher.add_system(build_destroy_in_time_system());
```

Sources: [amethyst_utils/src/time_destroy.rs:1-63]()

### Tag

The `Tag<T>` component provides a type-safe way to tag entities for processing.

```mermaid
flowchart TD
    A["Entity"] --> B["Tag<T> Component"]
    C["TagFinder<T>"] --> B
    C --> D["find()"]
    D --> E["Tagged Entity"]
```

This is a zero-sized component (no memory overhead) that provides type-safe tagging using generic parameters.

#### Usage Example

```rust
// Define tag types
struct PlayerTag;
struct EnemyTag;

// Tag entities
world.push((Tag::<PlayerTag>::default(),));
world.push((Tag::<EnemyTag>::default(),));

// Find tagged entities
let player_entity = TagFinder::<PlayerTag>::find(&mut world);
```

Sources: [amethyst_utils/src/tag.rs:1-51]()

## Networking Utilities

Amethyst provides basic TCP networking utilities for client-server communication.

```mermaid
flowchart TD
    A["TcpNetworkBundle"] --> B["TransportResource"]
    A --> C["EventChannel<NetworkSimulationEvent>"]
    A --> D["NetworkSimulationTime"]
    
    B --> E["send()"]
    
    C --> F["Connect"]
    C --> G["Disconnect"]
    C --> H["Message"]
    C --> I["RecvError"]
    C --> J["SendError"]
    
    K["Game Systems"] --- E
    C --- K
```

The network utility provides:

- TCP networking with non-blocking I/O
- Event-based networking through `NetworkSimulationEvent`
- Support for both client and server implementations
- Integration with Amethyst's ECS architecture

### Basic Client Example

```rust
// Add networking bundle (client)
dispatcher_builder.add_bundle(TcpNetworkBundle::new(None, 2048));

// Send message
let server_addr = "127.0.0.1:3457".parse().unwrap();
transport_resource.send(server_addr, payload.as_bytes());

// Process network events
for event in event_channel.read(&mut reader) {
    match event {
        NetworkSimulationEvent::Message(addr, payload) => {
            // Handle message
        }
        NetworkSimulationEvent::Connect(addr) => {
            // Handle new connection
        }
        // Other event types...
    }
}
```

### Basic Server Example

```rust
// Create TCP listener
let listener = TcpListener::bind("0.0.0.0:3457")?;
listener.set_nonblocking(true)?;

// Add networking bundle (server)
dispatcher_builder.add_bundle(TcpNetworkBundle::new(Some(listener), 2048));

// Process network events
for event in event_channel.read(&mut reader) {
    match event {
        NetworkSimulationEvent::Message(addr, payload) => {
            // Handle message and respond
            transport_resource.send(*addr, response.as_bytes());
        }
        // Other event types...
    }
}
```

Sources: [amethyst_network/src/lib.rs:1-15](), [examples/net_client/main.rs:1-115](), [examples/net_server/main.rs:1-106]()

## Integration with Amethyst ECS

All utility systems in Amethyst are designed to integrate with the Entity Component System architecture:

```mermaid
flowchart TD
    A["Amethyst Application"] --> B["World"]
    A --> C["Resources"]
    A --> D["Systems"]
    
    B --> E["Entities"]
    E --> E1["Components"]
    E1 --> E1a["CameraOrtho"]
    E1 --> E1b["AutoFov"]
    E1 --> E1c["Removal<I>"]
    E1 --> E1d["DestroyInTime"]
    E1 --> E1e["Tag<T>"]
    
    C --> C1["FpsCounter"]
    C --> C2["Time"]
    C --> C3["ScreenDimensions"]
    C --> C4["TransportResource"]
    
    D --> D1["FpsCounterSystem"]
    D --> D2["build_camera_normalize_system()"]
    D --> D3["AutoFovSystem"]
    D --> D4["build_destroy_in_time_system()"]
    D --> D5["build_destroy_at_time_system()"]
```

Sources: [amethyst_utils/src/fps_counter.rs:90-110](), [amethyst_utils/src/ortho_camera.rs:236-265](), [amethyst_utils/src/auto_fov.rs:59-85](), [amethyst_utils/src/time_destroy.rs:28-63]()

### Key Integration Points

- **Components**: Utility components like `CameraOrtho`, `AutoFov`, `Removal` attach to entities
- **Resources**: Global resources like `FpsCounter` and `TransportResource` store shared state
- **Systems**: Systems like `FpsCounterSystem` and `AutoFovSystem` process components and resources
- **Bundles**: Utility bundles simplify adding components, resources, and systems to your game

## Best Practices

- Use bundles when available to simplify setup (e.g., `FpsCounterBundle`)
- Choose appropriate sample sizes for FPS counter based on your needs (higher for smoother averages)
- Use camera utilities to ensure consistent rendering across different screen sizes
- Prefer entity management utilities over manual entity deletion for cleaner code
- Structure networking code with clear separation between server and client logic
- Consider combining multiple utility systems for more complex functionality

By leveraging these utilities, you can focus on game-specific code while letting Amethyst handle common tasks in a standardized way.

---

