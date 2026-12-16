<!-- source: DeepWiki mcp.deepwiki.com · repo bevyengine/bevy · page 2 Entity Component System (ECS) · fetched 2026-11-12 -->

# Entity Component System (ECS)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- _release-content/migration-guides/query_par_iter_many.md
- crates/bevy_ecs/macros/src/lib.rs
- crates/bevy_ecs/src/lib.rs
- crates/bevy_ecs/src/query/fetch.rs
- crates/bevy_ecs/src/query/filter.rs
- crates/bevy_ecs/src/query/iter.rs
- crates/bevy_ecs/src/query/mod.rs
- crates/bevy_ecs/src/query/par_iter.rs
- crates/bevy_ecs/src/query/state.rs
- crates/bevy_ecs/src/system/builder.rs
- crates/bevy_ecs/src/system/mod.rs
- crates/bevy_ecs/src/system/query.rs
- crates/bevy_ecs/src/system/system_param.rs
- crates/bevy_ecs/src/world/mod.rs
- crates/bevy_ecs/src/world/unsafe_world_cell.rs

</details>



**Purpose**: This page introduces Bevy's Entity Component System architecture, explaining the fundamental concepts of entities, components, systems, and the `World`. It provides a high-level overview of how these elements work together to enable data-driven game development.

