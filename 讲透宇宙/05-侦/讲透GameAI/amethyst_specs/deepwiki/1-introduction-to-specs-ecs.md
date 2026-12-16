<!-- source: DeepWiki mcp.deepwiki.com · repo amethyst/specs · page 1 Introduction to Specs ECS · fetched 2026-11-12 -->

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

