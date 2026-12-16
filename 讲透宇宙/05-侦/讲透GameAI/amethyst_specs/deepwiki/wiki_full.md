# Page: Introduction to Specs ECS

# Introduction to Specs ECS

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/ci.yml
- CHANGELOG.md
- Cargo.toml
- README.md
- examples/basic.rs
- examples/full.rs
- src/lib.rs
- tests/tests.rs

</details>



This page provides a high-level overview of the Specs Entity Component System (ECS) framework, explaining its core architecture and fundamental concepts. Specs is a Rust implementation of the ECS pattern designed with a focus on parallelism, flexibility, and performance.

## What is Specs ECS?

Specs (Specs Parallel ECS) is an Entity-Component-System library that provides:

- Easy parallelism for system execution
- High flexibility with multiple storage options for components
- High performance for real-world applications
- Safe access to components through the type system

The library separates data from logic by organizing game objects (entities) as collections of components, with systems operating on these components in a data-oriented manner.

Sources: [Cargo.toml:4-13](), [README.md:21-32](), [src/lib.rs:5-9]()

## Core Concepts

The ECS pattern is built around three primary concepts, which Specs implements with additional supporting abstractions:

```mermaid
classDiagram
    class Entity {
        +id: Index
        +generation: Generation
    }
    
    class Component {
        <<trait>>
        +type Storage
    }
    
    class System {
        <<trait>>
        +type SystemData
        +run(SystemData)
    }
    
    class World {
        +register~T: Component~()
        +create_entity() EntityBuilder
        +maintain()
        +delete_entity(Entity)
    }
    
    class Dispatcher {
        +dispatch(World)
        +setup(World)
    }
    
    World *-- "many" Entity : contains
    World *-- "many" Component : manages through Storage
    Entity o-- "many" Component : has
    System --> SystemData : requires
    SystemData --> "reads/writes" Component : accesses
    Dispatcher --> "many" System : executes
```

**Architecture of Specs ECS**

Sources: [src/lib.rs:18-86](), [README.md:21-32]()

### Entity

An entity is simply an ID (index + generation) that represents a game object or any object in your application. Entities don't contain data or behavior; they serve as identifiers to which components can be attached.

### Component

Components are pure data structures that can be attached to entities. They implement the `Component` trait, which defines the storage type to use for the component.

```rust
struct Position(f32, f32);

impl Component for Position {
    type Storage = VecStorage<Self>;
}
```

Sources: [examples/basic.rs:7-19](), [tests/tests.rs:10-22](), [src/lib.rs:34-42]()

### System

Systems contain the logic that transforms component data. Each system implements the `System` trait, which requires defining:
- `SystemData`: what component data the system needs access to
- `run()`: the function that processes the component data

```rust
impl<'a> System<'a> for MovementSystem {
    type SystemData = (WriteStorage<'a, Position>, ReadStorage<'a, Velocity>);

    fn run(&mut self, (mut positions, velocities): Self::SystemData) {
        for (pos, vel) in (&mut positions, &velocities).join() {
            pos.0 += vel.0;
            pos.1 += vel.1;
        }
    }
}
```

Sources: [examples/basic.rs:21-38](), [src/lib.rs:72-95]()

### World

The `World` is the central container that manages entities, components, and resources. It provides methods to:
- Create and delete entities
- Register component types
- Access component storages
- Store and retrieve resources

Sources: [src/lib.rs:23-28](), [examples/basic.rs:45](), [tests/tests.rs:24-31]()

### Storage

Specs provides multiple storage implementations for components, each optimized for different use cases:

```mermaid
classDiagram
    class Storage {
        <<generic>>
        +get(Entity) Option~Component~
        +insert(Entity, Component)
        +remove(Entity)
    }
    
    class VecStorage {
        "Dense array, good for components on most entities"
    }
    
    class DenseVecStorage {
        "Default, good balance"
    }
    
    class HashMapStorage {
        "Good for rarely used components"
    }
    
    class NullStorage {
        "For marker components (flag-like)"
    }
    
    class FlaggedStorage {
        "Tracks modifications to components"
    }
    
    Storage <|-- VecStorage
    Storage <|-- DenseVecStorage
    Storage <|-- HashMapStorage
    Storage <|-- NullStorage
    Storage <|-- FlaggedStorage
```

**Component Storage Types**

Sources: [src/lib.rs:62-70](), [examples/full.rs:10-29]()

### Resources

Resources are global data not associated with specific entities but available to systems. They are stored in the `World` and can be accessed by systems as part of their `SystemData`.

Sources: [examples/full.rs:31-37](), [src/lib.rs:91-93]()

## Basic Usage

### Creating a World and Registering Components

The first step is to create a `World` and register your component types:

```rust
let mut world = World::new();
world.register::<Position>();
world.register::<Velocity>();
```

Sources: [examples/basic.rs:45-46](), [README.md:80-85]()

### Creating Entities with Components

Entities can be created using the builder pattern:

```rust
world.create_entity()
    .with(Position(0.0, 0.0))
    .with(Velocity(1.0, 1.0))
    .build();
```

Sources: [examples/basic.rs:60-65](), [README.md:89-94]()

### System Execution Flow

```mermaid
sequenceDiagram
    participant App
    participant World
    participant DispatcherBuilder
    participant Dispatcher
    participant System
    
    App->>World: create()
    App->>World: register::<Component>()
    App->>World: create_entity().with(Component).build()
    
    App->>DispatcherBuilder: new()
    App->>DispatcherBuilder: with(System, "name", &dependencies)
    DispatcherBuilder->>Dispatcher: build()
    
    App->>Dispatcher: setup(&mut world)
    App->>Dispatcher: dispatch(&world)
    Dispatcher->>System: run(SystemData)
    System-->>World: read/write components
```

**System Execution Flow**

Sources: [examples/basic.rs:40-69](), [README.md:79-108](), [src/lib.rs:159-169]()

### Implementing Systems

Systems are implemented by defining a struct and implementing the `System` trait:

```rust
struct VelocitySystem;

impl<'a> System<'a> for VelocitySystem {
    type SystemData = (WriteStorage<'a, Position>, ReadStorage<'a, Velocity>);

    fn run(&mut self, (mut positions, velocities): Self::SystemData) {
        for (pos, vel) in (&mut positions, &velocities).join() {
            pos.0 += vel.0;
            pos.1 += vel.1;
        }
    }
}
```

The `join()` method is used to iterate over entities that have all the specified components.

Sources: [examples/basic.rs:21-38](), [src/lib.rs:119-139]()

### Setting up and Running Systems

Systems are organized and executed using a `Dispatcher`:

```rust
let mut dispatcher = DispatcherBuilder::new()
    .with(VelocitySystem, "velocity", &[])
    .with(RenderSystem, "render", &["velocity"])
    .build();

dispatcher.setup(&mut world);
dispatcher.dispatch(&world);
```

The third parameter of `with()` specifies system dependencies, ensuring systems run in the correct order.

Sources: [examples/basic.rs:47-68](), [README.md:96-107]()

## Joining Component Storages

The `join()` method is a core feature that allows iterating over entities that have a specific set of components:

```rust
for (position, velocity) in (&positions, &velocities).join() {
    // Process only entities with both Position and Velocity
}
```

In parallel environments, you can use `par_join()` for parallel iteration:

```rust
(&positions, &velocities).par_join().for_each(|(position, velocity)| {
    // Process in parallel
});
```