**Scope**: This is a parent page. For detailed technical specifications, see the following child pages:
- [World and Entity Management](#2.1) — Document the `World` as the central data store, entity lifecycle (allocation, spawning, despawning), and the `EntityAllocator`'s generational index system. For details, see `[crates/bevy_ecs/src/world/mod.rs:98-127]()`.
- [Components and Bundles](#2.2) — Explain component registration, bundle composition, required components, and component hooks (`on_add`, `on_insert`, `on_remove`). For details, see `[crates/bevy_ecs/src/world/mod.rs:32-55]()`.
- [Systems and SystemParams](#2.3) — Document system functions, `SystemParam` trait, common parameters (`Query`, `Res`, `ResMut`, `Commands`, `Local`), and the `SystemParam` lifecycle (`init_state`, `validate_param`, `get_param`). For details, see `[crates/bevy_ecs/src/system/system_param.rs:42-87]()`.
- [Queries and Filters](#2.4) — Explain `Query<D, F>` system parameter, `QueryData` and `QueryFilter` traits, query iteration patterns, and query caching via `QueryState`. For details, see `[crates/bevy_ecs/src/system/query.rs:22-37]()`.
- [Commands and Deferred Operations](#2.5) — Document the `Commands` system for deferred structural changes, command queue mechanics, `ApplyDeferred` system, `EntityCommands` API, and error handling for fallible systems and commands. For details, see `[crates/bevy_ecs/src/world/mod.rs:17-18]()` and `[crates/bevy_ecs/src/lib.rs:77-78]()`.
- [Change Detection](#2.6) — Explain change detection via `Added<T>` and `Changed<T>` filters, Tick-based tracking, and `Ref<T>`/`Mut<T>` wrappers. For details, see `[crates/bevy_ecs/src/world/mod.rs:16-19]()`.
- [Archetypes and Storage](#2.7) — Document archetype-based storage, table vs sparse-set storage, archetype transitions, and how they enable efficient query iteration. For details, see `[crates/bevy_ecs/src/query/state.rs:34-54]()`.
- [Observers and Relationships](#2.8) — Document the observer pattern for reactive ECS logic, entity relationships, hierarchy, and entity disabling. For details, see `[crates/bevy_ecs/src/world/mod.rs:45-54]()`.

---

## Core ECS Concepts

Bevy's ECS is built on four fundamental concepts:

| Concept | Description | Primary Type |
|---------|-------------|--------------|
| **Entity** | Unique identifier for a "thing" in the game world | `Entity` `[crates/bevy_ecs/src/lib.rs:76]()` |
| **Component** | Data associated with an entity | `Component` `[crates/bevy_ecs/src/lib.rs:75]()` |
| **System** | Logic that operates on entities with specific components | `System` `[crates/bevy_ecs/src/system/system.rs:1-100]()` |
| **World** | Container storing all entities, components, and resources | `World` `[crates/bevy_ecs/src/world/mod.rs:96-125]()` |

### Entities

An `Entity` is a lightweight identifier consisting of a `u32` index and a `u32` generation. It identifies a "game object" but contains no data itself. Entities follow a specific lifecycle managed by the `EntityAllocator`, which handles concurrent allocation of IDs. Generations are incremented when an entity is freed, ensuring that stale references to the same index are invalidated.

For details, see [World and Entity Management](#2.1).

Sources: `[crates/bevy_ecs/src/world/mod.rs:96-125]()`, `[crates/bevy_ecs/src/lib.rs:76]()`, `[crates/bevy_ecs/src/entity/mod.rs:1-100]()`

### Components

Components are Rust types that implement the `Component` trait. They store data associated with entities `[crates/bevy_ecs/src/world/mod.rs:77-83]()`. Each entity can have zero or one instance of each component type. Components are stored in either **Table** (dense, optimized for iteration) or **SparseSet** (optimized for rapid insertion/removal) storage `[crates/bevy_ecs/src/query/fetch.rs:8-15]()`. Bevy also supports **Required Components**, which automatically spawn dependencies when a component is added `[crates/bevy_ecs/src/world/mod.rs:41-43]()`.

For details, see [Components and Bundles](#2.2).

Sources: `[crates/bevy_ecs/src/lib.rs:75-80]()`, `[crates/bevy_ecs/src/query/fetch.rs:8-15]()`, `[crates/bevy_ecs/src/world/mod.rs:41-43]()`

### Systems

Systems are logic functions that declare their data dependencies through `SystemParam` parameters `[crates/bevy_ecs/src/system/system_param.rs:39-87]()`. Bevy automatically parallelizes systems that do not have conflicting mutable access to the same data. Systems can return `()` or a result type, allowing integration with error handling mechanisms `[crates/bevy_ecs/src/lib.rs:77-78]()`.

For details, see [Systems and SystemParams](#2.3).

Sources: `[crates/bevy_ecs/src/system/system_param.rs:39-87]()`, `[crates/bevy_ecs/src/lib.rs:77-78]()`

### World

The `World` is the central data store. It maintains:
- **Entities**: Metadata and location of every entity via the `Entities` struct `[crates/bevy_ecs/src/world/mod.rs:98]()`
- **EntityAllocator**: Handles concurrent allocation of entity IDs `[crates/bevy_ecs/src/world/mod.rs:99]()`
- **Components**: Registry of component types and their metadata `[crates/bevy_ecs/src/world/mod.rs:100-101]()`
- **Archetypes**: Groups of entities with identical component sets `[crates/bevy_ecs/src/world/mod.rs:103]()`
- **Storages**: The actual raw data buffers for components `[crates/bevy_ecs/src/world/mod.rs:104]()`
- **Resources**: Singleton data types stored outside the entity/archetype structure `[crates/bevy_ecs/src/world/mod.rs:89-95]()`

For details, see [World and Entity Management](#2.1).

Sources: `[crates/bevy_ecs/src/world/mod.rs:96-125]()`

---

## ECS Architecture

Title: "Natural Language Space to Code Entity Space - ECS World & Storage Architecture"
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        WorldConcept["Central Data Store"]
        EntityManagement["Entity Allocation"]
        ComponentRegistry["Component Metadata"]
    end

    subgraph "CodeEntitySpace [crates/bevy_ecs/src/world/mod.rs]"
        WorldStruct["World"]
        EntitiesStruct["Entities"]
        EntityAllocatorStruct["EntityAllocator"]
        ComponentsStruct["Components"]
        ArchetypesStruct["Archetypes"]
        StoragesStruct["Storages"]
    end

    WorldConcept --> WorldStruct
    EntityManagement --> EntitiesStruct
    EntityManagement --> EntityAllocatorStruct
    ComponentRegistry --> ComponentsStruct

    WorldStruct --> EntitiesStruct
    WorldStruct --> EntityAllocatorStruct
    WorldStruct --> ComponentsStruct
    WorldStruct --> ArchetypesStruct
    WorldStruct --> StoragesStruct
```
Sources: `[crates/bevy_ecs/src/world/mod.rs:96-125]()`

---

Title: "Natural Language Space to Code Entity Space - System Parameter & Query Execution"
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        SystemLogic["Game Logic Systems"]
        DataQuery["Selective Queries"]
        DeferredActions["Command Queue"]
    end

    subgraph "CodeEntitySpace [crates/bevy_ecs/src/system/]"
        IntoSystemTrait["IntoSystem"]
        SystemParamTrait["SystemParam"]
        QueryStruct["Query<D, F>"]
        QueryStateStruct["QueryState<D, F>"]
        CommandsStruct["Commands"]
    end

    SystemLogic --> IntoSystemTrait
    SystemLogic --> SystemParamTrait
    DataQuery --> QueryStruct
    DeferredActions --> CommandsStruct

    SystemParamTrait -.-> QueryStruct
    SystemParamTrait -.-> CommandsStruct
    QueryStruct --> QueryStateStruct
```
Sources: `[crates/bevy_ecs/src/system/system_param.rs:39-44]()`, `[crates/bevy_ecs/src/system/query.rs:22-37]()`, `[crates/bevy_ecs/src/query/state.rs:79-101]()`

---

## System Parameter Types

Systems use `SystemParam` to request data from the `World`. The `SystemParam` trait defines initialization and lifecycle hooks `[crates/bevy_ecs/src/system/system_param.rs:39-87]()`.

| Parameter Type | Access | Description |
|----------------|--------|-------------|
| `Query<D, F>` | Read/Write | Iterates entities matching data `D` and filter `F` `[crates/bevy_ecs/src/system/query.rs:22-37]()` |
| `Res<T>` | Read | Shared access to a `Resource` `[crates/bevy_ecs/src/system/system_param.rs:6-17]()` |
| `ResMut<T>` | Write | Exclusive access to a `Resource` `[crates/bevy_ecs/src/system/system_param.rs:6-17]()` |
| `Commands` | Deferred | Queue structural changes to be applied later `[crates/bevy_ecs/src/system/commands/mod.rs:43-57]()` |
| `Local<T>` | Read/Write | Persistent state unique to the system `[crates/bevy_ecs/src/lib.rs:95]()` |
| `Single<D, F>` | Read/Write | Access exactly one matching query item `[crates/bevy_ecs/src/lib.rs:98]()` |

For details, see [Systems and SystemParams](#2.3).

Title: "SystemParam Trait and Common Implementations"
```mermaid
graph LR
    subgraph "SystemParamTrait [crates/bevy_ecs/src/system/system_param.rs]"
        SystemParam["SystemParam"]
        State["Associated State Type"]
        Item["Associated Item Type"]
    end
    
    subgraph "Implementations"
        QueryParam["Query<D, F>"]
        ResParam["Res<T>"]
        ResMutParam["ResMut<T>"]
        CommandsParam["Commands"]
        LocalParam["Local<T>"]
    end
    
    SystemParam --> State
    SystemParam --> Item
    
    QueryParam -.-> SystemParam
    ResParam -.-> SystemParam
    ResMutParam -.-> SystemParam
    CommandsParam -.-> SystemParam
    LocalParam -.-> SystemParam
```
Sources: `[crates/bevy_ecs/src/system/system_param.rs:39-204]()`, `[crates/bevy_ecs/src/system/query.rs:22-57]()`, `[crates/bevy_ecs/src/system/commands/mod.rs:43-57]()`

---

## Query System

Queries provide selective access to entity data. They consist of `QueryData` (what to fetch) and `QueryFilter` (what to exclude) `[crates/bevy_ecs/src/system/query.rs:22-37]()`.

- **QueryData**: Includes `&T`, `&mut T`, `Option<&T>`, `Entity`, `Ref<T>`, `Mut<T>`, and tuples thereof (up to 15 elements) `[crates/bevy_ecs/src/query/fetch.rs:27-62]()`.
- **QueryFilter**: Includes `With<T>`, `Without<T>`, `Added<T>`, `Changed<T>`, `Or<F>`, and `AnyOf` `[crates/bevy_ecs/src/query/filter.rs:15-32]()`, `[crates/bevy_ecs/src/lib.rs:86-87]()`.

For details, see [Queries and Filters](#2.4).

Sources: `[crates/bevy_ecs/src/system/query.rs:22-230]()`, `[crates/bevy_ecs/src/query/fetch.rs:27-176]()`

---

## Archetype-Based Storage

Bevy organizes entities into **Archetypes**. An archetype is a unique set of component types; all entities in the same archetype have exactly the same components `[crates/bevy_ecs/src/world/mod.rs:103]()`.

This architecture allows `QueryIter` to iterate over contiguous arrays of data (**Tables**) for entities in the same archetype, maximizing CPU cache efficiency `[crates/bevy_ecs/src/query/state.rs:56-68]()`, `[crates/bevy_ecs/src/query/iter.rs:178-196]()`. Archetypes enable "dense" iteration where the query skips entities that do not match the required component layout `[crates/bevy_ecs/src/query/state.rs:94-96]()`.

For details, see [Archetypes and Storage](#2.7).

Sources: `[crates/bevy_ecs/src/world/mod.rs:96-125]()`, `[crates/bevy_ecs/src/query/state.rs:56-101]()`

---

## Commands and Deferred Mutations

Structural changes like spawning entities or adding components require exclusive access to the `World`. To allow these operations from parallel systems, Bevy uses `Commands` to queue changes in a `CommandQueue` `[crates/bevy_ecs/src/system/commands/mod.rs:43-57]()`.

Queued commands are applied during synchronization points, typically by the `ApplyDeferred` system `[crates/bevy_ecs/src/schedule/common_conditions.rs:1-50]()`. 

For details, see [Commands and Deferred Operations](#2.5).

Sources: `[crates/bevy_ecs/src/system/commands/mod.rs:43-57]()`, `[crates/bevy_ecs/src/world/mod.rs:112-125]()`

---

## Entity Lifecycle

Title: "Entity Lifecycle State Machine"
```mermaid
stateDiagram-v2
    [*] --> Unallocated
    Unallocated --> Allocated: "EntityAllocator::alloc()"
    Allocated --> Spawned: "World::spawn() / Commands::spawn()"
    Spawned --> Despawned: "World::despawn() / Commands::despawn()"
    Despawned --> Freed: "EntityAllocator::free()"
    Freed --> [*]
```
Sources: `[crates/bevy_ecs/src/world/mod.rs:96-125]()`, `[crates/bevy_ecs/src/system/commands/mod.rs:43-57]()`, `[crates/bevy_ecs/src/entity/mod.rs:1-100]()`

---

## Performance Characteristics

| Operation | Complexity | Notes |
|-----------|------------|-------|
| **Query iteration** | O(n) | Contiguous memory access for Table-stored components `[crates/bevy_ecs/src/query/iter.rs:178-196]()`. |
| **Random access** | O(1) | Look up via `Entity` index and generation check `[crates/bevy_ecs/src/lib.rs:76]()`. |
| **Archetype transition** | O(m) | m = number of components; happens on component add/remove `[crates/bevy_ecs/src/query/state.rs:56-68]()`. |

Sources: `[crates/bevy_ecs/src/system/query.rs:22-57]()`, `[crates/bevy_ecs/src/query/state.rs:56-101]()`

---

