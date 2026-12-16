<!-- source: DeepWiki mcp.deepwiki.com · repo amethyst/specs · page 2 Core Systems · fetched 2026-11-12 -->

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