For more advanced joining techniques, see [Join System](#3.1).

Sources: [examples/basic.rs:30-36](), [src/lib.rs:64-70](), [tests/tests.rs:341-352]()

## Relationship to Other Systems

Specs is built on several core libraries:

- **shred**: Provides the resource management and system execution framework
- **hibitset**: Efficient bit sets for tracking entity/component relationships
- **rayon**: Powers the parallel execution capabilities
- **shrev**: Event channels for component change notifications

For more details on specific subsystems of Specs, refer to:

- [Storage System](#2.3) for component storage implementations
- [System and Dispatcher](#2.4) for system execution details
- [Join System](#3.1) for efficient entity iteration
- [Save/Load System](#3.2) for serialization capabilities

Sources: [Cargo.toml:22-36](), [src/lib.rs:190-236]()

## Getting Started Example

Here's a complete minimal example of Specs in action:

```rust
use specs::prelude::*;

// Components
#[derive(Debug)]
struct Position(f32);

impl Component for Position {
    type Storage = VecStorage<Self>;
}

#[derive(Debug)]
struct Velocity(f32);

impl Component for Velocity {
    type Storage = VecStorage<Self>;
}

// System
struct MovementSystem;

impl<'a> System<'a> for MovementSystem {
    type SystemData = (WriteStorage<'a, Position>, ReadStorage<'a, Velocity>);

    fn run(&mut self, (mut pos, vel): Self::SystemData) {
        for (pos, vel) in (&mut pos, &vel).join() {
            pos.0 += vel.0;
        }
    }
}

fn main() {
    // Create world and register components
    let mut world = World::new();
    world.register::<Position>();
    world.register::<Velocity>();

    // Create entities
    world.create_entity().with(Position(0.0)).with(Velocity(2.0)).build();
    world.create_entity().with(Position(1.6)).with(Velocity(4.0)).build();
    world.create_entity().with(Position(5.4)).with(Velocity(1.5)).build();

    // This entity won't be processed by the system (no Velocity)
    world.create_entity().with(Position(2.0)).build();

    // Create and run dispatcher
    let mut dispatcher = DispatcherBuilder::new()
        .with(MovementSystem, "movement", &[])
        .build();
    
    dispatcher.setup(&mut world);
    dispatcher.dispatch(&world);
}
```

Sources: [examples/basic.rs:1-69](), [README.md:42-108]()

For more advanced usage, including resources, system dependencies, and other features, see the other pages in this wiki.

---

# Page: Key Concepts

# Key Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .rustfmt.toml
- Cargo.toml
- benches/parallel.rs
- benches/world.rs
- examples/cluster_bomb.rs
- src/lib.rs
- src/storage/data.rs
- src/world/lazy.rs
- src/world/mod.rs
- src/world/tests.rs
- src/world/world_ext.rs

</details>



This page explains the fundamental concepts of the Entity Component System (ECS) pattern as implemented in the Specs framework. Understanding these concepts is essential for effectively using Specs to build well-structured, performant game and simulation systems.

For information about specific implementations of these concepts, refer to the pages in the [Core Systems](#2) section.

## Entity Component System Architecture

The ECS pattern divides application logic into three primary elements:

```mermaid
graph TD
    subgraph "Entity (Identity)"
        E1["Entity { id, generation }"]
        E2["Entity { id, generation }"]
        E3["Entity { id, generation }"]
    end
    
    subgraph "Components (Data)"
        C1["Position Component"]
        C2["Velocity Component"]
        C3["Health Component"]
    end
    
    subgraph "Systems (Logic)"
        S1["Movement System"]
        S2["Collision System"]
    end
    
    E1 --- C1
    E1 --- C2
    E2 --- C1
    E2 --- C3
    E3 --- C2
    E3 --- C3
    
    S1 --> C1
    S1 --> C2
    S2 --> C1
    S2 --> C3
```

This architectural pattern provides several advantages:
- **Composition over inheritance**: Entities are defined by their component composition
- **Data-oriented design**: Components are pure data optimized for cache efficiency
- **Decoupling**: Systems operate on components without dependencies on entity types
- **Parallelism**: Systems can run in parallel when operating on different components

Sources: [src/lib.rs:5-24](), [src/lib.rs:98-140]()

## Entity

Entities are lightweight identifiers that serve as containers for components. In Specs, an Entity is simply a combination of an index and a generation counter.

```mermaid
classDiagram
    class Entity {
        +id: Index
        +generation: Generation
    }
    
    class Index {
        "u32 integer"
    }
    
    class Generation {
        "32-bit integer"
        +is_alive() bool
    }
    
    Entity *-- Index
    Entity *-- Generation
```

The generation value helps validate entity references after an entity has been deleted and its index potentially reused.

Typical entity operations:

```rust
// Create an entity
let entity = world.create_entity().build();

// Create multiple entities efficiently
let entities: Vec<_> = world.create_iter().take(5).collect();

// Delete an entity
world.delete_entity(entity).unwrap();
```

Sources: [src/world/mod.rs:8-9](), [src/world/world_ext.rs:225-270]()

## Component

Components are pure data structures associated with entities. Each component type must implement the `Component` trait, which specifies how the component data is stored.

```mermaid
classDiagram
    class Component {
        <<trait>>
        +type Storage
    }
    
    class VelocityComponent {
        +x: f32
        +y: f32
    }
    
    class PositionComponent {
        +x: f32
        +y: f32
    }
    
    Component <|.. VelocityComponent
    Component <|.. PositionComponent
    
    class Storage {
        <<trait>>
        +get(Entity) Option~Component~
        +insert(Entity, Component)
        +remove(Entity)
    }
    
    class VecStorage~T~ {
    }
    
    class HashMapStorage~T~ {
    }
    
    class DenseVecStorage~T~ {
    }
    
    class NullStorage~T~ {
    }
    
    Storage <|.. VecStorage
    Storage <|.. HashMapStorage
    Storage <|.. DenseVecStorage
    Storage <|.. NullStorage
```

Component implementation example:

```rust
struct Position(f32, f32);

impl Component for Position {
    type Storage = VecStorage<Self>;
}

struct Velocity(f32, f32);

impl Component for Velocity {
    type Storage = VecStorage<Self>;
}
```

Specs provides several storage implementations with different performance characteristics:

| Storage Type | Characteristics | Best Used For |
|--------------|-----------------|---------------|
| VecStorage | Contiguous memory, fast iteration | Components present on most entities |
| DenseVecStorage | Stores indices and values separately | General-purpose default storage |
| HashMapStorage | Hash-based lookup | Rarely used components |
| NullStorage | Zero memory overhead | Flag/marker components with no data |

Sources: [src/lib.rs:34-42](), [src/lib.rs:107-117](), [examples/cluster_bomb.rs:15-40]()

## System

Systems contain the logic that processes components. A system must implement the `System` trait, defining what data it needs access to and how it processes that data.

```mermaid
classDiagram
    class System {
        <<trait>>
        +type SystemData
        +run(SystemData)
    }
    
    class MovementSystem {
        +run((WriteStorage~Position~, ReadStorage~Velocity~))
    }
    
    class SystemData {
        <<trait>>
    }
    
    class ReadStorage~T~ {
    }
    
    class WriteStorage~T~ {
    }
    
    System <|.. MovementSystem
    SystemData <|.. ReadStorage
    SystemData <|.. WriteStorage
    MovementSystem --> ReadStorage : "uses"
    MovementSystem --> WriteStorage : "uses"
```

System implementation example:

```rust
struct MovementSystem;

impl<'a> System<'a> for MovementSystem {
    type SystemData = (WriteStorage<'a, Position>, ReadStorage<'a, Velocity>);

    fn run(&mut self, (mut positions, velocities): Self::SystemData) {
        // Process only entities with both Position and Velocity components
        for (position, velocity) in (&mut positions, &velocities).join() {
            position.0 += velocity.0;
            position.1 += velocity.1;
        }
    }
}
```

Systems are typically executed through a Dispatcher, which manages their execution order and dependencies:

```rust
let mut dispatcher = DispatcherBuilder::new()
    .with(MovementSystem, "movement", &[])
    .with(CollisionSystem, "collision", &["movement"])
    .build();

dispatcher.dispatch(&mut world);
```

Sources: [src/lib.rs:119-140](), [examples/cluster_bomb.rs:42-93](), [benches/parallel.rs:142-166]()

## World

The World is the central container that manages entities, components, and resources. It serves as the primary interface for creating and deleting entities and accessing component storages.

```mermaid
classDiagram
    class World {
        +register~T: Component~()
        +create_entity() EntityBuilder
        +maintain()
        +delete_entity(Entity)
        +read_storage~T~() ReadStorage~T~
        +write_storage~T~() WriteStorage~T~
        +insert~T~(T) Resource
    }
    
    class EntityBuilder {
        +with~T: Component~(T) EntityBuilder
        +build() Entity
    }
    
    class Entity {
        +id: Index
        +generation: Generation
    }
    
    class Storage {
        <<interface>>
    }
    
    class ReadStorage~T~ {
    }
    
    class WriteStorage~T~ {
    }
    
    class Resource {
        <<concept>>
    }
    
    World --> EntityBuilder : "creates"
    EntityBuilder --> Entity : "builds"
    World *-- Entity : "contains"
    World *-- Storage : "manages"
    World *-- Resource : "contains"
    ReadStorage ..|> Storage
    WriteStorage ..|> Storage
```

Basic World usage:

```rust
// Create a new world
let mut world = World::new();

// Register components
world.register::<Position>();
world.register::<Velocity>();

// Add global resources
world.insert(DeltaTime(0.016));

// Create entities with components
world.create_entity()
    .with(Position(0.0, 0.0))
    .with(Velocity(1.0, 0.5))
    .build();

// Access component storages
let positions = world.read_storage::<Position>();
let mut velocities = world.write_storage::<Velocity>();

// Process entity creation/deletion
world.maintain();
```

The `maintain()` method is particularly important as it applies any deferred operations (such as entity creation/deletion or component insertion) that have been queued through the LazyUpdate resource.

Sources: [src/world/world_ext.rs:14-42](), [src/world/world_ext.rs:102-296](), [src/lib.rs:142-169]()

## Resources

Resources are global data structures that aren't associated with specific entities. They are stored in the World and can be accessed by systems.

```mermaid
classDiagram
    class World {
        +insert~T: Resource~(T)
        +read_resource~T~() Fetch~T~
        +write_resource~T~() FetchMut~T~
    }
    
    class Resource {
        <<concept>>
    }
    
    class Fetch~T~ {
    }
    
    class FetchMut~T~ {
    }
    
    class DeltaTime {
        +0: f32
    }
    
    World *-- Resource : "contains"
    World --> Fetch : "provides"
    World --> FetchMut : "provides"
    Resource <|.. DeltaTime
    Fetch --> Resource : "accesses"
    FetchMut --> Resource : "accesses"
```

Resources can be anything from configuration data to game state:

```rust
// Define a resource
struct DeltaTime(f32);

// Add the resource to the world
world.insert(DeltaTime(0.016));

// Access resources in systems
impl<'a> System<'a> for PhysicsSystem {
    type SystemData = (
        WriteStorage<'a, Position>,
        ReadStorage<'a, Velocity>,
        Read<'a, DeltaTime>
    );
    
    fn run(&mut self, (mut positions, velocities, dt): Self::SystemData) {
        for (pos, vel) in (&mut positions, &velocities).join() {
            pos.0 += vel.0 * dt.0;
            pos.1 += vel.1 * dt.0;
        }
    }
}
```

Sources: [src/world/world_ext.rs:143-159](), [src/world/world_ext.rs:199-213](), [benches/parallel.rs:135-138]()

## Join Mechanism

The Join trait is a core feature of Specs that allows efficient iteration over entities that have a specific set of components.

```mermaid
flowchart TD
    subgraph "Entities"
        E1["Entity 1"]
        E2["Entity 2"]
        E3["Entity 3"]
    end
    
    subgraph "Position Storage"
        PS1["Position for Entity 1"]
        PS2["Position for Entity 2"]
    end
    
    subgraph "Velocity Storage"
        VS1["Velocity for Entity 1"]
        VS3["Velocity for Entity 3"]
    end
    
    subgraph "Join Result"
        JR1["(Position1, Velocity1) for Entity 1"]
    end
    
    E1 --> PS1
    E2 --> PS2
    E1 --> VS1
    E3 --> VS3
    
    PS1 --> JR1
    VS1 --> JR1
```

When you join component storages, you get an iterator that yields only entities that have all the specified components:

```rust
// Basic join
for (position, velocity) in (&positions, &velocities).join() {
    // Process only entities with both Position and Velocity
}

// Join with entity ID
for (entity, position) in (&entities, &positions).join() {
    // Access entity ID along with components
}

// Parallel join (requires "parallel" feature)
(&mut positions, &velocities).par_join().for_each(|(pos, vel)| {
    // Process components in parallel
});
```

The join system is implemented using efficient bitset operations, making it very performant even with large numbers of entities.

Sources: [src/lib.rs:64-70](), [src/lib.rs:131-136](), [examples/cluster_bomb.rs:82-91]()

## LazyUpdate

LazyUpdate is a built-in resource that allows for deferred entity and component operations. This is particularly useful for systems that need to create or modify entities without disturbing the current system execution.

```mermaid
sequenceDiagram
    participant System
    participant LazyUpdate
    participant World
    
    System->>LazyUpdate: create_entity()
    System->>LazyUpdate: insert(entity, component)
    System->>LazyUpdate: exec(closure)
    
    Note over System,LazyUpdate: Later...
    
    World->>LazyUpdate: maintain()
    LazyUpdate->>World: Apply all queued operations
```

LazyUpdate usage example:

```rust
// Access LazyUpdate resource
let lazy = world.read_resource::<LazyUpdate>();
let entities = world.entities();

// Create an entity lazily
let entity = lazy.create_entity(&entities)
    .with(Position(1.0, 3.0))
    .build();

// Insert component lazily
lazy.insert(entity, Velocity(-1.0, 0.0));

// Execute arbitrary code lazily
lazy.exec(|world| {
    // This will be executed during world.maintain()
    println!("Executing deferred operation");
});

// Apply lazy updates
world.maintain();
```

This mechanism is essential for systems that need to create or modify entities based on the state of other entities, such as spawning bullets from a weapon or creating particle effects.

Sources: [src/world/lazy.rs:142-189](), [src/world/lazy.rs:365-369](), [examples/cluster_bomb.rs:46-50]()

## Data Flow in ECS

To understand how these concepts interact, let's examine the typical data flow in a Specs application:

```mermaid
flowchart TD
    subgraph "Initialization"
        A["Create World"]
        B["Register Components"]
        C["Add Resources"]
        D["Create Initial Entities"]
        E["Build Dispatcher"]
    end
    
    subgraph "Game Loop"
        F["Update Resources"]
        G["Dispatch Systems"]
        H["World.maintain()"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    
    E --> F
    F --> G
    G --> H
    H -->|"Next Frame"| F
```

The initialization phase sets up the ECS structure, while the game loop processes the data each frame:

1. **Create World**: Initialize the central container
2. **Register Components**: Tell the world what component types to expect
3. **Add Resources**: Insert global data
4. **Create Initial Entities**: Populate the world
5. **Build Dispatcher**: Set up the system execution order

Game loop:
1. **Update Resources**: Modify global data (time, input, etc.)
2. **Dispatch Systems**: Run all systems in the specified order
3. **Maintain World**: Apply deferred operations and clean up deleted entities

This flow enables a clean separation of concerns and efficient parallel processing.

Sources: [src/lib.rs:142-169](), [examples/cluster_bomb.rs:142-199](), [benches/world.rs:170-175]()

## Summary

Specs implements the Entity Component System pattern with a focus on performance and ergonomics. The key concepts include:

| Concept | Role | Implementation |
|---------|------|----------------|
| Entity | Identity | Simple ID (index + generation) |
| Component | Data | Trait + associated Storage type |
| System | Logic | Trait with SystemData and run method |
| World | Container | Central manager for entities, components, resources |
| Storage | Data management | Various implementations for different use cases |
| Resources | Global data | Any type stored in World, not associated with entities |
| Join | Entity filtering | Mechanism to iterate over entities with specific components |
| LazyUpdate | Deferred operations | Resource for queuing operations to be applied later |

Understanding these concepts and their interactions is essential for effectively using Specs to build well-structured and performant applications.

Sources: [src/lib.rs:5-24](), [src/lib.rs:98-140](), [src/world/world_ext.rs:14-42]()

---

# Page: Core Systems

# Core Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Cargo.toml
- src/lib.rs
- src/storage/data.rs
- src/storage/mod.rs
- src/storage/storages.rs
- src/world/lazy.rs
- src/world/mod.rs
- src/world/tests.rs
- src/world/world_ext.rs

</details>



This page documents the foundational systems that form the backbone of the Specs Entity Component System (ECS) framework. Core Systems refers to the essential architectural components that enable efficient entity management, component storage, and system execution.

For more detailed information on specific subsystems, see:
- [World and Entity Management](#2.1)
- [Component System](#2.2)
- [Storage System](#2.3)
- [System and Dispatcher](#2.4)
- [Resources](#2.5)

## Architecture Overview

The following diagram illustrates the primary components that make up the Core Systems in Specs:

```mermaid
classDiagram
    class World {
        +register~T: Component~()
        +create_entity() EntityBuilder
        +maintain()
        +delete_entity(Entity)
    }
    
    class Entity {
        +id: Index
        +generation: Generation
    }
    
    class Component {
        <<trait>>
        +type Storage
    }
    
    class System {
        <<trait>>
        +type SystemData
        +run(SystemData)
    }
    
    class Dispatcher {
        +dispatch(World)
        +setup(World)
    }
    
    class Storage {
        <<interface>>
        +get(Entity) Option~Component~
        +insert(Entity, Component)
        +remove(Entity)
    }
    
    class Resource {
        <<concept>>
    }
    
    World *-- Entity : "contains"
    World *-- "many" Storage : "manages"
    World *-- Resource : "contains"
    Entity --> "many" Component : "has"
    Storage --> Component : "stores"
    System --> SystemData : "requires"
    SystemData --> Storage : "accesses"
    SystemData --> Resource : "accesses"
    Dispatcher --> "many" System : "executes"
```

Sources: [src/lib.rs:25-85](), [src/world/mod.rs:1-13]()

## World

The `World` serves as the central container for all entities, components, resources, and systems. It's based on the `World` struct from the `shred` crate but extended with additional ECS functionality through the `WorldExt` trait.

### Key Responsibilities:

- Entity creation and deletion
- Component type registration
- Resource management
- System execution coordination
- Maintenance operations (cleanup and lazy updates)

```mermaid
classDiagram
    class World {
        +new() Self
        +register~T: Component~()
        +register_with_storage~F, T~(storage: F)
        +read_storage~T: Component~() ReadStorage~T~
        +write_storage~T: Component~() WriteStorage~T~
        +read_resource~T: Resource~() Read~T~
        +write_resource~T: Resource~() Write~T~
        +create_entity() EntityBuilder
        +delete_entity(Entity) Result
        +maintain()
    }
    
    class WorldExt {
        <<trait>>
        +new() Self
        +register~T: Component~()
        +read_storage~T: Component~() ReadStorage~T~
        +write_storage~T: Component~() WriteStorage~T~
        +read_resource~T: Resource~() Read~T~
        +write_resource~T: Resource~() Write~T~
        +entities() Read~EntitiesRes~
        +create_entity() EntityBuilder
        +delete_entity(Entity) Result
        +maintain()
    }
    
    World ..|> WorldExt: "implements"
```

Sources: [src/world/world_ext.rs:102-296](), [src/world/world_ext.rs:298-421]()

## Entity Management

Entities in Specs are lightweight identifiers consisting of an index and a generation counter. The generation prevents use-after-free errors when entity IDs are reused.

### Entity Structure and Management:

```mermaid
classDiagram
    class Entity {
        +id: Index
        +generation: Generation
        +id() Index
        +gen() Generation
    }
    
    class EntitiesRes {
        +alloc: Allocator
        +create() Entity
        +delete(Entity) Result
        +is_alive(Entity) bool
    }
    
    class EntityBuilder {
        +entity: Entity
        +world: &World
        +with~T: Component~(T) Self
        +build() Entity
    }
    
    class Builder {
        <<trait>>
        +with~T: Component~(T) Self
        +build() Entity
    }
    
    Entity --> EntitiesRes: "managed by"
    Builder <|-- EntityBuilder: "implements"
    EntityBuilder --> Entity: "builds"
```

Sources: [src/world/mod.rs:25-39](), [src/world/mod.rs:42-106](), [src/world/mod.rs:178-221]()

## Component System

Components are pure data structures attached to entities. They are implemented as types that implement the `Component` trait, which specifies the storage type to use.

### Component Definition:

```mermaid
classDiagram
    class Component {
        <<trait>>
        +type Storage: UnprotectedStorage~Self~
    }

    class VecStorage~T~ {
        -data: Vec~MaybeUninit~T~~
    }
    
    class DenseVecStorage~T~ {
        -data: Vec~T~
        -entity_id: Vec~Index~
        -data_id: Vec~Index~
    }
    
    class HashMapStorage~T~ {
        -data: HashMap~Index, T~
    }
    
    class NullStorage~T~ {
        // For zero-sized types
    }
    
    Component --> VecStorage: "can use"
    Component --> DenseVecStorage: "can use"
    Component --> HashMapStorage: "can use"
    Component --> NullStorage: "can use"
```

Sources: [src/storage/storages.rs:30-645]()

## Storage System

The storage system efficiently manages component data through multiple layers:

1. `UnprotectedStorage` - Low-level storage trait that handles raw component data
2. `MaskedStorage` - Adds a bitset mask to track which entities have components
3. `Storage` - High-level interface providing safe access to components with entity validation

### Storage Hierarchy:

```mermaid
classDiagram
    class UnprotectedStorage~T~ {
        <<trait>>
        +type AccessMut
        +clean(BitSetLike)
        +get(Index) -> &T
        +get_mut(Index) -> AccessMut
        +insert(Index, T)
        +remove(Index) -> T
    }
    
    class MaskedStorage~T~ {
        -mask: BitSet
        -inner: T::Storage
        +new(T::Storage) Self
        +remove(Index) Option~T~
        +drop(Index)
        +clear()
    }
    
    class Storage~'e, T, D~ {
        +get(Entity) Option~&T~
        +get_mut(Entity) Option~&mut T~
        +insert(Entity, T) InsertResult~T~
        +remove(Entity) Option~T~
    }
    
    class ReadStorage~'a, T~ {
    }
    
    class WriteStorage~'a, T~ {
    }
    
    Storage o-- MaskedStorage: "contains"
    MaskedStorage --> UnprotectedStorage: "uses"
    
    ReadStorage --|> Storage: "is a"
    WriteStorage --|> Storage: "is a"
```

Sources: [src/storage/mod.rs:109-135](), [src/storage/mod.rs:167-237](), [src/storage/mod.rs:242-454](), [src/storage/data.rs:8-118](), [src/storage/data.rs:146-204]()

## System and Dispatcher

Systems contain the logic that processes entities and their components. The Dispatcher manages system execution order based on dependencies.

### System Structure:

```mermaid
classDiagram
    class System {
        <<trait>>
        +type SystemData
        +run(SystemData)
    }
    
    class SystemData {
        <<trait>>
        +setup(World)
        +fetch(World)
        +reads() Vec~ResourceId~
        +writes() Vec~ResourceId~
    }
    
    class Dispatcher {
        +dispatch(World)
        +setup(World)
    }
    
    class DispatcherBuilder {
        +new() Self
        +with(System, name, dependencies) Self
        +build() Dispatcher
    }
    
    System --> SystemData: "uses"
    Dispatcher --> System: "executes"
    DispatcherBuilder --> Dispatcher: "builds"
```

### System Execution Flow:

```mermaid
sequenceDiagram
    participant App
    participant World
    participant Dispatcher
    participant System
    participant Storage
    
    App->>Dispatcher: dispatch(world)
    Dispatcher->>System: run(system_data)
    System->>Storage: read/write components
    System-->>Dispatcher: complete
    Dispatcher-->>App: complete
    App->>World: maintain()
```

Sources: [src/lib.rs:72-87]()

## Resources

Resources are globally unique data objects stored in the `World`. They can be accessed by systems without being tied to specific entities.

### Built-in Resources:

```mermaid
classDiagram
    class EntitiesRes {
        +alloc: Allocator
        +create() Entity
        +delete(Entity)
        +is_alive(Entity) bool
    }
    
    class LazyUpdate {
        +insert(Entity, Component)
        +remove~Component~(Entity)
        +exec(FnOnce(World))
        +create_entity(EntitiesRes) LazyBuilder
    }
    
    class World {
        +read_resource~T~ Read~T~
        +write_resource~T~ Write~T~
        +insert(T)
    }
    
    World --> EntitiesRes: "contains"
    World --> LazyUpdate: "contains"
```

Sources: [src/world/lazy.rs:142-382](), [src/world/world_ext.rs:205-213]()

## LazyUpdate and Deferred Operations

The `LazyUpdate` system allows operations to be queued for execution during the next call to `World::maintain()`. This is useful for creating entities from within systems without running into borrowing issues.

### Lazy Operations Flow:

```mermaid
sequenceDiagram
    participant System
    participant LazyUpdate
    participant Queue
    participant World
    
    System->>LazyUpdate: insert(entity, component)
    LazyUpdate->>Queue: push(closure)
    System->>LazyUpdate: create_entity(entities)
    LazyUpdate->>LazyBuilder: new(entity, lazy)
    LazyBuilder-->>System: builder
    System->>World: maintain()
    World->>LazyUpdate: maintain()
    LazyUpdate->>Queue: pop()
    LazyUpdate->>World: execute closures
```

Sources: [src/world/lazy.rs:142-382](), [src/world/lazy.rs:82-120](), [src/world/world_ext.rs:406-414]()

## Storage Implementations

Specs provides several storage implementations with different performance characteristics:

| Storage Type | Description | Best Use Case |
|--------------|-------------|--------------|
| `VecStorage` | Contiguous array where entity IDs are indices | Components that most entities have |
| `DenseVecStorage` | Dense vector with entity ID redirection | Good balance of memory and performance |
| `HashMapStorage` | Hash map-based storage | Rare components |
| `NullStorage` | Special storage for zero-sized components | Flag components with no data |
| `BTreeStorage` | BTree-based storage | Ordered iteration by entity ID |
| `DefaultVecStorage` | Vec-based with default values | Components with sensible defaults |

Sources: [src/storage/storages.rs:30-645]()

## Integration of Core Systems

The following diagram shows how the core systems work together in a typical Specs application:

```mermaid
flowchart TD
    A["Application"] --> B["World::new()"]
    B --> C["register~Component~()"]
    B --> D["insert~Resource~()"]
    
    A --> E["DispatcherBuilder::new()"]
    E --> F["with(System, name, deps)"]
    F --> G["build() -> Dispatcher"]
    
    A --> H["create_entity().with(Component).build()"]
    
    A --> I["Dispatcher::dispatch(world)"]
    I --> J["System::run(system_data)"]
    J --> K["Components Read/Write"]
    J --> L["LazyUpdate Queue"]
    
    A --> M["World::maintain()"]
    M --> N["process LazyUpdate queue"]
    M --> O["cleanup deleted entities"]
```

Sources: [src/lib.rs:142-169](), [src/world/world_ext.rs:406-414]()

## Join System

The Join system is a powerful feature that allows for efficient iteration over entities with specific components:

```mermaid
classDiagram
    class Join {
        <<trait>>
        +type Mask: BitSetLike
        +type Type
        +type Value
        +open() -> (Mask, Value)
        +get(value: &mut Value, id: Index) -> Type
    }
    
    class Storage~'e, T, D~ {
    }
    
    class BitSetAnd {
    }
    
    class BitSetOr {
    }
    
    class BitSetNot {
    }
    
    Join <|.. Storage: "implements"
    BitSetAnd --> "2" BitSetLike: "combines"
    BitSetOr --> "2" BitSetLike: "combines"
    BitSetNot --> "1" BitSetLike: "inverts"
```

The `Join` trait enables filtering entities based on component presence, allowing operations like:
- `(&storage_a, &storage_b).join()` - Entities with both components
- `(&storage_a, !&storage_b).join()` - Entities with A but not B
- `(&entities, &mut storage_a).join()` - All entities with component A for mutation

Sources: [src/storage/mod.rs:477-528](), [src/storage/mod.rs:651-678]()

---

# Page: World and Entity Management

# World and Entity Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- examples/basic.rs
- examples/full.rs
- src/changeset.rs
- src/prelude.rs
- src/storage/data.rs
- src/world/entity.rs
- src/world/lazy.rs
- src/world/mod.rs
- src/world/tests.rs
- src/world/world_ext.rs
- tests/tests.rs

</details>



The World and Entity Management system is the core foundation of Specs ECS, responsible for creating, tracking, and destroying entities as well as managing components and resources. This page explains how the `World` container maintains entities and how they can be created, accessed, and deleted.

For information about component storage implementations, see [Storage System](#2.3). For information about systems and dispatchers, see [System and Dispatcher](#2.4).

## Core Concepts

```mermaid
classDiagram
    class World {
        +register~T: Component~()
        +create_entity() EntityBuilder
        +maintain()
        +delete_entity(Entity)
        +is_alive(Entity) bool
    }
    
    class Entity {
        +id: Index
        +generation: Generation
    }
    
    class EntitiesRes {
        -alloc: Allocator
        +create() Entity
        +delete(Entity)
        +is_alive(Entity) bool
    }
    
    class Allocator {
        -generations: Vec~ZeroableGeneration~
        -alive: BitSet
        -raised: AtomicBitSet
        -killed: AtomicBitSet
        -cache: EntityCache
        +allocate() Entity
        +kill(Entity[]) Result
    }
    
    class EntityBuilder {
        +entity: Entity
        +world: World
        +with~T: Component~(T) EntityBuilder
        +build() Entity
    }
    
    class LazyBuilder {
        +entity: Entity
        +lazy: LazyUpdate
        +with~T: Component~(T) LazyBuilder
        +build() Entity
    }
    
    class LazyUpdate {
        +exec(FnOnce)
        +insert~C: Component~(Entity, C)
        +remove~C: Component~(Entity)
        +maintain(World)
    }
    
    World *-- EntitiesRes : contains
    EntitiesRes *-- Allocator : contains
    World ..> EntityBuilder : creates
    World ..> LazyUpdate : contains
    LazyUpdate ..> LazyBuilder : creates
    Entity --> "id" Index
    Entity --> "generation" Generation
```

Sources: [src/world/mod.rs:1-222](), [src/world/entity.rs:1-140](), [src/world/lazy.rs:1-140]()

## World Container

The `World` is the central container for all ECS data, providing API functions to interact with entities, components, and resources.

```mermaid
flowchart TB
    World["World"]
    Entities["EntitiesRes"]
    Components["Component Storages"]
    Resources["Resources"]
    LazyUpdate["LazyUpdate"]
    MetaTable["MetaTable"]
    
    World --> Entities
    World --> Components
    World --> Resources
    World --> LazyUpdate
    World --> MetaTable
    
    subgraph "Entity Management"
        Entities --> Allocator
        Allocator --> EntityCache["EntityCache"]
        Allocator --> BitSets["BitSets (alive/killed/raised)"]
        Allocator --> Generations["Generations Vec"]
    end
    
    subgraph "Component Storage"
        Components --> Storage1["Storage<ComponentA>"]
        Components --> Storage2["Storage<ComponentB>"]
        Components --> StorageN["Storage<...>"]
    end
```

Sources: [src/world/world_ext.rs:1-70](), [src/world/entity.rs:20-65]()

The World is initialized with three default resources:

1. `EntitiesRes` - Manages entity creation and deletion
2. `MetaTable<dyn AnyStorage>` - Tracks component storages for cleanup
3. `LazyUpdate` - Handles deferred operations

```rust
// Create a new World
let mut world = World::new();
```

Sources: [src/world/world_ext.rs:298-307](), [examples/basic.rs:41-45]()

### Registration of Components

Before entities can have components, the component types must be registered with the world:

```rust
// Register a component type
world.register::<PositionComponent>();
world.register::<VelocityComponent>();
```

The `register` method creates a `MaskedStorage` for the component type if it doesn't already exist:

Sources: [src/world/world_ext.rs:308-324](), [examples/basic.rs:46-46](), [examples/full.rs:217-223]()

## Entity Management

### Entity Structure

An entity is represented by a simple struct containing two values:

```mermaid
classDiagram
    class Entity {
        +Index id
        +Generation generation
    }
    
    class Index {
        <<type>>
        u32
    }
    
    class Generation {
        <<struct>>
        -NonZeroI32 value
        +is_alive() bool
        +id() i32
    }
    
    Entity --> Index
    Entity --> Generation
```

Sources: [src/world/entity.rs:232-253]()

- `Index` (u32): A unique identifier for accessing component data
- `Generation` (NonZeroI32): A version counter used to validate entity references

### Entity Creation

There are multiple ways to create entities:

1. **Immediate creation** through the `World`:

```rust
// Create an entity with components
let entity = world.create_entity()
    .with(Position { x: 0.0, y: 0.0 })
    .with(Velocity { x: 1.0, y: 0.0 })
    .build();
```

2. **Atomic creation** through `EntitiesRes`:

```rust
// Create just an entity without components
let entity = world.entities().create();
```

3. **Lazy creation** through `LazyUpdate`:

```rust
// Create an entity that will be finalized on world.maintain()
let entity = lazy_update.create_entity(&entities)
    .with(Position { x: 0.0, y: 0.0 })
    .build();
```

4. **Batch creation** using iterator:

```rust
// Create multiple entities at once
let entities: Vec<Entity> = world.create_iter().take(5).collect();
```

Sources: [src/world/world_ext.rs:354-370](), [src/world/entity.rs:271-291](), [src/world/lazy.rs:365-369](), [examples/basic.rs:60-65]()

### Entity Builder Pattern

Entity creation uses a builder pattern to attach components:

```mermaid
sequenceDiagram
    participant Client
    participant World
    participant EntityBuilder
    participant ComponentStorage
    
    Client->>World: create_entity()
    World->>EntityBuilder: create EntityBuilder
    Client->>EntityBuilder: with(ComponentA)
    EntityBuilder->>ComponentStorage: insert(entity, componentA)
    Client->>EntityBuilder: with(ComponentB)
    EntityBuilder->>ComponentStorage: insert(entity, componentB)
    Client->>EntityBuilder: build()
    EntityBuilder-->>Client: entity
```

Sources: [src/world/mod.rs:108-221](), [examples/basic.rs:60-65]()

The `Builder` trait is implemented by both `EntityBuilder` and `LazyBuilder`, providing a common interface:

```rust
pub trait Builder {
    fn with<T: Component>(self, c: T) -> Self;
    fn build(self) -> Entity;
}
```

Sources: [src/world/mod.rs:40-106]()

### Entity Deletion

Entities can be deleted in multiple ways:

1. **Immediate deletion** through the `World`:

```rust
// Delete an entity and all its components
world.delete_entity(entity).unwrap();
```

2. **Atomic deletion** through `EntitiesRes`:

```rust
// Mark an entity for deletion (will be deleted on world.maintain())
world.entities().delete(entity).unwrap();
```

3. **Batch deletion**:

```rust
// Delete multiple entities at once
world.delete_entities(&entities).unwrap();

// Or delete all entities
world.delete_all();
```

Sources: [src/world/world_ext.rs:372-397](), [src/world/entity.rs:309-311](), [tests/tests.rs:17-33]()

### Entity Validation

The `Generation` value allows Specs to validate entity references. When an entity is deleted, its generation is changed, allowing the system to detect stale entity references:

```rust
// Check if an entity is still alive
if world.is_alive(entity) {
    // Use the entity...
}
```

Sources: [src/world/world_ext.rs:398-404](), [src/world/entity.rs:121-129](), [tests/tests.rs:185-200]()

## Allocator and Entity Lifecycle

```mermaid
flowchart TD
    CreateEntity["Create Entity"]
    AllocateIndex["Allocate Index (from cache or new)"]
    AssignGeneration["Assign Generation"]
    EntityCreated["Entity Created"]
    
    DeleteEntity["Delete Entity"]
    MarkDeleted["Mark Entity as Deleted"]
    IncrementGeneration["Increment Generation"]
    ReturnToCache["Return Index to Cache"]
    
    ReusedIndex["Reused Index gets new Generation"]
    
    CreateEntity --> AllocateIndex
    AllocateIndex --> AssignGeneration
    AssignGeneration --> EntityCreated
    
    DeleteEntity --> MarkDeleted
    MarkDeleted --> IncrementGeneration
    IncrementGeneration --> ReturnToCache
    
    ReturnToCache -.-> AllocateIndex
    ReturnToCache -.-> ReusedIndex
```

Sources: [src/world/entity.rs:58-214]()

The `Allocator` handles the internal mechanics of entity lifecycle:

1. **Creation**: Allocates a new index from cache or increases the max ID
2. **Deletion**: Marks entity as deleted and updates its generation
3. **Reuse**: Reuses deleted entity IDs with new generations

Generation values maintain entity validity:
- Positive generations indicate alive entities
- Negative generations indicate dead entities
- When reusing an index, increment the generation to invalidate old references

Sources: [src/world/entity.rs:432-531](), [tests/tests.rs:59-86]()

## Lazy Updates

The `LazyUpdate` resource provides deferred entity and component operations that are executed during `World::maintain()`:

```mermaid
sequenceDiagram
    participant System
    participant LazyUpdate
    participant Queue
    participant World
    
    System->>LazyUpdate: insert(entity, component)
    LazyUpdate->>Queue: push(operation)
    
    System->>LazyUpdate: remove<Component>(entity)
    LazyUpdate->>Queue: push(operation)
    
    System->>LazyUpdate: exec(closure)
    LazyUpdate->>Queue: push(operation)
    
    Note over System,World: Later...
    
    World->>World: maintain()
    World->>LazyUpdate: clone().maintain(world)
    LazyUpdate->>Queue: pop()
    Queue-->>LazyUpdate: operation
    LazyUpdate->>World: execute operation
    
    loop Until queue empty
        LazyUpdate->>Queue: pop()
        Queue-->>LazyUpdate: operation
        LazyUpdate->>World: execute operation
    end
```

Sources: [src/world/lazy.rs:142-382](), [src/world/world_ext.rs:406-414](), [tests/tests.rs:94-115]()

`LazyUpdate` allows operations that would otherwise cause borrow check issues in systems:

- Insert components: `lazy.insert(entity, component)`
- Remove components: `lazy.remove::<Component>(entity)`
- Create entities: `lazy.create_entity(&entities)`
- Execute arbitrary code: `lazy.exec(|world| { /* code */ })`

Sources: [src/world/lazy.rs:160-363](), [tests/tests.rs:36-73]()

## World Maintenance

The `maintain()` method is crucial for finalizing pending changes:

```rust
// Apply all pending entity operations and lazy updates
world.maintain();
```

During maintenance, the World:

1. Processes entity operations (creation/deletion)
2. Executes all queued `LazyUpdate` operations
3. Cleans up components from deleted entities

Sources: [src/world/world_ext.rs:406-421](), [examples/full.rs:264-264](), [tests/tests.rs:141-143]()

## Practical Example

Here's a complete example of World and Entity Management:

```rust
// Create a new world
let mut world = World::new();

// Register components
world.register::<Position>();
world.register::<Velocity>();

// Create entities with components
world.create_entity()
    .with(Position { x: 0.0, y: 0.0 })
    .with(Velocity { x: 1.0, y: 1.0 })
    .build();

let entity = world.create_entity()
    .with(Position { x: 2.0, y: 2.0 })
    .build();

// Lazy operations
{
    let lazy = world.read_resource::<LazyUpdate>();
    lazy.insert(entity, Velocity { x: 0.5, y: 0.5 });
}

// Apply lazy updates
world.maintain();

// Check if entity is alive
if world.is_alive(entity) {
    // Delete entity
    world.delete_entity(entity).unwrap();
}
```

Sources: [examples/basic.rs:40-68](), [examples/full.rs:216-272](), [tests/tests.rs:36-57]()

---

# Page: Component System

# Component System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .rustfmt.toml
- Cargo.toml
- benches/parallel.rs
- benches/world.rs
- examples/cluster_bomb.rs
- src/lib.rs
- src/storage/data.rs
- src/world/lazy.rs
- src/world/mod.rs
- src/world/tests.rs
- src/world/world_ext.rs

</details>



This page details how components are defined, registered, and associated with entities in the Specs Entity-Component-System (ECS) framework. Components represent the data aspect of the ECS pattern, containing attributes that can be attached to entities. For information about entities and how they're managed, see [World and Entity Management](#2.1). For details on how components are stored internally, see [Storage System](#2.3).

## What Are Components?

In the Specs ECS framework, components are strictly data - they don't contain any behavior. Components are attached to entities and represent specific aspects or properties of those entities.

```mermaid
graph TD
    subgraph "Component System Overview"
        Entity["Entity (ID)"] --- C1["Component A"]
        Entity --- C2["Component B"]
        Entity --- C3["Component C"]
        
        C1 --> S1["Storage<ComponentA>"]
        C2 --> S2["Storage<ComponentB>"]
        C3 --> S3["Storage<ComponentC>"]
    end
```

Sources: [src/lib.rs:30-42](), [src/world/mod.rs:6-7]()

## Defining Components

Components in Specs are user-defined types (typically structs) that implement the `Component` trait. The only requirement for implementing this trait is defining the associated `Storage` type that will be used to store the component data.

```mermaid
classDiagram
    class Component {
        <<trait>>
        +type Storage
    }
    
    class Position {
        +x: f32
        +y: f32
    }
    
    class Velocity {
        +x: f32
        +y: f32
    }
    
    class Health {
        +value: f32
    }
    
    Component <|-- Position
    Component <|-- Velocity
    Component <|-- Health
    
    note for Position "type Storage = VecStorage<Self>"
    note for Velocity "type Storage = VecStorage<Self>"
    note for Health "type Storage = HashMapStorage<Self>"
```

### Basic Component Definition

Here's how you define a simple component:

```rust
struct Position {
    x: f32,
    y: f32,
}

impl Component for Position {
    type Storage = VecStorage<Self>;
}
```

Sources: [src/lib.rs:99-117](), [benches/parallel.rs:20-27](), [examples/cluster_bomb.rs:30-33]()

### Storage Type Selection

When implementing the `Component` trait, you must specify a storage type. Specs provides several storage implementations with different performance characteristics:

| Storage Type | Description | Best Used For |
|--------------|-------------|--------------|
| `VecStorage` | Contiguous array storage | Components that most entities have |
| `DenseVecStorage` | Default storage, good general-purpose choice | General purpose components |
| `HashMapStorage` | Hash map based storage | Rarely used components |
| `NullStorage` | Special zero-size storage | Flag components (no data) |

The choice of storage affects the performance of component operations:

```rust
// For components that almost all entities have
impl Component for Position {
    type Storage = VecStorage<Self>;
}

// For rarely used components
impl Component for SpecialPower {
    type Storage = HashMapStorage<Self>;
}

// For flag components (unit structs)
impl Component for Selected {
    type Storage = NullStorage<Self>;
}
```

Sources: [src/lib.rs:62-63](), [examples/cluster_bomb.rs:15-17](), [examples/cluster_bomb.rs:37-40](), [benches/parallel.rs:26-27](), [benches/parallel.rs:40-41](), [benches/parallel.rs:47-48](), [benches/parallel.rs:64-65](), [benches/parallel.rs:75-76](), [benches/parallel.rs:85-86](), [benches/parallel.rs:104-105](), [benches/parallel.rs:125-126](), [benches/parallel.rs:131-133]()

### Using Derive Macros

If you enable the `"derive"` feature, you can use a custom derive macro to implement the `Component` trait:

```rust
#[derive(Component)]
#[storage(VecStorage)] // Default is DenseVecStorage if not specified
struct Position {
    x: f32,
    y: f32,
}
```

This is equivalent to manually implementing the trait as shown in the previous examples.

Sources: [src/lib.rs:46-60](), [Cargo.toml:43-44]()

## Component Registration

Before components can be used, they must be registered with the `World`. Registration creates the storage for the component type.

```mermaid
sequenceDiagram
    participant App as "Application"
    participant World as "World"
    participant Storage as "Component Storage"
    
    App->>World: "register::<Position>()"
    World->>Storage: "Create MaskedStorage<Position>"
    World->>World: "Register storage in MetaTable"
    
    Note over App,Storage: Now components of this type can be used
```

### Registering Components

```rust
let mut world = World::new();
world.register::<Position>();
world.register::<Velocity>();
world.register::<Health>();
```

You must register all component types before using them. If you try to use an unregistered component, you'll get a panic.

Sources: [src/lib.rs:147-149](), [src/world/world_ext.rs:131-133](), [src/world/world_ext.rs:308-313](), [benches/world.rs:44-47]()

### Custom Storage Initialization

You can also register components with custom storage initialization:

```rust
world.register_with_storage::<Position, _>(|| {
    let mut storage = VecStorage::new();
    // Custom initialization...
    storage
});
```

Sources: [src/world/world_ext.rs:138-141](), [src/world/world_ext.rs:315-323]()

## Component Association

Once registered, components can be associated with entities in several ways.

### With EntityBuilder

The most common way to associate components with entities is during entity creation using the entity builder pattern:

```rust
// Create entity with components
let entity = world
    .create_entity()
    .with(Position { x: 1.0, y: 3.0 })
    .with(Velocity { x: 0.0, y: 1.0 })
    .build();
```

Sources: [src/lib.rs:153-155](), [src/world/mod.rs:137-139](), [src/world/mod.rs:192-201](), [examples/cluster_bomb.rs:153-157]()

### With LazyUpdate

Components can be added lazily using the `LazyUpdate` resource, which will apply the changes on the next call to `world.maintain()`:

```rust
let entity = entities.create();
lazy.insert(entity, Position { x: 1.0, y: 3.0 });

// Later, after world.maintain()
// The component will be available
```

This is useful for adding components from systems without having to borrow the component storage mutably.

```mermaid
sequenceDiagram
    participant Sys as "System"
    participant Lazy as "LazyUpdate"
    participant World as "World"
    participant Comp as "Component Storage"
    
    Sys->>Lazy: "insert(entity, component)"
    Lazy->>Lazy: "Queue operation"
    
    Note over Sys,Comp: Later, in World::maintain()
    
    World->>Lazy: "maintain()"
    Lazy->>World: "Execute queued operations"
    World->>Comp: "Insert component"
```

Sources: [src/world/lazy.rs:186-196](), [src/world/lazy.rs:77-87](), [src/world/tests.rs:36-57]()

### Direct Storage Access

Components can also be added directly by accessing the storage:

```rust
let mut storage = world.write_storage::<Position>();
storage.insert(entity, Position { x: 1.0, y: 3.0 }).unwrap();
```

This approach requires mutable access to the storage and is typically used within systems.

Sources: [src/world/world_ext.rs:90-100](), [benches/world.rs:206-207]()

## Component Access

Components can be accessed through storage in read-only or mutable mode.

### Read Access

To access components without modifying them:

```rust
let positions = world.read_storage::<Position>();
if let Some(pos) = positions.get(entity) {
    // Use pos data
}
```

Sources: [src/storage/data.rs:9-117](), [src/world/world_ext.rs:185-187]()

### Write Access

To modify components:

```rust
let mut positions = world.write_storage::<Position>();
if let Some(pos) = positions.get_mut(entity) {
    pos.x += 1.0;
}
```

Sources: [src/storage/data.rs:146-204](), [src/world/world_ext.rs:195-197]()

## Component System Integration

The Component System integrates with other parts of the Specs ECS framework to form a complete system.

```mermaid
flowchart TD
    subgraph "Specs ECS Architecture"
        World["World"] --> Entities["EntitiesRes"]
        World --> Components["Component Storages"]
        World --> Resources["Resources"]
        
        Entities --> Entity["Entity"]
        Components --> Storage["Storage<T>"]
        Storage --> MaskedStorage["MaskedStorage<T>"]
        MaskedStorage --> VecStorage["VecStorage/etc."]
        
        subgraph "Component System"
            direction TB
            Component["Component Trait"] --> Registration["Registration"]
            Registration --> Assoc["Component-Entity Association"]
            Assoc --> Access["Component Access"]
        end
        
        Entity --- Component
        Component -.-> Storage
    end
```

Sources: [src/lib.rs:18-42](), [src/world/mod.rs:1-13](), [src/world/world_ext.rs:14-42]()

## Best Practices

When working with the Component System in Specs, consider these best practices:

1. **Choose appropriate storage types**:
   - Use `VecStorage` for components that most entities have
   - Use `HashMapStorage` for rare components
   - Use `NullStorage` for flag components (with no data)

2. **Component design**:
   - Keep components small and focused on a single aspect
   - Prefer composition of many small components over few large ones
   - Consider using flag components (unit structs) for boolean properties

3. **Registration and initialization**:
   - Register all components before creating any entities
   - Consider using a separate initialization phase in your application

4. **Access patterns**:
   - Use read-only access (`read_storage`) whenever possible
   - Minimize scope of mutable access (`write_storage`)
   - Consider using `LazyUpdate` for component modifications from systems

Sources: [examples/cluster_bomb.rs:15-17](), [examples/cluster_bomb.rs:24-26](), [examples/cluster_bomb.rs:37-40](), [src/world/lazy.rs:162-196]()

---

# Page: Storage System

# Storage System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- examples/track.rs
- src/storage/deref_flagged.rs
- src/storage/flagged.rs
- src/storage/generic.rs
- src/storage/mod.rs
- src/storage/storages.rs
- src/storage/tests.rs
- src/storage/track.rs

</details>



The Storage System is a core component of the Specs Entity Component System framework that manages how component data is stored, accessed, and organized. It provides various storage implementations with different performance characteristics optimized for different component distribution patterns and access patterns.

For information about component definition and registration, see [Component System](#2.2). For details on how systems access component data, see [System and Dispatcher](#2.4).

## Core Storage Architecture

```mermaid
classDiagram
    class Component {
        <<trait>>
        +type Storage: UnprotectedStorage~Self~
    }
    
    class UnprotectedStorage~T~ {
        <<trait>>
        +type AccessMut<'a>
        +clean(BitSetLike)
        +get(Index) -> &T
        +get_mut(Index) -> AccessMut~T~
        +insert(Index, T)
        +remove(Index) -> T
    }
    
    class Storage~'e, T, D~ {
        +get(Entity) -> Option~&T~
        +get_mut(Entity) -> Option~AccessMut~
        +insert(Entity, T) -> InsertResult~T~
        +remove(Entity) -> Option~T~
        +mask() -> &BitSet
    }
    
    class MaskedStorage~T~ {
        -mask: BitSet
        -inner: T::Storage
    }
    
    Component --> UnprotectedStorage : requires
    Storage o-- MaskedStorage : contains
    MaskedStorage --> UnprotectedStorage : contains
```

Sources: [src/storage/mod.rs:162-166](), [src/storage/mod.rs:167-182](), [src/storage/mod.rs:242-258](), [src/storage/mod.rs:763-860]()

The Storage System is structured around a layered architecture:

1. **UnprotectedStorage trait**: The foundational trait that defines low-level operations for storing and retrieving components.
2. **MaskedStorage struct**: Pairs an UnprotectedStorage implementation with a BitSet to track which entity IDs have components.
3. **Storage struct**: A safe wrapper that enforces entity validation and provides the public API.

## Storage Implementations

Specs provides several storage implementations, each optimized for different scenarios:

```mermaid
classDiagram
    class UnprotectedStorage~T~ {
        <<trait>>
    }
    
    class VecStorage~T~ {
        -Vec~MaybeUninit~T~~
    }
    
    class DenseVecStorage~T~ {
        -data: Vec~T~
        -entity_id: Vec~Index~
        -data_id: Vec~Index~
    }
    
    class HashMapStorage~T~ {
        -HashMap~Index, T~
    }
    
    class NullStorage~T~ {
        -PhantomData~T~
    }
    
    class DefaultVecStorage~T~ {
        -Vec~T~
    }
    
    class BTreeStorage~T~ {
        -BTreeMap~Index, T~
    }
    
    class FlaggedStorage~C, T~ {
        -storage: T
        -channel: EventChannel
    }
    
    UnprotectedStorage <|-- VecStorage : implements
    UnprotectedStorage <|-- DenseVecStorage : implements
    UnprotectedStorage <|-- HashMapStorage : implements
    UnprotectedStorage <|-- NullStorage : implements
    UnprotectedStorage <|-- DefaultVecStorage : implements
    UnprotectedStorage <|-- BTreeStorage : implements
    UnprotectedStorage <|-- FlaggedStorage : implements
```

Sources: [src/storage/storages.rs:80-131](), [src/storage/storages.rs:133-145](), [src/storage/storages.rs:301-305](), [src/storage/storages.rs:384-392](), [src/storage/storages.rs:29-79](), [src/storage/storages.rs:546-552](), [src/storage/flagged.rs:16-28]()

### VecStorage

Best suited for components that are present in most entities (dense distribution). Uses a simple vector where entity IDs directly index into component data.

```rust
impl Component for Position {
    type Storage = VecStorage<Self>;
}
```

Sources: [src/storage/storages.rs:384-536]()

### DenseVecStorage

Uses a redirection table to store component data without gaps. Efficient when a moderate percentage of entities have the component. Entity lookups require an indirection.

```rust
impl Component for Health {
    type Storage = DenseVecStorage<Self>;
}
```

Sources: [src/storage/storages.rs:133-299]()

### HashMapStorage

Uses a HashMap for storage. Ideal for components that appear in only a few entities (sparse distribution).

```rust
impl Component for RareAbility {
    type Storage = HashMapStorage<Self>;
}
```

Sources: [src/storage/storages.rs:80-131]()

### NullStorage

Specialized for zero-sized types (ZSTs) used as marker components. Doesn't store any data, just tracks which entities have the component.

```rust
impl Component for PlayerControlled {
    type Storage = NullStorage<Self>;
}
```

Sources: [src/storage/storages.rs:301-382]()

### DefaultVecStorage

Similar to VecStorage but initializes empty slots with default values, allowing safe slice access.

```rust
impl Component for Velocity {
    type Storage = DefaultVecStorage<Self>;
}
```

Sources: [src/storage/storages.rs:546-645]()

### BTreeStorage

Uses a BTreeMap for ordered iteration over components.

```rust
impl Component for DrawOrder {
    type Storage = BTreeStorage<Self>;
}
```

Sources: [src/storage/storages.rs:29-79]()

## Performance Characteristics

| Storage Type | Memory Usage | Access Speed | Best Used For |
|--------------|--------------|--------------|---------------|
| VecStorage | High (for sparse) | O(1) | Components in most entities |
| DenseVecStorage | Medium | O(1) with indirection | Moderate distribution |
| HashMapStorage | Low | O(1) average case | Rare components |
| NullStorage | Minimal | O(1) | Zero-sized marker components |
| DefaultVecStorage | High | O(1) | Components needing slice access |
| BTreeStorage | Medium | O(log n) | Components needing ordered access |

## Special Storage Features

### Component Change Tracking

Specs provides storage wrappers that track component modifications:

```mermaid
classDiagram
    class ComponentEvent {
        <<enum>>
        Inserted(Index)
        Modified(Index)
        Removed(Index)
    }
    
    class Tracked {
        <<trait>>
        +channel() -> &EventChannel
        +channel_mut() -> &mut EventChannel
    }
    
    class FlaggedStorage~C, T~ {
        -storage: T
        -channel: EventChannel
    }
    
    class DerefFlaggedStorage~C, T~ {
        -storage: T
        -channel: EventChannel
    }
    
    Tracked --> ComponentEvent : emits
    FlaggedStorage ..|> Tracked : implements
    DerefFlaggedStorage ..|> Tracked : implements
```

Sources: [src/storage/track.rs:10-43](), [src/storage/flagged.rs:16-190](), [src/storage/deref_flagged.rs:16-44]()

#### FlaggedStorage

Emits events whenever a component is inserted, modified, or removed. Useful for systems that need to react to component changes.

```rust
impl Component for Position {
    type Storage = FlaggedStorage<Self, VecStorage<Self>>;
}
```

When using a FlaggedStorage, you can register a reader to receive component events:

```rust
let mut reader_id = positions.register_reader();
// Later...
let events = positions.channel().read(&mut reader_id);
for event in events {
    match event {
        ComponentEvent::Modified(id) => { /* ... */ },
        ComponentEvent::Inserted(id) => { /* ... */ },
        ComponentEvent::Removed(id) => { /* ... */ },
    }
}
```

Sources: [src/storage/flagged.rs:16-190](), [examples/track.rs:13-62]()

#### DerefFlaggedStorage

Similar to FlaggedStorage but only emits modification events when a component is actually modified through mutable access, not just when `get_mut` is called.

Sources: [src/storage/deref_flagged.rs:16-157]()

### Slice Access

Some storage implementations provide direct slice access to their data for efficient bulk operations:

```mermaid
classDiagram
    class SliceAccess~T~ {
        <<trait>>
        +type Element
        +as_slice() -> &[Element]
        +as_mut_slice() -> &mut [Element]
    }
    
    class VecStorage~T~ {
    }
    
    class DefaultVecStorage~T~ {
    }
    
    class DenseVecStorage~T~ {
    }
    
    VecStorage ..|> SliceAccess : implements
    DefaultVecStorage ..|> SliceAccess : implements
    DenseVecStorage ..|> SliceAccess : implements
```

Sources: [src/storage/storages.rs:14-27](), [src/storage/storages.rs:161-183](), [src/storage/storages.rs:399-417](), [src/storage/storages.rs:554-569]()

## Parallel Processing Support

The `DistinctStorage` marker trait indicates that a storage implementation is safe for concurrent mutation of distinct components:

```rust
// SAFETY: `shared_get_mut` doesn't perform any overlapping mutable
// accesses when provided distinct indices and is safe to call from multiple
// threads at once.
unsafe impl<T> DistinctStorage for VecStorage<T> {}
```

This trait is essential for parallel execution with `ParJoin`, allowing multiple threads to modify different components simultaneously.

Sources: [src/storage/mod.rs:155-158](), [src/storage/storages.rs:533-536]()

## Storage Access Pattern

```mermaid
sequenceDiagram
    participant System
    participant Storage
    participant MaskedStorage
    participant UnprotectedStorage
    
    System->>Storage: get(entity)
    Storage->>Storage: Check entity validity
    Storage->>MaskedStorage: Check mask
    MaskedStorage->>UnprotectedStorage: get(id)
    UnprotectedStorage-->>System: &Component
    
    System->>Storage: insert(entity, component)
    Storage->>Storage: Check entity validity
    Storage->>MaskedStorage: Check mask
    MaskedStorage->>UnprotectedStorage: insert(id, component)
    MaskedStorage->>MaskedStorage: Update mask
```

Sources: [src/storage/mod.rs:264-294](), [src/storage/mod.rs:377-397]()

## Storage Selection Guidelines

When defining a component, you should choose the appropriate storage implementation based on:

1. **Component distribution**: How many entities have this component?
   - Most entities: `VecStorage`
   - Some entities: `DenseVecStorage`
   - Few entities: `HashMapStorage`

2. **Special requirements**:
   - Marker components (zero-sized): `NullStorage`
   - Change tracking needed: `FlaggedStorage`
   - Only track actual modifications: `DerefFlaggedStorage`
   - Need slice access with defaults: `DefaultVecStorage`
   - Need ordered iteration: `BTreeStorage`

Example component definitions with appropriate storage types:

```rust
// Position is common - most entities have one
impl Component for Position {
    type Storage = VecStorage<Self>;
}

// Health is moderately common
impl Component for Health {
    type Storage = DenseVecStorage<Self>;
}

// SpecialAbility is rare
impl Component for SpecialAbility {
    type Storage = HashMapStorage<Self>;
}

// PlayerControlled is just a marker (ZST)
impl Component for PlayerControlled {
    type Storage = NullStorage<Self>;
}

// Position needs change tracking for physics system
impl Component for Position {
    type Storage = FlaggedStorage<Self, VecStorage<Self>>;
}
```

Sources: [src/storage/mod.rs:242-241](), [src/storage/storages.rs:81-83](), [src/storage/storages.rs:135-145](), [src/storage/storages.rs:301-303](), [src/storage/flagged.rs:25-40]()

## Safe Access Methods

The Storage System provides several methods for safely accessing components:

- `get(entity)`: Get a reference to a component for an entity
- `get_mut(entity)`: Get a mutable reference to a component
- `insert(entity, component)`: Insert a component for an entity
- `remove(entity)`: Remove a component from an entity
- `contains(entity)`: Check if an entity has a component
- `join()`: Iterate over all entities with a component
- `restrict_mut()`: Get restricted access for safer mutable iteration

```rust
// Reading components
for (entity, position) in (&entities, &positions).join() {
    println!("Entity {:?} is at position {:?}", entity, position);
}

// Modifying components with restricted storage
for (entity, mut restricted) in (&entities, &mut positions.restrict_mut()).join() {
    if should_modify(entity) {
        let position = restricted.get_mut();
        position.x += 1.0;
    }
}
```

Sources: [src/storage/mod.rs:264-294](), [src/storage/mod.rs:359-369](), [src/storage/mod.rs:377-397](), [src/storage/mod.rs:433-440](), [examples/track.rs:71-76]()

## Summary

The Storage System in Specs provides a flexible foundation for component storage with various implementations optimized for different use cases. By choosing the appropriate storage type for each component based on its distribution and access patterns, you can optimize both memory usage and performance in your ECS application.

Sources: [src/storage/mod.rs:242-258](), [src/storage/storages.rs:14-27]()

---

# Page: System and Dispatcher

# System and Dispatcher

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Cargo.toml
- docs/tutorials/src/04_resources.md
- docs/tutorials/src/06_system_data.md
- docs/tutorials/src/08_join.md
- docs/tutorials/src/11_advanced_component.md
- examples/basic.rs
- examples/full.rs
- src/lib.rs
- tests/tests.rs

</details>



This page documents the System and Dispatcher components within the Specs Entity Component System (ECS) framework. Systems contain the logic that processes entities and their components, while Dispatchers manage the execution of these systems. For information about resources that can be shared between systems, see [Resources](#2.5).

## Systems

A System in Specs is a struct that implements the `System` trait. It defines what data it needs access to and contains logic for processing that data.

### The System Trait

The `System` trait is imported from the `shred` crate and re-exported by Specs:

```rust
pub trait System<'a> {
    type SystemData: SystemData<'a>;
    
    fn run(&mut self, data: Self::SystemData);
    
    fn setup(&mut self, world: &mut World) {
        <Self::SystemData as SystemData>::setup(world);
    }
}
```

The key components are:
- `SystemData`: Defines what world data the system needs access to
- `run`: The method containing the system's logic
- `setup`: A method that registers the system's data requirements with the world

Sources: [src/lib.rs:212-214]()

### SystemData

`SystemData` is how systems access components and resources. Common types include:

- `ReadStorage<'a, T>`: Read-only access to components of type T
- `WriteStorage<'a, T>`: Read-write access to components of type T
- `Read<'a, R>`: Read-only access to a resource of type R
- `Write<'a, R>`: Read-write access to a resource of type R
- `Entities<'a>`: Access to entity creation/deletion functions

You can combine these using tuples:

```rust
type SystemData = (
    ReadStorage<'a, Position>,
    WriteStorage<'a, Velocity>,
    Read<'a, DeltaTime>
);
```

For complex data requirements, you can create a custom struct with the `#[derive(SystemData)]` attribute:

```rust
#[derive(SystemData)]
struct MovementData<'a> {
    positions: WriteStorage<'a, Position>,
    velocities: ReadStorage<'a, Velocity>,
    time: Read<'a, DeltaTime>,
}
```

Sources: [src/lib.rs:213](), [docs/tutorials/src/06_system_data.md:4-19]()

### Example System Implementation

Here's a simple movement system from the basic example:

```rust
struct SysA;

impl<'a> System<'a> for SysA {
    // These are the resources required for execution
    type SystemData = (WriteStorage<'a, Pos>, ReadStorage<'a, Vel>);

    fn run(&mut self, (mut pos, vel): Self::SystemData) {
        // The `.join()` combines multiple components,
        // so we only access those entities which have
        // both of them.
        for (pos, vel) in (&mut pos, &vel).join() {
            pos.0 += vel.0;
        }
    }
}
```

Systems typically use the `.join()` method to iterate over entities that have specific combinations of components.

Sources: [examples/basic.rs:21-38]()

## System and Dispatcher Architecture

### System Components Relationship

```mermaid
classDiagram
    class World {
        +entities: EntitiesRes
        +resources: Resources
        +storages: MetaTable
    }
    
    class System {
        <<trait>>
        +type SystemData
        +run(SystemData)
        +setup(World)
    }
    
    class SystemData {
        <<trait>>
    }
    
    class ReadStorage~T~ {
        +get(Entity): Option~&T~
        +join(): JoinIter
    }
    
    class WriteStorage~T~ {
        +get(Entity): Option~&T~
        +get_mut(Entity): Option~&mut T~
        +insert(Entity, T)
        +remove(Entity)
        +join(): JoinIter
    }
    
    class Dispatcher {
        +dispatch(World)
        +setup(World)
    }
    
    World --> ReadStorage: "Contains"
    World --> WriteStorage: "Contains"
    System --> SystemData: "Uses"
    SystemData <|-- ReadStorage
    SystemData <|-- WriteStorage
    Dispatcher --> System: "Executes"
    Dispatcher --> World: "Operates on"
```

Sources: [src/lib.rs:210-215](), [src/lib.rs:225-232]()

## Dispatcher

The Dispatcher executes systems in the correct order based on their dependencies. It handles the sequencing and can run independent systems in parallel.

### Creating a Dispatcher

Use `DispatcherBuilder` to create a Dispatcher:

```rust
let mut dispatcher = DispatcherBuilder::new()
    .with(SystemA, "system_a", &[])               // No dependencies
    .with(SystemB, "system_b", &["system_a"])     // Depends on system_a
    .with(SystemC, "system_c", &["system_a"])     // Also depends on system_a
    .build();
```

The parameters for `.with()` are:
1. The system instance
2. A unique name for the system
3. An array of system names this system depends on

Sources: [examples/basic.rs:47-52](), [examples/full.rs:222-237]()

### Setting Up the Dispatcher

Before first use, set up the dispatcher with the world:

```rust
dispatcher.setup(&mut world);
```

This registers all system data requirements with the world, ensuring components and resources are properly initialized.

Sources: [examples/basic.rs:56](), [examples/full.rs:241]()

### Dispatching Systems

To execute all systems:

```rust
dispatcher.dispatch(&world);
```

This runs systems in dependency order, potentially in parallel when the "parallel" feature is enabled (which is the default).

Sources: [examples/basic.rs:68](), [examples/full.rs:263](), [examples/full.rs:271]()

### System Dependencies and Execution Flow

```mermaid
graph TD
    A["SystemA"] --> B["SystemB"]
    A --> C["SystemC"]
    B --> D["SystemD"]
    C --> D
    
    subgraph "Execution Order"
        direction LR
        Step1["1. SystemA runs first"] --> Step2["2. SystemB & SystemC run after SystemA (potentially in parallel)"] --> Step3["3. SystemD runs after both SystemB & SystemC"]
    end
```

The dispatcher builds a dependency graph from the system dependencies provided. In this example:
- SystemA runs first
- SystemB and SystemC run after SystemA (potentially in parallel)
- SystemD runs after both SystemB and SystemC complete

Sources: [examples/full.rs:222-237](), [tests/tests.rs:291-295]()

### Barriers

You can insert synchronization points with `with_barrier()`:

```rust
let mut dispatcher = dispatcher_builder
    .with_barrier() // all systems before this must complete before running the next one
    .with(AddIntToFloat, "add_float_int", &[])
    .build();
```

All systems before the barrier must complete before any systems after the barrier begin.

Sources: [examples/full.rs:235-237]()

## Typical Execution Flow

```mermaid
sequenceDiagram
    participant App as "Application"
    participant World as "World"
    participant Builder as "DispatcherBuilder"
    participant Dispatcher as "Dispatcher"
    participant Systems as "Systems"
    
    App->>World: Create World
    App->>World: Register components
    App->>World: Insert resources
    App->>World: Create entities
    
    App->>Builder: Create DispatcherBuilder
    App->>Builder: Add systems with dependencies
    Builder->>Dispatcher: Build
    
    Dispatcher->>World: setup(&mut world)
    
    loop Game Loop
        App->>Dispatcher: dispatch(&world)
        Dispatcher->>Systems: Execute systems in dependency order
        Systems->>World: Read/write component data
        App->>World: maintain()
    end
```

Sources: [examples/basic.rs:40-69](), [examples/full.rs:215-273]()

## Manual System Execution

While dispatchers are recommended, you can run systems manually with `RunNow`:

```rust
let mut system = MySystem;
system.run_now(&world);
```

This is useful for systems that need to run outside the normal dispatch cycle.

Sources: [src/lib.rs:213]()

## Examples

### Basic System and Dispatcher Usage

The following example shows a complete basic usage of systems and dispatchers:

```rust
// Define components
struct Vel(f32);
impl Component for Vel {
    type Storage = VecStorage<Self>;
}

struct Pos(f32);
impl Component for Pos {
    type Storage = VecStorage<Self>;
}

// Define a system
struct SysA;
impl<'a> System<'a> for SysA {
    type SystemData = (WriteStorage<'a, Pos>, ReadStorage<'a, Vel>);
    
    fn run(&mut self, (mut pos, vel): Self::SystemData) {
        for (pos, vel) in (&mut pos, &vel).join() {
            pos.0 += vel.0;
        }
    }
}

// Using the system with a dispatcher
let mut world = World::new();
world.register::<Pos>();
world.register::<Vel>();

// Create entities
world.create_entity().with(Vel(2.0)).with(Pos(0.0)).build();
world.create_entity().with(Vel(4.0)).with(Pos(1.6)).build();
world.create_entity().with(Vel(1.5)).with(Pos(5.4)).build();
world.create_entity().with(Pos(2.0)).build(); // No velocity, won't be processed

// Create and use dispatcher
let mut dispatcher = DispatcherBuilder::new()
    .with(SysA, "sys_a", &[]) // No dependencies
    .build();

dispatcher.setup(&mut world);
dispatcher.dispatch(&world);
```

Sources: [examples/basic.rs:1-69]()

### Systems with Dependencies

This example demonstrates systems with dependencies:

```rust
let mut dispatcher_builder = DispatcherBuilder::new()
    .with(SysPrintBool, "print_bool", &[])
    .with(SysCheckPositive, "check_positive", &["print_bool"])
    .with(SysStoreMax::new(), "store_max", &["check_positive"])
    .with(SysSpawn::new(), "spawn", &[])
    .with(SysPrintBool, "print_bool2", &["check_positive"]);
```

In this example:
- `SysPrintBool` has no dependencies and can run first
- `SysCheckPositive` depends on `print_bool` and will run after it
- `SysStoreMax` depends on `check_positive` and will run after it
- `SysSpawn` has no dependencies and can run in parallel with other systems
- `print_bool2` is another instance of `SysPrintBool` that depends on `check_positive`

Sources: [examples/full.rs:222-227]()

## Best Practices

1. **Keep systems focused**: Each system should have a single responsibility.
2. **Minimize dependencies**: Fewer dependencies allow for more parallelism.
3. **Use appropriate storage types**: Match storage types to component access patterns.
4. **Call `world.maintain()` after dispatching**: Process queued entity changes.
5. **Use custom `SystemData` for complex requirements**: Improves code organization.
6. **Watch for borrowing conflicts**: Don't request both read and write access to the same component.

Sources: [examples/basic.rs:40-69](), [examples/full.rs:215-273](), [docs/tutorials/src/06_system_data.md:21-25]()

---

# Page: Resources

# Resources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .rustfmt.toml
- benches/parallel.rs
- benches/world.rs
- docs/tutorials/src/04_resources.md
- docs/tutorials/src/06_system_data.md
- docs/tutorials/src/08_join.md
- docs/tutorials/src/11_advanced_component.md
- examples/cluster_bomb.rs
- src/storage/data.rs
- src/world/lazy.rs
- src/world/mod.rs
- src/world/tests.rs
- src/world/world_ext.rs

</details>



Resources are global data structures that can be shared between systems in Specs ECS. Unlike components, which are associated with specific entities, resources exist independently of entities and provide a way to share common data across the entire application.

## What Are Resources?

Resources serve as global singleton data that can be accessed by any system. They are useful for data that doesn't logically belong to any specific entity but is needed by multiple systems.

```mermaid
graph TD
    subgraph "Resource vs Component"
        R["Resources"]
        C["Components"]
        
        R -->|"1 per type in World"| G["Global Shared Data"]
        R -->|"Examples"| RE["DeltaTime, GameState, Config"]
        
        C -->|"Many per type"| E["Entity-Bound Data"]
        C -->|"Examples"| CE["Position, Velocity, Health"]
    end
```

Sources: [docs/tutorials/src/04_resources.md:1-11](), [src/world/world_ext.rs:22-28]()

Common uses for resources include:

- Game timing (delta time)
- Game state and configuration
- Input state
- Asset management
- Global services like physics, audio, etc.
- Cross-system communication

## Resource Management

Resources are stored in the `World` instance and can be inserted, retrieved, and modified through its API.

### Adding Resources

```rust
// Creating a simple resource
#[derive(Default)]
struct DeltaTime(f32);

// Insert the resource into the world
world.insert(DeltaTime(0.05));
```

Sources: [docs/tutorials/src/04_resources.md:12-25]()

### Accessing Resources

Resources can be accessed from the world using `read_resource` and `write_resource` methods:

```rust
// Read access (immutable)
let delta = world.read_resource::<DeltaTime>();
// Use delta.0 to access the value

// Write access (mutable)
let mut delta = world.write_resource::<DeltaTime>();
*delta = DeltaTime(0.04);
```

Sources: [docs/tutorials/src/04_resources.md:27-34](), [src/world/world_ext.rs:199-213]()

## Resource Flow

```mermaid
flowchart TD
    W["World"]
    SYS1["System A"]
    SYS2["System B"]
    
    R1["Resource X (Read)"]
    R2["Resource Y (Write)"]
    R3["Resource Z (Read)"]
    
    W -->|"read_resource"| R1
    W -->|"write_resource"| R2
    W -->|"read_resource"| R3
    
    R1 -->|"Read<'a, X>"| SYS1
    R2 -->|"Write<'a, Y>"| SYS1
    
    R1 -->|"Read<'a, X>"| SYS2
    R3 -->|"Read<'a, Z>"| SYS2
```

Sources: [src/world/world_ext.rs:199-213](), [docs/tutorials/src/06_system_data.md:1-25]()

## Using Resources in Systems

To access resources from within a system, include them in your system's `SystemData` using `Read<'a, T>` for immutable access or `Write<'a, T>` for mutable access:

```rust
use specs::{Read, ReadStorage, System, WriteStorage};

struct UpdatePos;

impl<'a> System<'a> for UpdatePos {
    type SystemData = (Read<'a, DeltaTime>,
                       ReadStorage<'a, Velocity>,
                       WriteStorage<'a, Position>);

    fn run(&mut self, data: Self::SystemData) {
        let (delta, vel, mut pos) = data;
        
        // `Read` implements `Deref`, so it
        // coerces to `&DeltaTime`
        let delta_value = delta.0;
        
        for (vel, pos) in (&vel, &mut pos).join() {
            pos.x += vel.x * delta_value;
            pos.y += vel.y * delta_value;
        }
    }
}
```

Sources: [docs/tutorials/src/04_resources.md:36-66](), [docs/tutorials/src/06_system_data.md:1-25]()

## Built-in Resources

Specs includes several built-in resources that provide essential functionality:

```mermaid
classDiagram
    class World {
        +insert(resource)
        +read_resource<T>()
        +write_resource<T>()
    }
    
    class EntitiesRes {
        +create() Entity
        +delete(Entity)
        +is_alive(Entity) bool
    }
    
    class LazyUpdate {
        +insert(Entity, Component)
        +remove<C>(Entity)
        +exec(FnOnce(&mut World))
        +create_entity(EntitiesRes) LazyBuilder
    }
    
    class MetaTable {
        <<internal>>
    }
    
    World --> EntitiesRes : contains
    World --> LazyUpdate : contains
    World --> MetaTable : contains
```

Sources: [src/world/world_ext.rs:30-41](), [src/world/lazy.rs:142-155]()

### EntitiesRes

The `EntitiesRes` resource manages entity creation and deletion. It's typically accessed through the `entities()` method on `World` which returns a `Read<EntitiesRes>`:

```rust
// Get read access to entities resource
let entities = world.entities();
// Create a new entity
let entity = entities.create();
```

Sources: [src/world/world_ext.rs:30-41](), [src/world/world_ext.rs:215-223]()

### LazyUpdate

The `LazyUpdate` resource allows for deferred operations that will be executed when `World::maintain()` is called. This is useful for operations that need to happen but shouldn't immediately affect the current system execution:

```rust
// Get LazyUpdate resource
let lazy = world.read_resource::<LazyUpdate>();

// Insert component lazily
lazy.insert(entity, ComponentType::new());

// Remove component lazily
lazy.remove::<ComponentType>(entity);

// Execute arbitrary code lazily
lazy.exec(|world| {
    // Do something with world
});

// Create entity lazily
let entity_builder = lazy.create_entity(&entities);
let entity = entity_builder.with(ComponentType::new()).build();
```

Sources: [src/world/lazy.rs:142-155](), [src/world/lazy.rs:161-343]()

## Resource Lifecycle

```mermaid
sequenceDiagram
    participant App
    participant World
    participant System1
    participant System2
    
    App->>World: insert(Resource)
    App->>World: run dispatcher
    World->>System1: run()
    System1->>World: read_resource::<Resource>()
    World-->>System1: Read<Resource>
    System1->>System1: process data
    System1-->>World: return
    World->>System2: run()
    System2->>World: write_resource::<Resource>()
    World-->>System2: Write<Resource>
    System2->>System2: modify resource
    System2-->>World: return
    World-->>App: return
    App->>World: maintain()
```

Sources: [src/world/world_ext.rs:406-414](), [src/world/lazy.rs:377-381]()

## Advanced Resource Usage

### Resources without Default

If a resource doesn't implement `Default`, you have three options:

1. Use `ReadExpect` and `WriteExpect`, which will panic if the resource doesn't exist
2. Use `Option<Read<T>>` to optionally access the resource
3. Implement a custom `SetupHandler`

```rust
// Using ReadExpect when resource must exist
impl<'a> System<'a> for Sys {
    type SystemData = ReadExpect<'a, NonDefaultResource>;
    // ...
}

// Using Option when resource might not exist
impl<'a> System<'a> for Sys {
    type SystemData = Option<Read<'a, MaybeResource>>;
    // ...
}
```

Sources: [docs/tutorials/src/04_resources.md:76-99]()

### Resource Tables and System Data

The table below shows different ways to access resources in systems:

| Access Type | Resource Exists | Resource Doesn't Exist |
|-------------|-----------------|------------------------|
| `Read<T>`   | Reference to T  | Uses `Default::default()` |
| `Write<T>`  | Mutable reference to T | Uses `Default::default()` |
| `ReadExpect<T>` | Reference to T | Panics |
| `WriteExpect<T>` | Mutable reference to T | Panics |
| `Option<Read<T>>` | `Some(Read<T>)` | `None` |
| `Option<Write<T>>` | `Some(Write<T>)` | `None` |

Sources: [docs/tutorials/src/04_resources.md:76-99](), [docs/tutorials/src/06_system_data.md:1-25]()

## Best Practices

Here are some guidelines for working with resources effectively:

1. **Use resources for globally shared data** - If data needs to be accessed by multiple systems but doesn't belong to a specific entity, make it a resource.

2. **Consider performance implications** - Resources can become bottlenecks if many systems need write access. Try to design your systems to minimize resource contention.

3. **Initialize resources early** - Make sure all required resources are inserted into the world before systems that need them are run.

4. **Use appropriate access patterns** - Use `Read` for immutable access and `Write` for mutable access to ensure proper borrowing rules.

5. **Leverage LazyUpdate for deferred operations** - Use `LazyUpdate` to defer entity and component operations to avoid borrow checker issues.

Sources: [src/world/lazy.rs:142-155](), [benches/parallel.rs:136-139](), [examples/cluster_bomb.rs:48-51]()

## Resource Usage Example

Here's a complete example showing how resources are commonly used in a game loop:

```rust
// Create world and register components
let mut world = World::new();
world.register::<Position>();
world.register::<Velocity>();

// Insert resources
world.insert(DeltaTime(0.0)); // Start with zero
world.insert(GameState::default());

// Game loop
loop {
    // Calculate delta time
    let now = std::time::Instant::now();
    let elapsed = now.duration_since(last_frame_time).as_secs_f32();
    last_frame_time = now;
    
    // Update delta time resource
    {
        let mut delta = world.write_resource::<DeltaTime>();
        *delta = DeltaTime(elapsed);
    }
    
    // Run systems
    dispatcher.dispatch(&world);
    
    // Apply any lazy updates
    world.maintain();
    
    // Check if game should exit
    let game_state = world.read_resource::<GameState>();
    if game_state.should_exit {
        break;
    }
}
```

Sources: [examples/cluster_bomb.rs:142-199](), [benches/world.rs:142-194]()

---

# Page: Advanced Features

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- examples/saveload.rs
- src/bitset.rs
- src/changeset.rs
- src/prelude.rs
- src/saveload/marker.rs
- src/saveload/mod.rs
- src/saveload/tests.rs
- src/world/entity.rs
- tests/saveload.rs

</details>



This document provides an overview of the advanced features in Specs ECS that extend the basic entity-component-system functionality. These features enable more complex game development scenarios, optimize performance, and provide additional capabilities like serialization and change tracking.

For information about core systems like World, Entity Management, Component System, and Dispatchers, see [Core Systems](#2).

## Overview

Specs provides several advanced features that go beyond the basic ECS pattern:

| Feature | Purpose | Key Components |
|---------|---------|----------------|
| Join System | Efficiently iterate over entities with specific components | `Join` trait, `BitSet` |
| Save/Load System | Serialize and deserialize entities and components | `Marker`, `MarkerAllocator`, `ConvertSaveload` |
| LazyUpdate and ChangeSet | Perform deferred operations and track changes | `LazyUpdate`, `ChangeSet` |
| FlaggedStorage | Track changes to components | `FlaggedStorage`, `Tracked` trait |
| Derive Macros | Generate boilerplate code for components | `#[derive(Component)]`, `#[derive(ConvertSaveload)]` |

## Join System

The Join system provides an efficient way to iterate over entities that have specific combinations of components. It leverages bitsets for fast filtering of entities.

```mermaid
classDiagram
    class Join {
        <<trait>>
        +type Mask: BitSetLike
        +type Type
        +type Value
        +open() -> (Mask, Value)
        +get(Value, Index) -> Type
    }
    
    class LendJoin {
        <<trait>>
        +type Type~'next~
        +type Value
        +type Mask: BitSetLike
        +open() -> (Mask, Value)
        +get(Value, Index) -> Type~'next~
    }
    
    class ParJoin {
        <<trait>>
        +type Type
        +type Value
        +type Mask: BitSetLike
        +open() -> (Mask, Value)
        +get(Value, Index) -> Type
    }
    
    class Storage {
        <<generic>>
    }
    
    class BitSet {
    }
    
    class BitSetLike {
        <<trait>>
    }
    
    BitSetLike <|-- BitSet
    
    Join <|.. Storage : "implements"
    LendJoin <|.. Storage : "implements"
    ParJoin <|.. Storage : "implements for parallel iteration"
    
    note for Join "Used to iterate over entities\nwith specific components"
```

Sources: [src/bitset.rs:9-14](), [src/bitset.rs:18-81]()

The Join system works by using bitsets to track which entities have which components. When you join multiple component storages, Specs efficiently filters to only the entities that have all requested components.

For more detailed information about the Join system, see [Join System](#3.1).

## Save/Load System

The Save/Load system enables serialization and deserialization of entities and their components, allowing for game state persistence, networking, and more. It uses markers to identify entities across serialization boundaries.

```mermaid
flowchart TB
    subgraph "Save/Load Process"
        direction TB

        World --> Marker["Marker Components"]
        World --> MarkerAllocator["MarkerAllocator"]
        
        subgraph "Serialization"
            SerializeComponents["SerializeComponents"]
            EntityData["EntityData"]
            ConvertSaveload["ConvertSaveload Trait"]
        end
        
        subgraph "Deserialization"
            DeserializeComponents["DeserializeComponents"]
        end
        
        Marker --> SerializeComponents
        MarkerAllocator --> SerializeComponents
        SerializeComponents --> ConvertSaveload
        ConvertSaveload --> EntityData
        EntityData --- DeserializeComponents
        DeserializeComponents --> MarkerAllocator
        MarkerAllocator --> World
    end
```

Sources: [src/saveload/mod.rs:1-25](), [src/saveload/marker.rs:18-47](), [src/saveload/marker.rs:144-168]()

The Save/Load system consists of several key components:

1. **Markers** - Components attached to entities you want to save/load, providing stable identifiers across serialization
2. **MarkerAllocator** - Resources that manage marker creation and entity mapping
3. **SerializeComponents/DeserializeComponents** - System data for serializing/deserializing components
4. **ConvertSaveload** - Trait for converting between in-memory and serializable forms

For more detailed information about the Save/Load system, see [Save/Load System](#3.2).

## LazyUpdate and ChangeSet

Specs provides mechanisms for deferred entity operations and batched component changes.

### LazyUpdate

LazyUpdate enables creating, modifying, or deleting entities outside of systems, with changes applied during the next `World::maintain()` call. This is useful for systems that need to create or modify entities based on events or user input.

### ChangeSet

ChangeSet provides a way to collect and apply batched changes to components. It's particularly useful for accumulating changes from different sources or over time.

```mermaid
classDiagram
    class ChangeSet~T~ {
        -mask: BitSet
        -inner: DenseVecStorage~T~
        +add(Entity, T)
        +clear()
    }
    
    class Join {
        <<trait>>
    }
    
    class FromIterator {
        <<trait>>
    }
    
    class Extend {
        <<trait>>
    }
    
    Join <|.. "ChangeSet~T~" : implements
    FromIterator <|.. "ChangeSet~T~" : implements
    Extend <|.. "ChangeSet~T~" : implements
    
    note for ChangeSet~T~ "Collects changes that can\nbe applied to components"
```

Sources: [src/changeset.rs:1-13](), [src/changeset.rs:43-62](), [src/changeset.rs:58-92]()

For more detailed information about LazyUpdate and ChangeSet, see [LazyUpdate and ChangeSet](#3.3).

## FlaggedStorage and Component Tracking

FlaggedStorage provides a way to track changes to components, which is useful for systems that only need to process components that have changed since the last frame.

```mermaid
classDiagram
    class Storage~T~ {
        <<generic>>
    }
    
    class FlaggedStorage~C, T~ {
        -storage: T
        -channel: EventChannel~ComponentEvent~
        +flagged()
        +flags()
    }
    
    class Tracked {
        <<trait>>
    }
    
    Storage~T~ <|-- FlaggedStorage~C, T~ : extends
    Tracked <|.. FlaggedStorage~C, T~ : implements
    
    note for FlaggedStorage~C, T~ "Tracks modifications to\ncomponents via events"
```

When a component in a FlaggedStorage is modified, an event is generated that can be consumed by systems interested in changes to that component type.

For more detailed information about FlaggedStorage and Component Tracking, see [FlaggedStorage and Component Tracking](#3.4).

## Marker System for Entity Identification

The marker system is a key part of the Save/Load functionality but is also useful for other cross-context entity identification needs.

```mermaid
classDiagram
    class Marker {
        <<trait>>
        +type Identifier
        +type Allocator: MarkerAllocator~Self~
        +id() -> Identifier
        +update(Self)
    }
    
    class MarkerAllocator~M~ {
        <<trait>>
        +allocate(Entity, Option~M::Identifier~) -> M
        +retrieve_entity_internal(M::Identifier) -> Option~Entity~
        +retrieve_entity(M, WriteStorage~M~, EntitiesRes) -> Entity
        +mark(Entity, WriteStorage~M~) -> Option~(&M, bool)~
        +maintain(EntitiesRes, ReadStorage~M~)
    }
    
    class SimpleMarker~T~ {
        -id: u64
        -phantom: PhantomData~T~
    }
    
    class SimpleMarkerAllocator~T~ {
        -index: u64
        -mapping: HashMap~u64, Entity~
    }
    
    Marker <|.. SimpleMarker~T~ : implements
    MarkerAllocator~SimpleMarker~T~~ <|.. SimpleMarkerAllocator~T~ : implements
    
    note for Marker "Provides stable identification\nfor entities across contexts"
    note for MarkerAllocator~M~ "Manages mapping between\nmarkers and entities"
```

Sources: [src/saveload/marker.rs:144-295](), [src/saveload/marker.rs:297-367](), [src/saveload/marker.rs:369-500]()

The marker system consists of:

1. **Marker trait** - Defines the interface for entity markers
2. **MarkerAllocator trait** - Manages the creation and mapping of markers to entities
3. **SimpleMarker/SimpleMarkerAllocator** - Standard implementations using u64 IDs

For examples of how markers are used in practice, see [examples/saveload.rs:103-149]().

## Integration of Advanced Features

These advanced features can be combined to create powerful gameplay systems. For example:

```mermaid
flowchart TB
    Event["Game Event"] --> LazyUpdate
    LazyUpdate --> World["World.maintain()"]
    World --> FlaggedStorage
    FlaggedStorage --> ChangedComponents["Changed Components"]
    ChangedComponents --> Systems["Processing Systems"]
    Systems --> ChangeSet
    ChangeSet --> World
    
    World --> SaveSystem["Serialization System"]
    SaveSystem --> Markers
    Markers --> SavedEntities["Saved Entities"]
    SavedEntities --> LoadSystem["Deserialization System"]
    LoadSystem --> World
```

For instance, a networked game might:
1. Use LazyUpdate to create entities from network messages
2. Track changes with FlaggedStorage
3. Collect changes using ChangeSet
4. Use the Save/Load system with markers to synchronize entities across the network

## Summary

Specs ECS provides advanced features that extend the core Entity-Component-System pattern:

- **Join** for efficient entity iteration
- **Save/Load** for serialization and persistence
- **LazyUpdate and ChangeSet** for deferred operations
- **FlaggedStorage** for change tracking
- **Markers** for cross-context entity identification

These features work together to provide a robust foundation for complex game systems while maintaining the performance benefits of the ECS architecture.

Sources: [src/prelude.rs:1-29]()

---

# Page: Join System

# Join System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/tutorials/src/04_resources.md
- docs/tutorials/src/06_system_data.md
- docs/tutorials/src/08_join.md
- docs/tutorials/src/11_advanced_component.md
- src/bitset.rs
- src/join/lend_join.rs
- src/join/maybe.rs
- src/join/mod.rs
- src/join/par_join.rs

</details>



## Purpose and Scope

The Join System is a core part of the Specs ECS (Entity Component System) framework that provides an efficient mechanism for iterating over entities that possess a specific set of components. This system allows for filtering entities based on component presence, accessing multiple component storages simultaneously, and supporting both sequential and parallel iteration patterns.

This document explains how the Join system works, its various types, and how to use it effectively in your ECS implementation. For information about component storage systems, see [Storage System](#2.3), and for details on parallel execution, see [System and Dispatcher](#2.4).

## Core Concepts

The Join system allows you to perform operations on entities that have a specific set of components. It provides an elegant solution to the question: "How do I efficiently iterate over all entities that have both component A and component B?"

```mermaid
graph TD
    subgraph "Join System Core Components"
        Join["Join Trait"]
        LendJoin["LendJoin Trait"]
        ParJoin["ParJoin Trait"]
        JoinIter["JoinIter"]
        BitSet["BitSet System"]
        MaybeJoin["MaybeJoin"]

        Join --> JoinIter
        LendJoin --> JoinLendIter["JoinLendIter"]
        ParJoin --> JoinParIter["JoinParIter"]
        
        Join -.-> BitSet
        LendJoin -.-> BitSet
        ParJoin -.-> BitSet
        
        Join --> MaybeJoin
        LendJoin --> MaybeJoin
    end
```

Sources: [src/join/mod.rs:22-144](), [src/join/lend_join.rs:6-164](), [src/join/par_join.rs:9-70](), [src/join/maybe.rs:10-20]()

## Join Trait

The `Join` trait is the foundation of the Join system. It allows you to efficiently iterate over all entities that have a specific set of components.

```mermaid
classDiagram
    class Join {
        <<trait>>
        +Type
        +Value
        +Mask: BitSetLike
        +join() JoinIter~Self~
        +open() (Self::Mask, Self::Value)
        +get(value: &mut Self::Value, id: Index) Self::Type
        +is_unconstrained() bool
    }
    
    class JoinIter~J~ {
        -keys: BitIter~J::Mask~
        -values: J::Value
        +new(j: J) JoinIter~J~
        +next() Option~J::Type~
    }
    
    Join --> JoinIter : creates
```

Sources: [src/join/mod.rs:23-144](), [src/join/mod.rs:146-185]()

### Safety Requirements

The `Join` trait has important safety requirements:

1. The `Mask` must correctly report which entities have valid components
2. The `get` method can only be called for entities that exist in the `Mask`
3. For the same values from `open()`, `get()` cannot be called multiple times with the same ID

These safety requirements ensure that component access is valid and prevent undefined behavior.

Sources: [src/join/mod.rs:94-98](), [src/join/mod.rs:128-134]()

## Join Types

The Join system provides several specialized join types for different use cases:

### LendJoin

`LendJoin` is similar to `Join` but uses a lending iterator pattern, which means only one item can be accessed at a time. This enables more patterns to be soundly implemented and serves as the "lowest common denominator" of the Join-like traits.

```rust
// Example of LendJoin in use
let mut join = (&mut positions, &velocities).lend_join();
while let Some((position, velocity)) = join.next() {
    // Work with position and velocity
}
```

Sources: [src/join/lend_join.rs:6-164]()

### MaybeJoin

`MaybeJoin` allows for optional component access, returning `None` when a component doesn't exist for an entity instead of excluding the entity from iteration.

```rust
// Example of MaybeJoin in use
for (position, velocity, health) in (&positions, &velocities, (&health_storage).maybe()).join() {
    // position and velocity are guaranteed to exist
    // health is an Option<&Health> that may be None
    if let Some(health) = health {
        // Do something with health
    }
}
```

Sources: [src/join/maybe.rs:10-134](), [docs/tutorials/src/08_join.md:42-74]()

### ParJoin

`ParJoin` enables parallel iteration over components using Rayon, allowing for efficient multi-threaded processing of entities and their components.

```rust
// Example of ParJoin in use
(&positions, &velocities).par_join().for_each(|(position, velocity)| {
    // This code runs in parallel across multiple threads
});
```

Sources: [src/join/par_join.rs:9-156]()

## Join Iteration Process

```mermaid
sequenceDiagram
    participant Client as "Client Code"
    participant JoinTuple as "Join Tuple (e.g., (&pos, &vel))"
    participant JoinIter as "JoinIter"
    participant Mask as "BitSet Mask"
    participant Storage as "Component Storages"
    
    Client->>JoinTuple: call .join()
    JoinTuple->>JoinIter: create new JoinIter
    JoinIter->>JoinTuple: call .open()
    JoinTuple->>Mask: combine individual masks with BitAnd
    JoinTuple->>Storage: wrap storages in tuple
    JoinTuple-->>JoinIter: return (combined_mask, storage_tuple)
    
    loop Until no more entities
        Client->>JoinIter: next()
        JoinIter->>Mask: get next entity ID
        alt Entity ID found
            Mask-->>JoinIter: entity ID
            JoinIter->>Storage: get components for entity ID
            Storage-->>JoinIter: component references
            JoinIter-->>Client: Some((component1, component2, ...))
        else No more entities
            Mask-->>JoinIter: None
            JoinIter-->>Client: None
        end
    end
```

Sources: [src/join/mod.rs:146-185](), [src/join/mod.rs:174-184]()

## BitSet Integration

The Join system relies heavily on bitsets to efficiently track which entities have specific components. These bitsets form the foundation of the filtering mechanism.

### How BitSets Work in Join

Each storage maintains a bitset that indicates which entities have a component in that storage. When you join multiple storages, these bitsets are combined (using bitwise AND) to create a mask that represents entities that have all the required components.

```mermaid
graph TD
    subgraph "BitSet Operations in Join"
        BitSet1["Storage A BitSet"]
        BitSet2["Storage B BitSet"]
        BitSet3["Storage C BitSet with NOT"]
        
        BitAnd["BitSetAnd"]
        Result["Final Mask"]
        
        BitSet1 --> BitAnd
        BitSet2 --> BitAnd
        BitSet3 --> BitAnd
        BitAnd --> Result
        
        Iterator["BitIter over Final Mask"]
        Result --> Iterator
        
        Iterator --> Components["Component Access"]
    end
```

Sources: [src/bitset.rs:7-95](), [src/join/mod.rs:190-337]()

### Bitset Operations

The Join system supports various bitset operations that allow for complex entity filtering:

- **AND**: Entities that have all the specified components
- **OR**: Entities that have any of the specified components
- **NOT**: Entities that do not have a specific component
- **XOR**: Entities that have exactly one of two components

These operations are implemented through the `BitSetLike` trait and are used extensively in the Join system.

Sources: [src/bitset.rs:7-95](), [src/bitset.rs:16-81]()

## Common Usage Patterns

### Basic Joining

The most common use of the Join system is to iterate over entities that have a specific set of components:

```rust
// Iterate over all entities with both Position and Velocity
for (position, velocity) in (&position_storage, &velocity_storage).join() {
    // Update position based on velocity
    *position += *velocity;
}
```

### Joining with Entities

You can also include the entity ID in your join:

```rust
// Get entity ID along with components
for (entity, position, velocity) in (&entities, &position_storage, &velocity_storage).join() {
    println!("Entity {:?} at position {:?} moving at velocity {:?}", entity, position, velocity);
}
```

### Optional Components with maybe()

The `maybe()` method allows you to handle entities that might not have a specific component:

```rust
// Health is optional in this join
for (entity, position, maybe_health) in (&entities, &position_storage, &health_storage.maybe()).join() {
    if let Some(health) = maybe_health {
        // Entity has health component
    } else {
        // Entity doesn't have health component
    }
}
```

### Excluding Components

You can use the not operator (`!`) to exclude entities that have a specific component:

```rust
// Iterate over entities that have Position but NOT Frozen
for (entity, position) in (&entities, &position_storage, !&frozen_storage).join() {
    // Only non-frozen entities
}
```

Sources: [docs/tutorials/src/08_join.md:15-119]()

## Performance Considerations

The Join system is designed to be efficient, but there are some important performance considerations:

1. **Avoid MaybeJoin-only joins**: Joining only with `MaybeJoin` will iterate over all possible entity IDs, which can be extremely inefficient. Always include at least one non-`MaybeJoin` component or the `Entities` resource.

2. **Order matters**: Place the most restrictive components (ones that fewer entities have) first in your join for better performance.

3. **Bitset operations are fast**: The Join system uses bitset operations which are very efficient for filtering large numbers of entities.

4. **ParJoin for heavy workloads**: Use `ParJoin` for computationally intensive operations to take advantage of parallel processing.

Sources: [src/join/maybe.rs:15-19](), [docs/tutorials/src/08_join.md:71-73]()

## Join Implementation for Tuples

The Join system implements `Join`, `LendJoin`, and `ParJoin` for tuples of up to 18 elements, allowing you to join over multiple component storages at once:

```mermaid
graph TD
    subgraph "Join Implementation for Tuples"
        Join["Join Trait"]
        LendJoin["LendJoin Trait"]
        ParJoin["ParJoin Trait"]
        
        Tuple1["(A,)"]
        Tuple2["(A, B)"]
        Tuple3["(A, B, C)"]
        TupleN["...up to 18 elements"]
        
        Join --> Tuple1
        Join --> Tuple2
        Join --> Tuple3
        Join --> TupleN
        
        LendJoin --> Tuple1
        LendJoin --> Tuple2
        LendJoin --> TupleN
        
        ParJoin --> Tuple1
        ParJoin --> Tuple2
        ParJoin --> TupleN
    end
```

The implementation uses a macro to generate the code for all tuple sizes, ensuring that the join behavior is consistent regardless of how many components you're accessing.

Sources: [src/join/mod.rs:190-359]()

## Resource Integration

The Join system also supports joining over resources like `Read<T>`, `Write<T>`, `ReadExpect<T>`, and `WriteExpect<T>`. This is implemented through wrapper types that defer to the underlying resource's implementation of the join traits.

```rust
// Join over entities, components, and resources
for (entity, position, delta_time) in (&entities, &position_storage, &delta_time_resource).join() {
    // Use entity, position, and delta_time
}
```

Sources: [src/join/mod.rs:360-607](), [docs/tutorials/src/06_system_data.md:1-140]()

---

# Page: Save/Load System

# Save/Load System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/tutorials/src/13_saveload.md
- docs/tutorials/src/14_troubleshooting.md
- docs/tutorials/src/SUMMARY.md
- examples/saveload.rs
- src/saveload/de.rs
- src/saveload/marker.rs
- src/saveload/mod.rs
- src/saveload/ser.rs
- src/saveload/tests.rs
- tests/saveload.rs

</details>



## Overview

The Save/Load System in Specs provides a mechanism for serializing and deserializing entities and their components. This system allows game state to be saved to disk, transferred over a network, or restored from a previous session. It leverages the [serde](https://serde.rs/) serialization framework while providing special handling for entity references.

The Save/Load system is designed around a few core concepts:
- **Markers**: Components that uniquely identify entities across save/load cycles
- **MarkerAllocators**: Resources that manage the creation and tracking of markers
- **Serialization and deserialization traits**: Special traits that handle the conversion of components to/from serializable formats

For related functionality around tracking changes to components, see [FlaggedStorage and Component Tracking](#3.4).

## Key Concepts

```mermaid
classDiagram
    class "Entity" {
        +id: u32
        +generation: u32
    }
    
    class "Component" {
        <<trait>>
    }
    
    class "Marker" {
        <<trait>>
        +id(): Identifier
        +update(new_revision)
    }
    
    class "MarkerAllocator" {
        <<trait>>
        +allocate(entity, id): M
        +retrieve_entity(marker): Entity
        +mark(entity): Option~(M, bool)~
        +maintain()
    }
    
    class "ConvertSaveload" {
        <<trait>>
        +convert_into(ids): Result~Data, Error~
        +convert_from(data, ids): Result~Self, Error~
    }
    
    class "SerializeComponents" {
        <<trait>>
        +serialize(entities, markers, serializer)
        +serialize_recursive(entities, markers, allocator, serializer)
    }
    
    class "DeserializeComponents" {
        <<trait>>
        +deserialize(entities, markers, allocator, deserializer)
    }
    
    Entity --> "0..n" Component : has
    Entity --> "0..1" Marker : may have
    Component ..|> ConvertSaveload : may implement
    Marker --> MarkerAllocator : managed by
    SerializeComponents --> Marker : uses
    SerializeComponents --> ConvertSaveload : uses
    DeserializeComponents --> Marker : uses
    DeserializeComponents --> ConvertSaveload : uses
    MarkerAllocator --> Entity : tracks
```

Sources:
- [src/saveload/marker.rs:144-295]()
- [src/saveload/mod.rs:129-147]()
- [src/saveload/ser.rs:17-46]()
- [src/saveload/de.rs:21-58]()

## Marker System

Markers are special components that uniquely identify entities across save/load cycles. They allow entities to be recognized after deserialization, even when entity IDs have changed.

```mermaid
flowchart TB
    subgraph "Entity Management"
        Entity["Entity"]
        Marker["Marker Component"]
        MarkerAlloc["MarkerAllocator Resource"]
        
        Entity -->|"has"| Marker
        MarkerAlloc -->|"allocates"| Marker
        MarkerAlloc -->|"tracks"| Entity
    end
    
    subgraph "Implementations"
        SimpleMarker["SimpleMarker&lt;T&gt;"]
        SimpleAllocator["SimpleMarkerAllocator&lt;T&gt;"]
        UuidMarker["UuidMarker (optional)"]
        UuidAllocator["UuidMarkerAllocator (optional)"]
        
        SimpleMarker -.->|"implements"| Marker
        SimpleAllocator -.->|"implements"| MarkerAlloc
        UuidMarker -.->|"implements"| Marker
        UuidAllocator -.->|"implements"| MarkerAlloc
    end
    
    subgraph "Save Process"
        SerializeComponents["SerializeComponents"]
        
        Entity -->|"filtered by"| SerializeComponents
        Marker -->|"provides ID to"| SerializeComponents
    end
    
    subgraph "Load Process"
        DeserializeComponents["DeserializeComponents"]
        
        DeserializeComponents -->|"creates/updates"| Entity
        Marker -->|"used to identify"| DeserializeComponents
        MarkerAlloc -->|"allocates new"| DeserializeComponents
    end
```

Sources:
- [src/saveload/marker.rs:18-105]()
- [src/saveload/marker.rs:241-367]()

### Marker Trait

The `Marker` trait defines the interface for components that identify entities across save/load cycles:

```rust
pub trait Marker: Clone + Component + Debug + Eq + Hash + DeserializeOwned + Serialize {
    type Identifier;
    type Allocator: MarkerAllocator<Self>;

    fn id(&self) -> Self::Identifier;
    fn update(&mut self, new_revision: Self);
}
```

The `id()` method returns a unique identifier for the entity, while `update()` allows updating the marker when an entity is deserialized.

Sources:
- [src/saveload/marker.rs:241-295]()

### MarkerAllocator Trait

The `MarkerAllocator` trait defines the interface for resources that allocate and manage markers:

```rust
pub trait MarkerAllocator<M: Marker>: Resource {
    fn allocate(&mut self, entity: Entity, id: Option<M::Identifier>) -> M;
    fn retrieve_entity_internal(&self, id: M::Identifier) -> Option<Entity>;
    fn retrieve_entity(
        &mut self,
        marker: M,
        storage: &mut WriteStorage<M>,
        entities: &EntitiesRes,
    ) -> Entity;
    fn mark<'m>(&mut self, entity: Entity, storage: &'m mut WriteStorage<M>) -> Option<(&'m M, bool)>;
    fn maintain(&mut self, entities: &EntitiesRes, storage: &ReadStorage<M>);
}
```

The `allocate()` method creates a new marker for an entity, `retrieve_entity_internal()` looks up an entity by marker ID, and `mark()` adds a marker to an entity.

Sources:
- [src/saveload/marker.rs:297-367]()

### Implementations

Specs provides two built-in marker implementations:

1. `SimpleMarker<T>` and `SimpleMarkerAllocator<T>`: Uses a u64 as the identifier
2. `UuidMarker` and `UuidMarkerAllocator`: Uses UUIDs as identifiers (requires the "uuid_entity" feature)

Sources:
- [src/saveload/marker.rs:369-500]()
- [src/saveload/mod.rs:41]()

### Marking Entities

To mark an entity for serialization, you can use the `MarkedBuilder` trait during entity creation:

```rust
world.create_entity()
    .with(Position { x: 10.0, y: 20.0 })
    .marked::<SimpleMarker<NetworkSync>>()
    .build();
```

You can also mark existing entities using the `MarkerAllocator::mark()` method:

```rust
let mut storage = world.write_storage::<SimpleMarker<NetworkSync>>();
let mut allocator = world.write_resource::<SimpleMarkerAllocator<NetworkSync>>();
allocator.mark(entity, &mut storage);
```

Sources:
- [src/saveload/marker.rs:18-105]()
- [examples/saveload.rs:119-132]()

## Component Serialization

The `ConvertSaveload` trait handles the conversion between components and their serializable forms:

```rust
pub trait ConvertSaveload<M>: Sized {
    type Data: Serialize + DeserializeOwned;
    type Error;

    fn convert_into<F>(&self, ids: F) -> Result<Self::Data, Self::Error>
    where
        F: FnMut(Entity) -> Option<M>;

    fn convert_from<F>(data: Self::Data, ids: F) -> Result<Self, Self::Error>
    where
        F: FnMut(M) -> Option<Entity>;
}
```

This trait is automatically implemented for components that are `Clone + Serialize + DeserializeOwned`. For components that contain entity references, custom implementations are needed.

Sources:
- [src/saveload/mod.rs:129-147]()
- [src/saveload/mod.rs:149-191]()

### Entity References in Components

For components that contain entity references, you need to create a serializable version of the component that uses markers instead of entities:

```mermaid
flowchart LR
    subgraph "Game Code"
        TargetComponent["Target(Entity)"]
    end
    
    subgraph "Serializable Form"
        TargetData["TargetData&lt;M&gt;(M)"]
    end
    
    TargetComponent -->|"convert_into"| TargetData
    TargetData -->|"convert_from"| TargetComponent
    
    subgraph "Entity Lookup"
        Entity["Entity"]
        Marker["Marker"]
        EntityToMarker["ids: Entity → Option&lt;M&gt;"]
        MarkerToEntity["ids: M → Option&lt;Entity&gt;"]
    end
    
    Entity -->|"lookup"| EntityToMarker
    EntityToMarker -->|"returns"| Marker
    Marker -->|"lookup"| MarkerToEntity
    MarkerToEntity -->|"returns"| Entity
```

Sources:
- [src/saveload/mod.rs:82-127]()
- [tests/saveload.rs:21-44]()

## Serializing Entities and Components

The `SerializeComponents` trait provides methods to serialize entities and their components:

```rust
pub trait SerializeComponents<E, M>
where
    M: Marker,
{
    type Data: Serialize;

    fn serialize_entity<F>(&self, entity: Entity, ids: F) -> Result<Self::Data, E>
    where
        F: FnMut(Entity) -> Option<M>;

    fn serialize<S>(
        &self,
        entities: &EntitiesRes,
        markers: &ReadStorage<M>,
        serializer: S,
    ) -> Result<S::Ok, S::Error>
    where
        E: Display,
        S: Serializer;

    fn serialize_recursive<S>(
        &self,
        entities: &EntitiesRes,
        markers: &mut WriteStorage<M>,
        allocator: &mut M::Allocator,
        serializer: S,
    ) -> Result<S::Ok, S::Error>
    where
        E: Display,
        M: Marker,
        S: Serializer;
}
```

The `serialize()` method serializes marked entities without adding new markers, while `serialize_recursive()` can mark unmarked entities that are referenced by marked entities.

Sources:
- [src/saveload/ser.rs:17-109]()

### Serialization Process

```mermaid
sequenceDiagram
    participant Client
    participant SerializeComponents as "SerializeComponents"
    participant EntityData as "EntityData"
    participant ConvertSaveload as "ConvertSaveload"
    participant Serializer

    Client->>SerializeComponents: serialize(entities, markers, serializer)
    SerializeComponents->>SerializeComponents: Count marked entities
    SerializeComponents->>Serializer: serialize_seq(count)
    loop For each marked entity
        SerializeComponents->>ConvertSaveload: serialize_entity(entity, ids)
        ConvertSaveload-->>SerializeComponents: serializable data
        SerializeComponents->>EntityData: Create EntityData with marker and data
        SerializeComponents->>Serializer: serialize_element(data)
    end
    SerializeComponents->>Serializer: end()
    Serializer-->>Client: serialization result
```

Sources:
- [src/saveload/ser.rs:37-59]()
- [examples/saveload.rs:157-186]()

## Deserializing Entities and Components

The `DeserializeComponents` trait provides methods to deserialize entities and their components:

```rust
pub trait DeserializeComponents<E, M>
where
    Self: Sized,
    E: Display,
    M: Marker,
{
    type Data: DeserializeOwned;

    fn deserialize_entity<F>(
        &mut self,
        entity: Entity,
        components: Self::Data,
        ids: F,
    ) -> Result<(), E>
    where
        F: FnMut(M) -> Option<Entity>;

    fn deserialize<'a: 'b, 'b, 'de, D>(
        &'b mut self,
        entities: &'b EntitiesRes,
        markers: &'b mut WriteStorage<'a, M>,
        allocator: &'b mut M::Allocator,
        deserializer: D,
    ) -> Result<(), D::Error>
    where
        D: Deserializer<'de>;
}
```

Sources:
- [src/saveload/de.rs:21-58]()

### Deserialization Process

```mermaid
sequenceDiagram
    participant Client
    participant DeserializeComponents as "DeserializeComponents"
    participant Deserializer
    participant MarkerAllocator as "MarkerAllocator"
    participant ConvertSaveload as "ConvertSaveload"

    Client->>DeserializeComponents: deserialize(entities, markers, allocator, deserializer)
    DeserializeComponents->>Deserializer: deserialize_seq(visitor)
    loop For each serialized entity
        Deserializer-->>DeserializeComponents: EntityData with marker and component data
        DeserializeComponents->>MarkerAllocator: retrieve_entity(marker, markers, entities)
        MarkerAllocator-->>DeserializeComponents: entity (existing or new)
        DeserializeComponents->>ConvertSaveload: convert_from(data, ids)
        ConvertSaveload-->>DeserializeComponents: component
        DeserializeComponents->>DeserializeComponents: insert component into storage
    end
    DeserializeComponents-->>Client: deserialization result
```

Sources:
- [src/saveload/de.rs:76-98]()
- [examples/saveload.rs:217-240]()

## Example Usage

Here's a complete example of how to use the Save/Load system:

1. First, register the marker component and allocator:

```rust
// Define a tag for our marker
struct NetworkSync;

let mut world = World::new();
world.register::<SimpleMarker<NetworkSync>>();
world.insert(SimpleMarkerAllocator::<NetworkSync>::new());
```

2. Mark entities for serialization:

```rust
world.create_entity()
    .with(Position { x: 10.0, y: 20.0 })
    .with(Velocity { x: 1.0, y: 1.0 })
    .marked::<SimpleMarker<NetworkSync>>()
    .build();
```

3. Serialize marked entities:

```rust
let mut serializer = /* create your serializer */;

SerializeComponents::<Infallible, SimpleMarker<NetworkSync>>::serialize(
    &(&position_storage, &velocity_storage),
    &entities,
    &marker_storage,
    &mut serializer,
).unwrap();
```

4. Deserialize entities:

```rust
let mut deserializer = /* create your deserializer */;

DeserializeComponents::<Error, SimpleMarker<NetworkSync>>::deserialize(
    &mut (position_storage, velocity_storage),
    &entities,
    &mut marker_storage,
    &mut marker_allocator,
    &mut deserializer,
).unwrap();
```

Sources:
- [examples/saveload.rs:105-139]()
- [examples/saveload.rs:180-192]()
- [examples/saveload.rs:227-240]()

## Entity References in Components

For components that contain entity references, you need to implement `ConvertSaveload` manually or use the `#[derive(Saveload)]` macro from `specs-derive`:

```rust
#[derive(Component)]
struct Target(Entity);

#[derive(Serialize, Deserialize)]
struct TargetData<M>(M);

impl<M: Marker + Serialize + DeserializeOwned> ConvertSaveload<M> for Target {
    type Data = TargetData<M>;
    type Error = Infallible;

    fn convert_into<F>(&self, mut ids: F) -> Result<Self::Data, Self::Error>
    where
        F: FnMut(Entity) -> Option<M>,
    {
        Ok(TargetData(ids(self.0).unwrap()))
    }

    fn convert_from<F>(data: Self::Data, mut ids: F) -> Result<Self, Self::Error>
    where
        F: FnMut(M) -> Option<Entity>,
    {
        Ok(Target(ids(data.0).unwrap()))
    }
}
```

You can also use the `ConvertSaveload` derive macro from `specs-derive` to automatically generate this code:

```rust
#[derive(Component, ConvertSaveload)]
struct Target(Entity);
```

Sources:
- [src/saveload/mod.rs:82-127]()
- [tests/saveload.rs:21-44]()

## Recursive Serialization

For components that reference other entities, you may want to serialize those entities as well. The `serialize_recursive` method can automatically mark and serialize referenced entities:

```rust
SerializeComponents::<Error, SimpleMarker<NetworkSync>>::serialize_recursive(
    &(&position_storage, &target_storage),
    &entities,
    &mut marker_storage,
    &mut marker_allocator,
    &mut serializer,
).unwrap();
```

Sources:
- [src/saveload/ser.rs:67-109]()

## Serialization Format

The serialized data typically consists of an array of `EntityData` objects, each containing:

1. A marker that identifies the entity
2. The serialized component data for that entity

Here's an example of how the serialized data might look:

```
[
    (
        marker: (0),
        components: (
            Some((
                x: 10,
                y: 20,
            )),
            Some((30.5)),
        ),
    ),
    (
        marker: (1),
        components: (
            Some(Pos(
                x: 5,
                y: 2,
            )),
            None,
        ),
    ),
]
```

Sources:
- [examples/saveload.rs:23-45]()
- [src/saveload/mod.rs:49-55]()

## Best Practices

1. **Register marker components and allocators early**: Make sure to register your marker components and insert the marker allocator before creating entities.

2. **Handle missing components gracefully**: When deserializing, check if components exist before accessing them.

3. **Maintain your marker allocators**: Call `maintain()` on your marker allocators regularly to keep their internal data structures up to date.

4. **Create custom marker types for different serialization contexts**: For example, use different markers for network synchronization and file persistence.

5. **Be mindful of serialization overhead**: Only mark entities that actually need to be serialized to minimize the size of the serialized data.

Sources:
- [src/saveload/marker.rs:366-367]()
- [src/saveload/tests.rs:157-160]()
- [docs/tutorials/src/13_saveload.md:21-41]()

---

# Page: LazyUpdate and ChangeSet

# LazyUpdate and ChangeSet

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .rustfmt.toml
- benches/parallel.rs
- benches/world.rs
- examples/cluster_bomb.rs
- src/changeset.rs
- src/prelude.rs
- src/storage/data.rs
- src/world/entity.rs
- src/world/lazy.rs
- src/world/mod.rs
- src/world/tests.rs
- src/world/world_ext.rs

</details>



This page documents two advanced features of the Specs ECS framework: `LazyUpdate` and `ChangeSet`. These features enable deferred operations and efficient change tracking within systems.

`LazyUpdate` allows for scheduling operations (like entity creation, component insertion, or custom logic) to be executed later during the world's maintenance phase. `ChangeSet` provides a way to collect and apply changes to components in a structured and efficient manner.

## LazyUpdate

`LazyUpdate` is a resource that enables deferred operations on the world. This is particularly useful when a system needs to create entities or modify components but doesn't have direct mutable access to the relevant storages.

### Structure and Core Concept

`LazyUpdate` maintains an internal queue of operations that will be executed when `World::maintain()` is called.

```mermaid
classDiagram
    class LazyUpdate {
        -Arc<Queue<Box<dyn LazyUpdateInternal>>> queue
        +insert<C>(Entity, C)
        +insert_all<C, I>(Iterator<Item=(Entity, C)>)
        +remove<C>(Entity)
        +exec(FnOnce(&mut World))
        +exec_mut(FnOnce(&mut World))
        +create_entity(EntitiesRes) LazyBuilder
    }
    
    class LazyBuilder {
        +entity: Entity
        +lazy: &LazyUpdate
        +with<C>(C) Self
        +build() Entity
    }
    
    class Builder {
        <<trait>>
        +with<C>(C) Self
        +build() Entity
    }
    
    LazyUpdate ..> LazyBuilder : creates
    LazyBuilder ..|> Builder : implements
```

Sources: [src/world/lazy.rs:142-389](), [src/world/mod.rs:40-106]()

### Operation Flow

The following diagram illustrates how operations are queued in `LazyUpdate` and later executed during `World::maintain()`:

```mermaid
sequenceDiagram
    participant System as "System<'a>"
    participant LazyUpdate as "LazyUpdate"
    participant World as "World"
    
    System->>LazyUpdate: insert(entity, component)
    System->>LazyUpdate: remove::<Component>(entity)
    System->>LazyUpdate: exec(|world| { ... })
    System->>LazyUpdate: create_entity(entities).with(component).build()
    
    Note over LazyUpdate: Operations queued for later execution
    
    World->>World: maintain()
    World->>LazyUpdate: maintain()
    
    loop Process queued operations
        LazyUpdate->>World: Execute operation on world
    end
```

Sources: [src/world/lazy.rs:377-381](), [src/world/world_ext.rs:406-414]()

### Usage in Systems

Here's how to use `LazyUpdate` in a system:

```rust
impl<'a> System<'a> for MySystem {
    type SystemData = (
        Entities<'a>,
        Read<'a, LazyUpdate>,
        // Other resources or storages...
    );

    fn run(&mut self, (entities, lazy, ...): Self::SystemData) {
        // Create an entity lazily
        let entity = lazy.create_entity(&entities)
            .with(Position { x: 0.0, y: 0.0 })
            .build();
        
        // Insert a component lazily
        lazy.insert(existing_entity, Velocity { x: 1.0, y: 0.0 });
        
        // Remove a component lazily
        lazy.remove::<Position>(another_entity);
        
        // Execute arbitrary code lazily
        lazy.exec(move |world| {
            // Access the world directly
            let mut positions = world.write_storage::<Position>();
            if let Some(pos) = positions.get_mut(entity) {
                pos.x += 1.0;
            }
        });
    }
}
```

Sources: [src/world/lazy.rs:162-342](), [examples/cluster_bomb.rs:42-93]()

### Benefits and Use Cases

LazyUpdate is particularly useful in these scenarios:

1. When a system needs to create entities but only has read access to `EntitiesRes`
2. When a system needs to insert or remove components without direct access to the component storage
3. For operations that should occur at the end of the frame, after all systems have run
4. For complex operations that require access to multiple resources and storages simultaneously

Sources: [src/world/lazy.rs:142-155]()

## ChangeSet

`ChangeSet` is a data structure that collects changes to components and allows applying them efficiently. It's particularly useful when a system computes changes to components that should be applied later or in batch.

### Structure and Core Concept

A `ChangeSet<T>` consists of a `BitSet` mask and a `DenseVecStorage<T>` that stores the actual changes.

```mermaid
classDiagram
    class ChangeSet~T~ {
        -BitSet mask
        -DenseVecStorage<T> inner
        +add(Entity, T) void
        +clear() void
    }
    
    class FromIterator {
        <<trait>>
        +from_iter(IntoIterator<Item=(Entity, T)>) Self
    }
    
    class Extend {
        <<trait>>
        +extend(IntoIterator<Item=(Entity, T)>) void
    }
    
    class Join {
        <<trait>>
    }
    
    ChangeSet ..|> FromIterator : implements
    ChangeSet ..|> Extend : implements
    ChangeSet ..|> Join : implements
```

Sources: [src/changeset.rs:43-117]()

### Usage Flow

The following diagram shows how changes are collected and applied using a `ChangeSet`:

```mermaid
sequenceDiagram
    participant System as "System<'a>"
    participant ChangeSet as "ChangeSet<T>"
    participant Storage as "WriteStorage<Component>"
    
    System->>ChangeSet: Create from iterator of (Entity, T)
    
    loop For each entity
        System->>ChangeSet: add(entity, value)
    end
    
    Note over ChangeSet: Changes collected but not yet applied
    
    loop For each (component, change) in join
        ChangeSet->>Storage: Join to apply changes
        Storage->>Storage: Modify component using change value
    end
    
    System->>ChangeSet: clear()
```

Sources: [src/changeset.rs:93-105](), [src/changeset.rs:146-166]()

### Example Usage

Here's an example of using `ChangeSet` to apply damage to health components:

```rust
// Collecting changes
let damage_changes = [
    (entity1, 10), // Entity1 takes 10 damage
    (entity2, 15), // Entity2 takes 15 damage
    (entity2, 5)   // Entity2 takes 5 more damage (will be combined)
].iter().cloned().collect::<ChangeSet<i32>>();

// Applying changes to health components
for (health, damage) in (&mut health_storage, &damage_changes).join() {
    health.value -= damage;
}
```

Note that if multiple changes target the same entity, they are combined using the `AddAssign` trait (addition for numeric types).

Sources: [src/changeset.rs:274-311]()

### Benefits and Use Cases

ChangeSet is particularly useful in these scenarios:

1. When multiple systems compute changes to the same components
2. For efficient batch processing of changes
3. When changes need to be collected over time and applied at a specific point
4. For combining multiple changes to the same entity (e.g., cumulative damage from different sources)

Sources: [src/changeset.rs:12-42]()

## Relationship Between LazyUpdate and ChangeSet

While `LazyUpdate` and `ChangeSet` serve different purposes, they can be complementary:

1. `LazyUpdate` is about *when* operations happen (deferring to the maintenance phase)
2. `ChangeSet` is about *how* changes are collected and applied (efficient batch processing)

You can use them together by collecting changes in a `ChangeSet` and then using `LazyUpdate` to apply those changes during the maintenance phase:

```rust
fn run(&mut self, (entities, lazy, ...): Self::SystemData) {
    // Collect changes
    let changes = compute_changes().collect::<ChangeSet<i32>>();
    
    // Apply changes lazily
    lazy.exec(move |world| {
        let mut health_storage = world.write_storage::<Health>();
        for (health, damage) in (&mut health_storage, &changes).join() {
            health.value -= damage;
        }
    });
}
```

Sources: [src/world/lazy.rs:303-310](), [src/changeset.rs:146-166]()

## Best Practices

### When to Use LazyUpdate

- When creating entities or modifying components from a system that only has read access
- For operations that should happen at the end of the frame
- When you need to perform complex operations that require multiple resources
- Remember to call `world.maintain()` to apply the queued operations

### When to Use ChangeSet

- When collecting changes from multiple sources to apply them in batch
- When you need to combine multiple changes to the same entity
- For systems that compute changes but don't immediately apply them
- When you want to process changes efficiently using the `Join` trait

Sources: [src/world/world_ext.rs:406-414](), [src/changeset.rs:12-42]()

## Implementation Details

### LazyUpdate Internals

`LazyUpdate` uses a thread-safe queue (`SegQueue` from the `crossbeam_queue` crate) to store operations. Each operation implements the `LazyUpdateInternal` trait, which has a single method `update` that takes a mutable reference to the world.

The `maintain` method pops operations from the queue and executes them until the queue is empty.

Sources: [src/world/lazy.rs:1-13](), [src/world/lazy.rs:377-381]()

### ChangeSet Internals

`ChangeSet` implements various Join traits (`Join`, `LendJoin`, `RepeatableLendGet`) to allow efficient iteration when joining with component storages. It also provides special join implementations that consume the changes, useful for one-time application of changes.

Sources: [src/changeset.rs:118-272]()

## Summary

`LazyUpdate` and `ChangeSet` are powerful tools in the Specs ECS framework:

- `LazyUpdate` enables deferred operations, allowing systems to schedule world modifications for later execution
- `ChangeSet` provides efficient collection and application of changes to components
- Both can be used together for complex scenarios requiring both deferred execution and batched change processing
- These features help maintain clean system architecture by separating when and how modifications happen

Sources: [src/world/lazy.rs](), [src/changeset.rs]()

---

# Page: FlaggedStorage and Component Tracking

# FlaggedStorage and Component Tracking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- examples/track.rs
- src/storage/deref_flagged.rs
- src/storage/flagged.rs
- src/storage/generic.rs
- src/storage/mod.rs
- src/storage/storages.rs
- src/storage/tests.rs
- src/storage/track.rs

</details>



This document explains how to track changes to components in Specs using `FlaggedStorage` and related mechanisms. The component tracking system enables you to monitor when components are inserted, modified, or removed, which is particularly useful for optimizing systems that only need to process entities when specific changes occur.

For general information about storage types, see [Storage System](#2.3). For information about delayed operations, see [LazyUpdate and ChangeSet](#3.3).

## Overview of Component Tracking

Component tracking in Specs is implemented through special storage wrappers that emit events when components are modified. This allows systems to efficiently respond only to changes rather than processing all components every frame.

```mermaid
flowchart TD
    subgraph "Component Tracking System"
        FlaggedStorage["FlaggedStorage"]
        DerefFlaggedStorage["DerefFlaggedStorage"]
        EventChannel["EventChannel<ComponentEvent>"]
        Tracked["Tracked trait"]
        ComponentEvent["ComponentEvent enum"]
        
        FlaggedStorage -->|"implements"| Tracked
        DerefFlaggedStorage -->|"implements"| Tracked
        Tracked -->|"provides"| EventChannel
        EventChannel -->|"emits"| ComponentEvent
        
        ComponentEvent -->|"types"| Inserted["Inserted(Index)"]
        ComponentEvent -->|"types"| Modified["Modified(Index)"]
        ComponentEvent -->|"types"| Removed["Removed(Index)"]
    end
```

Sources: [src/storage/track.rs:1-94](), [src/storage/flagged.rs:1-290](), [src/storage/deref_flagged.rs:1-158]()

## The Tracked Trait

At the core of component tracking is the `Tracked` trait, which provides the interface for accessing event channels and controlling event emission.

```mermaid
classDiagram
    class Tracked {
        <<trait>>
        +channel() -> &EventChannel<ComponentEvent>
        +channel_mut() -> &mut EventChannel<ComponentEvent>
        +set_event_emission(bool) [with feature]
        +event_emission() -> bool [with feature]
    }
    
    class ComponentEvent {
        <<enum>>
        Inserted(Index)
        Modified(Index)
        Removed(Index)
    }
    
    class FlaggedStorage~C, T~ {
        -channel: SyncUnsafeCell<EventChannel<ComponentEvent>>
        -storage: T
        -event_emission: bool [with feature]
    }
    
    class DerefFlaggedStorage~C, T~ {
        -channel: EventChannel<ComponentEvent>
        -storage: T
        -event_emission: bool [with feature]
    }
    
    Tracked <|.. FlaggedStorage : implements
    Tracked <|.. DerefFlaggedStorage : implements
```

Sources: [src/storage/track.rs:13-28]()

### Component Events

The `ComponentEvent` enum defines the three types of events that can be tracked:

```rust
pub enum ComponentEvent {
    Inserted(Index),  // Component was inserted for an entity
    Modified(Index),  // Component was modified
    Removed(Index),   // Component was removed from an entity
}
```

Each event includes the `Index` of the entity whose component was affected.

Sources: [src/storage/track.rs:30-43]()

## FlaggedStorage Implementation

`FlaggedStorage` is a wrapper around a regular component storage that monitors operations on components and emits events accordingly.

### How FlaggedStorage Works

1. It wraps any storage implementation (defaults to `DenseVecStorage`)
2. It maintains an `EventChannel<ComponentEvent>` to track component changes
3. It implements the `UnprotectedStorage` trait, adding event emission to key operations:
   - `insert` - Emits `Inserted` event
   - `get_mut` - Emits `Modified` event
   - `remove` - Emits `Removed` event

```mermaid
sequenceDiagram
    participant System as "User System"
    participant Storage as "FlaggedStorage"
    participant Channel as "EventChannel"
    participant InnerStorage as "Inner Storage (e.g. VecStorage)"
    
    System->>Storage: insert(entity, component)
    Storage->>Channel: single_write(ComponentEvent::Inserted(id))
    Storage->>InnerStorage: insert(id, component)
    
    System->>Storage: get_mut(entity)
    Storage->>Channel: single_write(ComponentEvent::Modified(id))
    Storage->>InnerStorage: get_mut(id)
    Storage-->>System: return mutable reference
    
    System->>Storage: remove(entity)
    Storage->>Channel: single_write(ComponentEvent::Removed(id))
    Storage->>InnerStorage: remove(id)
    Storage-->>System: return removed component
```

Sources: [src/storage/flagged.rs:170-190](), [src/storage/flagged.rs:205-250]()

### Using FlaggedStorage with Components

To use `FlaggedStorage`, specify it as the storage type when implementing the `Component` trait:

```rust
struct Position(f32, f32);

impl Component for Position {
    type Storage = FlaggedStorage<Self, VecStorage<Self>>;
}
```

This makes all operations on `Position` components emit events.

Sources: [examples/track.rs:7-11]()

## DerefFlaggedStorage: A More Precise Alternative

`FlaggedStorage` emits a `Modified` event whenever `get_mut()` is called, regardless of whether the component is actually modified. For more precise tracking, you can use `DerefFlaggedStorage`, which only emits modification events when the component is actually dereferenced mutably.

```mermaid
flowchart TD
    subgraph "Modification Event Comparison"
        subgraph "FlaggedStorage"
            GetMut["get_mut()"] -->|"always emits"| ModEvent1["ComponentEvent::Modified"]
        end
        
        subgraph "DerefFlaggedStorage"
            GetMut2["get_mut()"] -->|"returns"| FlaggedAccessMut["FlaggedAccessMut"]
            FlaggedAccessMut -->|"no event"| DerefOp["deref()"] 
            FlaggedAccessMut -->|"emits on"| DerefMutOp["deref_mut()"] 
            DerefMutOp -->|"when used"| ModEvent2["ComponentEvent::Modified"]
        end
    end
```

`DerefFlaggedStorage` returns a `FlaggedAccessMut` wrapper on `get_mut()` calls. This wrapper:
1. Implements `Deref` - No event is emitted
2. Implements `DerefMut` - Emits a `Modified` event only when mutably dereferenced

Sources: [src/storage/deref_flagged.rs:17-25](), [src/storage/deref_flagged.rs:126-157]()

## Reading Component Events

To listen for component events, your system needs to:
1. Register a reader with the storage's event channel
2. Read events in each update cycle

### System Setup for Event Tracking

```rust
struct TrackingSystem {
    reader_id: Option<ReaderId<ComponentEvent>>,
    modified: BitSet, // Tracks modified component indices
    inserted: BitSet, // Tracks inserted component indices
    removed: BitSet,  // Tracks removed component indices
}

impl<'a> System<'a> for TrackingSystem {
    type SystemData = (Entities<'a>, ReadStorage<'a, MyComponent>);
    
    fn setup(&mut self, res: &mut World) {
        Self::SystemData::setup(res);
        self.reader_id = Some(
            WriteStorage::<MyComponent>::fetch(&res).register_reader()
        );
    }
    
    fn run(&mut self, (entities, components): Self::SystemData) {
        // Clear the bitsets for this frame
        self.modified.clear();
        self.inserted.clear();
        self.removed.clear();
        
        // Read component events since last frame
        let events = components.channel()
            .read(self.reader_id.as_mut().unwrap());
            
        // Process events
        for event in events {
            match event {
                ComponentEvent::Modified(id) => { self.modified.add(*id); }
                ComponentEvent::Inserted(id) => { self.inserted.add(*id); }
                ComponentEvent::Removed(id) => { self.removed.add(*id); }
            }
        }
        
        // Process only modified components
        for (entity, component, _) in (&entities, &components, &self.modified).join() {
            // Handle modified component...
        }
    }
}
```

Sources: [examples/track.rs:14-63]()

## Best Practices for Component Tracking

### Performance Considerations

1. **Avoid Unnecessary Modification Events**:
   - Using `FlaggedStorage` with `&mut components.join()` will mark ALL components as modified
   - Instead, use `RestrictedStorage` to selectively modify components:

   ```rust
   // AVOID: This marks all components as modified
   for comp in (&mut components).join() {
       // ...
   }
   
   // BETTER: Only mark components as modified when they actually change
   for (entity, mut restricted) in (&entities, &mut components.restrict_mut()).join() {
       if some_condition {
           let comp = restricted.get_mut(); // Only now is it marked as modified
           // modify comp...
       }
   }
   ```

2. **Regular Event Reading**:
   - Always process events every frame to prevent the event channel from growing unbounded
   - Clear bitsets at the beginning of each frame to avoid stale data

3. **Combining with BitSets**:
   - Store event indices in a `BitSet` to efficiently join with component storages
   - For example: `(&components, &modified_bitset).join()`

Sources: [src/storage/flagged.rs:92-119](), [examples/track.rs:66-78]()

### Controlling Event Emission

When the `storage-event-control` feature is enabled, you can control whether events are emitted:

```rust
// Disable event emission temporarily
components.set_event_emission(false);

// Perform operations without generating events
// ...

// Re-enable event emission
components.set_event_emission(true);
```

This can be useful for bulk operations where tracking individual changes is unnecessary.

Sources: [src/storage/flagged.rs:179-187](), [src/storage/track.rs:85-94]()

## Complete Example: Tracking and Processing Component Changes

The following diagram illustrates a complete flow of using `FlaggedStorage` in a system:

```mermaid
sequenceDiagram
    participant World
    participant ComponentStorage as "FlaggedStorage<MyComponent>"
    participant SystemA as "System A (writes components)"
    participant SystemB as "System B (reads changes)"
    participant BitSets as "BitSets (modified/inserted/removed)"
    
    Note over World: Initialization
    World->>ComponentStorage: register::<MyComponent>()
    SystemB->>ComponentStorage: register_reader()
    
    loop Each frame
        Note over World: Frame start
        SystemB->>BitSets: clear()
        
        Note over World: System execution
        SystemA->>ComponentStorage: get_mut(entity)
        ComponentStorage-->>SystemA: return mutable reference
        SystemA->>ComponentStorage: modify component
        ComponentStorage->>ComponentStorage: emit Modified event
        
        SystemA->>ComponentStorage: insert(entity, new_component)
        ComponentStorage->>ComponentStorage: emit Inserted event
        
        SystemA->>ComponentStorage: remove(entity)
        ComponentStorage->>ComponentStorage: emit Removed event
        
        Note over World: After system A runs
        SystemB->>ComponentStorage: channel().read(reader_id)
        ComponentStorage-->>SystemB: return events
        SystemB->>BitSets: add events to appropriate BitSets
        
        SystemB->>World: process (entities, components, &modified_bitset).join()
    end
```

This pattern allows System B to efficiently process only the components that were changed by System A, rather than iterating over all components every frame.

Sources: [examples/track.rs:1-109]()

## Comparison: FlaggedStorage vs DerefFlaggedStorage

| Feature | FlaggedStorage | DerefFlaggedStorage |
|---------|----------------|---------------------|
| Event Timing | Emits Modified event whenever `get_mut()` is called | Emits Modified event only when `deref_mut()` is called |
| Usability | Simpler to understand | More precise tracking |
| Performance | May generate extraneous events | Minimizes unnecessary events |
| Use Case | Good for simple tracking needs | Better for performance-critical scenarios |

Sources: [src/storage/flagged.rs:1-290](), [src/storage/deref_flagged.rs:1-158]()

## Summary

The component tracking system in Specs provides a powerful mechanism for monitoring changes to your ECS data. By understanding when to use `FlaggedStorage` vs `DerefFlaggedStorage` and following the best practices for event handling, you can build efficient systems that only process data when it actually changes.

---

# Page: Derive Macros

# Derive Macros

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Cargo.toml
- examples/saveload.rs
- specs-derive/Cargo.toml
- specs-derive/src/impl_saveload.rs
- specs-derive/src/lib.rs
- src/error.rs
- src/lib.rs
- src/saveload/marker.rs
- src/saveload/mod.rs
- src/saveload/tests.rs
- tests/saveload.rs

</details>



Specs provides custom derive macros that automatically implement important traits for ECS components without requiring manual boilerplate code. These macros simplify component definition and entity serialization/deserialization. This page covers the two primary derive macros: `Component` and `ConvertSaveload`, their usage, implementation details, and best practices.

## Overview of Derive Macros

The Specs ECS framework provides two derive macros:

1. `#[derive(Component)]` - Automatically implements the `Component` trait
2. `#[derive(ConvertSaveload)]` - Automatically implements the `ConvertSaveload` trait for serialization/deserialization of components with entity references

These macros are provided by the `specs-derive` crate and are enabled through the `derive` feature flag.

```mermaid
graph TD
    subgraph "User Component Definition"
        A["struct MyComp"]
        B["#[derive(Component)]"]
        C["#[derive(ConvertSaveload)]"]
    end

    subgraph "specs-derive Macros"
        D["Component Macro"]
        E["ConvertSaveload Macro"]
    end

    subgraph "Generated Implementations"
        F["impl Component for MyComp"]
        G["impl ConvertSaveload for MyComp"]
    end

    B --> D
    C --> E
    D --> F
    E --> G
```

Sources: [Cargo.toml:33-34](), [Cargo.toml:43](), [src/lib.rs:220-221]()

## Enabling Derive Macros

To use the derive macros, you need to enable the `derive` feature in your `Cargo.toml`:

```toml
specs = { version = "0.20.0", features = ["derive"] }
```

This will include the `specs-derive` crate as a dependency and allow you to use the `#[derive(Component)]` and `#[derive(ConvertSaveload)]` macros.

Sources: [Cargo.toml:33-44]()

## Component Derive Macro

The `Component` derive macro automatically implements the `Component` trait for struct types. It simplifies the process of creating new components by generating the required trait implementation.

### Basic Usage

```rust
use specs::prelude::*;

#[derive(Component)]
struct Position {
    x: f32,
    y: f32,
}
```

This generates the following implementation:

```rust
impl Component for Position {
    type Storage = DenseVecStorage<Self>;
}
```

### Custom Storage Type

You can specify a custom storage type using the `#[storage(...)]` attribute:

```rust
use specs::prelude::*;
use specs::storage::VecStorage;

#[derive(Component)]
#[storage(VecStorage)] // Equivalent to VecStorage<Self>
struct Velocity {
    x: f32,
    y: f32,
}
```

The above example generates:

```rust
impl Component for Velocity {
    type Storage = VecStorage<Self>;
}
```

### Implementation Details

```mermaid
flowchart TD
    A["#[derive(Component)]"] --> B["Parse Struct Definition"]
    B --> C["Extract Storage Attribute"]
    C --> D{"Storage Specified?"}
    D -->|"Yes"| E["Use Specified Storage"]
    D -->|"No"| F["Use DenseVecStorage"]
    E --> G["Generate impl Component"]
    F --> G
```

The derive macro:
1. Inspects the struct's attributes to find `#[storage(...)]`
2. If found, uses the specified storage type
3. If not found, defaults to `DenseVecStorage<Self>`
4. Generates the appropriate trait implementation

Sources: [specs-derive/src/lib.rs:23-91](), [src/lib.rs:44-60]()

## ConvertSaveload Derive Macro

The `ConvertSaveload` derive macro automates the implementation of the `ConvertSaveload` trait, which is essential for serializing and deserializing components that contain entity references.

### Purpose

When serializing entities with components that reference other entities, you need a way to:
1. Convert entity references to a serializable form (typically a marker)
2. Convert those markers back to entity references when loading

The `ConvertSaveload` trait provides this functionality, and the derive macro generates the implementation automatically.

### Basic Usage

```rust
use specs::prelude::*;
use specs::saveload::{Marker, ConvertSaveload};

#[derive(ConvertSaveload)]
struct Enemy {
    target: Entity, // Entity reference that needs conversion
    health: f32     // Regular data
}
```

### How It Works

The macro generates:

1. A serializable data type (e.g., `EnemySaveloadData<MA>`)
2. An implementation of `ConvertSaveload<MA>` for the original type

```mermaid
flowchart LR
    subgraph "Original Component"
        A["struct Enemy { target: Entity, health: f32 }"]
    end
    
    subgraph "Generated Data Type"
        B["struct EnemySaveloadData<MA> { target: MA, health: f32 }"]
    end
    
    subgraph "Generated Implementation"
        C["impl ConvertSaveload<MA> for Enemy"]
        D["convert_into()"]
        E["convert_from()"]
    end
    
    A --> B
    C --> D
    C --> E
    D --> |"Enemy → EnemySaveloadData"| B
    E --> |"EnemySaveloadData → Enemy"| A
```

The implementation handles the conversion between entity references and markers during serialization and deserialization.

Sources: [specs-derive/src/impl_saveload.rs:25-101](), [src/saveload/mod.rs:56-129]()

### Special Attributes

The `ConvertSaveload` derive macro supports two special attributes:

1. `#[convert_save_load_skip_convert]` - Skip converting a field
2. `#[convert_save_load_attr(...)]` - Add attributes to the field in the generated data type

Example:

```rust
#[derive(ConvertSaveload)]
struct ComplexComponent {
    #[convert_save_load_skip_convert]
    #[convert_save_load_attr(serde(skip, default))]
    non_serializable: NonSerializableType,
    
    target: Entity, // Will be converted
}
```

Sources: [specs-derive/src/impl_saveload.rs:548-554](), [specs-derive/src/impl_saveload.rs:608-629]()

### Type Support

The derive macro can handle various Rust type structures:

| Type Structure | Support | Notes |
|----------------|---------|-------|
| Named Structs | ✅ | Fields are converted one-by-one |
| Tuple Structs | ✅ | Each field is converted by index |
| Enums | ✅ | Each variant is handled separately |
| Generics | ✅ | Type parameters must implement `ConvertSaveload` |
| Arrays | ✅ | Elements are converted |
| References | ❌ | References are not supported |
| Raw pointers | ❌ | Pointers are not supported |

Sources: [specs-derive/src/impl_saveload.rs:565-593](), [tests/saveload.rs:12-159]()

## Example Usage

Here's a complete example showing both derive macros in action:

```rust
use specs::prelude::*;
use specs::saveload::{Marker, ConvertSaveload, SimpleMarker};

// Define a marker type for our network synchronization
struct NetworkSync;

// Define components using derive macros
#[derive(Component, ConvertSaveload)]
#[storage(VecStorage)]
struct Position {
    x: f32,
    y: f32,
}

#[derive(Component, ConvertSaveload)]
struct Target {
    entity: Entity,  // References another entity
}

// Usage in a system
fn serialize_entities<M: Marker>(world: &mut World) {
    // ... serialization code ...
}
```

Sources: [examples/saveload.rs:103-140]()

## Best Practices

### When to Use

- `#[derive(Component)]` should be used for all component types - it's simple and has no drawbacks
- `#[derive(ConvertSaveload)]` should be used when:
  - Your component contains `Entity` references
  - You need to serialize/deserialize your components
  - You want to avoid writing boilerplate conversion code

### Performance Considerations

- The derive macros generate code at compile time, so there's no runtime performance overhead
- For complex types with many nested entity references, the generated code can be substantial
- Use `#[convert_save_load_skip_convert]` for fields that don't need to be serialized

Sources: [src/saveload/marker.rs:144-292]()

## Implementation Details

Here's how the macros are implemented:

1. `Component` derive macro:
   - Defined in `specs-derive/src/lib.rs`
   - Parses the `#[storage(...)]` attribute
   - Generates the appropriate trait implementation

2. `ConvertSaveload` derive macro:
   - Defined in `specs-derive/src/lib.rs` and `specs-derive/src/impl_saveload.rs`
   - Creates a companion data type with entity references replaced by marker types
   - Implements conversion methods between the original type and the data type

The macros are exposed through the `specs-derive` crate and re-exported by the main `specs` crate when the `derive` feature is enabled.

Sources: [specs-derive/src/lib.rs:14-115](), [specs-derive/src/impl_saveload.rs:1-629]()

## Relationship to Save/Load System

The `ConvertSaveload` derive macro is an integral part of the Save/Load system in Specs:

```mermaid
graph TD
    subgraph "Component Definition"
        A["#[derive(Component, ConvertSaveload)]"]
        B["struct MyComp { entity: Entity }"]
    end
    
    subgraph "Generated Code"
        C["impl Component for MyComp"]
        D["impl ConvertSaveload<M> for MyComp"]
        E["struct MyCompSaveloadData<M>"]
    end
    
    subgraph "Save/Load System"
        F["SerializeComponents"]
        G["DeserializeComponents"]
        H["Marker/MarkerAllocator"]
    end
    
    A --> C
    A --> D
    A --> E
    D --> F
    D --> G
    H --> F
    H --> G
```

The generated `ConvertSaveload` implementation works with:

1. `SerializeComponents` - For serializing components with entity references
2. `DeserializeComponents` - For deserializing components with entity references
3. `Marker`/`MarkerAllocator` - For tracking entity mappings between sessions

Sources: [src/saveload/mod.rs:1-191](), [src/saveload/marker.rs:1-500]()

## Conclusion

The derive macros in Specs provide a convenient way to implement essential traits for ECS components. The `Component` macro simplifies component registration, while the `ConvertSaveload` macro automates the complex task of serializing and deserializing entity references. By leveraging these macros, you can reduce boilerplate code and focus on your game's logic.

---

# Page: Specialized Features

# Specialized Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- benches/storage_cmp.rs
- benches/storage_sparse.rs
- src/saveload/uuid.rs
- src/storage/drain.rs
- src/storage/entry.rs
- src/storage/restrict.rs

</details>



## Purpose and Scope

This document covers specialized features of the Specs ECS framework that provide fine-grained control over component access, conditional operations, and entity identification. These features address specific use cases beyond the core functionality, offering additional flexibility and safety in systems that require precise control over component manipulations.

For information about core systems such as World, Entity Management, and the basic Component System, see [Core Systems](#2).

## RestrictedStorage

RestrictedStorage provides controlled access to component data, allowing only reading and modifying components while preventing structural changes like insertion or removal. This ensures that component iteration remains safe and valid throughout operations.

### RestrictedStorage Flow Diagram

```mermaid
graph LR
    Storage["Storage"] -- "restrict()" --> ReadRS["RestrictedStorage<readonly>"]
    Storage -- "restrict_mut()" --> WriteRS["RestrictedStorage<mutable>"]
    ReadRS -- "get()" --> Component["Component"]
    WriteRS -- "get()" --> Component
    WriteRS -- "get_mut()" --> Component
    ReadRS -. "Cannot insert/remove" .-> Component
    WriteRS -. "Cannot insert/remove" .-> Component
```

Sources: [src/storage/restrict.rs:54-59](), [src/storage/restrict.rs:61-80](), [src/storage/restrict.rs:82-99]()

The primary advantage of RestrictedStorage is that it prevents the bitset (used for component iteration) from being invalidated during operations. This solves a common source of bugs in ECS systems where component insertion or removal during iteration can lead to unpredictable behavior.

RestrictedStorage offers three main patterns of access:

1. Immutable restriction (`restrict()`) - for thread-safe read-only access
2. Mutable restriction (`restrict_mut()`) - for exclusive mutable access
3. Shared mutable access in parallel contexts (via `SharedGetMutStorage` + `DistinctStorage`)

Example usage in a system:

```rust
// Example from restrict.rs documentation
struct RestrictedSystem;
impl<'a> System<'a> for RestrictedSystem {
    type SystemData = (Entities<'a>, WriteStorage<'a, SomeComp>);

    fn run(&mut self, (entities, mut some_comps): Self::SystemData) {
        // Join with restricted storage for safe iteration
        for (entity, mut comps) in (&entities, &mut some_comps.restrict_mut()).join() {
            // Check a condition before mutating
            if comps.get().0 < 5 {
                // Get a mutable reference
                let mut mutable = comps.get_mut();
                mutable.0 += 1;
            }
        }
    }
}
```

Sources: [src/storage/restrict.rs:24-53](), [src/storage/restrict.rs:424-584]()

## StorageEntry

StorageEntry provides an API for conditional component access, similar to HashMap's entry API. It allows checking if a component exists for an entity and either accessing it or inserting a new one.

### StorageEntry System Diagram

```mermaid
graph TD
    Storage["Storage"] -- "entry(entity)" --> StorageEntry["StorageEntry"]
    StorageEntry -- "Component exists" --> OccupiedEntry["OccupiedEntry"]
    StorageEntry -- "Component doesn't exist" --> VacantEntry["VacantEntry"]
    
    OccupiedEntry -- "get()" --> Component["Component Reference"]
    OccupiedEntry -- "get_mut()" --> MutComponent["Mutable Component"]
    OccupiedEntry -- "remove()" --> RemovedComponent["Removed Component"]
    OccupiedEntry -- "insert()" --> ReplacedComponent["Replaced Component"]
    
    VacantEntry -- "insert()" --> NewComponent["New Component"]
    
    StorageEntry -- "or_insert()" --> Component
    StorageEntry -- "or_insert_with()" --> Component
    StorageEntry -- "replace()" --> MaybeOldComponent["Maybe Old Component"]
```

Sources: [src/storage/entry.rs:7-56](), [src/storage/entry.rs:251-293]()

StorageEntry API allows for concise, conditional operations on components:

```rust
// Example from entry.rs documentation
if let Ok(entry) = storage.entry(entity) {
    // Insert a component only if it doesn't exist
    entry.or_insert(Comp { field: 55 });
}

// Or with a more complex pattern:
entry.or_insert_with(|| {
    // Only executed if component doesn't exist
    let value = expensive_computation();
    Comp { field: value }
});
```

The API also allows bulk operations on all entities through the `entries()` method:

```rust
// Efficiently process all components
let mut join = (counters.entries(), &marker).lend_join();
while let Some((mut counter, _)) = join.next() {
    let counter = counter.or_insert_with(Default::default);
    counter.increase();
    
    if counter.reached_limit() {
        counter.reset();
    }
}
```

Sources: [src/storage/entry.rs:57-129](), [src/storage/entry.rs:132-171]()

## Drain

Drain provides a mechanism for component removal during iteration. Unlike standard storage operations, Drain allows you to iterate over components while removing them from storage.

### Drain Operation Diagram

```mermaid
graph LR
    Storage["Storage"] -- "drain()" --> Drain["Drain"]
    Drain -- "join()" --> Iterator["Join Iterator"]
    Iterator -- "next()" --> Component["Component"]
    Component -. "Removed after yielding" .-> Storage
```

Sources: [src/storage/drain.rs:11-16](), [src/storage/drain.rs:19-45](), [src/storage/drain.rs:47-70]()

Drain is particularly useful for cleanup operations or when you need to process components before removing them. The component is removed from storage after it's yielded during iteration:

```rust
let mut comps = world.write_storage::<Comp>();
let entities = world.entities();

// Components are removed as they're iterated over
let mut iter = (comps.drain(), &entities).join();
while let Some((comp, entity)) = iter.next() {
    // Process component before it's removed
    process_component(comp);
    // After this, the component is removed from storage
}

// No components remain after drain().join()
assert_eq!((&comps).join().count(), 0);
```

Sources: [src/storage/drain.rs:72-111]()

## UuidMarker and Entity Identification

UuidMarker provides persistent identification for entities across sessions by associating each entity with a UUID, enabling consistent entity tracking even when entity IDs change due to serialization/deserialization.

### UuidMarker System Diagram

```mermaid
graph TD
    Entity["Entity"] -- "has" --> UuidMarker["UuidMarker Component"]
    UuidMarker -- "id()" --> Uuid["Uuid"]
    UuidMarkerAllocator["UuidMarkerAllocator"] -- "allocate(entity, id)" --> UuidMarker
    UuidMarkerAllocator -- "maintain()" --> Mapping["Entity-UUID Mapping"]
    Mapping -- "retrieve_entity_internal(uuid)" --> Entity
```

Sources: [src/saveload/uuid.rs:13-48](), [src/saveload/uuid.rs:50-94]()

UuidMarker is particularly valuable in save/load systems and networked environments where entity IDs might not be consistent across sessions:

```rust
// Create a marker allocator
let mut allocator = UuidMarkerAllocator::new();

// Allocate a UuidMarker for an entity (random UUID)
let marker = allocator.allocate(entity, None);
world.write_storage::<UuidMarker>().insert(entity, marker).unwrap();

// Or use a specific UUID (e.g., from a save file)
let specific_uuid = load_uuid_from_save();
let marker = allocator.allocate(entity, Some(specific_uuid));

// Later retrieve entity by UUID
let uuid = marker.uuid();
if let Some(entity) = allocator.retrieve_entity_internal(uuid) {
    // Use the entity, guaranteed to be the same logical entity
    // even if the internal ID changed
}
```

The allocator maintains a mapping between UUIDs and entities, which is updated through the `maintain()` method. This should be called regularly, especially after entity creation or component changes.

Sources: [src/saveload/uuid.rs:71-94]()

## Performance Considerations

Different specialized features have different performance characteristics. Understanding these is crucial for making the best use of them in your application.

### Storage Performance Comparison

```mermaid
graph TD
    subgraph "Access Speed"
        RestrictedStorage["RestrictedStorage"] --> Fast["Fast"]
        Drain["Drain"] --> Fast
        StorageEntry["StorageEntry"] --> Medium["Medium"]
    end
    
    subgraph "Memory Overhead"
        RestrictedStorage --> Low["Low"]
        StorageEntry --> Low
        Drain --> Medium["Medium"]
        UuidMarker["UuidMarker"] --> High["High"]
    end
    
    subgraph "Use Case Fit"
        RestrictedStorage --> SafeIteration["Safe Iteration"]
        StorageEntry --> ConditionalAccess["Conditional Access"]
        Drain --> BatchRemoval["Batch Removal"]
        UuidMarker --> PersistentIds["Persistent IDs"]
    end
```

Sources: [benches/storage_sparse.rs:1-174](), [benches/storage_cmp.rs:1-255]()

Performance considerations for each feature:

1. **RestrictedStorage**: Minimal overhead, designed for safe iteration with near-native performance
2. **StorageEntry**: Slight overhead for conditional checks, but provides cleaner code than manual if-else logic
3. **Drain**: Involves copying the bitset for safe iteration, which can be expensive for very large component sets
4. **UuidMarker**: Has memory overhead for UUID storage and lookup tables, but provides persistence guarantees

These features should be selected based on the specific requirements of your system, considering both functionality and performance characteristics.

## Usage Patterns

Each specialized feature is designed for specific usage patterns within the Specs ECS ecosystem:

| Feature | When to Use | When to Avoid |
|---------|-------------|---------------|
| RestrictedStorage | During component iteration where safety is critical | When you need to add/remove components |
| StorageEntry | For conditional component access or initialization | In tight loops where performance is critical |
| Drain | For batch component removal | When components need to be preserved |
| UuidMarker | For persistence across save/load or network | For short-lived entities or in memory-constrained environments |

Sources: All above-mentioned files

## Conclusion

The specialized features of Specs provide powerful tools for managing component access, conditional operations, and entity identification. By combining these features appropriately, you can create robust, efficient ECS systems that handle complex game and application logic while maintaining safety and performance.

For more advanced topics on component tracking and change detection, see [FlaggedStorage and Component Tracking](#3.4).

---

# Page: RestrictedStorage

# RestrictedStorage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- examples/track.rs
- src/storage/mod.rs
- src/storage/restrict.rs
- src/storage/storages.rs
- src/storage/tests.rs
- src/storage/track.rs

</details>



RestrictedStorage provides controlled access to component data without allowing modification of the underlying storage structure (the bitset that tracks which entities have components), preventing insertion or removal during iteration. This ensures that iteration operations remain valid throughout their execution.

## Purpose and Design

RestrictedStorage serves as a safety mechanism when working with components in the Specs ECS framework. It allows you to:

1. Safely access components during iteration without risking invalidating the iteration
2. Get and modify component data with guaranteed safety
3. Prevent accidental insertion or removal of components during iteration

When using regular storage access methods, it's possible to inadvertently modify the storage structure during iteration, which could lead to undefined behavior. RestrictedStorage prevents this by offering a restricted view that only allows getting and modifying component data.

### RestrictedStorage Architecture

```mermaid
classDiagram
    class Storage {
        +restrict() RestrictedStorage
        +restrict_mut() RestrictedStorage
    }
    
    class RestrictedStorage {
        -bitset: &BitSet
        -data: S
        -entities: &Fetch<EntitiesRes>
        +join() Iterator
    }

    class PairedStorageRead {
        +get() &Component
        +get_other(Entity) Option<&Component>
    }

    class PairedStorageWriteExclusive {
        +get() &Component
        +get_mut() AccessMutReturn
        +get_other(Entity) Option<&Component>
        +get_other_mut(Entity) Option<AccessMutReturn>
    }

    class PairedStorageWriteShared {
        +get() &Component
        +get_mut() AccessMutReturn
    }

    class Join {
        <<trait>>
    }

    Storage --> RestrictedStorage : creates
    RestrictedStorage ..> PairedStorageRead : yields via join
    RestrictedStorage ..> PairedStorageWriteExclusive : yields via lend_join
    RestrictedStorage ..> PairedStorageWriteShared : yields via join/par_join
    RestrictedStorage --> Join : implements
```

Sources: [src/storage/restrict.rs:1-62](), [src/storage/restrict.rs:423-637]()

## Creating Restricted Views

RestrictedStorage is never instantiated directly by users. Instead, it's created by calling methods on a storage object:

1. `storage.restrict()` - Creates an immutable restricted view
2. `storage.restrict_mut()` - Creates a mutable restricted view

```mermaid
sequenceDiagram
    participant System
    participant Storage as "Storage<Component>"
    participant Restricted as "RestrictedStorage"
    participant PStorage as "PairedStorage"
    
    System->>Storage: restrict_mut()
    Storage-->>Restricted: Create RestrictedStorage
    System->>Restricted: join()
    loop For each entity with component
        Restricted-->>PStorage: Create PairedStorage for entity
        System->>PStorage: get() / get_mut()
        PStorage-->>System: Component reference
    end
```

Sources: [src/storage/restrict.rs:61-99]()

## Access Patterns

RestrictedStorage introduces a paired access pattern through various `PairedStorage` types that provide controlled access to components. These are automatically created when joining on a RestrictedStorage.

### Types of Paired Storage

1. **PairedStorageRead**: Created when joining on `&storage.restrict()`
   - Provides immutable access via `get()`
   - Can check other entities with `get_other()`

2. **PairedStorageWriteExclusive**: Created when using `lend_join` on `&mut storage.restrict_mut()`
   - Provides mutable access via `get_mut()`
   - Can check/modify other entities with `get_other()` and `get_other_mut()`

3. **PairedStorageWriteShared**: Created when using `join` or `par_join` on `&mut storage.restrict_mut()`
   - Provides mutable access via `get_mut()`
   - Does not allow checking other entities

Sources: [src/storage/restrict.rs:423-637]()

## Usage Examples

A typical usage pattern involves:

1. Obtaining a restricted view of a storage
2. Joining with other components or entities
3. Using the paired storage to access component data

### Basic Read/Modify Example

```rust
// For each entity with the component
for (entity, mut comps) in (&entities, &mut some_comps.restrict_mut()).join() {
    // First get an immutable reference to check a condition
    if comps.get().value < 5 {
        // Then get a mutable reference to modify the component
        let mut mutable = comps.get_mut();
        mutable.value += 1;
    }
}
```

### Using Restricted Storage with Component Tracking

The track example demonstrates using RestrictedStorage with flagged storage to track component modifications:

```rust
// From examples/track.rs
for (entity, mut restricted) in (&entities, &mut tracked.restrict_mut()).join() {
    if entity.id() % 2 == 0 {
        let comp = restricted.get_mut();
        comp.0 += 1;
    }
}
```

Sources: [examples/track.rs:67-78](), [src/storage/restrict.rs:31-53]()

## Thread Safety and Parallel Execution

RestrictedStorage provides thread-safety guarantees for parallel execution through the `ParJoin` trait, but requires certain constraints:

### Safety Requirements

1. For immutable access (`&storage.restrict()`):
   - Component's storage must implement `Sync`

2. For mutable access (`&mut storage.restrict_mut()`):
   - Component's storage must implement `Sync`
   - Component's storage must implement `SharedGetMutStorage<T>`
   - Component's storage must implement `DistinctStorage`

The `DistinctStorage` trait is particularly important for parallel mutation - it guarantees that calling `shared_get_mut()` with distinct indices from multiple threads is safe.

```mermaid
graph TD
    subgraph "Thread Safety Requirements"
        RE["&RestrictedStorage"] -->|"ParJoin requires"| S["Storage: Sync"]
        REM["&mut RestrictedStorage"] -->|"ParJoin requires"| MGS["Storage: Sync + SharedGetMutStorage"]
        MGS --> DS["Storage: DistinctStorage"]
    end
    
    subgraph "Storage Types with DistinctStorage"
        DS --> VS["VecStorage"]
        DS --> HMS["HashMapStorage"]
        DS --> DVS["DenseVecStorage"]
        DS --> BTS["BTreeStorage"]
        DS --> NS["NullStorage"]
        DS --> DFVS["DefaultVecStorage"]
    end
```

Sources: [src/storage/restrict.rs:359-422](), [src/storage/storages.rs:75-79](), [src/storage/storages.rs:127-131](), [src/storage/storages.rs:295-299](), [src/storage/storages.rs:379-382](), [src/storage/storages.rs:645]()

## Benefits and Limitations

### Benefits

1. **Safety**: Prevents accidental modification of storage structure during iteration
2. **Performance**: Allows optimized access to components with pre-validated indices
3. **Flexibility**: Provides both read and write access in a controlled manner
4. **Parallel Execution**: Supports parallel iteration with appropriate safety guarantees

### Limitations

1. **No Insertion/Removal**: Cannot insert or remove components during iteration
2. **Temporary View**: RestrictedStorage has a lifetime tied to the original storage
3. **Thread Safety Constraints**: Parallel mutable access requires specific storage types

## Technical Details

### Join Implementation

RestrictedStorage implements several join traits:

1. `LendJoin` for both immutable and mutable restricted storage
2. `Join` for both immutable and mutable restricted storage
3. `ParJoin` for parallel execution (with appropriate constraints)

The implementation uses specialized mask and value types to ensure safe access to components.

Sources: [src/storage/restrict.rs:101-183](), [src/storage/restrict.rs:187-213](), [src/storage/restrict.rs:326-349](), [src/storage/restrict.rs:359-422]()

### SharedGetOnly Helper

A critical internal helper type is `SharedGetOnly`, which enables safe shared mutable access to components. It ensures that:

1. No aliasing references exist for a component
2. Multiple threads cannot mutate the same component simultaneously
3. Proper Send/Sync bounds are applied for thread safety

Sources: [src/storage/restrict.rs:215-321]()

### Implementation and Safety Notes

RestrictedStorage makes extensive use of unsafe code with careful safety guarantees to enable its functionality. Key safety features include:

1. Proper lifetime bounds to prevent dangling references
2. Controlled access patterns via the paired storage types
3. Safety requirements for parallel execution
4. Protection against aliasing references to the same component

The implementation includes several safety-critical SAFETY comments explaining the reasoning behind unsafe code blocks.

Sources: [src/storage/restrict.rs:104-183](), [src/storage/restrict.rs:216-320]()

## Related Pages

- For more information about component storage types, see [Storage System](#2.3)
- For details about joins and component iteration, see [Join System](#3.1)
- For information about tracking component changes, see [FlaggedStorage and Component Tracking](#3.4)

---

# Page: StorageEntry and Drain

# StorageEntry and Drain

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- examples/basic.rs
- examples/full.rs
- src/storage/drain.rs
- src/storage/entry.rs
- src/storage/mod.rs
- src/storage/storages.rs
- tests/tests.rs

</details>



This page documents two specialized features in the Specs ECS framework: StorageEntry and Drain. These features provide advanced mechanisms for conditional component access and component removal, respectively. For information about basic storage types and their implementations, see [Storage System](#2.3).

## StorageEntry API Overview

The StorageEntry API provides a way to conditionally access and modify components associated with entities, similar to the entry API in Rust's standard collections. This enables efficient operations like inserting a component only if it doesn't already exist or updating an existing component.

```mermaid
classDiagram
    class StorageEntry["StorageEntry~'a, 'b, T, D~"] {
        <<enum>>
        +replace(T) Option~T~
        +or_insert(T) AccessMutReturn~'a, T~
        +or_insert_with(FnOnce() -> T) AccessMutReturn~'a, T~
    }
    
    class OccupiedEntry["OccupiedEntry~'a, 'b, T, D~"] {
        -id: Index
        -storage: &'a mut Storage~'b, T, D~
        +get() &T
        +get_mut() AccessMutReturn~'_, T~
        +into_mut() AccessMutReturn~'a, T~
        +insert(T) T
        +remove() T
    }
    
    class VacantEntry["VacantEntry~'a, 'b, T, D~"] {
        -id: Index
        -storage: &'a mut Storage~'b, T, D~
        +insert(T) AccessMutReturn~'a, T~
    }
    
    StorageEntry <|-- OccupiedEntry : "Occupied variant"
    StorageEntry <|-- VacantEntry : "Vacant variant"
```

Sources: [src/storage/entry.rs:251-294](), [src/storage/entry.rs:174-222](), [src/storage/entry.rs:226-247]()

### Creating Entries

The entry API is accessed through the `entry` method on a `Storage` object, which returns a `StorageEntry` for a specific entity. This entry can be either `Occupied` if the entity has the component, or `Vacant` if it doesn't.

```mermaid
sequenceDiagram
    participant Client
    participant Storage["Storage~'e, T, D~"]
    participant Entity
    participant StorageEntry["StorageEntry~'a, 'b, T, D~"]
    
    Client->>Storage: entry(entity)
    Storage->>Entity: is_alive(entity)
    Entity-->>Storage: true/false
    
    alt Entity is alive
        Storage->>Storage: entry_inner(entity.id())
        
        alt Entity has component
            Storage-->>StorageEntry: StorageEntry::Occupied(...)
        else Entity doesn't have component
            Storage-->>StorageEntry: StorageEntry::Vacant(...)
        end
        
        StorageEntry-->>Client: Ok(StorageEntry)
    else Entity is not alive
        Storage-->>Client: Err(WrongGeneration)
    end
```

Sources: [src/storage/entry.rs:37-55](), [src/storage/entry.rs:123-129]()

### Working with StorageEntry

The `StorageEntry` enum provides methods for working with components conditionally, allowing for a more declarative style of component management:

| Method | Description |
|--------|-------------|
| `replace(component)` | Inserts a component and returns the old one if it existed |
| `or_insert(component)` | Inserts a component if it doesn't exist, returns mutable reference |
| `or_insert_with(fn)` | Like `or_insert` but computes the component lazily |

Sources: [src/storage/entry.rs:258-293]()

When a `StorageEntry` is `Occupied`, you can:
- Get a reference to the component with `get()`
- Get a mutable reference with `get_mut()`
- Replace the component with `insert()`
- Remove the component with `remove()`

When a `StorageEntry` is `Vacant`, you can:
- Insert a new component with `insert()`

Sources: [src/storage/entry.rs:179-221](), [src/storage/entry.rs:231-246]()

### The Entries Iterator

For bulk operations, the `entries()` method on `Storage` returns an `Entries` structure that implements `LendJoin`, allowing iteration over all potential entities with conditional access to their components:

```mermaid
flowchart TD
    A["Storage.entries()"] --> B["Entries"]
    B -->|"LendJoin"| C["for each entity ID"]
    C --> D["entry_inner(id)"]
    D -->|"Has component"| E["StorageEntry::Occupied"]
    D -->|"No component"| F["StorageEntry::Vacant"]
```

Sources: [src/storage/entry.rs:116-118](), [src/storage/entry.rs:136-171]()

Note that `Entries` implements `LendJoin` which iterates over all possible entity indices. To avoid iterating over the entire index space, it should be joined with `EntitiesRes` or another joined component to limit the iteration to valid entities.

## Drain API

The Drain API provides a mechanism to remove components while iterating over them. It returns the removed components as part of the iteration, making it ideal for bulk component removal or transfer operations.

```mermaid
classDiagram
    class Drain["Drain~'a, T: Component~"] {
        -data: &'a mut MaskedStorage~T~
    }
    
    class Join {
        <<trait>>
        +type Mask
        +type Type
        +type Value
        +open() -> (Mask, Value)
        +get() -> Type
    }
    
    class LendJoin {
        <<trait>>
        +type Mask
        +type Type~'next~
        +type Value
        +open() -> (Mask, Value)
        +get() -> Type~'next~
    }
    
    Drain ..|> Join
    Drain ..|> LendJoin
```

Sources: [src/storage/drain.rs:13-16](), [src/storage/drain.rs:21-42](), [src/storage/drain.rs:49-70]()

### Using Drain for Component Removal

The `drain()` method on a `Storage` object creates a `Drain` structure which can be joined with other joinable structures. During iteration, components are removed from the storage and returned to the caller:

```mermaid
sequenceDiagram
    participant Client
    participant Storage["Storage~'e, T, D~"]
    participant Drain["Drain~'a, T~"]
    participant Join
    
    Client->>Storage: drain()
    Storage-->>Drain: Drain { data: &mut self.data }
    Client->>Join: (drain, other_storages).join()
    
    loop For each matching entity
        Join->>Drain: get(id)
        Drain->>Storage: remove(id)
        Storage-->>Drain: component
        Drain-->>Join: component
        Join-->>Client: (component, ...)
    end
```

Sources: [src/storage/drain.rs:39-41](), [src/storage/drain.rs:67-69](), [src/storage/mod.rs:449-453]()

## Use Cases and Examples

### Conditional Component Access with StorageEntry

The entry API is particularly useful for operations that depend on whether a component exists for an entity:

#### Example: Updating a Counter Component

```rust
// Check if entity has counter component
if let Ok(entry) = counters.entry(entity) {
    // Insert default if not present, then update
    let counter = entry.or_insert_with(Default::default);
    counter.increase();
    
    if counter.reached_limit() {
        counter.reset();
        // Do something else...
    }
}
```

This pattern is more concise and efficient than separately checking for existence, retrieving, and potentially inserting a component.

Sources: [src/storage/entry.rs:37-36](), [src/storage/entry.rs:274-293]()

### Bulk Component Removal with Drain

The drain API is useful for operations where you need to process and remove components in a single pass:

#### Example: Removing and Processing Components

```rust
let mut removed_comps = Vec::new();

// Join entities with the drain of components to remove them all
for (comp, entity) in (&mut comps.drain(), &entities).join() {
    // Process the removed component
    removed_comps.push((entity, comp));
}

// All components have been removed from storage
assert_eq!((&comps).join().count(), 0);
```

This is more efficient than manually removing components after iteration, as it avoids the need to store entity IDs and perform a second pass.

Sources: [src/storage/drain.rs:72-111]()

## Implementation Details

### StorageEntry Implementation

The `StorageEntry` enum leverages Rust's pattern matching to provide a clean API for conditional component access. Internally, it relies on the `MaskedStorage` bitset to determine if a component exists for an entity.

When inserting through a `VacantEntry`, it uses the `not_present_insert` method on `Storage` which is optimized for this specific case and handles the necessary mask updates.

Sources: [src/storage/entry.rs:237-246](), [src/storage/mod.rs:404-431]()

### Drain Implementation

The `Drain` struct implements both `Join` and `LendJoin` traits to make it compatible with the join system. During iteration, it calls `remove` on the underlying `MaskedStorage`, which updates the storage's mask to track the removal of components.

A notable implementation detail is that `Drain` clones the storage's mask during the `open` operation to ensure consistent iteration, as the mask is modified during component removal.

Sources: [src/storage/drain.rs:29-37](), [src/storage/drain.rs:57-65]()

In summary, StorageEntry and Drain provide specialized tools for efficient component management in the Specs ECS framework, enabling more complex patterns of component access and removal than the basic storage operations.

---

# Page: UuidMarker and Entity Identification

# UuidMarker and Entity Identification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- benches/storage_cmp.rs
- benches/storage_sparse.rs
- docs/tutorials/src/13_saveload.md
- docs/tutorials/src/14_troubleshooting.md
- docs/tutorials/src/SUMMARY.md
- examples/saveload.rs
- src/saveload/marker.rs
- src/saveload/mod.rs
- src/saveload/tests.rs
- src/saveload/uuid.rs
- tests/saveload.rs

</details>



This page documents the `UuidMarker` component and `UuidMarkerAllocator` system, which provide persistent entity identification using Universally Unique Identifiers (UUIDs). This system is part of the saveload mechanism in Specs, enabling robust tracking of entities across game sessions, save files, or networked instances.

For information about the general save/load system and other marker implementations, see [Save/Load System](#3.2).

## Purpose and Integration

The `UuidMarker` system provides a way to give entities persistent identifiers that remain consistent across application restarts or between different application instances. Unlike `SimpleMarker`, which uses sequential numeric IDs local to a single session, `UuidMarker` uses globally unique UUIDs that are extremely unlikely to collide, making it suitable for networked games or applications requiring persistent entity identification.

UUID Markers Diagram:
```mermaid
graph TD
    World["World"] --> UuidM["UuidMarker Component"]
    World --> UuidA["UuidMarkerAllocator Resource"]
    UuidA --> HashMap["UUID to Entity Mapping"]
    
    Entity["Entity"] --> UuidM
    
    UuidM --> SerializeSystem["Serialization System"]
    UuidM --> DeserializeSystem["Deserialization System"]
    
    SerializeSystem --> SaveFile["Save File/Network Data"]
    SaveFile --> DeserializeSystem
```

Sources: [src/saveload/uuid.rs:15-17](), [src/saveload/uuid.rs:51-55](), [src/saveload/mod.rs:38-41]()

## UuidMarker Component

The `UuidMarker` is a component that stores a UUID for an entity. It implements the `Marker` trait, which is used by the saveload system to track entities across serialization boundaries.

UuidMarker Component Structure:
```mermaid
classDiagram
    class UuidMarker {
        "uuid: Uuid"
        "new(uuid: Uuid) -> UuidMarker"
        "new_random() -> UuidMarker"
        "uuid() -> Uuid"
    }
    
    class Marker {
        <<trait>>
        "type Identifier"
        "type Allocator"
        "id() -> Identifier"
        "update(Self)"
    }
    
    class Component {
        <<trait>>
        "type Storage"
    }
    
    UuidMarker ..|> Marker : "implements"
    UuidMarker ..|> Component : "implements"
```

The `UuidMarker` component provides these methods:

1. `new(uuid: Uuid)` - Creates a new marker with a specific UUID
2. `new_random()` - Creates a new marker with a random UUID (using the UUID v4 algorithm)
3. `uuid()` - Returns the UUID stored in the marker

Implementation details:
- Storage type: `VecStorage<UuidMarker>`
- Marker allocator: `UuidMarkerAllocator`
- Identifier type: `Uuid`

Sources: [src/saveload/uuid.rs:14-47](), [src/saveload/marker.rs:241-295]()

## UuidMarkerAllocator

The `UuidMarkerAllocator` is a resource that manages the allocation of UUIDs to entities and maintains mappings between UUIDs and entities. It implements the `MarkerAllocator` trait for `UuidMarker`.

UuidMarkerAllocator Structure:
```mermaid
classDiagram
    class UuidMarkerAllocator {
        "mapping: HashMap<Uuid, Entity>"
        "new() -> UuidMarkerAllocator"
        "allocate(entity: Entity, id: Option<Uuid>) -> UuidMarker"
        "retrieve_entity_internal(id: Uuid) -> Option<Entity>"
        "maintain(entities, storage)"
    }
    
    class MarkerAllocator {
        <<trait>>
        "allocate(Entity, Option<M::Identifier>) -> M"
        "retrieve_entity_internal(M::Identifier) -> Option<Entity>"
        "retrieve_entity(M, storage, entities) -> Entity"
        "mark(Entity, storage) -> Option<(&M, bool)>"
        "maintain(entities, storage)"
    }
    
    UuidMarkerAllocator ..|> MarkerAllocator : "implements for UuidMarker"
```

Key functionality:

1. **Allocate UUIDs**: Assigns a UUID to an entity, either using a provided ID or generating a random one
2. **Entity Retrieval**: Looks up an entity by its UUID
3. **Mapping Maintenance**: Updates the internal UUID-to-Entity mapping

Sources: [src/saveload/uuid.rs:51-94](), [src/saveload/marker.rs:302-367]()

## Entity Identification Flow

The typical workflow for using `UuidMarker` for entity identification follows this pattern:

Entity Marking and Identification Flow:
```mermaid
sequenceDiagram
    participant App as "Application"
    participant World as "World"
    participant Builder as "EntityBuilder"
    participant UMA as "UuidMarkerAllocator"
    participant Entity as "Entity"
    
    App->>World: register::<UuidMarker>()
    App->>World: insert(UuidMarkerAllocator::new())
    
    App->>World: create_entity()
    World->>Builder: EntityBuilder
    App->>Builder: marked::<UuidMarker>()
    Builder->>UMA: mark(entity, storage)
    UMA->>UMA: allocate(entity, None)
    UMA->>Entity: attach UuidMarker
    
    Note over Entity: Later, during serialization
    App->>World: SerializeComponents::<Error, UuidMarker>::serialize(...)
    
    Note over Entity: Later, during deserialization
    App->>World: DeserializeComponents::<Error, UuidMarker>::deserialize(...)
    World->>UMA: retrieve_entity(marker, storage, entities)
```

This flow enables entities to maintain their identity across save/load cycles or network synchronization.

Sources: [src/saveload/uuid.rs:71-81](), [src/saveload/marker.rs:346-363](), [tests/saveload.rs:122]()

## Comparison with SimpleMarker

The Specs saveload system provides two marker implementations:

| Feature | UuidMarker | SimpleMarker |
|---------|------------|--------------|
| ID Type | Uuid (128-bit) | u64 (64-bit) |
| ID Generation | Random or specified | Sequential |
| ID Collision Probability | Extremely low (even across systems) | None within a single session, but potential collisions across systems |
| ID Persistence | Globally unique | Local to the session |
| Use Case | Cross-session persistence, networking | Simple save/load within a session |
| Storage Overhead | Higher (128-bit IDs) | Lower (64-bit IDs) |
| Feature Flag Required | Yes (`uuid_entity`) | No |

Marker Systems Comparison:
```mermaid
classDiagram
    class Marker {
        <<trait>>
        "type Identifier"
        "type Allocator"
        "id() -> Identifier"
        "update(Self)"
    }
    
    class UuidMarker {
        "uuid: Uuid"
        "uuid() -> Uuid"
    }
    
    class SimpleMarker {
        "id: u64"
        "phantom: PhantomData<T>"
    }
    
    class UuidMarkerAllocator {
        "mapping: HashMap<Uuid, Entity>"
    }
    
    class SimpleMarkerAllocator {
        "index: u64"
        "mapping: HashMap<u64, Entity>"
    }
    
    UuidMarker ..|> Marker : "implements"
    SimpleMarker ..|> Marker : "implements"
    UuidMarkerAllocator ..|> MarkerAllocator : "implements for UuidMarker"
    SimpleMarkerAllocator ..|> MarkerAllocator : "implements for SimpleMarker"
```

Sources: [src/saveload/uuid.rs:14-17](), [src/saveload/marker.rs:371-373](), [tests/saveload.rs:15-122]()

## Usage Example

To use the `UuidMarker` system, you need to:

1. Enable the `uuid_entity` feature in your `Cargo.toml`
2. Register the `UuidMarker` component in your `World`
3. Insert the `UuidMarkerAllocator` resource
4. Mark entities that need persistent identification

Lifecycle of an entity with UuidMarker:

1. **Creation and Marking**: An entity is created and marked with `UuidMarker`
2. **Serialization**: The entity and its components are serialized, using the UUID for identification
3. **Deserialization**: When deserializing, the system looks up entities by their UUIDs
4. **Reconnection**: If an entity with the same UUID exists, components are updated; otherwise, a new entity is created

Sources: [tests/saveload.rs:116-122](), [src/saveload/tests.rs:31-35]()

## Implementation Details and Considerations

1. **Feature Flag**: `UuidMarker` is only available when the `uuid_entity` feature is enabled in your `Cargo.toml`:
   ```toml
   specs = { version = "0.16", features = ["uuid_entity"] }
   ```

2. **UUID Generation**: By default, `UuidMarker::new_random()` uses UUID v4 (random) generation, which provides a good balance of uniqueness and simplicity.

3. **Maintenance**: The `maintain` method of `UuidMarkerAllocator` updates the internal UUID-to-Entity mapping by joining entities with their markers. This should be called after entity creation or deletion to ensure the mapping stays current.

4. **Serialization Format**: When serializing UUIDs, ensure your serialization format can correctly handle them. Most formats like RON, JSON, and CBOR support UUIDs natively or through extensions.

5. **Performance**: UUID comparison is slower than integer comparison, but this is usually negligible compared to other operations in a game loop. The mapping uses a `HashMap` for efficient lookups.

Sources: [src/saveload/uuid.rs:87-93](), [src/saveload/mod.rs:41]()

---

# Page: Development and Contribution

# Development and Contribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/ci.yml
- .github/workflows/website.yml
- CHANGELOG.md
- README.md
- deny.toml

</details>



This document provides comprehensive guidelines for developers who want to contribute to the Specs ECS framework. It covers the development workflow, testing infrastructure, CI/CD configuration, documentation practices, and dependency management. For information about specific features or systems within Specs, please refer to the respective wiki pages in the [Core Systems](#2) or [Advanced Features](#3) sections.

## Setting Up Your Development Environment

Before contributing to Specs, you need to set up your development environment. Specs requires Rust 1.70.0 or higher as its minimum supported Rust version (MSRV).

```mermaid
flowchart TD
    A["1. Fork Repository"] --> B["2. Clone Repository"]
    B --> C["3. Install Rust Toolchain (1.70.0+)"]
    C --> D["4. Install Development Tools"]
    D --> E["5. Run Tests"]
    E --> F["6. Make Changes"]
    F --> G["7. Submit PR"]
    
    D --> D1["cargo-hack"]
    D --> D2["mdbook (for documentation)"]
    D --> D3["cargo-deny (for dependency checks)"]
```

Sources: [README.md:34-34](), [.github/workflows/ci.yml:28-28]()

### Installation Steps

1. Fork the Specs repository at https://github.com/amethyst/specs
2. Clone your fork to your local machine
3. Ensure you have Rust 1.70.0 or higher installed
4. Install development tools (optional but recommended):
   - `cargo-hack` for testing multiple feature combinations
   - `mdbook` for documentation development
   - `cargo-deny` for dependency checking

## Contribution Guidelines

Specs welcomes contributions from developers of all experience levels. The project follows these basic guidelines:

- New contributors can look for issues labeled "easy" or "good first issue" to get started
- All contributions are assumed to be dual-licensed under Apache-2.0/MIT
- Follow the Rust formatting standards and use `cargo fmt` before submitting PRs
- Add tests for new functionality

Sources: [README.md:122-126]()

## Testing Infrastructure

Specs has a comprehensive testing infrastructure to ensure code quality and prevent regressions.

```mermaid
flowchart LR
    subgraph "Testing Process"
        A["Unit Tests"] --> B["Feature Combination Tests"]
        B --> C["Miri Tests (Advanced)"]
    end
    
    subgraph "Testing Commands"
        D["cargo test"]
        E["cargo hack test --workspace \n--each-feature"]
        F["./miri.sh"]
    end
    
    A --- D
    B --- E
    C --- F
```

Sources: [.github/workflows/ci.yml:58-64](), [.github/workflows/ci.yml:81-94]()

### Running Tests

To run the basic test suite:

```
cargo test
```

To test all feature combinations:

```
cargo hack test --workspace --each-feature
```

For advanced memory safety checks, you can use Miri (requires nightly Rust):

```
rustup toolchain install nightly --component miri
rustup override set nightly
cargo miri setup
./miri.sh
```

The CI system automatically runs tests on multiple platforms (Linux, macOS, Windows) and multiple Rust toolchains (stable, beta, nightly, and MSRV 1.70.0).

## CI/CD Configuration

Specs uses GitHub Actions for continuous integration and deployment of documentation.

```mermaid
graph TD
    subgraph "Continuous Integration"
        A["Push to Repository"] --> B["Trigger CI Workflow"]
        B --> C["Run on Multiple OS/Toolchains"]
        C --> D["Format Check"]
        C --> E["Feature Combination Tests"]
        C --> F["Miri Tests"]
    end
    
    subgraph "Documentation Deployment"
        G["Push to Master Branch"] --> H["Build Documentation"]
        H --> I["Build Tutorial Book"]
        H --> J["Generate API Docs"]
        H --> K["Build Website"]
        I --> L["Deploy to GitHub Pages"]
        J --> L
        K --> L
    end
```

Sources: [.github/workflows/ci.yml:1-94](), [.github/workflows/website.yml:1-120]()

### CI Workflow

The CI workflow is triggered on:
- Pushes to `main`, `master`, `staging`, and `trying` branches
- Pull requests to any branch

The CI process:
1. Runs tests on multiple operating systems (Linux, macOS, Windows)
2. Tests against multiple Rust toolchains (stable, beta, nightly, and 1.70.0)
3. Performs code formatting checks using `rustfmt`
4. Runs tests with all feature combinations using `cargo-hack`
5. Performs memory safety checks with Miri

### Documentation Workflow

The documentation workflow:
1. Builds the tutorial book with `mdbook`
2. Generates API documentation with `cargo doc`
3. Builds the website with Zola
4. Deploys the compiled documentation to GitHub Pages

## Documentation Guidelines

Good documentation is crucial for the Specs project. There are three main types of documentation:

```mermaid
graph TD
    A["Specs Documentation"] --> B["API Documentation"]
    A --> C["Tutorial Book"]
    A --> D["Website"]
    
    B --> B1["Inline Code Comments"]
    B --> B2["Module-level Documentation"]
    C --> C1["Getting Started Guide"]
    C --> C2["Advanced Tutorials"]
    D --> D1["Landing Page"]
    D --> D2["Reference Materials"]
```

Sources: [.github/workflows/website.yml:16-85]()

### API Documentation

- Use doc comments `///` for functions, structs, and modules
- Include examples where appropriate
- Document all public APIs
- Build with `cargo doc --all --features "parallel serde derive uuid_entity storage-event-control"`

### Tutorial Book

The tutorial book is written in Markdown and built with `mdbook`. It's located in the `docs/tutorials` directory.

### Building Documentation Locally

To build the documentation locally:

1. API documentation:
   ```
   cargo doc --all --features "parallel serde derive uuid_entity storage-event-control"
   ```

2. Tutorial book:
   ```
   cd docs/tutorials
   mdbook build
   ```

3. Website:
   ```
   cd docs/website
   zola build
   ```

## Dependency Management and Licensing

Specs uses `cargo-deny` to manage dependencies and ensure license compliance.

```mermaid
flowchart LR
    A["New Dependency"] --> B["License Check"]
    B --> C{"License Allowed?"}
    C -- "Yes" --> D["Version Check"]
    C -- "No" --> E["Reject Dependency"]
    D --> F{"Multiple Versions?"}
    F -- "Yes" --> G["Flag for Review"]
    F -- "No" --> H["Accept Dependency"]
```

Sources: [deny.toml:1-34]()

### Allowed Licenses

Specs only accepts dependencies with the following licenses:
- MIT
- Apache-2.0
- Unlicense
- BSD-3-Clause

Copyleft licenses are explicitly denied.

### Dependency Guidelines

When adding new dependencies:
- Avoid multiple versions of the same dependency
- Do not use wildcard version specifications
- Only use dependencies from known registries or Git repositories
- Be aware of security advisories for dependencies

## Release Process

The release process for Specs is documented in the changelog. Each release includes:

```mermaid
graph TD
    A["Prepare Release"] --> B["Update Version Number"]
    B --> C["Update CHANGELOG.md"]
    C --> D["Run Final Tests"]
    D --> E["Create Release Tag"]
    E --> F["Publish to crates.io"]
```

Sources: [CHANGELOG.md:1-155]()

### Changelog Format

The changelog follows a standard format with:
- Version number and release date
- List of changes with links to relevant PRs
- Breaking changes explicitly marked
- Changes to MSRV noted when applicable

Recent releases include:
- 0.20.0 (2023-09-24): MSRV update to 1.70.0, refactor of `Join` and related traits
- 0.19.0 (2023-06-10): MSRV update to 1.65.0, bug fixes in entity deletion
- 0.18.0 (2022-07-02): MSRV update to 1.56.1

## Contributing to Specific Components

Below is a table of the main components in Specs and how to contribute to each:

| Component | Description | Development Focus | Files |
|-----------|-------------|------------------|-------|
| Core ECS | Entity, Component, System traits | Performance, safety | `src/world/`, `src/storage/` |
| Storage System | Component storage implementations | Memory efficiency, access patterns | `src/storage/` |
| Dispatcher | System execution and parallelism | Dependency resolution, execution order | `src/dispatcher/` |
| Join System | Entity iteration and filtering | Performance, ergonomics | `src/join/` |
| Save/Load | Serialization and deserialization | Data preservation, backwards compatibility | `src/saveload/` |

When contributing to these components, consider:
1. The impact on existing code and backward compatibility
2. Performance implications, especially for hot paths
3. Thread safety when using parallel features
4. Proper documentation for new functionality

Sources: Based on system overviews in the provided repository description

## Getting Help

If you need help while contributing to Specs, you can:
- Join the [Specs Gitter channel](https://gitter.im/slide-rs/specs)
- Open an issue on GitHub for technical questions
- Ask questions in pull requests

Sources: [README.md:10-14]()

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .config/nextest.toml
- examples/basic.rs
- examples/full.rs
- examples/track.rs
- miri.sh
- src/storage/tests.rs
- src/storage/track.rs
- tests/no_parallel.rs
- tests/tests.rs

</details>



This document provides a comprehensive overview of testing approaches and patterns used in the Specs Entity Component System (ECS) framework. It covers testing components, systems, entity management, and advanced testing techniques to ensure the reliability of Specs-based applications.

## Introduction to Testing in Specs

Specs uses Rust's built-in testing framework for unit and integration testing. Tests are organized into multiple categories to ensure proper coverage of components, storages, systems, and entity operations.

The testing infrastructure is designed to verify:
- Component registration and storage behaviors
- System execution and data access patterns
- Entity creation, modification, and deletion operations
- Parallel execution and race condition prevention
- Edge cases and error handling

Sources: [tests/tests.rs:1-32](). [src/storage/tests.rs:1-18]().

## Setting Up Test Environments

Most tests in Specs follow a common pattern for setting up test environments:

```mermaid
flowchart TD
    A["Create World"] --> B["Register Components"]
    B --> C["Create Entities with Components"]
    C --> D1["Test Component Operations"]
    C --> D2["Test System Operations"]
    C --> D3["Test Entity Operations"]
```

### Creating Test Worlds

The simplest way to create a test environment is:

```rust
// Create a new world
let mut world = World::new();

// Register components
world.register::<ComponentA>();
world.register::<ComponentB>();

// Create entities with components
world.create_entity()
    .with(ComponentA(...))
    .with(ComponentB(...))
    .build();
```

Many tests in Specs use helper functions like `create_world()` to set up standard test environments:

```rust
fn create_world() -> World {
    let mut w = World::new();
    w.register::<CompInt>();
    w.register::<CompBool>();
    w
}
```

Sources: [tests/tests.rs:24-31](). [src/storage/tests.rs:11-18]().

## Testing Components and Storages

### Component Storage Tests

Specs implements extensive tests for various storage types:

```mermaid
classDiagram
    class "StorageTest" {
        test_add()
        test_sub()
        test_get_mut()
        test_get_mut_or_default()
        test_add_gen()
        test_sub_gen()
        test_clear()
        test_anti()
        test_slice_access()
    }
    
    "StorageTest" --> "VecStorage"
    "StorageTest" --> "HashMapStorage"
    "StorageTest" --> "DefaultVecStorage"
    "StorageTest" --> "BTreeStorage"
    "StorageTest" --> "NullStorage"
    "StorageTest" --> "FlaggedStorage"
```

Storage tests typically verify:
1. Component insertion
2. Component removal
3. Component access and modification
4. Generation handling
5. Default value behavior
6. Storage-specific optimizations

Test components are usually simple structs that hold a value and implement the `Component` trait with a specific storage type:

```rust
#[derive(PartialEq, Eq, Debug, Default)]
struct Cvec(u32);

impl Component for Cvec {
    type Storage = VecStorage<Self>;
}
```

Sources: [src/storage/tests.rs:132-246](). [src/storage/tests.rs:484-519]().

### Testing Different Storage Types

When testing components with different storage types, common test functions are used with different component types. The pattern looks like:

```rust
fn test_add<T: Component + From<u32> + Debug + Eq>()
where
    T::Storage: Default,
{
    let mut w = World::new();
    let mut s: Storage<T, _> = create(&mut w);
    
    // Test insertion
    for i in 0..ITERATIONS {
        s.insert(Entity::new(i, Generation::new(1)), (i + 2718).into()).unwrap();
    }
    
    // Verify insertion
    for i in 0..ITERATIONS {
        assert_eq!(
            s.get(Entity::new(i, Generation::new(1))).unwrap(),
            &(i + 2718).into()
        );
    }
}
```

These generic test functions are then called with specific component types to test each storage implementation:

```rust
#[test]
fn vec_test_add() {
    test_add::<Cvec>();
}

#[test]
fn hash_test_add() {
    test_add::<Cmap>();
}
```

Sources: [src/storage/tests.rs:248-267](). [src/storage/tests.rs:484-635]().

## Testing Systems

### System Behavior Tests

Systems are tested by creating temporary implementations and verifying their behavior when run through a dispatcher:

```mermaid
flowchart TD
    A["Create Test World"] --> B["Create Test System"]
    B --> C["Create Dispatcher"]
    C --> D["Setup Test Data"]
    D --> E["Run Dispatcher"]
    E --> F["Verify Results"]
```

A typical system test includes:

1. Creating a test-specific system
2. Setting up a world with test data
3. Running the system through a dispatcher
4. Verifying the expected changes to components

Example:

```rust
#[test]
fn join_two_components() {
    // Setup world and components
    let mut world = create_world();
    world.create_entity().with(CompInt(1)).with(CompBool(false)).build();
    world.create_entity().with(CompInt(2)).with(CompBool(true)).build();
    world.create_entity().with(CompInt(3)).build();

    // Define test system
    struct Iter;
    impl<'a> System<'a> for Iter {
        type SystemData = (ReadStorage<'a, CompInt>, ReadStorage<'a, CompBool>);

        fn run(&mut self, (int, boolean): Self::SystemData) {
            // System logic and assertions
            // ...
        }
    }
    
    // Run and test
    let mut dispatcher = DispatcherBuilder::new().with(Iter, "iter", &[]).build();
    dispatcher.dispatch(&mut world);
}
```

Sources: [tests/tests.rs:321-365](). [tests/tests.rs:368-428]().

### Testing System Panics

The framework includes tests to ensure system panics are handled properly:

```rust
#[should_panic]
#[test]
fn task_panics() {
    struct Sys;

    impl<'a> System<'a> for Sys {
        type SystemData = ();

        fn run(&mut self, _: ()) {
            panic!()
        }
    }

    let mut world = create_world();
    world.create_entity().with(CompInt(7)).with(CompBool(false)).build();

    DispatcherBuilder::new().with(Sys, "s", &[]).build().dispatch(&mut world);
}
```

Sources: [tests/tests.rs:33-57]().

### Testing Parallel Execution

Specs includes specialized tests for parallel execution when the `parallel` feature is enabled:

```rust
#[test]
#[cfg(feature = "parallel")]
fn par_join_two_components() {
    // Set up shared state for verification
    let first = AtomicBool::new(false);
    let second = AtomicBool::new(false);
    let error = Mutex::new(None);
    
    // Define system that uses parallel join
    struct Iter<'a>(&'a AtomicBool, &'a AtomicBool, &'a Mutex<Option<(i8, bool)>>);
    impl<'a, 'b> System<'a> for Iter<'b> {
        type SystemData = (ReadStorage<'a, CompInt>, ReadStorage<'a, CompBool>);

        fn run(&mut self, (int, boolean): Self::SystemData) {
            use rayon::iter::ParallelIterator;
            // Test parallel join
            (&int, &boolean).par_join().for_each(|...| { /*...*/ });
        }
    }
    
    // Run and test
    let mut dispatcher = DispatcherBuilder::new()
        .with(Iter(&first, &second, &error), "iter", &[])
        .build();
    dispatcher.dispatch(&mut world);
    
    // Verify results
    assert_eq!(*error.lock().unwrap(), None, "Entity shouldn't be in the join");
    assert!(first.load(Ordering::SeqCst), "Expected entity state");
    assert!(second.load(Ordering::SeqCst), "Expected entity state");
}
```

Sources: [tests/tests.rs:368-428](). [tests/tests.rs:431-503]().

## Testing Entity Management

Specs has extensive tests for entity lifecycle management:

```mermaid
flowchart TD
    subgraph "Entity Lifecycle Tests"
        A["Creation Tests"] --> B["Modification Tests"]
        B --> C["Deletion Tests"]
        C --> D["Generation Tests"]
    end
    
    subgraph "Entity Operations"
        E["Dynamic Creation"] --> F["Access Tests"]
        F --> G["Dynamic Deletion"]
        G --> H["Entity Reuse Tests"]
    end
```

### Testing Entity Creation and Deletion

```rust
#[test]
fn dynamic_create() {
    struct Sys;
    impl<'a> System<'a> for Sys {
        type SystemData = Entities<'a>;
        fn run(&mut self, entities: Self::SystemData) {
            entities.create();
        }
    }

    let mut world = create_world();
    let mut dispatcher = DispatcherBuilder::new().with(Sys, "s", &[]).build();

    for _ in 0..ITERATIONS {
        dispatcher.dispatch(&mut world);
    }
}
```

Sources: [tests/tests.rs:88-106](). [tests/tests.rs:109-127]().

### Testing Entity Generation Handling

Tests ensure that entity generations are properly handled during entity deletion and recreation:

```rust
#[test]
fn delete_wrong_gen() {
    let mut world = create_world();

    // Create entity
    let entity_a = world.create_entity().with(CompInt(7)).build();
    
    // Delete and verify
    assert!(world.delete_entity(entity_a).is_ok());
    assert_eq!(world.read_component::<CompInt>().get(entity_a), None);
    
    // Create new entity with same id but different generation
    let entity_b = world.create_entity().with(CompInt(6)).build();
    
    // Attempt to delete original entity (should fail due to generation)
    assert!(world.delete_entity(entity_a).is_err());
}
```

Sources: [tests/tests.rs:59-86](). [tests/tests.rs:186-200]().

## Advanced Testing Techniques

### Testing Component Tracking

Specs provides a `FlaggedStorage` system for tracking component modifications. Tests verify that component events (inserted, modified, removed) are properly tracked:

```rust
#[test]
fn flagged() {
    use crate::join::Join;

    let mut w = World::new();
    w.register::<FlaggedCvec>();

    let mut s1: Storage<FlaggedCvec, _> = w.write_storage();

    let mut inserted = BitSet::new();
    let mut modified = BitSet::new();
    let mut removed = BitSet::new();
    let mut reader_id = s1.register_reader();

    // Create entities with components
    for i in 0..15 {
        let entity = w.entities().create();
        s1.insert(entity, i.into()).unwrap();
    }

    // Read events and check insertions
    let events = s1.channel().read(&mut reader_id);
    for event in events {
        match event {
            ComponentEvent::Modified(id) => modified.add(*id),
            ComponentEvent::Inserted(id) => inserted.add(*id),
            ComponentEvent::Removed(id) => removed.add(*id),
        };
    }

    // Verify insertion events
    for (entity, _) in (&w.entities(), &s1).join() {
        assert!(inserted.contains(entity.id()));
        assert!(!modified.contains(entity.id()));
        assert!(!removed.contains(entity.id()));
    }
}
```

Sources: [src/storage/tests.rs:906-996](). [src/storage/track.rs:1-94]().

### Testing Edge Cases

Specs includes tests for various edge cases:

1. **Stale Entity References**: Testing behavior when accessing entities that have been deleted or modified.
2. **Stillborn Entities**: Entities that are deleted immediately after creation.
3. **Mixed Creation**: Testing entity creation through different methods simultaneously.

Sources: [tests/tests.rs:202-300](). [tests/tests.rs:145-183]().

## Running Tests with Miri

Specs uses Miri, a Rust interpreter for checking memory safety issues, to validate the codebase against undefined behavior:

```mermaid
flowchart LR
    A["miri.sh Script"] --> B["Filters Long Tests"]
    B --> C["Sets Miri Flags"]
    C --> D["Run Standard Tests"]
    D --> E["Run No-Parallel Tests"]
```

The `miri.sh` script:
1. Configures test threads based on available CPU
2. Filters out long-running tests that would take too much time in Miri
3. Sets Miri flags to ignore certain issues (like leaks in external libraries)
4. Runs the test suite with these configurations

Miri is particularly useful for finding:
- Use-after-free bugs
- Data races
- Invalid pointer operations
- Other undefined behavior issues

To run tests with Miri:

```bash
./miri.sh
```

Sources: [miri.sh:1-35](). [.config/nextest.toml:1-4]().

## Testing Non-Parallel Features

Specs includes tests specifically for when the parallel feature is disabled:

```rust
#[test]
fn non_send_component_is_accepted() {
    let mut world = World::new();
    world.register::<CompNonSend>();

    let entity = world
        .create_entity()
        .with(CompNonSend(Rc::new(123)))
        .build();

    let comp_non_sends = world.read_storage::<CompNonSend>();
    let comp_non_send = comp_non_sends
        .get(entity)
        .expect("Expected component to exist.");
    assert_eq!(123, *comp_non_send.0);
}
```

These tests verify that components that don't implement `Send` (and thus can't be shared between threads) work correctly when parallel processing is disabled.

Sources: [tests/no_parallel.rs:1-29]().

## Test Coverage

The Specs testing framework covers all major components of the ECS system:

| Component | Test Coverage | Test Files |
|-----------|---------------|------------|
| Entity Management | Creation, deletion, component operations, generations | tests/tests.rs |
| Component Storage | Insert, remove, access, modify, clear operations | src/storage/tests.rs |
| Systems | System execution, data access, parallel processing | tests/tests.rs |
| Dispatcher | System dependencies, execution order, barriers | tests/tests.rs |
| Component Tracking | Event generation and handling | src/storage/tests.rs |
| Non-Parallel Mode | Components without Send trait | tests/no_parallel.rs |

Sources: [tests/tests.rs](). [src/storage/tests.rs](). [tests/no_parallel.rs]().

## Best Practices for Testing Specs Applications

1. **Create helper functions** for world and component setup to avoid code duplication
2. **Test component operations** with different storage types
3. **Test system interactions** by creating test-specific systems
4. **Verify entity lifecycle** handling for creation, modification, and deletion
5. **Use tracking features** to validate component event handling
6. **Test parallel execution** when using the `parallel` feature
7. **Run with Miri periodically** to catch memory safety issues

Thorough testing ensures your Specs-based application correctly handles entity management, component operations, and system execution, leading to more robust and maintainable ECS applications.

---

# Page: CI/CD Configuration

# CI/CD Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/ci.yml
- .github/workflows/website.yml
- CHANGELOG.md
- README.md
- deny.toml

</details>



This document details the Continuous Integration and Continuous Deployment (CI/CD) configuration used by the Specs ECS framework. It covers the GitHub Actions workflows for testing, code quality checks, and documentation deployment, as well as tooling for dependency management.

## CI/CD Architecture Overview

The Specs project employs GitHub Actions as its primary CI/CD solution, with separate workflows for code testing and documentation building/deployment. 

```mermaid
flowchart TD
    subgraph "GitHub Events"
        PushMaster["Push to master"]
        PR["Pull Request"]
        PushStagingTrying["Push to staging/trying"]
    end

    subgraph "CI Workflows"
        TestJob["Tests Job"]
        MiriJob["Miri Job"]
    end

    subgraph "Documentation Workflows"
        Tutorials["Tutorials Job"]
        RustAPI["Rust API Job"]
        Website["Website Job"]
        DeployJob["Deploy Job"]
    end

    PushMaster --> TestJob
    PushMaster --> MiriJob
    PushMaster --> Tutorials
    PushMaster --> RustAPI
    PushMaster --> Website
    
    PR --> TestJob
    PR --> MiriJob
    PR --> Tutorials
    PR --> RustAPI
    PR --> Website
    
    PushStagingTrying --> TestJob
    PushStagingTrying --> MiriJob

    Tutorials --> DeployJob
    RustAPI --> DeployJob
    Website --> DeployJob
```

Sources: [.github/workflows/ci.yml:3-11](), [.github/workflows/website.yml:3-7]()

## CI Testing Workflow

The CI workflow is defined in the `ci.yml` file and is responsible for ensuring code quality and correctness.

### Testing Matrix

The CI system tests Specs across a comprehensive matrix of environments:

```mermaid
flowchart LR
    subgraph "Operating Systems"
        Ubuntu["ubuntu-latest"]
        macOS["macos-latest"]
        Windows["windows-latest"]
    end

    subgraph "Rust Toolchains"
        Stable["stable"]
        Beta["beta"]
        Nightly["nightly"]
        MSRV["1.70.0 (MSRV)"]
    end

    Ubuntu --- Stable
    Ubuntu --- Beta
    Ubuntu --- Nightly
    Ubuntu --- MSRV
    
    macOS --- Stable
    macOS --- Beta
    macOS --- Nightly
    macOS --- MSRV
    
    Windows --- Stable
    Windows --- Beta
    Windows --- Nightly
    Windows --- MSRV
```

Sources: [.github/workflows/ci.yml:22-28](), [README.md:34]()

### CI Workflow Steps

The CI workflow consists of the following key steps:

1. **Code Checkout**: Retrieves the repository code
2. **Toolchain Installation**: Sets up the specified Rust toolchain
3. **Code Formatting Check**: Verifies code formatting with rustfmt (only on stable/Ubuntu)
4. **Feature Testing**: Tests each feature combination using cargo-hack
5. **Miri Testing**: Runs a separate job for testing with the Miri interpreter to catch undefined behavior

```mermaid
flowchart TD
    Checkout["Checkout Repository"] --> InstallToolchain["Install Rust Toolchain"]
    InstallToolchain --> FormatCheck["Run rustfmt (Ubuntu+stable only)"]
    FormatCheck --> InstallCargoHack["Install cargo-hack"]
    InstallCargoHack --> TestFeatures["Test Each Feature Combination"]
    
    subgraph "Miri Job (Parallel)"
        MiriCheckout["Checkout Repository"] --> InstallMiri["Install Miri"]
        InstallMiri --> SetupMiri["Setup Miri Environment"]
        SetupMiri --> InstallNextest["Install nextest"]
        InstallNextest --> RunMiri["Run Tests with Miri"]
    end
```

Sources: [.github/workflows/ci.yml:30-94]()

### Feature Testing

The project uses cargo-hack to test different feature combinations, ensuring compatibility between features:

| Command | Purpose |
|---------|---------|
| `cargo hack test --workspace --each-feature` | Tests each feature in isolation (nightly) |
| `cargo hack test --workspace --each-feature --skip nightly` | Tests each feature except nightly features (stable/beta/MSRV) |

Sources: [.github/workflows/ci.yml:61-64]()

## Documentation Workflow

The documentation workflow is defined in `website.yml` and handles building and deploying three types of documentation:

1. **Tutorials**: Built with mdBook
2. **Rust API Documentation**: Generated with cargo doc
3. **Project Website**: Built with Zola

```mermaid
flowchart TD
    subgraph "Documentation Generation"
        Tutorials["Build Tutorials (mdBook)"]
        RustAPI["Build Rust API (cargo doc)"]
        Website["Build Website (Zola)"]
    end

    subgraph "Deployment Process"
        Artifacts["Collect Documentation Artifacts"]
        Upload["Upload Pages Artifact"]
        Deploy["Deploy to GitHub Pages"]
    end

    Tutorials --> Artifacts
    RustAPI --> Artifacts
    Website --> Artifacts
    
    Artifacts --> Upload
    Upload --> Deploy
```

Sources: [.github/workflows/website.yml:16-120]()

### Documentation Build Details

Each documentation component is built independently and then combined for deployment:

| Component | Tool | Source Directory | Output Directory |
|-----------|------|------------------|------------------|
| Tutorials | mdBook | docs/tutorials | public/docs/tutorials |
| Rust API | cargo doc | src/ | public/docs/api |
| Website | Zola | docs/website | public |

Sources: [.github/workflows/website.yml:23-57]()

### Features Included in API Documentation

The API documentation is built with all major features enabled:

```
parallel serde derive uuid_entity storage-event-control
```

This ensures comprehensive documentation covering all framework capabilities.

Sources: [.github/workflows/website.yml:51-52]()

## Dependency Management

The project uses cargo-deny to manage dependencies and enforce license compliance. The configuration is stored in `deny.toml`.

### Dependency Policies

```mermaid
flowchart TD
    subgraph "cargo-deny Checks"
        Advisories["Security Advisories"]
        Bans["Multiple Versions"]
        Sources["Source Verification"]
        Licenses["License Compliance"]
    end
    
    Advisories --> A1["Unmaintained: warn"]
    Advisories --> A2["Vulnerability: warn"]
    Advisories --> A3["Yanked: deny"]
    Advisories --> A4["Notice: deny"]
    
    Bans --> B1["Multiple Versions: warn"]
    Bans --> B2["Wildcards: deny"]
    
    Sources --> S1["Unknown Registry: deny"]
    Sources --> S2["Unknown Git: deny"]
    
    Licenses --> L1["Copyleft: deny"]
    Licenses --> L2["Allowed: MIT, Apache-2.0, Unlicense, BSD-3-Clause"]
```

Sources: [deny.toml:1-34]()

### License Compliance

The project strictly controls the licenses allowed for dependencies:

- MIT
- Apache-2.0
- Unlicense
- BSD-3-Clause

With a special exception for `unicode-ident` which uses the Unicode-DFS-2016 license.

Sources: [deny.toml:21-34]()

## Working with the CI/CD Pipeline

### Local Testing

Before submitting a pull request, contributors should:

1. Run `cargo fmt` to ensure proper code formatting
2. Test with feature combinations using `cargo hack test --workspace --each-feature`
3. Check dependency compliance with `cargo deny check`

### CI Status Badges

The project uses status badges in the README to show the current state of the CI pipeline:

| Badge | Purpose |
|-------|---------|
| Build Status | Shows status of the CI workflow |
| Crates.io | Shows the latest published version |
| Docs.rs | Shows status of documentation |

Sources: [README.md:5-19]()

## Release Process and Versioning

The CHANGELOG.md file indicates that the project follows semantic versioning, with detailed tracking of changes between versions. Major changes that affect the CI/CD configuration include:

1. MSRV updates (Minimum Supported Rust Version)
2. Dependency version updates
3. Feature changes and additions

Sources: [CHANGELOG.md:1-326]()

## Conclusion

The Specs project maintains a robust CI/CD pipeline that ensures code quality, cross-platform compatibility, and comprehensive documentation. By leveraging GitHub Actions, the project automates testing and deployment processes, making it easier for contributors to maintain high standards of quality.

For information on how to write tests for your contributions to Specs, see [Testing](#5.1).

For information on documentation guidelines and standards, see [Documentation](#5.3).

---

# Page: Documentation

# Documentation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/website.yml
- docs/tutorials/src/04_resources.md
- docs/tutorials/src/06_system_data.md
- docs/tutorials/src/08_join.md
- docs/tutorials/src/11_advanced_component.md
- docs/tutorials/src/13_saveload.md
- docs/tutorials/src/14_troubleshooting.md
- docs/tutorials/src/SUMMARY.md

</details>



This page provides information about the documentation system for the Specs project, including its structure, how it's built, and guidelines for contributing to documentation. For information about using Specs in your projects, refer to the [Introduction to Specs ECS](#1) and [Key Concepts](#1.1).

## Documentation Architecture

The Specs project maintains three distinct documentation components that serve different purposes but work together to provide comprehensive documentation for users and contributors.

```mermaid
flowchart TD
    subgraph "Documentation Components"
        tutorials["Tutorials (mdbook)"]
        api["API Documentation (rustdoc)"]
        website["Website (Zola)"]
    end

    tutorials --> combined["Combined Documentation Site"]
    api --> combined
    website --> combined
    
    user["User"] --> combined
```

Sources: [.github/workflows/website.yml:16-35](), [.github/workflows/website.yml:36-59](), [.github/workflows/website.yml:60-86]()

## Documentation Structure

### Tutorials (The Specs Book)

The Specs Book is a comprehensive tutorial collection that guides users through learning and using the Specs ECS framework. It's written in Markdown and built with mdbook.

```mermaid
flowchart LR
    subgraph "Tutorials Structure"
        intro["Introduction"]
        basics["Basic Concepts"]
        advanced["Advanced Features"]
        special["Specialized Features"]
        trouble["Troubleshooting"]
    end
    
    intro --> basics
    basics --> advanced
    advanced --> special
    special --> trouble
```

Sources: [docs/tutorials/src/SUMMARY.md:1-18]()

The tutorials cover a progression from basic to advanced topics:

| Section | Content |
|---------|---------|
| Introduction | High-level overview and core ECS concepts |
| Basic Concepts | World, entities, components, systems, resources |
| Advanced Features | Joining, save/load, lazy updates, flagged storage |
| Specialized Features | RestrictedStorage, UuidMarker, etc. |
| Troubleshooting | Common issues and solutions |

Sources: [docs/tutorials/src/SUMMARY.md:1-18]()

### API Documentation

The API documentation is generated from code comments using Rustdoc. It provides detailed information about all public types, traits, functions, and modules in the Specs codebase.

```mermaid
flowchart TD
    subgraph "API Documentation Generation"
        source["Source Code Comments"]
        rustdoc["rustdoc"]
        api["HTML API Documentation"]
    end
    
    source --> rustdoc
    rustdoc --> api
```

Sources: [.github/workflows/website.yml:36-59]()

### Website

The project website is built using Zola, a static site generator. It provides the landing page and overall structure for hosting both the tutorials and API documentation.

## Building Documentation

The documentation build process is automated through GitHub Actions workflows:

```mermaid
flowchart TD
    subgraph "Documentation Build Process"
        checkout["Checkout Repository"]
        build_tutorials["Build Tutorials (mdbook)"]
        build_api["Build API Docs (cargo doc)"]
        build_website["Build Website (Zola)"]
        combine["Combine Outputs"]
        deploy["Deploy to GitHub Pages"]
    end
    
    checkout --> build_tutorials
    checkout --> build_api
    checkout --> build_website
    build_tutorials --> combine
    build_api --> combine
    build_website --> combine
    combine --> deploy
```

Sources: [.github/workflows/website.yml:16-120]()

### Building Tutorials

Tutorials are built using mdbook:

```bash
mdbook build docs/tutorials --dest-dir ${GITHUB_WORKSPACE}/public/docs/tutorials
```

Sources: [.github/workflows/website.yml:29]()

### Building API Documentation

API documentation is built using cargo doc with specific feature flags:

```bash
cargo doc --all --features "parallel serde derive uuid_entity storage-event-control"
```

Sources: [.github/workflows/website.yml:52]()

### Building Website

The website is built using Zola:

```bash
zola build --base-url $GITHUB_PAGES_URL
```

Sources: [.github/workflows/website.yml:79]()

## Documentation Guidelines

### Code Documentation

When writing documentation for Specs code, follow these guidelines:

1. **Document public APIs**: All public types, traits, functions, and modules should have documentation comments
2. **Include examples**: Provide usage examples for complex functionality
3. **Cross-reference**: Link to related items using Rustdoc cross-references (`[`Type`]`)
4. **Explain concepts**: Explain the underlying concepts, not just the API mechanics

### Tutorial Writing Guidelines

When contributing to tutorials, follow these guidelines:

1. **Progressive learning**: Start with basic concepts and build to more complex topics
2. **Practical examples**: Include complete, working examples that demonstrate concepts
3. **Clear explanations**: Explain both what the code does and why it works that way
4. **Navigation aids**: Include references to related tutorial sections

## Documentation Contribution Workflow

```mermaid
flowchart LR
    subgraph "Documentation Contribution Process"
        identify["Identify Documentation Need"]
        fork["Fork Repository"]
        branch["Create Branch"]
        write["Write Documentation"]
        build_local["Build Locally"]
        PR["Submit Pull Request"]
        review["Review Process"]
        merge["Merge and Deploy"]
    end
    
    identify --> fork
    fork --> branch
    branch --> write
    write --> build_local
    build_local --> PR
    PR --> review
    review --> merge
```

### Testing Documentation Changes

Before submitting a pull request with documentation changes:

1. Build the documentation locally to ensure it renders correctly
2. Review links to ensure they work properly
3. Test any code examples to confirm they function as described

## Documentation Deployment

Documentation is automatically deployed to GitHub Pages when changes are merged to the master branch:

```mermaid
flowchart TD
    subgraph "Documentation Deployment Process"
        merge["Merge to Master"]
        workflow["Trigger GitHub Action"]
        build["Build All Documentation"]
        artifact["Create Artifact"]
        deploy["Deploy to GitHub Pages"]
        public["Public Documentation Site"]
    end
    
    merge --> workflow
    workflow --> build
    build --> artifact
    artifact --> deploy
    deploy --> public
```

Sources: [.github/workflows/website.yml:87-120]()

The deployment process:

1. Builds tutorials, API docs, and website
2. Combines them into a single artifact
3. Uploads the artifact to GitHub Pages
4. Makes the documentation publicly available

Sources: [.github/workflows/website.yml:97-120]()