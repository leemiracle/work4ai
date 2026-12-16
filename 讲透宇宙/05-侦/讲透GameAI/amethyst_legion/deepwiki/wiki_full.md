# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Cargo.toml
- readme.md
- src/lib.rs
- src/query.rs
- src/storage.rs

</details>



## Purpose and Scope

This document provides a comprehensive introduction to the Legion ECS (Entity Component System) library, covering its core architecture, key features, and how its various subsystems integrate together. Legion is a high-performance ECS framework designed primarily for game development in Rust, emphasizing minimal boilerplate while providing advanced features like parallel execution and serialization.

For detailed information about specific subsystems, see [Core ECS Concepts](#2), [System Execution](#3), [Advanced Features](#4), and [Internal Architecture](#5).

## What is Legion

Legion is a feature-rich, high-performance Entity Component System library that implements the archetype-based storage model. It provides a complete framework for organizing game logic around entities (unique identifiers), components (data), and systems (behavior), with automatic parallelization and advanced query capabilities.

**Core Design Principles:**
- **Performance First**: Optimized for cache-friendly memory access patterns
- **Safety**: Compile-time and runtime safety guarantees for concurrent access
- **Ergonomics**: Minimal boilerplate through procedural macros and intuitive APIs
- **Modularity**: Optional features allow users to include only what they need

Sources: [Cargo.toml:1-11](), [src/lib.rs:3-4](), [readme.md:12]()

## Core Architecture Overview

Legion's architecture is built around several key abstractions that work together to provide efficient entity-component management:

### High-Level System Architecture

```mermaid
graph TB
    subgraph "User Interface Layer"
        World["World"]
        Entity["Entity"]
        Query["Query<T>"]
        Schedule["Schedule"]
    end
    
    subgraph "Data Management"
        Archetype["Archetype"]
        ComponentStorage["ComponentStorage"]
        EntityStore["EntityStore"]
        Resources["Resources"]
    end
    
    subgraph "Execution Layer"
        SystemBuilder["SystemBuilder"]
        Executor["Executor"]
        CommandBuffer["CommandBuffer"]
        SubWorld["SubWorld"]
    end
    
    subgraph "Storage Layer"
        PackedStorage["PackedStorage"]
        ComponentSlice["ComponentSlice"]
        SliceVec["SliceVec"]
    end
    
    World -->|"contains"| EntityStore
    World -->|"organizes"| Archetype
    Entity -->|"stored in"| Archetype
    Archetype -->|"backed by"| ComponentStorage
    ComponentStorage -->|"implements"| PackedStorage
    
    Query -->|"operates on"| Archetype
    Query -->|"returns"| ComponentSlice
    
    Schedule -->|"contains"| SystemBuilder
    SystemBuilder -->|"executed by"| Executor
    Executor -->|"creates"| SubWorld
    Executor -->|"uses"| CommandBuffer
    
    SubWorld -->|"partitions"| World
    CommandBuffer -->|"defers changes to"| World
```

Sources: [src/lib.rs:192-214](), [src/query.rs:1-103](), [src/storage.rs:1-95]()

### Data Flow Architecture

```mermaid
graph LR
    subgraph "Component Definition"
        ComponentTypes["Component Types\n(Rust structs)"]
        GroupDef["GroupDef"]
        WorldOptions["WorldOptions"]
    end
    
    subgraph "World State"
        WorldStorage["World storage"]
        ArchetypeIndex["ArchetypeIndex"]
        EntityLocation["Entity locations"]
    end
    
    subgraph "Query Processing"
        QueryFilter["Query filters"]
        ChunkIter["ChunkIter"]
        ViewTuple["View tuples"]
    end
    
    subgraph "System Execution"
        SystemMacro["#[system] macro"]
        ParallelExecution["Parallel execution"]
        ResourceAccess["Resource access"]
    end
    
    ComponentTypes -->|"grouped by"| GroupDef
    GroupDef -->|"configured in"| WorldOptions
    WorldOptions -->|"creates optimized"| WorldStorage
    
    WorldStorage -->|"maintains"| ArchetypeIndex
    WorldStorage -->|"tracks"| EntityLocation
    
    QueryFilter -->|"processes"| ArchetypeIndex
    QueryFilter -->|"produces"| ChunkIter
    ChunkIter -->|"yields"| ViewTuple
    
    SystemMacro -->|"generates"| ParallelExecution
    ParallelExecution -->|"uses"| ViewTuple
    ParallelExecution -->|"accesses"| ResourceAccess
```

Sources: [src/storage.rs:46-77](), [src/lib.rs:150-175](), [src/systems.rs]()

## Key Features and Capabilities

### Entity-Component Management

| Feature | Description | Key Types |
|---------|-------------|-----------|
| **Entity Creation** | Unique identifiers for game objects | `Entity`, `World::push()`, `World::extend()` |
| **Component Storage** | Archetype-based component organization | `Component`, `Archetype`, `ComponentStorage` |
| **Dynamic Access** | Runtime component addition/removal | `world::Entry`, `CommandBuffer` |

### Query System

| Query Type | Purpose | Performance |
|------------|---------|-------------|
| **Basic Queries** | Component iteration with type safety | Cache-optimized |
| **Filtered Queries** | Conditional entity selection | Archetype-level filtering |
| **Parallel Queries** | Multi-threaded iteration | Automatic work distribution |

### System Execution

| Feature | Implementation | Benefits |
|---------|----------------|----------|
| **Automatic Parallelization** | `Schedule` + `Executor` | Maximum CPU utilization |
| **Dependency Resolution** | Static analysis of system access | Deadlock prevention |
| **Resource Sharing** | `Resources` container | Global state management |

Sources: [src/lib.rs:7-46](), [src/lib.rs:74-130](), [src/lib.rs:132-175]()

## Module Organization

The Legion codebase is organized into several key modules, each serving a specific architectural purpose:

### Module Dependency Structure

```mermaid
graph TD
    subgraph "Public API Modules"
        QueryMod["query module"]
        StorageMod["storage module"] 
        SystemsMod["systems module"]
        WorldMod["world module"]
        SerializeMod["serialize module"]
    end
    
    subgraph "Internal Implementation"
        Internals["internals module"]
        QueryImpl["query implementation"]
        StorageImpl["storage implementation"]
        SystemsImpl["systems implementation"]
    end
    
    subgraph "Code Generation"
        LegionCodegen["legion_codegen crate"]
        SystemMacro["#[system] macro"]
    end
    
    QueryMod -->|"re-exports from"| QueryImpl
    StorageMod -->|"re-exports from"| StorageImpl
    SystemsMod -->|"re-exports from"| SystemsImpl
    WorldMod -->|"uses"| StorageImpl
    
    QueryImpl -->|"part of"| Internals
    StorageImpl -->|"part of"| Internals
    SystemsImpl -->|"part of"| Internals
    
    SystemMacro -->|"provided by"| LegionCodegen
    SystemsMod -->|"uses"| SystemMacro
    
    SerializeMod -->|"optional feature"| StorageImpl
```

**Module Responsibilities:**

- **`world`**: Entity lifecycle, world state management, entry API
- **`query`**: High-performance entity iteration and filtering  
- **`storage`**: Archetype-based component storage and memory layout
- **`systems`**: System definition, scheduling, and parallel execution
- **`serialize`**: Optional world state persistence via serde

Sources: [src/lib.rs:191-214](), [src/lib.rs:188-189]()

## Performance Characteristics

Legion is designed with performance as a primary concern, implementing several optimization strategies:

### Storage Optimization

- **Archetype Storage**: Components grouped by type combinations for cache efficiency
- **Packed Arrays**: Contiguous memory layout for each component type
- **Group Optimization**: User-defined component groups for query optimization

### Execution Optimization  

- **Parallel Iteration**: Automatic parallelization via `rayon` integration
- **Work Stealing**: Dynamic load balancing across CPU cores
- **Minimal Allocations**: Reuse of internal data structures

### Memory Access Patterns

- **Sequential Access**: Component arrays accessed in order for optimal cache usage
- **Batch Operations**: Bulk entity operations minimize per-entity overhead
- **Layout Hints**: `WorldOptions` allow optimization for specific query patterns

Sources: [src/storage.rs:20-50](), [Cargo.toml:15](), [Cargo.toml:35]()

## Feature Configuration

Legion uses Cargo feature flags to allow selective compilation of functionality:

| Feature | Default | Dependencies | Purpose |
|---------|---------|--------------|---------|
| `parallel` | ✓ | `rayon` | Parallel query iteration and system execution |
| `serialize` | ✓ | `serde`, `uuid` | World state serialization/deserialization |
| `crossbeam-events` | ✓ | `crossbeam-channel` | Event system integration |
| `codegen` | ✓ | `legion_codegen` | `#[system]` procedural macro |
| `extended-tuple-impls` | ✗ | None | Support for larger component tuples (8→24) |

**Platform Considerations:**
- **WebAssembly**: Requires `default-features = false` due to single-threaded execution
- **Embedded**: Can disable unused features to reduce binary size
- **Development**: All features enabled by default for full functionality

Sources: [Cargo.toml:13-23](), [src/lib.rs:179-186](), [readme.md:135-150]()

## Getting Started

Legion provides a straightforward path from basic entity-component operations to advanced parallel system execution:

**Basic Usage Pattern:**
1. Create a `World` to contain entities and components
2. Insert entities with component tuples using `World::push()` or `World::extend()`
3. Query entities using type-safe query builders
4. Define systems with the `#[system]` macro
5. Execute systems in parallel using a `Schedule`

**Typical Application Structure:**
- **Initialization**: Create world, register component groups, build schedule
- **Game Loop**: Execute schedule, process command buffers, handle events
- **Cleanup**: Optional world state serialization

For detailed examples and API usage, see [Core ECS Concepts](#2) and [System Execution](#3).

Sources: [src/lib.rs:12-46](), [src/lib.rs:150-175](), [readme.md:14-131]()

---

# Page: Core ECS Concepts

# Core ECS Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/lib.rs
- src/query.rs
- src/storage.rs
- tests/query_api.rs
- tests/world_api.rs

</details>



This page introduces the five fundamental abstractions that form the foundation of the Legion ECS: World, Entity, Component, Query, and System. These concepts provide the building blocks for organizing game data and logic in an Entity-Component-System architecture.

For detailed information about world management and entity lifecycle, see [World and Entity Management](#2.1). For component storage implementation details, see [Components and Storage](#2.2). For comprehensive query usage patterns, see [Queries and Data Access](#2.3).

## The Five Core Abstractions

Legion ECS is built around five interconnected concepts that work together to provide efficient data organization and processing:

### ECS Concept Relationships

```mermaid
graph TB
    World["World<br/>Container"]
    Entity["Entity<br/>Identifier"]  
    Component["Component<br/>Data"]
    Query["Query<br/>Data Access"]
    System["System<br/>Logic"]
    
    World -->|"contains"| Entity
    Entity -->|"has"| Component
    Query -->|"finds"| Entity
    Query -->|"accesses"| Component
    System -->|"uses"| Query
    System -->|"operates on"| World
    
    World -.->|"organizes via"| Archetype["Archetype<br/>Storage Groups"]
    Component -.->|"grouped in"| Archetype
```

Sources: [src/lib.rs:9-11](), [src/lib.rs:74-78](), [src/lib.rs:133-142]()

## World - The Central Container

The `World` is the main container that holds all entities and their associated components. It serves as the entry point for creating entities, accessing data, and coordinating ECS operations.

### World Code Mapping

```mermaid
graph LR
    WorldStruct["World"]
    DefaultCreation["World::default()"]
    EntityCreation["World::push()"]
    BatchCreation["World::extend()"]
    EntityAccess["World::entry()"]
    EntityQuery["World + Query"]
    
    WorldStruct -->|"creates via"| DefaultCreation
    WorldStruct -->|"single entity"| EntityCreation
    WorldStruct -->|"batch entities"| BatchCreation
    WorldStruct -->|"individual access"| EntityAccess
    WorldStruct -->|"bulk access"| EntityQuery
```

The `World` provides these key operations:
- **Creation**: `World::default()` creates a new empty world
- **Entity insertion**: `World::push(components)` adds a single entity
- **Batch insertion**: `World::extend(iter)` adds multiple entities efficiently
- **Individual access**: `World::entry(entity)` provides mutable access to a specific entity
- **Bulk operations**: Used with queries for efficient iteration

Sources: [src/lib.rs:14](), [src/lib.rs:37-45](), [src/lib.rs:55-69]()

## Entity - Unique Identifiers

Entities are lightweight unique identifiers that represent individual game objects. They don't contain data themselves but serve as keys for associating components together.

| Entity Property | Description | Code Reference |
|----------------|-------------|----------------|
| **Type** | Opaque identifier | `Entity` |
| **Creation** | Returned from world insertion | `world.push(...)` |
| **Uniqueness** | Guaranteed unique within world | Generated by world |
| **Lifetime** | Managed by world | `world.remove(entity)` |

Entities are created automatically when components are inserted into the world and remain valid until explicitly removed or the world is destroyed.

Sources: [src/lib.rs:17-19](), [src/lib.rs:37-38]()

## Component - Typed Data

Components are plain Rust types that implement specific traits allowing them to be attached to entities. Any type that is `'static + Send + Sync + Sized` can be used as a component.

### Component Type Requirements

```mermaid
graph TB
    ComponentTrait["Component Trait"]
    StaticBound["'static"]
    SendBound["Send"]
    SyncBound["Sync"] 
    SizedBound["Sized"]
    
    ComponentTrait -->|"requires"| StaticBound
    ComponentTrait -->|"requires"| SendBound
    ComponentTrait -->|"requires"| SyncBound
    ComponentTrait -->|"requires"| SizedBound
    
    UserStruct["User Struct<br/>(Position, Velocity, etc.)"]
    UserStruct -.->|"implements"| ComponentTrait
```

Common component patterns:
- **Data components**: `Position { x: f32, y: f32 }`
- **Tag components**: `Player`, `Enemy` (empty structs)
- **Resource components**: Shared data across systems

Sources: [src/lib.rs:24-35](), [src/storage.rs:87-88]()

## Query - Efficient Data Access

Queries provide the primary mechanism for accessing entity data. They specify what components to access and how to filter entities, then provide efficient iteration over matching entities.

### Query Construction Pattern

```mermaid
graph LR
    ViewType["View Type<br/>&Position, &mut Velocity"]
    QueryCall[".query()"]
    FilterChain[".filter(...)"]
    QueryObject["Query Object"]
    Iteration["iter() / iter_mut()"]
    
    ViewType -->|"call"| QueryCall
    QueryCall -->|"returns"| QueryObject
    QueryObject -->|"optional"| FilterChain  
    FilterChain -->|"returns"| QueryObject
    QueryObject -->|"execute via"| Iteration
```

### View Types and Access Patterns

| View Type | Purpose | Mutability | Fallback |
|-----------|---------|------------|----------|
| `Read<T>` | Immutable access | No | Panics if missing |
| `Write<T>` | Mutable access | Yes | Panics if missing |  
| `TryRead<T>` | Optional immutable | No | Returns `Option<&T>` |
| `TryWrite<T>` | Optional mutable | Yes | Returns `Option<&mut T>` |

Query construction follows this pattern:
1. Define view tuple: `<(&Position, &mut Velocity)>`
2. Create query: `::query()`
3. Apply filters: `.filter(component::<Player>())`
4. Execute: `.iter_mut(&mut world)`

Sources: [src/lib.rs:84-90](), [src/lib.rs:100-107](), [src/query.rs:18-23](), [src/query.rs:98-102]()

## System - Computational Logic

Systems are functions that contain the game logic, operating on entity data through queries and shared resources. They are defined using regular Rust functions and the `#[system]` procedural macro.

### System Definition and Execution Flow

```mermaid
graph TB
    SystemFn["System Function<br/>fn update_positions(...)"]
    SystemMacro["#[system] Macro"] 
    GeneratedSystem["Generated System<br/>update_positions_system()"]
    Schedule["Schedule::builder()"]
    ScheduleExec["schedule.execute()"]
    
    SystemFn -->|"annotated with"| SystemMacro
    SystemMacro -->|"generates"| GeneratedSystem
    GeneratedSystem -->|"added to"| Schedule
    Schedule -->|"runs via"| ScheduleExec
```

System function patterns:
- **Query parameters**: Access entity data through view tuples
- **Resource parameters**: Access shared data with `#[resource]`
- **Entity iteration**: Use `#[system(for_each)]` for automatic iteration
- **Manual queries**: Use `#[system]` for custom query handling

Sources: [src/lib.rs:150-175](), [src/lib.rs:201-202]()

## How the Concepts Work Together

The five core concepts form an integrated system where each plays a specific role in the data flow:

### ECS Data Flow

```mermaid
graph TD    
    CreateWorld["1. Create World<br/>World::default()"]
    InsertEntities["2. Insert Entities<br/>world.push((Position, Velocity))"]
    DefineSystem["3. Define System<br/>#[system] fn update(...)"]
    BuildSchedule["4. Build Schedule<br/>Schedule::builder().add_system(...)"]
    ExecuteSchedule["5. Execute Schedule<br/>schedule.execute(&mut world, &mut resources)"]
    
    CreateWorld --> InsertEntities
    InsertEntities --> DefineSystem
    DefineSystem --> BuildSchedule
    BuildSchedule --> ExecuteSchedule
    
    ExecuteSchedule -.->|"repeats each frame"| ExecuteSchedule
```

### Runtime Entity-Component Organization

```mermaid
graph TB
    subgraph "World Storage"
        EntityId1["Entity(1)"]
        EntityId2["Entity(2)"] 
        EntityId3["Entity(3)"]
        
        subgraph "Archetype (Position, Velocity)"
            PosArray["[Position, Position]"]
            VelArray["[Velocity, Velocity]"]
        end
        
        subgraph "Archetype (Position, Health)"
            PosArray2["[Position]"]
            HealthArray["[Health]"]
        end
    end
    
    EntityId1 -.->|"index 0"| PosArray
    EntityId1 -.->|"index 0"| VelArray
    EntityId2 -.->|"index 1"| PosArray  
    EntityId2 -.->|"index 1"| VelArray
    EntityId3 -.->|"index 0"| PosArray2
    EntityId3 -.->|"index 0"| HealthArray
```

This organization allows Legion to:
- **Group similar entities**: Entities with the same component types are stored together in archetypes
- **Optimize memory access**: Components are stored in contiguous arrays for cache efficiency  
- **Enable parallel processing**: Different archetypes can be processed simultaneously
- **Support efficient queries**: Filters operate at the archetype level before entity iteration

Sources: [src/storage.rs:8-18](), [src/storage.rs:20-25]()

## Basic Usage Pattern

Here's the fundamental pattern for using Legion's core concepts together:

```rust
// 1. Create world
let mut world = World::default();

// 2. Define components  
#[derive(Clone, Copy, Debug)]
struct Position { x: f32, y: f32 }

#[derive(Clone, Copy, Debug)]  
struct Velocity { dx: f32, dy: f32 }

// 3. Insert entities
let entity = world.push((Position { x: 0.0, y: 0.0 }, Velocity { dx: 1.0, dy: 0.0 }));

// 4. Query and process
let mut query = <(&mut Position, &Velocity)>::query();
for (position, velocity) in query.iter_mut(&mut world) {
    position.x += velocity.dx;
    position.y += velocity.dy;
}
```

This pattern demonstrates the core workflow: create a world container, define component types, populate with entities, then use queries to access and modify the data efficiently.

Sources: [src/lib.rs:12-46](), [src/lib.rs:100-107]()

---

# Page: World and Entity Management

# World and Entity Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/internals/entity.rs
- src/internals/systems/command.rs
- src/internals/systems/schedule.rs
- src/internals/systems/system.rs
- src/world.rs

</details>



This document covers the fundamental mechanisms for managing the World container and Entity lifecycle in Legion ECS. The World serves as the primary data container holding all entities and their components, while entities represent unique identifiers for collections of components.

For information about component storage and archetype organization, see [Components and Storage](#2.2). For details about querying entity data, see [Queries and Data Access](#2.3). For advanced world access patterns, see [SubWorld and Permissions](#5.1).

## World Container Architecture

The `World` serves as the central container for all ECS data, managing entity storage, component organization, and providing controlled access to the underlying data structures.

**World Container Overview**

```mermaid
graph TB
    World["World"] 
    
    subgraph "Entity Management"
        EntityAlloc["Allocate (entity allocator)"]
        LocationMap["LocationMap"]
        EntityStore["EntityStore"]
    end
    
    subgraph "Component Storage"
        Archetypes["Archetype Collection"]
        Components["Component Storage"]
    end
    
    subgraph "Access Control"
        Entry["Entry API"]
        SubWorld["SubWorld (splits)"]
        Commands["CommandBuffer"]
    end
    
    World --> EntityAlloc
    World --> LocationMap
    World --> EntityStore
    World --> Archetypes
    World --> Components
    World --> Entry
    World --> SubWorld
    World --> Commands
    
    EntityAlloc --> LocationMap
    LocationMap --> Archetypes
    Archetypes --> Components
```

The World provides several key capabilities:
- **Entity Creation**: Via `push()` and `extend()` methods for single and batch insertion
- **Entity Modification**: Through the Entry API for adding/removing components
- **Entity Deletion**: Direct removal or via command buffers
- **Safe Access**: World splitting for concurrent access patterns

Sources: [src/world.rs:1-172](), [src/internals/world.rs]()

## Entity Identification and Allocation

Entities in Legion are represented by the `Entity` type, which provides globally unique identification across the entire ECS instance.

**Entity Structure and Allocation**

```mermaid
graph LR
    subgraph "Entity Generation"
        Allocate["Allocate (iterator)"]
        BlockSystem["Block-based allocation"]
        GlobalCounter["NEXT_ENTITY (AtomicU64)"]
    end
    
    subgraph "Entity Tracking"
        Entity["Entity (NonZeroU64)"]
        LocationMap["LocationMap"]
        EntityLocation["EntityLocation"]
    end
    
    subgraph "Storage Location"
        ArchetypeIndex["ArchetypeIndex"]
        ComponentIndex["ComponentIndex"]
    end
    
    Allocate --> BlockSystem
    BlockSystem --> GlobalCounter
    GlobalCounter --> Entity
    Entity --> LocationMap
    LocationMap --> EntityLocation
    EntityLocation --> ArchetypeIndex
    EntityLocation --> ComponentIndex
```

Key characteristics of Legion's entity system:

| Feature | Implementation | Purpose |
|---------|---------------|---------|
| **Unique IDs** | `NonZeroU64` wrapper | Globally unique identification |
| **Block Allocation** | 16-entity blocks | Reduced atomic contention |
| **Location Tracking** | `LocationMap` | Maps entities to storage locations |
| **Thread Safety** | Atomic allocation | Safe concurrent entity creation |

Sources: [src/internals/entity.rs:15-88](), [src/internals/entity.rs:113-218]()

## Entity Lifecycle Management

Entities progress through distinct lifecycle phases, from creation through modification to deletion. Each phase involves specific operations on both the entity registry and component storage.

**Entity Lifecycle State Diagram**

```mermaid
stateDiagram-v2
    [*] --> Allocated: "Allocate::next()"
    Allocated --> Inserted: "World::push() / extend()"
    Inserted --> Modified: "Entry::add_component()"
    Modified --> Modified: "Entry::remove_component()"
    Inserted --> Queried: "Query access"
    Modified --> Queried: "Query access"
    Queried --> Modified: "Component changes"
    Queried --> Inserted: "No changes"
    Inserted --> Deleted: "World::remove()"
    Modified --> Deleted: "World::remove()"
    Deleted --> [*]
    
    note right of Allocated
        Entity ID reserved but
        not yet in world storage
    end note
    
    note right of Inserted
        Entity exists in world
        with initial components
    end note
    
    note right of Modified
        Entity archetype may change
        based on component changes
    end note
```

### Entity Creation Patterns

Legion supports multiple entity creation patterns optimized for different use cases:

```rust
// Single entity creation
let entity = world.push((Position::new(), Velocity::new()));

// Batch creation (more efficient)
let entities = world.extend(vec![
    (Position::new(), Velocity::new()),
    (Position::new(), Velocity::new()),
]);

// Structure-of-arrays insertion (fastest)
let entities = world.extend((
    vec![pos1, pos2, pos3],      // Position components
    vec![vel1, vel2, vel3],      // Velocity components
).into_soa());
```

Sources: [src/world.rs:13-65]()

## Component Management via Entry API

The Entry API provides fine-grained control over individual entity component composition. This API handles the complex archetype transitions that occur when components are added or removed.

**Entry API Component Operations**

```mermaid
graph TD
    subgraph "Entry API Flow"
        WorldEntry["world.entry(entity)"]
        EntryCheck["Option&lt;Entry&gt;"]
        AddComponent["entry.add_component(C)"]
        RemoveComponent["entry.remove_component::&lt;C&gt;()"]
        GetComponent["entry.get_component::&lt;C&gt;()"]
    end
    
    subgraph "Archetype Management"
        SourceArch["Source Archetype"]
        TargetArch["Target Archetype"] 
        ArchetypeMove["Component Move"]
    end
    
    subgraph "Storage Updates"
        LocationUpdate["LocationMap update"]
        ComponentStorage["Component Storage"]
        EntityCleanup["Source cleanup"]
    end
    
    WorldEntry --> EntryCheck
    EntryCheck -->|Some| AddComponent
    EntryCheck -->|Some| RemoveComponent
    EntryCheck -->|Some| GetComponent
    EntryCheck -->|None| EntryNotFound["Entity not found"]
    
    AddComponent --> SourceArch
    RemoveComponent --> SourceArch
    SourceArch --> TargetArch
    TargetArch --> ArchetypeMove
    ArchetypeMove --> LocationUpdate
    ArchetypeMove --> ComponentStorage
    ArchetypeMove --> EntityCleanup
```

The Entry API handles several critical operations:
- **Archetype Transitions**: Moving entities between archetypes when components change
- **Location Updates**: Maintaining accurate entity-to-storage mappings
- **Memory Management**: Cleaning up old storage locations
- **Type Safety**: Compile-time component type checking

Sources: [src/world.rs:66-109](), [src/internals/entry.rs]()

## Command Buffer Pattern

Command buffers provide a deferred execution pattern for entity operations, essential for safe modifications within system execution contexts.

**Command Buffer Execution Flow**

```mermaid
sequenceDiagram
    participant System as "System"
    participant CmdBuffer as "CommandBuffer"
    participant Commands as "Command Queue"
    participant World as "World"
    
    System->>CmdBuffer: push((components))
    CmdBuffer->>Commands: Queue InsertCommand
    CmdBuffer->>CmdBuffer: Allocate Entity ID
    
    System->>CmdBuffer: add_component(entity, comp)
    CmdBuffer->>Commands: Queue AddComponentCommand
    
    System->>CmdBuffer: remove(entity)
    CmdBuffer->>Commands: Queue DeleteEntityCommand
    
    Note over System,World: System execution completes
    
    CmdBuffer->>Commands: flush()
    loop For each command
        Commands->>World: Execute command
        World->>World: Apply changes
    end
    
    Commands->>CmdBuffer: Clear queue
```

### Command Types and Operations

| Command Type | Purpose | World Operation |
|--------------|---------|-----------------|
| `InsertBufferedCommand<T>` | Batch entity creation | `world.extend()` |
| `DeleteEntityCommand` | Entity removal | `world.remove()` |
| `AddComponentCommand<C>` | Add component to entity | `entry.add_component()` |
| `RemoveComponentCommand<C>` | Remove component from entity | `entry.remove_component()` |

The command buffer ensures:
- **Deferred Execution**: Changes applied after system execution
- **Ordering Guarantees**: FIFO execution of commands
- **World Consistency**: Atomic application of batched changes
- **Memory Safety**: No direct world mutation during system execution

Sources: [src/internals/systems/command.rs:1-387]()

## World Splitting for Concurrent Access

World splitting enables safe concurrent access by partitioning world access based on component permissions, preventing data races while maximizing parallelism.

**World Splitting Architecture**

```mermaid
graph TB
    subgraph "Original World"
        World["World"]
        AllArchetypes["All Archetypes"]
        AllComponents["All Components"]
    end
    
    subgraph "Split Operation"
        SplitCall["world.split::&lt;(Read&lt;A&gt;, Write&lt;B&gt;)&gt;()"]
        PermissionAnalysis["Permission Analysis"]
    end
    
    subgraph "Left SubWorld"
        LeftSW["SubWorld (left)"]
        ReadA["Read access to A"]
        WriteB["Write access to B"]
    end
    
    subgraph "Right SubWorld"
        RightSW["SubWorld (right)"]
        ReadOnlyAccess["Read-only access to other components"]
        NoABAccess["No access to A or B"]
    end
    
    World --> SplitCall
    SplitCall --> PermissionAnalysis
    PermissionAnalysis --> LeftSW
    PermissionAnalysis --> RightSW
    
    LeftSW --> ReadA
    LeftSW --> WriteB
    RightSW --> ReadOnlyAccess
    RightSW --> NoABAccess
```

World splitting provides several benefits:
- **Data Race Prevention**: Compile-time guaranteed safe access
- **Parallel System Execution**: Multiple systems accessing different components
- **Flexible Permissions**: Fine-grained read/write access control
- **Zero-Cost Abstraction**: No runtime overhead for safety guarantees

Example usage pattern:
```rust
let (mut left, mut right) = world.split::<(Read<A>, Write<B>)>();

// left can read A and read/write B
// right can access everything except A and B
```

Sources: [src/world.rs:127-159](), [src/internals/subworld.rs]()

## Integration with System Execution

World and entity management integrates closely with Legion's system execution framework, providing the data access patterns that systems require.

**System-World Integration**

```mermaid
graph LR
    subgraph "System Definition"
        SystemBuilder["SystemBuilder"]
        QueryDef["Query Definitions"]
        ResourceAccess["Resource Access"]
    end
    
    subgraph "Execution Context"
        Schedule["Schedule"]
        Executor["Executor"]
        SubWorld["SubWorld"]
        CommandBuffer["CommandBuffer"]
    end
    
    subgraph "World Operations"
        WorldSplit["World Splitting"]
        EntityAccess["Entity Access"]
        ComponentAccess["Component Access"]
        DeferredOps["Deferred Operations"]
    end
    
    SystemBuilder --> Schedule
    QueryDef --> SubWorld
    ResourceAccess --> SubWorld
    Schedule --> Executor
    Executor --> WorldSplit
    WorldSplit --> SubWorld
    SubWorld --> EntityAccess
    SubWorld --> ComponentAccess
    Executor --> CommandBuffer
    CommandBuffer --> DeferredOps
```

This integration ensures:
- **Safe Concurrent Access**: Systems access non-conflicting world partitions
- **Efficient Query Execution**: Optimized component access patterns  
- **Deferred Modifications**: Entity changes applied after system execution
- **Resource Coordination**: Shared access to global resources

Sources: [src/internals/systems/schedule.rs:1-774](), [src/internals/systems/system.rs:1-489]()

---

# Page: Components and Storage

# Components and Storage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/internals/storage/archetype.rs
- src/internals/storage/component.rs
- src/internals/storage/group.rs
- src/internals/storage/mod.rs
- src/internals/storage/slicevec.rs
- src/lib.rs
- src/query.rs
- src/storage.rs

</details>



This document explains how component data is organized and stored in Legion ECS, including the archetype-based storage model, component types, and performance optimizations. This covers the foundational data structures that enable efficient querying and iteration over entity components.

For information about querying component data, see [Queries and Data Access](#2.3). For details about accessing individual entities and their components, see [Entry API and Component Access](#5.2).

## Component Trait and Type System

Components in Legion are any Rust types that implement the `Component` trait. This trait has a blanket implementation for all types that are `'static`, `Sized`, `Send`, and `Sync`.

### Component Type Identification

```mermaid
graph TD
    CT["Component Trait"] --> CTI["ComponentTypeId"]
    CTI --> TID["TypeId"]
    CTI --> NAME["Debug Name"]
    
    CT --> CS["Component::Storage"]
    CS --> PS["PackedStorage<T>"]
    
    subgraph "Type System"
        TID --> |"unique per type"| HASH["Hash/Eq Implementation"]
        NAME --> |"debug only"| DEBUG["Debug Display"]
    end
    
    subgraph "Storage Association"
        PS --> |"default impl"| USC["UnknownComponentStorage"]
        USC --> |"trait object"| STORAGE["World Storage"]
    end
```

Each component type is uniquely identified by a `ComponentTypeId` that wraps Rust's `TypeId`. This enables runtime type identification and storage management.

**Sources:** [src/internals/storage/component.rs:11-70](), [src/internals/storage/mod.rs:21-63]()

### Component Storage Trait

```mermaid
graph TB
    USC["UnknownComponentStorage"] --> |"downcast to"| CS["ComponentStorage<T>"]
    CS --> |"default impl"| PS["PackedStorage<T>"]
    
    subgraph "Storage Operations"
        USC --> INS["insert_archetype()"]
        USC --> TRANS["transfer_component()"]
        USC --> PACK["pack()"]
        USC --> FRAG["fragmentation()"]
    end
    
    subgraph "Typed Operations"
        CS --> GET["get()"]
        CS --> GETMUT["get_mut()"]
        CS --> ITER["iter()"]
        CS --> EXTEND["extend_memcopy()"]
    end
    
    subgraph "Component Access"
        GET --> SLICE["ComponentSlice<T>"]
        GETMUT --> SLICEMUT["ComponentSliceMut<T>"]
        SLICE --> |"deref to"| RUSTSLICE["&[T]"]
        SLICEMUT --> |"deref to"| RUSTSLICEMUT["&mut [T]"]
    end
```

The storage system uses trait objects (`UnknownComponentStorage`) to store different component types in a homogeneous collection, with downcasting to typed storage (`ComponentStorage<T>`) when needed.

**Sources:** [src/internals/storage/mod.rs:84-151](), [src/internals/storage/mod.rs:238-281]()

## Archetype-Based Storage Model

Legion uses an archetype-based storage model where entities with identical component type sets are grouped together for optimal memory layout and query performance.

### Archetype Structure

```mermaid
graph TB
    subgraph "World Level"
        W["World"] --> |"contains"| ARCHS["Vec<Archetype>"]
        W --> |"manages"| COMPS["Components Storage"]
    end
    
    subgraph "Archetype Level"
        ARCHS --> A1["Archetype[0]"]
        ARCHS --> A2["Archetype[1]"]
        ARCHS --> A3["Archetype[N]"]
        
        A1 --> EL1["EntityLayout"]
        A1 --> ENT1["Vec<Entity>"]
        
        EL1 --> |"defines"| CT1["[ComponentTypeId]"]
        EL1 --> |"creates"| STOR1["Storage Constructors"]
    end
    
    subgraph "Storage Level"
        COMPS --> |"maps type to"| STORMAP["HashMap<ComponentTypeId, Box<Storage>>"]
        STORMAP --> PS1["PackedStorage<Position>"]
        STORMAP --> PS2["PackedStorage<Velocity>"]
        STORMAP --> PS3["PackedStorage<Health>"]
        
        PS1 --> |"archetype slices"| SV1["SliceVec<Position>"]
        PS2 --> |"archetype slices"| SV2["SliceVec<Velocity>"]
    end
```

Each archetype stores entities with identical component layouts. Components are stored separately by type, with each component storage containing slices for each archetype that has that component.

**Sources:** [src/internals/storage/archetype.rs:61-135](), [src/internals/storage/mod.rs:283-365]()

### Entity Layout Definition

```mermaid
graph LR
    subgraph "EntityLayout Creation"
        EL["EntityLayout"] --> |"register_component<T>()"| CT["ComponentTypeId"]
        EL --> |"stores"| CTORS["Storage Constructors"]
        
        CT --> |"Vec of"| TYPES["component_types()"]
        CTORS --> |"Vec of"| FUNCS["component_constructors()"]
    end
    
    subgraph "Layout Matching"
        TYPES --> |"input to"| FILTER["LayoutFilter::matches_layout()"]
        FILTER --> |"returns"| FR["FilterResult::Match(bool)"]
    end
    
    subgraph "Storage Creation"
        FUNCS --> |"fn() -> Box<Storage>"| NEWSTOR["New Storage Instance"]
        NEWSTOR --> |"inserted into"| WORLDSTOR["World Components"]
    end
```

EntityLayout defines which component types belong to an archetype and provides constructors for creating the appropriate storage instances.

**Sources:** [src/internals/storage/archetype.rs:146-228]()

## Storage Layer Architecture

The storage system is built in layers, from low-level memory management up to high-level component access.

### SliceVec Foundation

```mermaid
graph TB
    subgraph "SliceVec<T> Structure"
        SV["SliceVec<T>"] --> DATA["data: Vec<T>"]
        SV --> COUNTS["counts: Vec<usize>"]
        SV --> INDICES["indices: Vec<usize>"]
    end
    
    subgraph "Storage Layout"
        DATA --> |"linear storage"| MEM["[T, T, T, T, T, T, T, T]"]
        COUNTS --> |"slice sizes"| SIZES["[3, 2, 3]"]
        INDICES --> |"slice starts"| STARTS["[0, 3, 5]"]
    end
    
    subgraph "Access Pattern"
        MEM --> |"slice 0"| S0["[T, T, T]"]
        MEM --> |"slice 1"| S1["[T, T]"]
        MEM --> |"slice 2"| S2["[T, T, T]"]
        
        S0 --> |"archetype 0"| A0["Components for Archetype 0"]
        S1 --> |"archetype 1"| A1["Components for Archetype 1"]
        S2 --> |"archetype 2"| A2["Components for Archetype 2"]
    end
```

`SliceVec` provides the foundational storage primitive, storing multiple variable-length slices in a single contiguous vector for cache efficiency.

**Sources:** [src/internals/storage/slicevec.rs:5-45]()

### Component Storage Hierarchy

```mermaid
graph TD
    subgraph "Trait Hierarchy"
        USC["UnknownComponentStorage"] --> |"trait object"| WORLD["World::Components"]
        USC --> |"downcast to"| CS["ComponentStorage<'a, T>"]
        CS --> |"implemented by"| PS["PackedStorage<T>"]
    end
    
    subgraph "PackedStorage Implementation"
        PS --> |"contains"| SV["SliceVec<T>"]
        PS --> |"tracks"| VERS["Vec<Version>"]
        PS --> |"manages"| EPOCHS["Vec<Epoch>"]
    end
    
    subgraph "Version Tracking"
        VERS --> |"incremented on"| MUTACCESS["Mutable Access"]
        MUTACCESS --> |"enables"| CHANGEDET["Change Detection"]
    end
    
    subgraph "Epoch Management"
        EPOCHS --> |"tracks"| STABILITY["Archetype Stability"]
        STABILITY --> |"enables"| PACKING["Automatic Packing"]
    end
```

The storage hierarchy provides both type-erased and typed access to component data, with automatic change tracking and performance optimization.

**Sources:** [src/internals/storage/mod.rs:283-365](), [src/internals/storage/mod.rs:405-472]()

## Performance Optimizations

Legion includes several performance optimizations to minimize cache misses and improve query iteration speed.

### Component Packing Strategy

```mermaid
graph TB
    subgraph "Fragmentation Problem"
        ARCH1["Archetype 1"] --> |"Position components"| MEM1["Memory Block 1"]
        ARCH2["Archetype 2"] --> |"Position components"| MEM2["Memory Block 2"]  
        ARCH3["Archetype 3"] --> |"Position components"| MEM3["Memory Block 3"]
        
        MEM1 -.->|"cache miss"| MEM2
        MEM2 -.->|"cache miss"| MEM3
    end
    
    subgraph "Packing Solution"
        PACK["pack()"] --> |"consolidates"| PACKED["Packed Memory"]
        PACKED --> CONT["[Arch1 Data | Arch2 Data | Arch3 Data]"]
        CONT --> |"sequential access"| CACHE["Cache Friendly"]
    end
    
    subgraph "Packing Heuristics"
        FRAG["fragmentation()"] --> |"estimates"| CACHEMISS["Cache Miss Cost"]
        STABLE["Stability Threshold"] --> |"ensures"| MATURE["Mature Archetypes"]
        CACHEMISS --> |"above threshold"| TRIGGER["Trigger Packing"]
        MATURE --> |"eligible for"| TRIGGER
    end
```

Component packing reduces memory fragmentation by consolidating archetype slices that haven't changed recently, improving cache locality during iteration.

**Sources:** [src/storage.rs:27-50](), [src/internals/storage/mod.rs:367-403]()

### Group-Based Optimization

```mermaid
graph LR
    subgraph "Group Definition"
        GD["GroupDef"] --> |"contains"| COMPTYPES["Vec<ComponentTypeId>"]
        COMPTYPES --> |"example"| GROUP["(Position, Velocity, Health)"]
    end
    
    subgraph "Subgroup Hierarchy"
        GROUP --> |"defines"| SG1["(Position, Velocity, Health)"]
        GROUP --> |"implies"| SG2["(Position, Velocity)"]
        GROUP --> |"implies"| SG3["(Position)"]
    end
    
    subgraph "Storage Optimization"
        SG1 --> |"archetypes stored"| TOGETHER["Sequentially"]
        SG2 --> |"archetypes stored"| TOGETHER
        SG3 --> |"archetypes stored"| TOGETHER
        
        TOGETHER --> |"improves"| QUERYPERF["Query Performance"]
    end
    
    subgraph "WorldOptions Integration"
        WO["WorldOptions"] --> |"groups: Vec<GroupDef>"| GROUPVEC["Group Definitions"]
        GROUPVEC --> |"optimized for"| COMMONQUERIES["Common Query Patterns"]
    end
```

Component groups allow pre-declaring common query patterns to optimize archetype storage layout for frequently accessed component combinations.

**Sources:** [src/storage.rs:46-77](), [src/internals/storage/group.rs:1-178]()

## Practical Component Usage

### Component Definition

Components are defined as regular Rust types with automatic trait implementation:

```rust
// Any type that is 'static + Sized + Send + Sync automatically implements Component
#[derive(Clone, Copy, Debug)]
struct Position { x: f32, y: f32 }

#[derive(Clone, Copy, Debug)]  
struct Velocity { dx: f32, dy: f32 }

// Component trait is automatically implemented
// type Position::Storage = PackedStorage<Position>
```

### Storage Access Patterns

```mermaid
graph TB
    subgraph "World Access"
        W["World"] --> |"get_storage()"| CS["ComponentStorage<T>"]
        W --> |"entry(entity)"| ENTRY["Entry"]
    end
    
    subgraph "Bulk Access"
        CS --> |"get(archetype)"| SLICE["ComponentSlice<T>"]
        CS --> |"get_mut(archetype)"| SLICEMUT["ComponentSliceMut<T>"]
        SLICE --> |"&[T]"| BULK["Bulk Processing"]
        SLICEMUT --> |"&mut [T]"| BULKMUT["Bulk Mutation"]
    end
    
    subgraph "Individual Access"
        ENTRY --> |"get_component::<T>()"| SINGLE["&T or &mut T"]
        ENTRY --> |"add_component(T)"| ADD["Component Addition"]
        ENTRY --> |"remove_component::<T>()"| REMOVE["Component Removal"]
    end
```

The storage system supports both bulk operations (via slices for entire archetypes) and individual entity access (via the Entry API).

**Sources:** [src/lib.rs:48-70](), [src/internals/storage/mod.rs:153-236]()

---

# Page: Queries and Data Access

# Queries and Data Access

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/internals/query/mod.rs
- src/internals/query/view/entity.rs
- src/internals/query/view/mod.rs
- src/internals/query/view/read.rs
- src/internals/query/view/try_read.rs
- src/internals/query/view/try_write.rs
- src/internals/query/view/write.rs
- src/internals/subworld.rs
- src/lib.rs
- src/query.rs
- src/storage.rs
- tests/query_api.rs
- tests/world_api.rs

</details>



This document provides a comprehensive guide to querying entity data in Legion ECS, covering view types, filters, iteration patterns, and performance optimization. Queries are the primary mechanism for accessing and manipulating component data across entities in a performant, safe manner.

For information about world management and entity lifecycle, see [World and Entity Management](#2.1). For details about component storage organization, see [Components and Storage](#2.2). For system execution that uses queries, see [System Execution](#3).

## Query Architecture Overview

Legion's query system is built around two fundamental concepts: **Views** and **Filters**. Views declare what component data to access and how to access it, while filters determine which entities should be included in query results.

### Core Query Components

```mermaid
graph TB
    subgraph "Query Construction"
        V["View Types<br/>(Read, Write, TryRead, TryWrite, Entity)"]
        F["Filter Types<br/>(ComponentFilter, TryComponentFilter, Any)"]
        Q["Query<V, F>"]
        
        V --> Q
        F --> Q
    end
    
    subgraph "Execution Pipeline"
        Q --> E["Query Evaluation"]
        E --> AM["Archetype Matching"]
        AM --> CF["Chunk Fetching"] 
        CF --> IT["Iterator Creation"]
    end
    
    subgraph "Access Patterns"
        IT --> CI["Chunk Iteration<br/>(iter_chunks_*)"]
        IT --> EI["Entity Iteration<br/>(iter_*, for_each_*)"]
        IT --> PI["Parallel Iteration<br/>(par_iter_*, par_for_each_*)"]
    end
```

Sources: [src/query.rs:1-104](), [src/internals/query/mod.rs:125-140]()

## View Types

Views define what component data to access and the access permissions required. Legion provides several view types for different access patterns.

### Basic View Types

| View Type | Access Pattern | Safety | Use Case |
|-----------|---------------|---------|----------|
| `Read<T>` | Immutable reference | Read-only | Query component data without modification |
| `Write<T>` | Mutable reference | Exclusive | Modify component data |
| `TryRead<T>` | Optional immutable | Read-only | Access components that may not exist |
| `TryWrite<T>` | Optional mutable | Exclusive | Modify components that may not exist |
| `Entity` | Entity identifier | Read-only | Access entity IDs alongside components |

### View Construction and Usage

```mermaid
graph LR
    subgraph "View Construction"
        T1["&T"] --> R["Read<T>"]
        T2["&mut T"] --> W["Write<T>"]
        T3["Option<&T>"] --> TR["TryRead<T>"]
        T4["Option<&mut T>"] --> TW["TryWrite<T>"]
    end
    
    subgraph "Query Creation"
        R --> Q1["<Read<Position>>::query()"]
        W --> Q2["<Write<Position>>::query()"]
        TR --> Q3["<TryRead<Position>>::query()"]
        TW --> Q4["<TryWrite<Position>>::query()"]
    end
    
    subgraph "Tuple Views"
        Q1 --> TV["<(Read<A>, Write<B>)>::query()"]
        Q2 --> TV
    end
```

Sources: [src/internals/query/view/mod.rs:30-48](), [src/internals/query/view/read.rs:22-41](), [src/internals/query/view/write.rs:22-40]()

### Read View Implementation

The `Read<T>` view provides immutable access to component data with optimized iteration paths for both grouped and indexed access patterns.

```mermaid
graph TD
    subgraph "Read<T> Architecture"
        RF["ReadFetch<T>"] --> CS["ComponentSlice<T>"]
        RF --> V["&u64 version"]
        RF --> C["&[T] components"]
        
        RI["ReadIter<T>"] --> I["Indexed Access"]
        RI --> G["Grouped Access"] 
        RI --> E["Empty Result"]
        
        I --> RF
        G --> RF
    end
    
    subgraph "Access Validation"
        CV["ComponentAccess::allows_read()"] --> VAL["View Validation"]
        VAL --> RF
    end
```

Sources: [src/internals/query/view/read.rs:84-110](), [src/internals/query/view/read.rs:144-156]()

### Write View Implementation

The `Write<T>` view provides mutable access with automatic version tracking for change detection.

```mermaid
graph TD
    subgraph "Write<T> Architecture"
        WF["WriteFetch<T>"] --> CSM["ComponentSliceMut<T>"]
        WF --> V["&mut u64 version"]
        WF --> C["&mut [T] components"]
        WF --> NV["u64 next_version"]
        
        WI["WriteIter<T>"] --> I["Indexed Access"]
        WI --> G["Grouped Access"]
        WI --> E["Empty Result"]
        
        I --> WF
        G --> WF
    end
    
    subgraph "Version Management"
        NV --> A["accepted()"]
        A --> VU["Version Update"]
    end
```

Sources: [src/internals/query/view/write.rs:84-109](), [src/internals/query/view/write.rs:144-157](), [src/internals/query/view/write.rs:225-228]()

## Filter System

Filters determine which entities are included in query results. They operate at both the archetype level (layout filters) and entity level (dynamic filters).

### Filter Types and Composition

```mermaid
graph TB
    subgraph "Core Filter Types"
        CF["ComponentFilter<T>"] --> LF["Layout Filter"]
        TCF["TryComponentFilter<T>"] --> LF
        CCF["ComponentChangedFilter<T>"] --> DF["Dynamic Filter"]
        ANY["Any"] --> LF
        PT["Passthrough"] --> DF
    end
    
    subgraph "Filter Composition"
        LF --> AND["And<L, R>"]
        DF --> AND
        AND --> NOT["Not<F>"]
        AND --> OR["Or<L, R>"]
    end
    
    subgraph "Query Integration"
        AND --> ETF["EntityFilterTuple<Layout, Dynamic>"]
        OR --> ETF
        NOT --> ETF
        ETF --> Q["Query<V, F>"]
    end
```

Sources: [src/internals/query/filter/mod.rs:86-96](), [src/query.rs:85-103]()

### Filter Functions

Legion provides several filter constructor functions for common filtering patterns.

| Function | Purpose | Example Usage |
|----------|---------|---------------|
| `component::<T>()` | Entities with component T | `.filter(component::<Position>())` |
| `maybe_changed::<T>()` | Entities where T may have changed | `.filter(maybe_changed::<Position>())` |
| `any()` | All entities (no filtering) | `.filter(any())` |
| `passthrough()` | Pass-through for composition | Internal use |

Sources: [src/internals/query/filter/filter_fns.rs](), [src/query.rs:85-103]()

## Query Construction and Execution

### Query Lifecycle

```mermaid
sequenceDiagram
    participant U as "User Code"
    participant Q as "Query<V, F>"
    participant E as "Query Evaluation"
    participant S as "Storage Accessor"  
    participant A as "Archetype Matching"
    participant F as "Fetch Creation"
    
    U->>Q: <View>::query()
    U->>Q: .filter(filter_fn)
    U->>Q: .iter_mut(&mut world)
    Q->>E: evaluate_query()
    E->>S: get_component_storage()
    E->>A: layout_index().search_from()
    A->>E: archetype indices
    E->>F: View::fetch()
    F->>Q: Iterator<ChunkView<Fetch>>
    Q->>U: Iterator<View::Element>
```

Sources: [src/internals/query/mod.rs:180-230](), [src/internals/query/mod.rs:341-396]()

### Archetype Matching and Caching

Query execution involves finding matching archetypes and caching results for performance.

```mermaid
graph TD
    subgraph "Query Cache System"
        WID["WorldId"] --> CM["Cache Lookup"]
        CM --> HIT["Cache Hit"]
        CM --> MISS["Cache Miss"]
        
        HIT --> UC["Use Cached Results"]
        MISS --> AS["Archetype Search"]
        
        AS --> UN["Unordered Search"]
        AS --> GRP["Group Match"]
        
        UN --> IDX["layout_index().search_from()"]
        GRP --> SG["SubGroup Access"]
        
        IDX --> CACHE["Update Cache"]
        SG --> CACHE
        CACHE --> QR["QueryResult"]
    end
```

Sources: [src/internals/query/mod.rs:180-230](), [src/internals/query/mod.rs:114-123]()

## Iteration Patterns

Legion provides multiple iteration patterns optimized for different use cases, from fine-grained entity access to bulk chunk processing.

### Iteration Method Hierarchy

```mermaid
graph TB
    subgraph "Chunk-Level Iteration"
        ICC["iter_chunks()"] --> CV["ChunkView<Fetch>"]
        ICCM["iter_chunks_mut()"] --> CV
        ICCU["iter_chunks_unchecked()"] --> CV
        
        CV --> CA["chunk.archetype()"]
        CV --> CS["chunk.component_slice::<T>()"]
        CV --> IC["chunk.into_components()"]
    end
    
    subgraph "Entity-Level Iteration"
        I["iter()"] --> E["View::Element"]
        IM["iter_mut()"] --> E
        IU["iter_unchecked()"] --> E
        
        FE["for_each()"] --> E
        FEM["for_each_mut()"] --> E
        FEU["for_each_unchecked()"] --> E
    end
    
    subgraph "Parallel Iteration"
        PI["par_iter()"] --> PE["Parallel Elements"]
        PIC["par_iter_chunks()"] --> PCV["Parallel ChunkViews"]
        PFE["par_for_each()"] --> PE
    end
```

Sources: [src/internals/query/mod.rs:415-471](), [src/internals/query/mod.rs:484-560](), [src/internals/query/mod.rs:668-760]()

### ChunkView Access Patterns

The `ChunkView` provides efficient access to component slices within a single archetype.

```mermaid
graph LR
    subgraph "ChunkView<Fetch>"
        CV["ChunkView"] --> A["archetype()"]
        CV --> CSL["component_slice::<T>()"]
        CV --> CSLM["component_slice_mut::<T>()"]
        CV --> ITC["into_components()"]
        CV --> IIE["into_iter_entities()"]
    end
    
    subgraph "Component Access"
        CSL --> OPT1["Option<&[T]>"]
        CSLM --> OPT2["Option<&mut [T]>"]
        ITC --> TD["Fetch::Data"]
        IIE --> ZIP["Iterator<(Entity, Components)>"]
    end
```

Sources: [src/internals/query/mod.rs:763-849](), [tests/query_api.rs:806-810]()

## Performance Optimization

### Grouped vs Indexed Access

Legion optimizes query performance through two access patterns based on component group configuration.

```mermaid
graph TD
    subgraph "Access Pattern Selection"
        QE["Query Evaluation"] --> GM["Group Matching"]
        GM --> MATCH["Group Match Found"]
        GM --> NOMATCH["No Group Match"]
        
        MATCH --> GA["Grouped Access"]
        NOMATCH --> IA["Indexed Access"]
    end
    
    subgraph "Grouped Access Benefits"
        GA --> CO["Contiguous Memory"]
        GA --> CL["Cache Locality"] 
        GA --> RL["Reduced Lookups"]
    end
    
    subgraph "Indexed Access"
        IA --> AL["Archetype Lookup"]
        AL --> CM["Component Mapping"]
        CM --> FC["Fetch Creation"]
    end
```

Sources: [src/internals/query/mod.rs:185-225](), [src/internals/query/view/read.rs:99-109](), [src/internals/query/view/write.rs:99-109]()

### Parallel Query Execution

When the `parallel` feature is enabled, Legion provides parallel iteration capabilities.

```mermaid
graph TB
    subgraph "Parallel Query Architecture"
        PQ["Parallel Query"] --> PCI["ParChunkIter"]
        PCI --> WS["Work Splitting"]
        WS --> TP["Thread Pool (Rayon)"]
        
        TP --> T1["Thread 1<br/>Chunk Range"]
        TP --> T2["Thread 2<br/>Chunk Range"] 
        TP --> T3["Thread N<br/>Chunk Range"]
        
        T1 --> R1["Results 1"]
        T2 --> R2["Results 2"]
        T3 --> R3["Results N"]
        
        R1 --> C["Collect"]
        R2 --> C
        R3 --> C
    end
```

Sources: [src/internals/query/par_iter.rs](), [src/internals/query/mod.rs:406-413](), [tests/query_api.rs:116-170]()

## Safety and Access Control

### SubWorld Integration

Queries integrate with Legion's SubWorld system to provide safe concurrent access to different parts of the world.

```mermaid
graph TD
    subgraph "SubWorld Access Control"
        SW["SubWorld"] --> CA["ComponentAccess"]
        SW --> AA["ArchetypeAccess"]
        
        CA --> AR["allows_read()"]
        CA --> AW["allows_write()"]
        AA --> VAA["validate_archetype_access()"]
    end
    
    subgraph "Query Validation"
        Q["Query<V, F>"] --> VVA["View::validate_access()"]
        VVA --> AR
        VVA --> AW
        
        Q --> ESA["EntityStore Access"]
        ESA --> VAA
    end
    
    subgraph "Safety Guarantees"
        VVA --> NS["No Mutable Aliasing"]
        VAA --> PA["Partition Access"]
        NS --> SC["Safe Concurrency"]
        PA --> SC
    end
```

Sources: [src/internals/subworld.rs:52-147](), [src/internals/subworld.rs:248-261](), [src/internals/query/view/mod.rs:89-90]()

### Access Permission Types

Legion enforces component access permissions through a type-safe permission system.

| Permission Type | Read Access | Write Access | Concurrency |
|----------------|-------------|--------------|-------------|
| `ComponentAccess::All` | All components | All components | Exclusive |
| `ComponentAccess::Allow` | Listed components | Listed components | Controlled |
| `ComponentAccess::Disallow` | All except listed | All except listed | Shared |

Sources: [src/internals/subworld.rs:52-80](), [src/internals/subworld.rs:84-146]()

## Error Handling

### Query Access Errors

```mermaid
graph TD
    subgraph "Query Error Types"
        EAE["EntityAccessError"] --> ENF["EntityNotFound"]
        EAE --> AD["AccessDenied"]
        EAE --> CE["ComponentError"]
    end
    
    subgraph "Error Sources"
        ENF --> EL["Entity Lookup Failed"]
        AD --> PA["Permission Denied"]
        AD --> AA["Archetype Access Denied"]
        CE --> CT["Component Type Mismatch"]
    end
    
    subgraph "Error Handling"
        Q["Query Methods"] --> R["Result<T, EntityAccessError>"]
        R --> OK["Ok(data)"]
        R --> ERR["Err(error)"]
    end
```

Sources: [src/internals/world/mod.rs](), [src/internals/query/mod.rs:254-301](), [src/internals/query/mod.rs:304-328]()

This comprehensive query system provides the foundation for efficient, safe, and flexible entity data access in Legion ECS, supporting everything from simple component reads to complex parallel processing workflows.

---

# Page: System Execution

# System Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/internals/entity.rs
- src/internals/systems/command.rs
- src/internals/systems/schedule.rs
- src/internals/systems/system.rs
- src/lib.rs
- src/query.rs
- src/storage.rs

</details>



System execution in Legion provides the computational framework for processing entity data within the ECS architecture. This document covers how systems are defined, organized into schedules, executed (potentially in parallel), and how they interact with world data through queries and command buffers.

For information about defining individual systems and their scheduling, see [System Definition and Scheduling](#3.1). For details about the procedural macros that simplify system creation, see [Code Generation and Macros](#3.2). For managing shared global data that systems access, see [Resource Management](#3.3).

## System Overview

In Legion, a system is a unit of computational logic that operates on entity data. Systems are implemented as functions that receive access to queries, resources, and command buffers. The core system abstraction is defined by the `Runnable` trait in [src/internals/systems/schedule.rs:43-78]().

**System Architecture**

```mermaid
graph TB
    subgraph "System Definition"
        SystemBuilder["SystemBuilder"]
        SystemFn["SystemFn trait"]
        System["System&lt;R,Q,F&gt;"]
    end
    
    subgraph "System Organization"
        Schedule["Schedule"]
        Builder["Builder"]
        Executor["Executor"]
        Step["Step enum"]
    end
    
    subgraph "Execution Interface"
        Runnable["Runnable trait"]
        ParallelRunnable["ParallelRunnable trait"]
        SystemBox["SystemBox"]
    end
    
    subgraph "Data Access"
        QuerySet["QuerySet trait"]
        ResourceSet["ResourceSet trait"]
        CommandBuffer["CommandBuffer"]
        SubWorld["SubWorld"]
    end
    
    SystemBuilder --> System
    SystemFn --> System
    System -.-> Runnable
    Runnable -.-> ParallelRunnable
    
    Builder --> Schedule
    Schedule --> Step
    Step --> Executor
    Executor --> SystemBox
    SystemBox --> ParallelRunnable
    
    System -.-> QuerySet
    System -.-> ResourceSet
    System -.-> CommandBuffer
    System -.-> SubWorld
```

Sources: [src/internals/systems/system.rs:126-134](), [src/internals/systems/schedule.rs:42-78](), [src/internals/systems/schedule.rs:415-494]()

## System Definition

Systems are created using the `SystemBuilder` pattern, which provides a fluent API for specifying system dependencies and behavior. The builder accumulates queries and resource access requirements before constructing the final `System` instance.

**System Construction Flow**

```mermaid
graph LR
    subgraph "Builder Pattern"
        SB_new["SystemBuilder::new()"]
        SB_query["with_query()"]
        SB_read["read_resource()"]
        SB_write["write_resource()"]
        SB_build["build()"]
    end
    
    subgraph "Generated System"
        SystemStruct["System&lt;R,Q,F&gt;"]
        SystemAccess["SystemAccess"]
        Permissions["Permissions"]
    end
    
    subgraph "Runtime Components"
        ArchetypeAccess["ArchetypeAccess"]
        CommandBufferMap["HashMap&lt;WorldId, CommandBuffer&gt;"]
    end
    
    SB_new --> SB_query
    SB_query --> SB_read
    SB_read --> SB_write
    SB_write --> SB_build
    
    SB_build --> SystemStruct
    SB_build --> SystemAccess
    SystemAccess --> Permissions
    
    SystemStruct --> ArchetypeAccess
    SystemStruct --> CommandBufferMap
```

The `SystemBuilder` tracks component and resource access patterns through `Permissions<ComponentTypeId>` and `Permissions<ResourceTypeId>` as seen in [src/internals/systems/system.rs:260-266](). This information is used for dependency analysis during schedule construction.

Sources: [src/internals/systems/system.rs:233-452](), [src/internals/systems/system.rs:82-87]()

## System Organization and Scheduling

Systems are organized into `Schedule` instances, which define the execution order and manage parallelization. The schedule builder collects systems and creates `Executor` instances that handle the actual execution coordination.

**Schedule Structure**

```mermaid
graph TB
    subgraph "Schedule Building"
        ScheduleBuilder["Schedule::builder()"]
        BuilderAddSystem["Builder::add_system()"]
        BuilderFlush["Builder::flush()"]
        BuilderBuild["Builder::build()"]
    end
    
    subgraph "Schedule Steps"
        StepSystems["Step::Systems(Executor)"]
        StepFlush["Step::FlushCmdBuffers"]
        StepThreadLocal["Step::ThreadLocalSystem"]
        StepThreadLocalFn["Step::ThreadLocalFn"]
    end
    
    subgraph "Executor Components"
        ExecutorSystems["Vec&lt;SystemBox&gt;"]
        StaticDeps["static_dependants"]
        DynamicDeps["dynamic_dependants"]
        DependencyCounts["static_dependency_counts"]
    end
    
    ScheduleBuilder --> BuilderAddSystem
    BuilderAddSystem --> BuilderFlush
    BuilderFlush --> BuilderBuild
    
    BuilderBuild --> StepSystems
    BuilderBuild --> StepFlush
    BuilderBuild --> StepThreadLocal
    BuilderBuild --> StepThreadLocalFn
    
    StepSystems --> ExecutorSystems
    StepSystems --> StaticDeps
    StepSystems --> DynamicDeps
    StepSystems --> DependencyCounts
```

The `Executor` performs dependency analysis by examining resource and component access patterns from each system's `reads()` and `writes()` methods as implemented in [src/internals/systems/schedule.rs:146-158]().

Sources: [src/internals/systems/schedule.rs:415-494](), [src/internals/systems/schedule.rs:496-506](), [src/internals/systems/schedule.rs:86-413]()

## Execution Model

System execution follows a multi-phase process: preparation, dependency resolution, parallel execution, and command buffer flushing. The execution model differs based on whether the `parallel` feature is enabled.

**Parallel Execution Flow**

```mermaid
graph TD
    subgraph "Preparation Phase"
        PrepareCall["system.prepare(world)"]
        FilterArchetypes["filter_archetypes()"]
        ArchetypeAccess["ArchetypeAccess::Some(bitset)"]
    end
    
    subgraph "Dependency Analysis"
        StaticDeps["Static Dependencies"]
        DynamicDeps["Dynamic Dependencies"]
        ArchetypeIntersect["Archetype Intersection"]
        DependencyCount["Dependency Counting"]
    end
    
    subgraph "Parallel Execution"
        RayonJoin["rayon::join()"]
        RunRecursive["run_recursive()"]
        SystemExecution["system.run_unsafe()"]
        DependencyDecrement["awaiting.fetch_sub()"]
    end
    
    subgraph "Command Processing"
        CommandFlush["flush_command_buffers()"]
        WorldWritable["WorldWritable::write()"]
    end
    
    PrepareCall --> FilterArchetypes
    FilterArchetypes --> ArchetypeAccess
    
    ArchetypeAccess --> StaticDeps
    StaticDeps --> DynamicDeps
    DynamicDeps --> ArchetypeIntersect
    ArchetypeIntersect --> DependencyCount
    
    DependencyCount --> RayonJoin
    RayonJoin --> RunRecursive
    RunRecursive --> SystemExecution
    SystemExecution --> DependencyDecrement
    DependencyDecrement --> RunRecursive
    
    SystemExecution --> CommandFlush
    CommandFlush --> WorldWritable
```

The parallel execution implementation uses atomic counters for dependency tracking and recursive execution to cascade through the dependency graph as seen in [src/internals/systems/schedule.rs:401-412]().

Sources: [src/internals/systems/schedule.rs:314-383](), [src/internals/systems/schedule.rs:401-412](), [src/internals/systems/schedule.rs:385-394]()

## Command Buffers

Command buffers provide deferred write operations to avoid conflicts during parallel system execution. Systems queue operations like entity creation, deletion, and component modifications through the `CommandBuffer` API.

**Command Buffer Architecture**

| Command Type | Implementation | Purpose |
|--------------|----------------|---------|
| `InsertBufferedCommand<T>` | Entity creation with pre-allocated IDs | Bulk entity insertion |
| `DeleteEntityCommand` | Single entity removal | Entity deletion |
| `AddComponentCommand<C>` | Component addition to entity | Component attachment |
| `RemoveComponentCommand<C>` | Component removal from entity | Component detachment |
| `ExecMutWorld` | Arbitrary world mutation | Custom operations |

```mermaid
graph LR
    subgraph "System Execution"
        SystemRun["system.run_unsafe()"]
        CommandQueue["command.push()"]
        CommandBuffer["CommandBuffer"]
    end
    
    subgraph "Command Types"
        WorldWritable["WorldWritable trait"]
        InsertCmd["InsertBufferedCommand"]
        DeleteCmd["DeleteEntityCommand"]
        AddCompCmd["AddComponentCommand"]
        RemoveCompCmd["RemoveComponentCommand"]
    end
    
    subgraph "Flush Process"
        FlushCall["command_buffer.flush()"]
        WorldWrite["WorldWritable::write()"]
        WorldUpdate["world.extend() / world.remove()"]
    end
    
    SystemRun --> CommandQueue
    CommandQueue --> CommandBuffer
    
    CommandBuffer --> WorldWritable
    WorldWritable -.-> InsertCmd
    WorldWritable -.-> DeleteCmd
    WorldWritable -.-> AddCompCmd
    WorldWritable -.-> RemoveCompCmd
    
    CommandBuffer --> FlushCall
    FlushCall --> WorldWrite
    WorldWrite --> WorldUpdate
```

Command buffers maintain entity allocation state through the `Allocate` iterator and track pending insertions in a `SmallVec<[Entity; 64]>` as shown in [src/internals/systems/command.rs:260-265]().

Sources: [src/internals/systems/command.rs:234-387](), [src/internals/systems/command.rs:36-40](), [src/internals/systems/command.rs:283-300]()

## Data Access Patterns

Systems access world data through three primary mechanisms: queries for component data, resource fetching for global state, and subworld splitting for fine-grained access control.

**Access Control Flow**

```mermaid
graph TB
    subgraph "System Access Declaration"
        ResourceAccess["Permissions&lt;ResourceTypeId&gt;"]
        ComponentAccess["Permissions&lt;ComponentTypeId&gt;"]
        SystemAccess["SystemAccess"]
    end
    
    subgraph "Runtime Access"
        SubWorldSplit["SubWorld::new_unchecked()"]
        ComponentAccessAllow["ComponentAccess::Allow"]
        ResourceFetch["ResourceSet::fetch_unchecked()"]
        QueryExecution["query.iter_mut()"]
    end
    
    subgraph "Safety Guarantees"
        ArchetypeBitset["ArchetypeAccess::bitset()"]
        PermissionCheck["component_access validation"]
        BorrowChecking["ECS-level borrow checking"]
    end
    
    ResourceAccess --> SystemAccess
    ComponentAccess --> SystemAccess
    
    SystemAccess --> SubWorldSplit
    SystemAccess --> ResourceFetch
    
    SubWorldSplit --> ComponentAccessAllow
    ComponentAccessAllow --> QueryExecution
    
    SubWorldSplit --> ArchetypeBitset
    ArchetypeBitset --> PermissionCheck
    PermissionCheck --> BorrowChecking
```

The system execution model ensures safety through compile-time dependency analysis and runtime access validation. The `SubWorld` abstraction provides controlled access to world data based on the system's declared permissions as implemented in [src/internals/systems/system.rs:186-188]().

Sources: [src/internals/systems/system.rs:174-196](), [src/internals/systems/system.rs:28-31](), [src/internals/systems/system.rs:82-87]()

---

# Page: System Definition and Scheduling

# System Definition and Scheduling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/internals/entity.rs
- src/internals/systems/command.rs
- src/internals/systems/schedule.rs
- src/internals/systems/system.rs
- src/lib.rs
- src/query.rs
- src/storage.rs
- tests/systems_basic.rs
- tests/systems_failures.rs
- tests/systems_for_each.rs
- tests/systems_par_for_each.rs

</details>



This page covers how to define computational logic as systems and organize them into schedules for execution within the Legion ECS framework. Systems are units of work that process entity data and shared resources, while schedules manage their execution order and parallelization.

For information about querying entity data within systems, see [Queries and Data Access](#2.3). For details about resource management, see [Resource Management](#3.3). For the procedural macros that simplify system definition, see [Code Generation and Macros](#3.2).

## System Definition Approaches

Legion provides two primary approaches for defining systems: the high-level `#[system]` procedural macro and the low-level `SystemBuilder` API.

### Procedural Macro Approach

The `#[system]` macro automatically generates system implementations from annotated functions:

```rust
#[system(for_each)]
fn update_positions(pos: &mut Position, vel: &Velocity, #[resource] time: &Time) {
    pos.x += vel.dx * time.elapsed_seconds;
    pos.y += vel.dy * time.elapsed_seconds;
}
```

The macro supports three execution modes:
- Basic systems that receive queries and resources
- `for_each` systems that iterate over component tuples
- `par_for_each` systems that enable parallel iteration

Sources: [src/lib.rs:150-175](), [tests/systems_basic.rs:1-206](), [tests/systems_for_each.rs:1-86](), [tests/systems_par_for_each.rs:1-62]()

### SystemBuilder Approach

The `SystemBuilder` provides fine-grained control over system construction:

```rust
let system = SystemBuilder::new("movement_system")
    .read_resource::<Time>()
    .with_query(<(&mut Position, &Velocity)>::query())
    .build(|cmd, world, resources, queries| {
        // System implementation
    });
```

This approach allows explicit declaration of resource and component access patterns, enabling better optimization and dependency analysis.

Sources: [src/internals/systems/system.rs:233-452]()

## System Architecture

The following diagram shows the relationship between system definition components:

```mermaid
graph TB
    subgraph "System Definition"
        SM["#[system] Macro"]
        SB["SystemBuilder"]
        SF["System Function"]
    end
    
    subgraph "Core Types"
        S["System&lt;R, Q, F&gt;"]
        R["Runnable trait"]
        SA["SystemAccess"]
        SI["SystemId"]
    end
    
    subgraph "Execution Context"
        CB["CommandBuffer"]
        SW["SubWorld"]
        RS["Resources"]
        QS["QuerySet"]
    end
    
    SM -->|"generates"| S
    SB -->|"builds"| S
    SF -->|"implements"| R
    S -->|"implements"| R
    S -->|"contains"| SA
    S -->|"identified by"| SI
    
    R -->|"accesses"| CB
    R -->|"accesses"| SW
    R -->|"accesses"| RS
    R -->|"uses"| QS
```

Sources: [src/internals/systems/system.rs:119-197](), [src/internals/systems/schedule.rs:42-78]()

## Schedule Construction

Schedules organize systems into execution sequences using the `Builder` pattern:

### Builder API

The `Schedule::builder()` creates a `Builder` instance that accumulates systems and execution steps:

| Method | Purpose | Thread Safety |
|--------|---------|---------------|
| `add_system()` | Adds a parallel-safe system | Send + Sync |
| `add_thread_local()` | Adds a thread-local system | Main thread only |
| `add_thread_local_fn()` | Adds a thread-local closure | Main thread only |
| `flush()` | Forces command buffer flush | N/A |

### Execution Steps

Schedules consist of different step types defined in the `Step` enum:

- `Systems(Executor)` - Batch of parallelizable systems
- `FlushCmdBuffers` - Command buffer flush point  
- `ThreadLocalFn` - Main thread function execution
- `ThreadLocalSystem` - Main thread system execution

Sources: [src/internals/systems/schedule.rs:415-484](), [src/internals/systems/schedule.rs:496-521]()

## Parallel Execution Model

The `Executor` manages parallel system execution while maintaining ordering constraints:

```mermaid
graph TB
    subgraph "Dependency Analysis"
        RA["Resource Access"]
        CA["Component Access"] 
        SD["Static Dependencies"]
        DD["Dynamic Dependencies"]
    end
    
    subgraph "Execution Phases"
        PP["Prepare Phase"]
        DP["Dependency Resolution"]
        EP["Execution Phase"]
        FP["Flush Phase"]
    end
    
    subgraph "Parallel Execution"
        ST["Static Dependency Tree"]
        AR["Archetype Resolution"]
        RE["Recursive Execution"]
    end
    
    RA -->|"creates"| SD
    CA -->|"creates"| DD
    SD -->|"input to"| ST
    DD -->|"resolved in"| AR
    
    PP -->|"filters archetypes"| DP
    DP -->|"builds dependency tree"| EP
    EP -->|"executes recursively"| RE
    EP -->|"followed by"| FP
```

### Dependency Resolution

The executor performs two-phase dependency analysis:

1. **Static Dependencies**: Based on resource access conflicts, computed at schedule build time
2. **Dynamic Dependencies**: Based on archetype access conflicts, resolved at execution time

When the `parallel` feature is enabled, systems with no outstanding dependencies execute concurrently using Rayon's parallel iterators.

Sources: [src/internals/systems/schedule.rs:149-274](), [src/internals/systems/schedule.rs:314-382]()

## System Traits and Interfaces

### Runnable Trait

All systems must implement the `Runnable` trait, which defines the system execution interface:

```rust
pub trait Runnable {
    fn name(&self) -> Option<&SystemId>;
    fn reads(&self) -> (&[ResourceTypeId], &[ComponentTypeId]);
    fn writes(&self) -> (&[ResourceTypeId], &[ComponentTypeId]);
    fn prepare(&mut self, world: &World);
    fn accesses_archetypes(&self) -> &ArchetypeAccess;
    unsafe fn run_unsafe(&mut self, world: &World, resources: &UnsafeResources);
    fn command_buffer_mut(&mut self, world: WorldId) -> Option<&mut CommandBuffer>;
}
```

### QuerySet Trait  

The `QuerySet` trait abstracts over tuples of queries, enabling systems to declare multiple query dependencies:

```rust
pub trait QuerySet: Send + Sync {
    fn filter_archetypes(&mut self, world: &World, archetypes: &mut BitSet);
}
```

Sources: [src/internals/systems/schedule.rs:42-78](), [src/internals/systems/system.rs:28-80]()

## Command Buffer Integration

Systems use `CommandBuffer` instances to queue deferred world modifications:

```mermaid
graph LR
    subgraph "System Execution"
        SE["System Execution"]
        CB["CommandBuffer"]
        WW["WorldWritable"]
    end
    
    subgraph "Command Types"
        IC["InsertCommand"]
        DC["DeleteEntityCommand"]
        AC["AddComponentCommand"]
        RC["RemoveComponentCommand"]
        EM["ExecMutWorld"]
    end
    
    subgraph "Flush Process"
        FP["Flush Phase"]
        WM["World Modification"]
        RM["Resource Modification"]
    end
    
    SE -->|"writes to"| CB
    CB -->|"contains"| WW
    WW -->|"implements"| IC
    WW -->|"implements"| DC
    WW -->|"implements"| AC
    WW -->|"implements"| RC
    CB -->|"contains"| EM
    
    CB -->|"flushed during"| FP
    FP -->|"applies"| WM
    FP -->|"applies"| RM
```

Command buffers ensure that world modifications are applied at safe points during schedule execution, preventing data races and maintaining consistency.

Sources: [src/internals/systems/command.rs:234-387](), [src/internals/systems/schedule.rs:385-394]()

## Thread Safety and Execution Modes

Legion distinguishes between parallel-safe and thread-local systems:

### Parallel Systems

Systems implementing `ParallelRunnable` (which requires `Send + Sync`) can execute concurrently. They are added via `Builder::add_system()` and managed by the `Executor`.

### Thread-Local Systems

Systems that are `!Send` or `!Sync` must execute on the main thread. They are added via `Builder::add_thread_local()` and execute sequentially during schedule execution.

The scheduler automatically handles the transition between parallel and thread-local execution phases.

Sources: [src/internals/systems/schedule.rs:31-34](), [src/internals/systems/schedule.rs:463-476](), [tests/systems_basic.rs:41-58]()

---

# Page: Code Generation and Macros

# Code Generation and Macros

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- codegen/Cargo.toml
- codegen/src/lib.rs
- tests/failures/par_mut_command.rs
- tests/failures/par_mut_command.stderr
- tests/failures/par_mut_resource.rs
- tests/failures/par_mut_resource.stderr
- tests/failures/par_mut_world.rs
- tests/failures/par_mut_world.stderr
- tests/systems_basic.rs
- tests/systems_failures.rs
- tests/systems_for_each.rs
- tests/systems_par_for_each.rs

</details>



The Legion ECS framework provides procedural macros to simplify system definition and reduce boilerplate code. This page covers the code generation infrastructure, primarily the `#[system]` macro that transforms user-defined functions into executable ECS systems.

For information about how systems are executed and scheduled, see [System Definition and Scheduling](#3.1). For details about the underlying system execution infrastructure, see [SubWorld and Permissions](#5.1).

## Purpose and Architecture

The Legion codegen system eliminates the need for manual system construction by automatically generating the necessary boilerplate code. The core component is the `#[system]` procedural macro, which analyzes function signatures and attributes to produce complete system implementations.

### Macro Processing Pipeline

```mermaid
graph TD
    UF["User Function with #[system]"] --> PA["Parse Attributes"]
    PA --> PS["Parse Signature"] 
    PS --> V["Validate Parameters"]
    V --> CG["Code Generation"]
    CG --> SC["System Constructor"]
    
    PA --> AT["SystemAttr Structure"]
    PS --> SIG["Sig Structure"] 
    V --> CFG["Config Structure"]
    CG --> TST["TokenStream Output"]
    
    AT --> CFG
    SIG --> CFG
    CFG --> CG
```

Sources: [codegen/src/lib.rs:158-184](), [codegen/src/lib.rs:240-303](), [codegen/src/lib.rs:305-489]()

## System Types

The `#[system]` macro supports three distinct system execution patterns, each optimized for different use cases.

### System Type Characteristics

| Type | Query Required | Parallel Execution | Component Access | Resource Access |
|------|---------------|-------------------|------------------|-----------------|
| `simple` | No | No | Via SubWorld | Full |
| `for_each` | Yes | No | Direct parameters | Full |
| `par_for_each` | Yes | Yes | Direct parameters | Read-only |

### System Type Processing Flow

```mermaid
graph TD
    ST["SystemType Enum"] --> Simple["Simple"]
    ST --> ForEach["ForEach"] 
    ST --> ParForEach["ParForEach"]
    
    Simple --> SB["SystemBuilder::new()"]
    ForEach --> QG["Query Generation"]
    ParForEach --> PQG["Parallel Query Generation"]
    
    QG --> FE["for_each_mut() call"]
    PQG --> PFE["par_for_each_mut() call"]
    
    SB --> Build["build() closure"]
    FE --> Build
    PFE --> Build
```

Sources: [codegen/src/lib.rs:511-532](), [codegen/src/lib.rs:518-525](), [codegen/src/lib.rs:806-824]()

## Parameter Types and Attributes

The macro recognizes specific parameter patterns and transforms them into appropriate system access patterns.

### Parameter Classification

```mermaid
graph TD
    Param["Function Parameter"] --> TypeCheck{"Parameter Type?"}
    
    TypeCheck --> Ref["Reference Type"]
    TypeCheck --> Opt["Option<Reference>"]
    TypeCheck --> Other["Other Types"]
    
    Ref --> AttrCheck{"Has Attribute?"}
    AttrCheck --> Resource["#[resource]"]
    AttrCheck --> State["#[state]"]
    AttrCheck --> None["No Attribute"]
    
    Resource --> ResParam["Parameter::Resource"]
    State --> StateParam["Parameter::State"]
    None --> CompCheck{"Component/System Type?"}
    
    CompCheck --> CB["CommandBuffer"]
    CompCheck --> SW["SubWorld"]
    CompCheck --> Q["Query"]
    CompCheck --> E["Entity"]
    CompCheck --> Comp["Component"]
    
    Opt --> TryComp["TryRead/TryWrite"]
```

Sources: [codegen/src/lib.rs:534-545](), [codegen/src/lib.rs:315-489](), [codegen/src/lib.rs:491-494]()

### Supported Parameter Patterns

The macro recognizes these parameter patterns in function signatures:

- **Resources**: `#[resource] resource: &ResourceType` or `#[resource] resource: &mut ResourceType`
- **State**: `#[state] state: &StateType` or `#[state] state: &mut StateType`  
- **Components**: `component: &ComponentType` or `component: &mut ComponentType`
- **Optional Components**: `component: Option<&ComponentType>` or `component: Option<&mut ComponentType>`
- **System Access**: `world: &SubWorld`, `cmd: &mut CommandBuffer`, `query: &mut Query<QueryType>`
- **Entity Access**: `entity: &Entity`

Sources: [codegen/src/lib.rs:423-455](), [codegen/src/lib.rs:332-422]()

## Code Generation Process

The macro transforms user functions through a multi-stage process that validates parameters, constructs queries, and generates system builder code.

### Generated System Constructor

```mermaid
graph LR
    UserFn["fn my_system()"] --> Macro["#[system] macro"]
    Macro --> GenFn["fn my_system_system()"]
    
    GenFn --> SB["SystemBuilder::new()"]
    SB --> Perms["Component/Resource permissions"]
    Perms --> Query["Query construction"]
    Query --> Build["build() closure"]
    Build --> Runnable["impl Runnable"]
```

### Component Access Translation

The macro automatically translates component references into appropriate query types:

- `&ComponentType` → `Read<ComponentType>`
- `&mut ComponentType` → `Write<ComponentType>`
- `Option<&ComponentType>` → `TryRead<ComponentType>`
- `Option<&mut ComponentType>` → `TryWrite<ComponentType>`

Sources: [codegen/src/lib.rs:341-362](), [codegen/src/lib.rs:446-452]()

### Generated Code Structure

For a typical `for_each` system, the macro generates:

1. **Permission declarations**: `.read_component::<T>()`, `.write_component::<T>()`
2. **Query construction**: `<(Views...)>::query().filter(...)`
3. **Execution wrapper**: `query.for_each_mut(world, |components| { ... })`
4. **Parameter binding**: Maps function parameters to query results and resources

Sources: [codegen/src/lib.rs:850-863](), [codegen/src/lib.rs:702-713](), [codegen/src/lib.rs:806-824]()

## Validation and Error Handling

The macro performs comprehensive validation to catch common mistakes at compile time.

### Validation Rules

```mermaid
graph TD
    Val["Validation Process"] --> ST["System Type Check"]
    Val --> PC["Parameter Compatibility"] 
    Val --> GC["Generic Constraints"]
    Val --> AC["Access Consistency"]
    
    ST --> STC1["Simple: No component params"]
    ST --> STC2["ForEach: Requires components"]
    ST --> STC3["ParForEach: No mut access"]
    
    PC --> SW["SubWorld permissions"]
    PC --> MR["Mutable references"]
    PC --> QT["Query types"]
    
    GC --> LT["No lifetime params"]
    AC --> WP["World permissions"]
```

### Common Error Patterns

The macro catches and reports specific error conditions:

- **`par_for_each` restrictions**: Cannot accept mutable world, resource, or command buffer references
- **Permission consistency**: SubWorld access requires component permissions or queries
- **Query parameter validation**: Queries must be mutable references
- **Component parameter validation**: Optional components must wrap references

Sources: [codegen/src/lib.rs:607-685](), [codegen/src/lib.rs:186-238](), [tests/failures/par_mut_resource.stderr:1-8]()

## Usage Examples

### Basic System Types

**Simple System** (runs once per execution):
```rust
#[system]
fn update_time(#[resource] time: &mut GameTime) {
    time.tick();
}
```

**For Each System** (iterates over matching entities):
```rust
#[system(for_each)]
fn update_positions(pos: &mut Position, vel: &Velocity, #[resource] dt: &DeltaTime) {
    pos.x += vel.x * dt.seconds;
    pos.y += vel.y * dt.seconds;
}
```

**Parallel For Each System** (parallel iteration):
```rust
#[system(par_for_each)]
fn calculate_forces(pos: &Position, mass: &Mass, #[resource] gravity: &Gravity) -> Force {
    Force::new(0.0, -gravity.strength * mass.value)
}
```

Sources: [tests/systems_basic.rs:18-22](), [tests/systems_for_each.rs:67-73](), [tests/systems_par_for_each.rs:42-49]()

### Advanced Features

**Generic Systems**:
```rust
#[system(for_each)]
fn debug_component<T: Component + Debug>(component: &T) {
    println!("{:?}", component);
}
```

**Systems with State**:
```rust
#[system]
fn stateful_counter(#[state] counter: &mut usize) {
    *counter += 1;
    println!("Count: {}", counter);
}
```

**Systems with Filters**:
```rust
#[system(for_each)]
#[filter(maybe_changed::<Position>())]
fn sync_transforms(pos: &Position, transform: &mut Transform) {
    transform.translation = pos.into();
}
```

Sources: [tests/systems_basic.rs:118-131](), [tests/systems_basic.rs:153-158](), [codegen/src/lib.rs:106-120]()

### Generated Constructor Usage

The macro creates constructor functions that integrate with the scheduling system:

```rust
let schedule = Schedule::builder()
    .add_system(update_time_system())
    .add_system(update_positions_system())
    .add_system(debug_component_system::<Health>())
    .add_system(stateful_counter_system(0usize))
    .build();
```

Sources: [tests/systems_basic.rs:21](), [tests/systems_basic.rs:157](), [tests/systems_basic.rs:129]()

## Implementation Details

### Core Structures

The macro implementation centers around these key structures:

- **`SystemAttr`**: Parsed macro attributes (constructor name, system type)
- **`Sig`**: Analyzed function signature with categorized parameters  
- **`Config`**: Complete system configuration ready for code generation
- **`Parameter`**: Enumeration of all supported parameter types

Sources: [codegen/src/lib.rs:240-253](), [codegen/src/lib.rs:305-313](), [codegen/src/lib.rs:547-554](), [codegen/src/lib.rs:534-545]()

### TokenStream Generation

The final code generation produces a `TokenStream` containing:

1. **Constructor function**: Named `{original_name}_system` by default
2. **SystemBuilder chain**: Configures permissions and queries
3. **Execution closure**: Wraps the original function with ECS integration
4. **Original function**: Preserved with `#[allow(dead_code)]`

The generated constructor returns `impl Runnable`, making it compatible with Legion's scheduling system.

Sources: [codegen/src/lib.rs:688-891](), [codegen/src/lib.rs:177-183]()

---

# Page: Resource Management

# Resource Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/ci.yml
- .gitignore
- src/internals/systems/resources.rs
- src/lib.rs
- src/query.rs
- src/storage.rs
- src/systems.rs

</details>



Resource management in Legion provides a system for storing and accessing shared global data that systems can use. Resources are singleton values that exist independently of entities and components, allowing systems to share state, configuration, and external interfaces such as rendering contexts, input handlers, or game timers.

This document covers the resource storage container, access patterns, thread safety mechanisms, and integration with the system execution framework. For information about how systems are defined and scheduled, see [System Definition and Scheduling](#3.1). For details about how resources are accessed within system functions, see [Code Generation and Macros](#3.2).

## Resource Types and Identification

Every resource in Legion must implement the `Resource` trait, which is a blanket implementation for any type that is `'static`. The library uses `ResourceTypeId` to uniquely identify each resource type using Rust's `TypeId` system.

```mermaid
graph TB
    subgraph "Resource Type System"
        Resource["`Resource`<br/>trait"]
        ResourceTypeId["`ResourceTypeId`<br/>struct"]
        TypeId["`std::any::TypeId`"]
        
        Resource --> ResourceTypeId
        ResourceTypeId --> TypeId
    end
    
    subgraph "Concrete Resource Types"
        GameTime["`GameTime`<br/>struct"]
        RenderContext["`RenderContext`<br/>struct"]
        InputState["`InputState`<br/>struct"]
        
        GameTime --> Resource
        RenderContext --> Resource
        InputState --> Resource
    end
```

**Resource Type Identification**
Sources: [src/internals/systems/resources.rs:22-63]()

The `ResourceTypeId` struct wraps Rust's `TypeId` and provides debug information in debug builds. Each resource type gets a unique identifier that enables type-safe storage and retrieval from the resource container.

## Resource Storage Architecture

The resource storage system uses a three-layer architecture to provide safe access while supporting both single-threaded and multi-threaded scenarios.

```mermaid
graph TB
    subgraph "Storage Layers"
        Resources["`Resources`<br/>!Send !Sync"]
        UnsafeResources["`UnsafeResources`<br/>Send + Sync"]
        ResourceCell["`ResourceCell`<br/>AtomicRefCell wrapper"]
        HashMap["`HashMap<ResourceTypeId, ResourceCell>`"]
        
        Resources --> UnsafeResources
        UnsafeResources --> HashMap
        HashMap --> ResourceCell
    end
    
    subgraph "Access Patterns"
        SyncResources["`SyncResources`<br/>Thread-safe accessor"]
        ReadAccess["`Read<T>`<br/>Immutable access"]
        WriteAccess["`Write<T>`<br/>Mutable access"]
        
        Resources --> SyncResources
        SyncResources --> ReadAccess
        SyncResources --> WriteAccess
    end
    
    subgraph "Runtime Safety"
        AtomicRefCell["`AtomicRefCell<Box<dyn Resource>>`"]
        BorrowCheck["Runtime borrow checking"]
        
        ResourceCell --> AtomicRefCell
        AtomicRefCell --> BorrowCheck
    end
```

**Storage Implementation**
Sources: [src/internals/systems/resources.rs:187-268](), [src/internals/systems/resources.rs:270-419]()

The `Resources` container is the main API for resource management. It wraps `UnsafeResources` and ensures thread safety by being `!Send` and `!Sync`. The `UnsafeResources` type provides the actual storage implementation using a `HashMap` with `ResourceCell` wrappers that handle runtime borrow checking through `AtomicRefCell`.

## Resource Access Patterns

Legion provides several mechanisms for accessing resources, from individual resource retrieval to bulk fetching for system parameters.

```mermaid
graph LR
    subgraph "Individual Access"
        Insert["`insert<T>(value: T)`"]
        Remove["`remove<T>() -> Option<T>`"]
        Get["`get<T>() -> Option<AtomicRef<T>>`"]
        GetMut["`get_mut<T>() -> Option<AtomicRefMut<T>>`"]
    end
    
    subgraph "Bulk Access"
        ResourceSet["`ResourceSet<'a>`<br/>trait"]
        Fetch["`fetch(resources) -> Self::Result`"]
        FetchMut["`fetch_mut(resources) -> Self::Result`"]
        
        ResourceSet --> Fetch
        ResourceSet --> FetchMut
    end
    
    subgraph "System Integration"
        ReadResource["`Read<T>`<br/>System parameter"]
        WriteResource["`Write<T>`<br/>System parameter"]
        
        ReadResource --> ResourceSet
        WriteResource --> ResourceSet
    end
```

**ResourceSet Implementation**
Sources: [src/internals/systems/resources.rs:70-185]()

The `ResourceSet` trait enables ergonomic fetching of multiple resources simultaneously. It's implemented for tuples of `Read<T>` and `Write<T>` types, allowing systems to declaratively specify their resource requirements.

## Thread Safety and Synchronization

Legion's resource system provides different levels of thread safety depending on the access pattern and resource requirements.

```mermaid
graph TB
    subgraph "Thread Safety Model"
        MainThread["`Resources`<br/>Main thread only"]
        SyncAccess["`SyncResources`<br/>Send + Sync accessor"]
        
        MainThread -->|".sync()"| SyncAccess
    end
    
    subgraph "Resource Constraints"
        SyncResource["`T: Resource + Sync`<br/>Read access across threads"]
        SendResource["`T: Resource + Send`<br/>Write access across threads"]
        LocalResource["`T: Resource`<br/>Main thread only"]
        
        SyncAccess --> SyncResource
        SyncAccess --> SendResource
        MainThread --> LocalResource
    end
    
    subgraph "Borrow Checking"
        AtomicBorrow["Atomic borrow checking"]
        PanicOnConflict["Panic on borrow conflicts"]
        
        SyncResource --> AtomicBorrow
        SendResource --> AtomicBorrow
        LocalResource --> AtomicBorrow
        AtomicBorrow --> PanicOnConflict
    end
```

**Thread Safety Implementation**
Sources: [src/internals/systems/resources.rs:421-442]()

The `SyncResources` type provides thread-safe access to resources that implement `Sync` (for read access) or `Send` (for write access). This allows parallel systems to access appropriate resources while maintaining safety guarantees.

## System Integration

Resources integrate with Legion's system execution through the `ResourceSet` trait and system parameter declarations.

```mermaid
graph TB
    subgraph "System Declaration"
        SystemFn["`#[system]`<br/>fn update_physics(...)"]
        ResourceParam["`#[resource] time: &Time`"]
        
        SystemFn --> ResourceParam
    end
    
    subgraph "Code Generation"
        SystemBuilder["`SystemBuilder`"]
        AccessRequirements["`Vec<ResourceTypeId>`"]
        
        ResourceParam --> SystemBuilder
        SystemBuilder --> AccessRequirements
    end
    
    subgraph "Runtime Access"
        Schedule["`Schedule`"]
        ResourceFetch["`ResourceSet::fetch()`"]
        SystemExecution["`system_fn(resources)`"]
        
        Schedule --> ResourceFetch
        ResourceFetch --> SystemExecution
    end
```

**System Resource Access**
Sources: [src/lib.rs:150-175]()

When systems are defined using the `#[system]` macro, resource parameters are automatically detected and converted into appropriate `ResourceSet` implementations. The schedule executor then fetches the required resources and provides them to the system function.

## Advanced Usage Patterns

### Resource Initialization

```mermaid
graph LR
    subgraph "Initialization Patterns"
        GetOrInsert["`get_or_insert<T>(value: T)`"]
        GetOrInsertWith["`get_or_insert_with<T, F>(f: F)`"]
        GetOrDefault["`get_or_default<T: Default>()`"]
        
        GetOrInsert --> LazyInit["Lazy initialization"]
        GetOrInsertWith --> LazyInit
        GetOrDefault --> LazyInit
    end
    
    subgraph "Resource Lifecycle"
        Insert["`insert<T>()`"]
        Access["`get<T>() / get_mut<T>()`"]
        Remove["`remove<T>()`"]
        
        Insert --> Access
        Access --> Remove
    end
```

**Lazy Initialization**
Sources: [src/internals/systems/resources.rs:347-406]()

The resource system supports lazy initialization patterns where resources are created on first access rather than explicitly during setup. This is useful for resources that depend on runtime conditions or expensive-to-create objects.

### World Merging

```mermaid
graph LR
    subgraph "World Merge Process"
        SourceWorld["`Resources (source)`"]
        TargetWorld["`Resources (target)`"]
        MergeOp["`merge(other: Resources)`"]
        
        SourceWorld --> MergeOp
        TargetWorld --> MergeOp
        MergeOp --> MergedWorld["`Resources (merged)`"]
    end
    
    subgraph "Merge Strategy"
        LocalRetain["Retain local resources"]
        RemoteAdd["Add non-existent remote resources"]
        
        MergeOp --> LocalRetain
        MergeOp --> RemoteAdd
    end
```

**Resource Merging**
Sources: [src/internals/systems/resources.rs:408-418]()

When worlds are merged, their resource collections are also merged. The merge operation retains existing resources in the target world while adding any new resources from the source world. This preserves local state while incorporating external resources.

Sources: [src/internals/systems/resources.rs:1-484](), [src/systems.rs:1-9](), [src/lib.rs:144-175]()

---

# Page: Advanced Features

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Cargo.toml
- src/lib.rs
- src/query.rs
- src/storage.rs

</details>



This document covers the advanced capabilities of the Legion ECS library that extend beyond the core entity-component-system functionality. These features are primarily controlled through Cargo feature flags and provide optional functionality for specialized use cases such as parallel processing, serialization, WebAssembly deployment, and code generation.

For detailed information about the internal architecture and implementation details, see [Internal Architecture](#5). For basic ECS concepts and usage patterns, see [Core ECS Concepts](#2).

## Feature Flag Architecture

Legion uses a modular architecture where advanced features are enabled through Cargo feature flags. This allows users to include only the functionality they need, reducing compile times and binary size for applications that don't require all capabilities.

### Feature Flag Dependencies

```mermaid
graph TB
    subgraph "Default Features"
        parallel["parallel"]
        serialize["serialize"]
        crossbeam_events["crossbeam-events"]
        codegen["codegen"]
    end
    
    subgraph "Optional Features"
        extended_tuple["extended-tuple-impls"]
        stdweb["stdweb"]
        wasm_bindgen["wasm-bindgen"]
        reexport["reexport"]
        no_reexport["no-reexport"]
    end
    
    subgraph "External Dependencies"
        rayon["rayon"]
        serde["serde"]
        uuid["uuid"]
        erased_serde["erased-serde"]
        scoped_tls["scoped-tls-hkt"]
        crossbeam_channel["crossbeam-channel"]
        legion_codegen["legion_codegen"]
    end
    
    parallel --> rayon
    serialize --> serde
    serialize --> uuid
    serialize --> erased_serde
    serialize --> scoped_tls
    crossbeam_events --> crossbeam_channel
    codegen --> legion_codegen
    stdweb --> uuid
    wasm_bindgen --> uuid
    reexport --> legion_codegen
    no_reexport --> legion_codegen
```

Sources: [Cargo.toml:13-23]()

### Feature Flag Configuration

| Feature | Default | Purpose | Dependencies |
|---------|---------|---------|-------------|
| `parallel` | ✓ | Enables parallel query iteration and system execution | rayon |
| `serialize` | ✓ | Enables world and component serialization | serde, uuid, erased-serde, scoped-tls-hkt |
| `crossbeam-events` | ✓ | Event system integration | crossbeam-channel |
| `codegen` | ✓ | Procedural macro support for system definition | legion_codegen |
| `extended-tuple-impls` | ✗ | Extends tuple size limits from 8 to 24 components | - |
| `stdweb` | ✗ | WebAssembly support via stdweb | uuid/stdweb |
| `wasm-bindgen` | ✗ | WebAssembly support via wasm-bindgen | uuid/wasm-bindgen |

Sources: [Cargo.toml:13-24]()

## Parallel Processing

Legion provides comprehensive parallel processing capabilities through the `parallel` feature flag, which integrates with the Rayon library for work-stealing parallelism.

### Parallel Query Execution

The parallel processing system extends the core query functionality with parallel iterators that can automatically distribute work across multiple CPU cores.

```mermaid
graph LR
    subgraph "Query Types"
        serial_query["Query::iter()"]
        parallel_query["Query::par_iter()"]
    end
    
    subgraph "Execution Models"
        single_thread["Single Thread"]
        thread_pool["Rayon Thread Pool"]
    end
    
    subgraph "Performance Characteristics"
        sequential["Sequential Access"]
        work_stealing["Work Stealing"]
    end
    
    serial_query --> single_thread
    parallel_query --> thread_pool
    single_thread --> sequential
    thread_pool --> work_stealing
```

Sources: [src/query.rs:83-84](), [Cargo.toml:54-56]()

### System Schedule Parallelization

The system execution framework automatically parallelizes compatible systems within a schedule, maintaining logical ordering while maximizing CPU utilization.

For detailed information about parallel processing implementation, see [Parallel Processing](#4.2).

Sources: [src/lib.rs:147-148]()

## Serialization and Persistence

The `serialize` feature enables comprehensive serialization support for world state persistence, save games, and network synchronization.

### Serialization Architecture

```mermaid
graph TB
    subgraph "Serialization Components"
        registry["Registry"]
        world_serializer["WorldSerializer"]
        entity_serializer["EntitySerializer"]
        component_mapping["Component Type Mapping"]
    end
    
    subgraph "Serialization backends"
        serde_json["serde_json"]
        bincode["bincode"]
        custom_format["Custom Formats"]
    end
    
    subgraph "Persistence Targets"
        file_system["File System"]
        network["Network"]
        database["Database"]
    end
    
    registry --> world_serializer
    registry --> entity_serializer
    registry --> component_mapping
    
    world_serializer --> serde_json
    world_serializer --> bincode
    world_serializer --> custom_format
    
    serde_json --> file_system
    bincode --> network
    custom_format --> database
```

Sources: [src/lib.rs:197-198](), [Cargo.toml:17]()

The serialization system provides:
- **Type-safe component serialization** through the `Registry` system
- **Entity ID stability** across serialization boundaries  
- **Selective serialization** of world subsets
- **Version compatibility** handling for evolving schemas

For comprehensive serialization documentation, see [Serialization and Persistence](#4.1).

Sources: [src/lib.rs:204-205]()

## WebAssembly Support

Legion provides WebAssembly compatibility through two feature flags that integrate with different WASM ecosystems.

### WASM Feature Integration

```mermaid
graph TB
    subgraph "WASM Features"
        stdweb_feature["stdweb"]
        wasm_bindgen_feature["wasm-bindgen"]
    end
    
    subgraph "UUID Integration"
        uuid_stdweb["uuid/stdweb"]
        uuid_wasm_bindgen["uuid/wasm-bindgen"]
    end
    
    subgraph "WASM Runtimes"
        browser["Browser"]
        node["Node.js"]
        wasi["WASI"]
    end
    
    stdweb_feature --> uuid_stdweb
    wasm_bindgen_feature --> uuid_wasm_bindgen
    
    uuid_stdweb --> browser
    uuid_wasm_bindgen --> browser
    uuid_wasm_bindgen --> node
    uuid_wasm_bindgen --> wasi
```

Sources: [Cargo.toml:20-21]()

The WebAssembly support ensures that:
- **Entity IDs remain stable** in WASM environments
- **Random number generation** works correctly across platforms
- **Memory management** is compatible with WASM constraints

## Event System Integration

The `crossbeam-events` feature provides integration with crossbeam channels for event-driven architectures.

### Event Architecture

```mermaid
graph LR
    subgraph "Event Sources"
        system_events["System Events"]
        component_changes["Component Changes"]
        entity_lifecycle["Entity Lifecycle"]
    end
    
    subgraph "Event Channels"
        crossbeam_sender["crossbeam::Sender"]
        crossbeam_receiver["crossbeam::Receiver"]
    end
    
    subgraph "Event Consumers"
        event_systems["Event Handler Systems"]
        external_systems["External Systems"]
        ui_systems["UI Systems"]
    end
    
    system_events --> crossbeam_sender
    component_changes --> crossbeam_sender
    entity_lifecycle --> crossbeam_sender
    
    crossbeam_sender --> crossbeam_receiver
    
    crossbeam_receiver --> event_systems
    crossbeam_receiver --> external_systems
    crossbeam_receiver --> ui_systems
```

Sources: [Cargo.toml:18](), [src/lib.rs:185]()

## Code Generation Features

The `codegen` feature enables procedural macros that significantly reduce boilerplate when defining systems.

### Macro System Architecture

```mermaid
graph TB
    subgraph "Macro Input"
        system_fn["#[system] fn"]
        for_each_attr["#[system(for_each)]"]
        resource_attr["#[resource]"]
    end
    
    subgraph "Code Generation"
        legion_codegen["legion_codegen crate"]
        proc_macro["Procedural Macro"]
        system_builder["SystemBuilder generation"]
    end
    
    subgraph "Generated Output"
        system_struct["System Implementation"]
        query_builder["Query Builder"]
        resource_access["Resource Access"]
    end
    
    system_fn --> legion_codegen
    for_each_attr --> legion_codegen
    resource_attr --> legion_codegen
    
    legion_codegen --> proc_macro
    proc_macro --> system_builder
    
    system_builder --> system_struct
    system_builder --> query_builder
    system_builder --> resource_access
```

Sources: [Cargo.toml:19](), [src/lib.rs:201-202]()

### System Macro Features

The `#[system]` macro provides:
- **Automatic query generation** from function parameters
- **Resource injection** through `#[resource]` attributes  
- **Parallel execution support** with `for_each` semantics
- **Type safety** at compile time

Example macro expansion workflow:
1. User defines function with `#[system]` attribute
2. `legion_codegen` processes the function signature
3. Generates appropriate `SystemBuilder` implementation
4. Integrates with Legion's execution framework

Sources: [src/lib.rs:159-175]()

## Performance Optimization Features

### Extended Tuple Support

The `extended-tuple-impls` feature extends the maximum number of components that can be accessed in a single query from 8 to 24, at the cost of longer compile times.

```mermaid
graph LR
    subgraph "Standard Tuples"
        tuple_8["(A, B, C, D, E, F, G, H)"]
    end
    
    subgraph "Extended Tuples"
        tuple_24["(A, B, ..., X)"]
    end
    
    subgraph "Trade-offs"
        compile_time["Longer Compile Time"]
        flexibility["Greater Flexibility"]
    end
    
    tuple_8 --> flexibility
    tuple_24 --> flexibility
    tuple_24 --> compile_time
```

Sources: [Cargo.toml:16](), [src/lib.rs:183]()

### Reexport Control

The `reexport` and `no-reexport` features control whether the `legion_codegen` crate re-exports its symbols, allowing fine-grained control over the public API surface.

Sources: [Cargo.toml:22-23]()

## Integration Patterns

### Feature Combination Matrix

| Use Case | Required Features | Optional Features |
|----------|------------------|-------------------|
| Game Development | `parallel`, `codegen` | `serialize`, `extended-tuple-impls` |
| Web Games | `wasm-bindgen`, `codegen` | `parallel` |
| Server Applications | `parallel`, `serialize` | `crossbeam-events` |
| Embedded Systems | None (minimal) | `codegen` |

### Development vs Production

Different feature combinations are typically used during development versus production:

- **Development**: All default features enabled for maximum functionality
- **Production**: Selective features based on deployment requirements
- **Testing**: Additional features like benchmarking capabilities

Sources: [Cargo.toml:42-47]()

---

# Page: Serialization and Persistence

# Serialization and Persistence

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/internals/serialize/de.rs
- src/internals/serialize/entities.rs
- src/internals/serialize/id.rs
- src/internals/serialize/mod.rs
- src/internals/serialize/ser.rs
- src/internals/world.rs
- src/serialize.rs

</details>



This document covers Legion's serialization and persistence system, which enables saving and loading World state to and from various formats like JSON and binary. The system provides stable component type mapping and entity ID persistence across serialization cycles.

For information about the World container itself, see [World and Entity Management](#2.1). For details about component storage internals, see [Components and Storage](#2.2).

## Purpose and Scope

Legion's serialization system solves several key challenges:

- **Type Stability**: Component types must be identifiable across recompiles using stable type keys
- **Entity ID Persistence**: Entity IDs must remain consistent across save/load cycles
- **Format Flexibility**: Support for both human-readable (JSON) and binary formats
- **Selective Serialization**: Ability to serialize only specific entities or component types
- **Unknown Type Handling**: Graceful handling of unrecognized component types

The system is built around the `Registry` type, which maps runtime component types to stable serializable identifiers.

Sources: [src/internals/serialize/mod.rs:1-91](), [src/serialize.rs:1-50]()

## Core Architecture

```mermaid
graph TD
    subgraph "Public API"
        Reg["Registry&lt;T&gt;"]
        WS["WorldSerializer"]
        WD["WorldDeserializer"]
        ES["EntitySerializer"]
    end
    
    subgraph "Type System"
        TK["TypeKey"]
        ATK["AutoTypeKey&lt;T&gt;"]
        CT["ComponentTypeId"]
        UnT["UnknownType"]
    end
    
    subgraph "Entity Serialization"
        Canon["Canon"]
        EN["EntityName"]
        CES["CustomEntitySerializer"]
    end
    
    subgraph "World Serialization"
        SW["SerializableWorld"]
        ARCS["ArchetypeLayoutSerializer"]
        ENTS["EntitiesLayoutSerializer"]
    end
    
    subgraph "Storage Layer"
        W["World"]
        Arch["Archetype"]
        Comp["Components"]
    end
    
    Reg -.->|implements| WS
    Reg -.->|implements| WD
    Canon -.->|implements| ES
    
    TK -->|constraint| Reg
    ATK -->|extends| TK
    CT -->|maps to| TK
    
    Canon -->|uses| EN
    Canon -.->|implements| CES
    
    SW -->|serializes| W
    ARCS -->|packed format| SW
    ENTS -->|human readable| SW
    
    W -->|contains| Arch
    W -->|contains| Comp
```

Sources: [src/internals/serialize/mod.rs:28-91](), [src/internals/serialize/id.rs:10-41](), [src/internals/serialize/ser.rs:15-47]()

## Component Type Registration

The `Registry<T>` manages the mapping between runtime component types and stable serializable type keys. Components must be explicitly registered before they can be serialized.

### TypeKey Requirements

```mermaid
graph LR
    subgraph "TypeKey Constraints"
        TK["TypeKey"]
        Ser["Serialize"]
        Des["Deserialize"]
        Ord["Ord"]
        Clone["Clone"]
        Hash["Hash"]
    end
    
    TK -.->|requires| Ser
    TK -.->|requires| Des
    TK -.->|requires| Ord
    TK -.->|requires| Clone
    TK -.->|requires| Hash
    
    subgraph "Common TypeKey Types"
        Str["String"]
        Int["i32/u32"]
        UUID["uuid::Uuid"]
    end
    
    Str -.->|implements| TK
    Int -.->|implements| TK
    UUID -.->|implements| TK
```

Sources: [src/internals/serialize/mod.rs:28-39]()

### Registration Process

Components are registered using either manual or automatic type key assignment:

```mermaid
sequenceDiagram
    participant User
    participant Registry
    participant Components as "Component Storage"
    
    User->>Registry: register::<MyComponent>("my_component")
    Registry->>Registry: Generate SerializeFn
    Registry->>Registry: Generate DeserializeFn
    Registry->>Registry: Store type mapping
    
    alt Auto-mapped registration
        User->>Registry: register_auto_mapped::<MyComponent>()
        Registry->>Registry: Generate TypeKey via AutoTypeKey
    end
    
    Registry->>Components: Register component constructor
```

The registration process creates serialization and deserialization function pointers for each component type:

- `SerializeFn`: Serializes individual components
- `SerializeSliceFn`: Serializes component arrays 
- `DeserializeSliceFn`: Deserializes component arrays
- `DeserializeSingleBoxedFn`: Deserializes individual components

Sources: [src/internals/serialize/mod.rs:112-176](), [src/internals/serialize/mod.rs:46-55]()

## Entity ID Canonization

Entity IDs are not stable across program runs, so the system uses `Canon` to provide stable entity names using UUIDs.

```mermaid
graph TD
    subgraph "Canon Internal State"
        ToName["to_name: HashMap&lt;Entity, EntityName&gt;"]
        ToId["to_id: HashMap&lt;EntityName, Entity&gt;"]
        Alloc["allocator: Allocate"]
    end
    
    subgraph "Entity Mapping Process"
        E1["Entity(123)"] -->|canonize_id| UUID1["UUID: abc-def-123"]
        UUID2["UUID: xyz-789-456"] -->|canonize_name| E2["Entity(456)"]
    end
    
    ToName -.->|bidirectional| ToId
    Alloc -->|generates new| E2
    
    subgraph "Serialization Context"
        Thread["Thread Local Context"]
        SerFn["Serialize Function"]
        DesFn["Deserialize Function"]
    end
    
    Thread -->|provides| SerFn
    Thread -->|provides| DesFn
```

The `Canon` type maintains bidirectional mappings between runtime entity IDs and stable UUIDs. During serialization/deserialization, the canon is set as thread-local context to enable automatic entity ID translation.

Sources: [src/internals/serialize/id.rs:148-238](), [src/internals/serialize/id.rs:68-95]()

## Serialization Process

World serialization supports two output formats depending on whether the serializer is human-readable:

```mermaid
flowchart TD
    Start["World.as_serializable()"] --> Check{"serializer.is_human_readable()?"}
    
    Check -->|true| Entities["EntitiesLayoutSerializer"]
    Check -->|false| Packed["ArchetypeLayoutSerializer"]
    
    Entities --> EntityLoop["For each entity"]
    EntityLoop --> EntityComponents["Serialize entity components as map"]
    
    Packed --> ArchLoop["For each archetype"]
    ArchLoop --> ComponentArrays["Serialize component arrays"]
    
    subgraph "Component Serialization"
        GetType["Get ComponentTypeId"]
        MapType["WorldSerializer.map_id()"]
        SerComp["Serialize component data"]
        
        GetType --> MapType
        MapType --> SerComp
    end
    
    EntityComponents --> GetType
    ComponentArrays --> GetType
    
    subgraph "Entity Context"
        SetContext["set_entity_serializer()"]
        ThreadLocal["ENTITY_SERIALIZER thread local"]
        
        SetContext --> ThreadLocal
    end
    
    Start --> SetContext
```

The serialization process:

1. Sets the `EntitySerializer` as thread-local context
2. Chooses format based on `serializer.is_human_readable()`
3. For human-readable: serializes each entity as a map of components
4. For binary: serializes component arrays grouped by archetype
5. Uses `WorldSerializer.map_id()` to convert `ComponentTypeId` to stable type keys

Sources: [src/internals/serialize/ser.rs:90-137](), [src/internals/serialize/entities.rs:24-91]()

## Deserialization Process  

Deserialization reconstructs the world state from serialized data:

```mermaid
sequenceDiagram
    participant Deserializer
    participant WorldVisitor
    participant ArchetypeDeserializer
    participant EntityDeserializer
    participant World as "Target World"
    
    Deserializer->>WorldVisitor: deserialize_map()
    
    alt Packed format
        WorldVisitor->>ArchetypeDeserializer: WorldField::Packed
        ArchetypeDeserializer->>World: Bulk insert component arrays
    else Entity format
        WorldVisitor->>EntityDeserializer: WorldField::Entities
        loop For each entity
            EntityDeserializer->>EntityDeserializer: Parse component map
            EntityDeserializer->>World: Insert single entity
        end
    end
    
    Note over WorldVisitor: Thread-local EntitySerializer context set during process
```

The deserialization process involves:

1. Setting up thread-local `EntitySerializer` context
2. Detecting serialization format (packed vs entities)
3. For each component type:
   - Using `WorldDeserializer.unmap_id()` to convert stable type key to `ComponentTypeId`
   - Deserializing component data into appropriate storage
4. Reconstructing entity locations and archetype layouts
5. Handling unknown component types based on `UnknownType` policy

Sources: [src/internals/serialize/de.rs:48-104](), [src/internals/serialize/entities.rs:175-356]()

## Serialization Format Comparison

The system produces different output structures based on the target format:

| Aspect | Human-Readable (JSON) | Binary (Packed) |
|--------|----------------------|-----------------|
| Structure | `{"entities": {entity_id: {component_type: data}}}` | `{"packed": {archetype_id: {component_type: [data_array]}}}` |
| Entity Access | Direct by entity ID | Requires archetype traversal |
| Size Efficiency | Lower (repeated keys) | Higher (arrays, minimal metadata) |
| Readability | High | Low |
| Deserialization | Entity-by-entity | Bulk archetype insertion |

Sources: [src/internals/serialize/ser.rs:103-137]()

## Usage Examples

### Basic Component Registration

```rust
// Create registry with string type keys
let mut registry = Registry::<String>::default();

// Register components with explicit type keys
registry.register::<Position>("position".to_string());
registry.register::<Velocity>("velocity".to_string());
registry.register::<Health>("health".to_string());
```

### Serialization with Filtering

```rust
// Serialize only entities with Position component
let entity_serializer = Canon::default();
let serializable = world.as_serializable(
    component::<Position>(),
    &registry,
    &entity_serializer,
);

let json = serde_json::to_value(&serializable).unwrap();
```

### Deserialization into Existing World

```rust
use serde::de::DeserializeSeed;

let deserializer = registry.as_deserialize_into_world(
    &mut existing_world,
    &entity_serializer
);
deserializer.deserialize(json_data).unwrap();
```

Sources: [src/internals/serialize/mod.rs:460-632]()

## Error Handling

The system provides configurable handling of unknown component types:

- `UnknownType::Error`: Abort serialization/deserialization with error
- `UnknownType::Ignore`: Skip unknown components silently

This is configured via `Registry::on_unknown()` and allows for forward compatibility when loading data that contains newer component types.

Sources: [src/internals/serialize/mod.rs:57-63](), [src/internals/serialize/mod.rs:106-109]()

---

# Page: Parallel Processing

# Parallel Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Cargo.toml
- benches/benchmarks.rs
- benches/parallel_query.rs
- benches/transform.rs
- src/lib.rs
- src/query.rs
- src/storage.rs

</details>



This document explains how Legion leverages parallelism to achieve high performance in ECS operations. It covers parallel query iteration, parallel system execution, and the safety mechanisms that make concurrent operations possible.

For information about system scheduling and execution order, see [System Definition and Scheduling](#3.1). For details about how world access is partitioned for safe concurrent operations, see [SubWorld and Permissions](#5.1).

## Overview

Legion's parallel processing capabilities are built on top of the Rayon library and are enabled through the `parallel` feature flag. The system provides parallel execution at two primary levels: query iteration and system execution, while maintaining memory safety through compile-time borrow checking and runtime access control.

```mermaid
graph TB
    subgraph "Parallel Processing Architecture"
        PF["parallel Feature Flag"]
        R["Rayon Integration"]
        
        subgraph "Query Level Parallelism"
            PQ["Parallel Query Iteration"]
            PC["Parallel Chunks"]
            PFE["par_for_each Methods"]
        end
        
        subgraph "System Level Parallelism"
            PS["Parallel System Groups"]
            SW["SubWorld Splitting"]
            CC["Concurrent Access Control"]
        end
        
        subgraph "Safety Mechanisms"
            BC["Borrow Checking"]
            UP["Unsafe Patterns"]
            AC["Access Validation"]
        end
    end
    
    PF --> R
    R --> PQ
    R --> PS
    
    PQ --> PC
    PQ --> PFE
    
    PS --> SW
    PS --> CC
    
    BC --> UP
    UP --> AC
```

**Parallel Processing Components**

Sources: [Cargo.toml:13-24](), [src/lib.rs:182](), [src/query.rs:83-84]()

## Feature Configuration

The parallel processing capabilities are controlled by the `parallel` feature flag, which is enabled by default. When enabled, it provides access to Rayon-based parallel iteration and system execution.

| Feature Flag | Dependencies | Default | Description |
|--------------|-------------|---------|-------------|
| `parallel` | `rayon = "1.4"` | ✓ | Enables parallel iterators and system execution |

```mermaid
graph LR
    subgraph "Build Configuration"
        CF["Cargo Features"]
        RF["parallel Flag"]
        RD["Rayon Dependency"]
    end
    
    subgraph "Runtime Capabilities"
        PI["Parallel Iteration"]
        PSE["Parallel System Execution"]
        TC["Thread Coordination"]
    end
    
    CF --> RF
    RF --> RD
    RD --> PI
    RD --> PSE
    RD --> TC
```

**Feature Flag Configuration**

Sources: [Cargo.toml:14-15](), [Cargo.toml:35]()

## Parallel Query Iteration

Legion provides several methods for parallel iteration over query results. The parallel iteration operates at the chunk level, where each chunk contains entities with identical component layouts.

### Basic Parallel Methods

The query system exposes parallel iteration through methods that leverage Rayon's parallel iterators:

- `par_for_each_mut()` - Parallel iteration with mutable access
- Chunk-level parallelism using `into_par_iter()`
- Unsafe unchecked methods for advanced use cases

```mermaid
graph TD
    subgraph "Query Parallel Execution"
        Q["Query<(Write<T>, Read<U>)>"]
        PFM["par_for_each_mut()"]
        CPI["Chunk Parallel Iteration"]
        
        subgraph "Chunk Processing"
            C1["Chunk 1"]
            C2["Chunk 2"] 
            C3["Chunk N"]
        end
        
        subgraph "Thread Pool"
            T1["Thread 1"]
            T2["Thread 2"]
            T3["Thread N"]
        end
    end
    
    Q --> PFM
    PFM --> CPI
    
    CPI --> C1
    CPI --> C2
    CPI --> C3
    
    C1 --> T1
    C2 --> T2
    C3 --> T3
```

**Parallel Query Processing Flow**

### Concurrent Query Execution

For more advanced scenarios, Legion supports concurrent execution of different queries using Rayon's `join` function. This allows multiple queries to run simultaneously when they access disjoint sets of components.

```mermaid
graph LR
    subgraph "Concurrent Query Pattern"
        J["rayon::join()"]
        
        subgraph "Query Branch A"
            QA["Query<(Write<B>, Read<A>)>"]
            IUA["iter_unchecked()"]
        end
        
        subgraph "Query Branch B" 
            QB["Query<(Write<C>, Read<A>)>"]
            IUB["iter_unchecked()"]
        end
    end
    
    J --> QA
    J --> QB
    
    QA --> IUA
    QB --> IUB
```

**Concurrent Query Execution Pattern**

Sources: [benches/parallel_query.rs:120-133](), [benches/parallel_query.rs:135-165](), [benches/transform.rs:71-81]()

## Parallel System Execution

System-level parallelism is achieved through the Schedule's ability to execute systems in parallel when they don't have conflicting resource access requirements. The scheduler analyzes system dependencies and creates parallel execution groups.

### Schedule-Based Parallelism

The Schedule automatically identifies systems that can run in parallel by analyzing their resource access patterns. Systems that read/write disjoint sets of components can execute concurrently.

```mermaid
graph TB
    subgraph "System Parallel Execution"
        S["Schedule"]
        DA["Dependency Analysis"]
        
        subgraph "Parallel Groups"
            PG1["Group 1"]
            PG2["Group 2"]
        end
        
        subgraph "Systems in Group 1"
            S1["System A: (Read<Position>, Write<Velocity>)"]
            S2["System B: (Read<Health>, Write<Status>)"]
        end
        
        subgraph "Systems in Group 2"
            S3["System C: (Write<Position>, Read<Time>)"]
        end
    end
    
    S --> DA
    DA --> PG1
    DA --> PG2
    
    PG1 --> S1
    PG1 --> S2
    PG2 --> S3
```

**System Parallel Grouping**

Sources: [src/lib.rs:140-148]()

## Safety and Concurrency Control

Legion ensures memory safety in parallel operations through several mechanisms:

### SubWorld Partitioning

The `SubWorld` system allows safe partitioning of world access, ensuring that different threads can access disjoint sets of components without data races.

### Unsafe Patterns

For performance-critical scenarios, Legion provides unsafe methods like `iter_unchecked()` and `for_each_chunk_unchecked()` that bypass runtime borrow checking. These require manual verification of access safety.

```mermaid
graph TD
    subgraph "Safety Mechanisms"
        subgraph "Safe Patterns"
            SW["SubWorld Splitting"]
            BC["Borrow Checker"]
            RA["Resource Analysis"]
        end
        
        subgraph "Unsafe Patterns"
            IU["iter_unchecked()"]
            FCU["for_each_chunk_unchecked()"]
            MV["Manual Verification"]
        end
        
        subgraph "Runtime Validation"
            AC["Access Control"]
            CC["Conflict Detection"]
        end
    end
    
    SW --> BC
    BC --> RA
    
    IU --> MV
    FCU --> MV
    
    RA --> AC
    AC --> CC
```

**Concurrency Safety Architecture**

Sources: [benches/parallel_query.rs:122-133](), [benches/parallel_query.rs:151-164]()

## Performance Characteristics

Parallel processing in Legion is designed to scale with the number of available CPU cores while maintaining cache efficiency through the archetype-based storage model.

### Benchmarking Results

The Legion codebase includes comprehensive benchmarks comparing sequential vs parallel execution:

- Transform calculations show significant speedup with `par_for_each_mut`
- Concurrent queries demonstrate effective CPU utilization
- Chunk-level parallelism maintains cache locality

```mermaid
graph LR
    subgraph "Performance Scaling"
        subgraph "Sequential"
            SS["Single Thread"]
            SL["Linear Processing"]
        end
        
        subgraph "Parallel" 
            MT["Multi-Thread"]
            PP["Parallel Processing"]
            CS["Cache Sharing"]
        end
        
        subgraph "Optimizations"
            AL["Archetype Locality"]
            CP["Chunk Partitioning"]
            TP["Thread Pool Reuse"]
        end
    end
    
    SS --> SL
    MT --> PP
    PP --> CS
    
    AL --> CP
    CP --> TP
```

**Performance Scaling Characteristics**

Sources: [benches/parallel_query.rs:167-195](), [benches/transform.rs:83-105](), [benches/benchmarks.rs:170-179]()

## Integration Points

Parallel processing integrates with other Legion systems through well-defined interfaces:

- **Query System**: Provides parallel iteration methods
- **Schedule System**: Automatically parallelizes system execution
- **Resource Management**: Coordinates access to shared resources
- **World Splitting**: Enables safe concurrent world access

The parallel processing capabilities are fundamental to Legion's performance characteristics and are designed to work transparently with the existing ECS abstractions while providing escape hatches for performance-critical code paths.

Sources: [src/query.rs:83-84](), [src/lib.rs:182](), [Cargo.toml:54-61]()

---

# Page: Internal Architecture

# Internal Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/internals/insert.rs
- src/internals/permissions.rs
- src/internals/query/filter/mod.rs
- src/internals/query/mod.rs
- src/internals/subworld.rs

</details>



## Purpose and Scope

This document explains the internal architecture and implementation details of Legion's core systems. It covers the fundamental data structures, execution pipelines, and design patterns that enable Legion's performance and safety guarantees.

For specific details about world partitioning and access control, see [SubWorld and Permissions](#5.1). For individual entity manipulation APIs, see [Entry API and Component Access](#5.2).

## Query Execution Pipeline

Legion's query system follows a multi-stage pipeline that efficiently resolves entity archetypes, validates access permissions, and provides optimized iteration over matching data.

### Query Resolution Architecture

```mermaid
graph TB
    subgraph "Query Construction"
        QC["Query&lt;V,F&gt;::new()"] --> QF["Query::filter()"]
        QF --> QFinal["Configured Query"]
    end
    
    subgraph "Archetype Resolution"
        QFinal --> EQ["evaluate_query()"]
        EQ --> CM["Cache::Unordered"] 
        EQ --> CO["Cache::Ordered"]
        CM --> LSI["LayoutIndex::search_from()"]
        CO --> GP["Group::exact_match()"]
        LSI --> QR["QueryResult::unordered()"]
        GP --> QRO["QueryResult::ordered()"]
    end
    
    subgraph "Access Validation"
        QR --> VAA["validate_archetype_access()"]
        QRO --> VAA
        VAA --> SA["StorageAccessor::can_access_archetype()"]
    end
    
    subgraph "Iteration"
        SA --> CI["ChunkIter&lt;V,F&gt;"]
        CI --> CV["ChunkView&lt;F::Fetch&gt;"]
        CV --> FE["F::Element"]
    end
```

The query execution begins when `Query::evaluate_query()` is called, which performs archetype resolution through either unordered search via `LayoutIndex` or optimized group lookup. The system validates archetype access through `StorageAccessor` before constructing iterators.

Sources: [src/internals/query/mod.rs:180-230]()

### Fetch and View System

```mermaid
graph LR
    subgraph "View Types"
        IV["IntoView"] --> V["View&lt;'world&gt;"]
        V --> VF["View::Fetch"]
        V --> VE["View::Element"]
    end
    
    subgraph "Fetch Implementation"
        VF --> F["Fetch::find&lt;T&gt;()"]
        VF --> FM["Fetch::find_mut&lt;T&gt;()"]
        VF --> IC["Fetch::into_components()"]
        F --> CS["Component Slices"]
        FM --> CSM["Mutable Component Slices"]
    end
    
    subgraph "Iteration Interface"
        IC --> CV["ChunkView&lt;Fetch&gt;"]
        CV --> IIE["into_iter_entities()"]
        CV --> II["into_iter()"]
        IIE --> TupleEnt["(Entity, Components)"]
        II --> Components["Components"]
    end
```

The view system abstracts component access through the `Fetch` trait, which provides type-safe component slice access. `ChunkView` wraps fetch results to provide both entity-component tuples and raw component iteration.

Sources: [src/internals/query/mod.rs:766-857](), [src/internals/query/view/mod.rs]()

## Storage Access Control Architecture

Legion implements a sophisticated permission system that enables safe concurrent access to world data through compile-time and runtime validation.

### Permission Resolution Flow

```mermaid
graph TD
    subgraph "Permission Definition"
        P["Permissions&lt;ComponentTypeId&gt;"] --> PR["reads()"]
        P --> PW["writes()"]
        P --> PRO["reads_only()"]
        P --> PWO["writes_only()"]
        P --> PRW["readwrite()"]
    end
    
    subgraph "Access Control"
        CA["ComponentAccess::All"] --> VRAC["validate_read_access()"]
        CAA["ComponentAccess::Allow"] --> VRAC
        CAD["ComponentAccess::Disallow"] --> VRAC
        CAA --> VWAC["validate_write_access()"]
        CAD --> VWAC
    end
    
    subgraph "Access Validation"
        VRAC --> AR["allows_read()"]
        VWAC --> AW["allows_write()"]
        AR --> SAD["StorageAccessor"]
        AW --> SAD
    end
    
    subgraph "Archetype Filtering"
        SAD --> AAA["with_allowed_archetypes()"]
        AAA --> BS["BitSet filtering"]
        BS --> SAAF["Filtered StorageAccessor"]
    end
```

The permission system tracks read and write access through `Permissions<ComponentTypeId>`, which maintains separate categories for read-only, write-only, and read-write access. `ComponentAccess` enums provide different access strategies (All, Allow specific, Disallow specific).

Sources: [src/internals/permissions.rs:16-256](), [src/internals/subworld.rs:52-146]()

### SubWorld Splitting Mechanism

```mermaid
graph TB
    subgraph "World Splitting"
        W["World"] --> SW["SubWorld::split&lt;T&gt;()"]
        SW --> VRPT["T::View::requires_permissions()"]
        VRPT --> CS["ComponentAccess::split()"]
    end
    
    subgraph "Permission Splitting Logic"
        CS --> AI["append_incompatible()"]
        CS --> INC["incompatible()"]
        AI --> LD["Left: Allow(access)"]
        INC --> RD["Right: Disallow(denied)"]
    end
    
    subgraph "Validation"
        LD --> SWL["SubWorld (left)"]
        RD --> SWR["SubWorld (right)"]
        SWL --> VAL["validate_archetype_access()"]
        SWR --> VAR["validate_archetype_access()"]
    end
    
    subgraph "Access Control"
        VAL --> ESCL["EntityStore for left"]
        VAR --> ESCR["EntityStore for right"]
        ESCL --> GCSL["get_component_storage()"]
        ESCR --> GCSR["get_component_storage()"]
    end
```

World splitting creates disjoint `SubWorld` instances by calculating incompatible permissions. The left subworld receives the requested permissions, while the right receives everything that doesn't conflict.

Sources: [src/internals/subworld.rs:209-228](), [src/internals/subworld.rs:84-146]()

## Component Insertion Architecture

Legion provides multiple strategies for efficient entity insertion, supporting both Array of Structures (AoS) and Structure of Arrays (SoA) patterns.

### Insertion Pipeline

```mermaid
graph TB
    subgraph "Source Types"
        ICS["IntoComponentSource"] --> AOS["Aos&lt;T, Iter&gt;"]
        ICS --> SOA["Soa&lt;Components&gt;"]
        VT["Vec&lt;T&gt; tuples"] --> IS["IntoSoa::into_soa()"]
        IS --> SOA
    end
    
    subgraph "Archetype Resolution"
        AOS --> AS["ArchetypeSource::layout()"]
        SOA --> AS
        AS --> EL["EntityLayout"]
        EL --> AF["ArchetypeSource::filter()"]
        AF --> CSF["ComponentSourceFilter&lt;T&gt;"]
    end
    
    subgraph "Writer Construction"
        CSF --> AW["ArchetypeWriter"]
        AW --> CC["claim_components&lt;T&gt;()"]
        CC --> CW["ComponentWriter&lt;T&gt;"]
        AW --> CCU["claim_components_unknown()"]
        CCU --> UCW["UnknownComponentWriter"]
    end
    
    subgraph "Data Transfer"
        CW --> EM["extend_memcopy()"]
        UCW --> EMR["extend_memcopy_raw()"]
        EM --> CS["Component Storage"]
        EMR --> CS
    end
```

The insertion system abstracts over different data layouts through `ComponentSource`, which can handle both iterator-based (AoS) and vector-based (SoA) insertion patterns. `ArchetypeWriter` coordinates the insertion process by claiming component storages and managing entity placement.

Sources: [src/internals/insert.rs:199-233](), [src/internals/insert.rs:16-109]()

### Memory Management Strategy

```mermaid
graph LR
    subgraph "SoA Implementation"
        VEC["Vec&lt;T&gt;"] --> SE["SoaElement&lt;T&gt;"]
        SE --> PTR["raw pointer"]
        SE --> LEN["length"]
        SE --> CAP["capacity"]
    end
    
    subgraph "Transfer Process"
        PTR --> CW["ComponentWriter"]
        CW --> EMC["extend_memcopy(ptr, len)"]
        EMC --> TS["Target Storage"]
        LEN --> ZERO["len = 0"]
    end
    
    subgraph "Memory Safety"
        ZERO --> DROP["SoaElement::drop()"]
        DROP --> VFRP["Vec::from_raw_parts()"]
        VFRP --> CLEANUP["Automatic cleanup"]
    end
```

SoA insertion uses `SoaElement` wrappers that manage raw pointers from deconstructed vectors. After memcopy transfer, the source length is zeroed to prevent double-free, and `Drop` implementation reconstructs the vector for proper cleanup.

Sources: [src/internals/insert.rs:235-258](), [src/internals/insert.rs:389-487]()

## Filter System Architecture

The filter system provides a two-stage filtering mechanism: layout-based filtering for archetype selection and dynamic filtering for runtime data validation.

### Filter Type Hierarchy

```mermaid
graph TD
    subgraph "Filter Traits"
        EF["EntityFilter"] --> LF["LayoutFilter"]
        EF --> DF["DynamicFilter"] 
        EF --> GM["GroupMatcher"]
    end
    
    subgraph "Filter Implementation"
        EFT["EntityFilterTuple&lt;L,F&gt;"] --> EF
        LF --> ML["matches_layout()"]
        DF --> PA["prepare()"]
        DF --> MA["matches_archetype()"]
        GM --> CMG["can_match_group()"]
        GM --> GC["group_components()"]
    end
    
    subgraph "Filter Results"
        ML --> FR["FilterResult"]
        MA --> FR
        FR --> MATCH["Match(bool)"]
        FR --> DEFER["Defer"]
        MATCH --> IP["is_pass()"]
        DEFER --> IP
    end
    
    subgraph "Filter Composition"
        FR --> CA["coalesce_and()"]
        FR --> CO["coalesce_or()"]
        CA --> CFR["Combined FilterResult"]
        CO --> CFR
    end
```

`EntityFilter` combines layout and dynamic filtering through `EntityFilterTuple`. Layout filters operate on component type lists, while dynamic filters access archetype data. `FilterResult` provides composable boolean logic with deferred evaluation.

Sources: [src/internals/query/filter/mod.rs:138-201](), [src/internals/query/filter/mod.rs:47-106]()

### Filter Execution Pipeline

```mermaid
graph LR
    subgraph "Layout Phase"
        CT["ComponentTypeId[]"] --> LF["LayoutFilter::matches_layout()"]
        LF --> LFR["Layout FilterResult"]
    end
    
    subgraph "Dynamic Phase"
        F["Fetch"] --> DF["DynamicFilter::matches_archetype()"]
        DF --> DFR["Dynamic FilterResult"]
    end
    
    subgraph "Result Combination"
        LFR --> AND["FilterResult::coalesce_and()"]
        DFR --> AND
        AND --> FINAL["Final FilterResult"]
        FINAL --> PASS["is_pass()"]
    end
    
    subgraph "Query Integration"
        PASS --> CI["ChunkIter::next()"]
        CI --> CV["ChunkView or None"]
    end
```

Filter execution occurs in two phases: layout filtering during archetype resolution, and dynamic filtering during iteration. Results are combined using boolean logic, with the final result determining whether a chunk is yielded to the iterator.

Sources: [src/internals/query/mod.rs:890-906](), [src/internals/query/filter/mod.rs:152-177]()

---

# Page: SubWorld and Permissions

# SubWorld and Permissions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/internals/insert.rs
- src/internals/permissions.rs
- src/internals/query/filter/mod.rs
- src/internals/query/mod.rs
- src/internals/subworld.rs

</details>



This document covers Legion's internal mechanisms for partitioning world access and controlling concurrent operations through the `SubWorld` and `Permissions` systems. These systems enable safe parallel execution by ensuring that different parts of the world can be accessed simultaneously without data races.

For information about the higher-level query system that uses these mechanisms, see [Queries and Data Access](#2.3). For details about system execution that leverages world splitting, see [System Execution](#3).

## Purpose and Architecture

The `SubWorld` system addresses a fundamental challenge in ECS design: allowing multiple systems to access different parts of the world simultaneously while maintaining memory safety. Rather than requiring exclusive access to the entire world, `SubWorld` enables fine-grained partitioning based on component types and archetypes.

### SubWorld Structure

```mermaid
graph TB
    subgraph "SubWorld Components"
        SW["SubWorld&lt;'a&gt;"]
        W["world: &'a World"]
        CA["components: ComponentAccess&lt;'a&gt;"]
        AA["archetypes: Option&lt;&'a BitSet&gt;"]
        
        SW --> W
        SW --> CA
        SW --> AA
    end
    
    subgraph "ComponentAccess Variants"
        CAAll["ComponentAccess::All"]
        CAAllow["ComponentAccess::Allow(Permissions)"]
        CADisallow["ComponentAccess::Disallow(Permissions)"]
        
        CA --> CAAll
        CA --> CAAllow
        CA --> CADisallow
    end
    
    subgraph "ArchetypeAccess Variants"
        AAAll["ArchetypeAccess::All"]
        AASome["ArchetypeAccess::Some(BitSet)"]
        
        AA --> AAAll
        AA --> AASome
    end
```

*Sources: [src/internals/subworld.rs:161-165](), [src/internals/subworld.rs:20-27](), [src/internals/subworld.rs:52-61]()*

### Permission System Structure

```mermaid  
graph TB
    subgraph "Permissions&lt;T&gt; Internal Layout"
        P["Permissions&lt;T&gt;"]
        Items["items: SmallVec&lt;[T; 4]&gt;"]
        Shared["shared: usize"]
        Write["write: usize"]
        
        P --> Items
        P --> Shared  
        P --> Write
    end
    
    subgraph "Permission Regions"
        RO["Read-Only Region<br/>[0..shared)"]
        RW["Read-Write Region<br/>[shared..write)"] 
        WO["Write-Only Region<br/>[write..len)"]
        
        Items --> RO
        Items --> RW
        Items --> WO
    end
    
    subgraph "Permission Operations"
        PR["push_read()"]
        PW["push_write()"]
        P2["push() // read+write"]
        RR["remove_read()"]
        RW2["remove_write()"]
        
        PR --> RO
        P2 --> RW
        PW --> WO
    end
```

*Sources: [src/internals/permissions.rs:9-14](), [src/internals/permissions.rs:177-200]()*

## SubWorld Splitting Mechanism

The core functionality of `SubWorld` is its ability to split into two disjoint subworlds, ensuring that concurrent access to different component types is safe.

### Splitting Process

```mermaid
sequenceDiagram
    participant Client
    participant SubWorld as "SubWorld"
    participant ComponentAccess as "ComponentAccess"
    participant Permissions as "Permissions"
    
    Client->>SubWorld: split::<T::View>()
    SubWorld->>+ComponentAccess: requires_permissions()
    ComponentAccess-->>-SubWorld: permissions
    SubWorld->>+ComponentAccess: split(permissions)
    ComponentAccess->>+Permissions: calculate_incompatible()
    Permissions-->>-ComponentAccess: denied_permissions
    ComponentAccess-->>-SubWorld: (left_access, right_access)
    SubWorld-->>Client: (left_subworld, right_subworld)
```

*Sources: [src/internals/subworld.rs:209-228](), [src/internals/subworld.rs:84-146]()*

### Component Access Splitting Logic

The `ComponentAccess::split()` method implements the core logic for ensuring disjoint access:

| Original Access | Split Permissions | Left Result | Right Result |
|----------------|------------------|-------------|--------------|
| `All` | `Read<A>, Write<B>` | `Allow(A:read, B:read+write)` | `Disallow(A:write, B:read+write)` |
| `Allow(perms)` | `subset` | `Allow(subset)` | `Allow(perms - subset)` |
| `Disallow(denied)` | `disjoint_perms` | `Allow(disjoint_perms)` | `Disallow(denied + incompatible)` |

*Sources: [src/internals/subworld.rs:84-146]()*

## Permission System Implementation

The `Permissions<T>` struct uses a sophisticated internal layout to efficiently manage read and write access rights.

### Permission State Management

```mermaid
graph LR
    subgraph "Permission Transitions"
        RO["Read-Only"]
        RW["Read-Write"] 
        WO["Write-Only"]
        None["No Access"]
        
        None -->|"push_read()"| RO
        None -->|"push_write()"| WO
        None -->|"push()"| RW
        RO -->|"push_write()"| RW
        WO -->|"push_read()"| RW
        RW -->|"remove_read()"| WO
        RW -->|"remove_write()"| RO
        RO -->|"remove_read()"| None
        WO -->|"remove_write()"| None
        RW -->|"remove()"| None
    end
```

*Sources: [src/internals/permissions.rs:30-51](), [src/internals/permissions.rs:54-78](), [src/internals/permissions.rs:80-92]()*

### Disjoint Access Validation

The permission system ensures safety through disjoint access validation:

```rust
// From permissions.rs - checking if two permission sets are disjoint
pub fn is_disjoint(&self, other: &Self) -> bool {
    // Read-only permissions conflict with any write access
    // Write permissions conflict with any access
    // Read-write permissions conflict with any access
}
```

*Sources: [src/internals/permissions.rs:232-256]()*

## Integration with Query System

`SubWorld` integrates tightly with the query system to validate access and prevent unauthorized component access.

### Query Validation Flow

```mermaid
graph TD
    subgraph "Query Execution in SubWorld"
        QE["Query::evaluate_query()"]
        VA["validate_archetype_access()"]
        SA["StorageAccessor::with_allowed_archetypes()"]
        VCA["View::validate_access()"]
        ES["EntityStore::get_component_storage()"]
        
        QE --> VA
        QE --> SA
        ES --> VCA
        VCA --> SA
    end
    
    subgraph "Access Control Points"
        AV["Archetype Validation"]
        CV["Component Validation"] 
        EV["Entity Validation"]
        
        VA --> AV
        VCA --> CV
        ES --> EV
    end
    
    subgraph "Error Conditions"
        AD["EntityAccessError::AccessDenied"]
        ENF["EntityAccessError::EntityNotFound"]
        
        AV -->|"invalid archetype"| AD
        CV -->|"invalid component"| AD
        EV -->|"entity not found"| ENF
    end
```

*Sources: [src/internals/query/mod.rs:172-178](), [src/internals/subworld.rs:239-245](), [src/internals/subworld.rs:248-261]()*

### Entry API Integration

The `SubWorld` also controls access through the Entry API:

```mermaid
graph LR
    subgraph "Entry Access Control"
        ER["entry_ref()"]
        EM["entry_mut()"]
        WER["World::entry_ref()"]
        WEM["World::entry_unchecked()"]
        
        ER --> WER
        EM --> WEM
        ER --> VAA["validate_archetype_access()"]
        EM --> VAA
    end
    
    subgraph "Access Validation"
        VAA --> EntryRef["EntryRef { allowed_components }"]
        VAA --> EntryMut["EntryMut { allowed_components }"]
        
        EntryRef --> CAC["ComponentAccess checks"]
        EntryMut --> CAC
    end
```

*Sources: [src/internals/subworld.rs:263-288]()*

## Safety Guarantees and Invariants

The `SubWorld` and `Permissions` systems maintain several critical safety invariants:

### Memory Safety Invariants

1. **Disjoint Access**: Split subworlds never provide overlapping write access to the same component type
2. **Lifetime Safety**: SubWorld references are bounded by the original World lifetime
3. **Archetype Isolation**: Archetype access is validated before any component access

### Construction Safety

```rust
// From subworld.rs - unsafe constructor requires manual validation
pub unsafe fn new_unchecked(
    world: &'a World,
    components: ComponentAccess<'a>,
    archetypes: Option<&'a BitSet>,
) -> Self
```

The `unsafe` constructor places responsibility on the caller to ensure:
- Subworlds represent disjoint portions of the world
- The world is not used while subworlds are alive
- Component and archetype access are properly validated

*Sources: [src/internals/subworld.rs:173-183]()*

### Runtime Validation

```mermaid
graph TD
    subgraph "Runtime Safety Checks"
        QVA["Query::validate_archetype_access()"]
        SVA["SubWorld::validate_archetype_access()"]
        VCA["View::validate_access()"]
        PVD["Permissions::is_disjoint()"]
        
        QVA --> Panic1["panic: archetype not available"]
        SVA --> AD["EntityAccessError::AccessDenied"]
        VCA --> AD2["EntityAccessError::AccessDenied"]
        PVD --> Panic2["panic: overlapping access"]
    end
```

*Sources: [src/internals/query/mod.rs:172-178](), [src/internals/subworld.rs:126-128](), [src/internals/subworld.rs:136-138]()*

## Usage Patterns

### Basic World Splitting

```rust
// Split world for concurrent access to different component types
let (left, right) = world.split::<&mut Position>();
// left: access only to Position (read+write)  
// right: access to everything except Position writes
```

### Query-Based Splitting

```rust
// Split world based on query requirements
let (left, right) = world.split_for_query(&query);
// Permissions calculated from query's view requirements
```

*Sources: [src/internals/subworld.rs:232-237]()*

This system forms the foundation for Legion's safe concurrent execution model, enabling multiple systems to operate on disjoint portions of the world simultaneously while maintaining Rust's memory safety guarantees.

---

# Page: Entry API and Component Access

# Entry API and Component Access

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- benches/insertion.rs
- src/internals/entry.rs
- src/world.rs
- tests/codegen.rs

</details>



The Entry API provides fine-grained access to individual entities and their components within a Legion World. This API is designed for scenarios where you need to access or modify specific entities by their ID, rather than performing bulk operations across multiple entities. For bulk data access patterns, see [Queries and Data Access](#2.3). For understanding the permission system that controls entry access, see [SubWorld and Permissions](#5.1).

## Overview

The Entry API consists of three main types that provide different levels of access to entity data:

- `EntryRef` - Read-only access to entity components
- `EntryMut` - Read and write access to entity components  
- `Entry` - Full access including the ability to add/remove components and modify entity structure

## Entry Type Hierarchy

```mermaid
graph TD
    W["World"]
    SW["SubWorld"]
    E["Entity ID"]
    
    ER["EntryRef<'a>"]
    EM["EntryMut<'a>"]
    EN["Entry<'a>"]
    
    CA["ComponentAccess<'a>"]
    EL["EntityLocation"]
    CS["Components"]
    AS["Archetypes"]
    
    W -->|"entry_ref(entity)"| ER
    SW -->|"entry_ref(entity)"| ER
    SW -->|"entry_mut(entity)"| EM
    W -->|"entry(entity)"| EN
    
    ER -.->|"contains"| EL
    ER -.->|"references"| CS
    ER -.->|"references"| AS
    ER -.->|"constrained by"| CA
    
    EM -.->|"contains"| EL
    EM -.->|"references"| CS
    EM -.->|"references"| AS
    EM -.->|"constrained by"| CA
    
    EN -.->|"contains"| EL
    EN -.->|"owns reference to"| W
```

Sources: [src/internals/entry.rs:42-48](), [src/internals/entry.rs:183-188](), [src/internals/entry.rs:342-350](), [src/world.rs:67-82]()

## Component Access Methods

Each entry type provides different methods for accessing components, with varying safety guarantees and permission requirements:

```mermaid
graph LR
    subgraph "EntryRef Methods"
        ER_GC["get_component<T>()"]
        ER_GCU["get_component_unchecked<T>()"]
        ER_IC["into_component<T>()"]
        ER_ICU["into_component_unchecked<T>()"]
    end
    
    subgraph "EntryMut Methods"
        EM_GC["get_component<T>()"]
        EM_GCM["get_component_mut<T>()"]
        EM_GCU["get_component_unchecked<T>()"]
        EM_IC["into_component<T>()"]
        EM_ICM["into_component_mut<T>()"]
        EM_ICU["into_component_unchecked<T>()"]
    end
    
    subgraph "Entry Methods"
        E_GC["get_component<T>()"]
        E_GCM["get_component_mut<T>()"]
        E_GCU["get_component_unchecked<T>()"]
        E_IC["into_component<T>()"]
        E_ICM["into_component_mut<T>()"]
        E_ICU["into_component_unchecked<T>()"]
        E_AC["add_component<T>()"]
        E_RC["remove_component<T>()"]
    end
    
    subgraph "Return Types"
        RT_R["Result<&T, ComponentError>"]
        RT_RM["Result<&mut T, ComponentError>"]
        RT_V["void"]
    end
    
    ER_GC --> RT_R
    ER_GCU --> RT_RM
    ER_IC --> RT_R
    ER_ICU --> RT_RM
    
    EM_GC --> RT_R
    EM_GCM --> RT_RM
    EM_GCU --> RT_RM
    EM_IC --> RT_R
    EM_ICM --> RT_RM
    EM_ICU --> RT_RM
    
    E_GC --> RT_R
    E_GCM --> RT_RM
    E_GCU --> RT_RM
    E_IC --> RT_R
    E_ICM --> RT_RM
    E_ICU --> RT_RM
    E_AC --> RT_V
    E_RC --> RT_V
```

Sources: [src/internals/entry.rs:129-179](), [src/internals/entry.rs:276-338](), [src/internals/entry.rs:408-513]()

## Component Access Flow

The component access process involves several validation and lookup steps:

```mermaid
flowchart TD
    Start["Component Access Request"]
    PT["Permission Check"]
    CL["Component Lookup"]
    AL["Archetype Lookup"]
    SL["Storage Lookup"]
    
    Start --> PT
    PT -->|"allows_read/write"| CL
    PT -->|"denied"| CE["ComponentError::Denied"]
    
    CL --> AL
    AL -->|"archetype found"| SL
    AL -->|"archetype not found"| CNF["ComponentError::NotFound"] 
    
    SL -->|"component exists"| CR["Component Reference"]
    SL -->|"component missing"| CNF
    
    subgraph "Storage Resolution"
        SR1["components.get_downcast::<T>()"]
        SR2["storage.get(archetype)"]
        SR3["slice.into_slice().get(component)"]
        
        SR1 --> SR2
        SR2 --> SR3
    end
    
    SL --> SR1
    SR3 --> CR
```

Sources: [src/internals/entry.rs:130-150](), [src/internals/entry.rs:277-300](), [src/internals/entry.rs:409-422]()

## Error Handling

The Entry API uses `ComponentError` to handle two main failure scenarios:

| Error Type | Description | When It Occurs |
|------------|-------------|----------------|
| `ComponentError::NotFound` | Component not found on entity | Entity exists but doesn't have the requested component type |
| `ComponentError::Denied` | Access permission denied | SubWorld permissions don't allow read/write access to component type |

The error types include both the `ComponentTypeId` and human-readable type name for debugging purposes.

Sources: [src/internals/entry.rs:18-40]()

## Entity Modification Operations

The full `Entry` type supports structural modifications to entities through archetype transitions:

```mermaid
flowchart TD
    AM["add_component<T>()"]
    RM["remove_component<T>()"]
    
    subgraph "Add Component Flow"
        AC1["Check if component exists"]
        AC2["Replace existing value"]
        AC3["Create target archetype"]
        AC4["Transfer entity to new archetype"]
        AC5["Add component to storage"]
        AC6["Update entity location"]
        
        AM --> AC1
        AC1 -->|"exists"| AC2
        AC1 -->|"missing"| AC3
        AC3 --> AC4
        AC4 --> AC5
        AC5 --> AC6
    end
    
    subgraph "Remove Component Flow"
        RC1["Check if component exists"]
        RC2["Create target archetype"]
        RC3["Transfer entity to new archetype"]
        RC4["Update entity location"]
        
        RM --> RC1
        RC1 -->|"exists"| RC2
        RC1 -->|"missing"| RN["No operation"]
        RC2 --> RC3
        RC3 --> RC4
    end
    
    subgraph "Archetype System"
        DA["DynamicArchetype"]
        AS["ArchetypeSource"]
        LF["LayoutFilter"]
        
        DA -.->|"implements"| AS
        DA -.->|"implements"| LF
    end
    
    AC3 -.-> DA
    RC2 -.-> DA
```

Sources: [src/internals/entry.rs:452-485](), [src/internals/entry.rs:487-513](), [src/internals/entry.rs:516-560]()

## Safety Considerations

The Entry API provides both safe and unsafe variants of component access methods:

### Safe Methods
- `get_component<T>()` - Borrows immutably, checked at compile time
- `get_component_mut<T>()` - Borrows mutably, checked at compile time  
- `into_component<T>()` - Consumes entry, returns borrowed reference

### Unsafe Methods
- `get_component_unchecked<T>()` - Bypasses borrow checking
- `into_component_unchecked<T>()` - Bypasses borrow checking

The unsafe methods are marked with appropriate documentation warning that the caller must ensure no mutable aliasing occurs.

Sources: [src/internals/entry.rs:153-179](), [src/internals/entry.rs:303-331](), [src/internals/entry.rs:431-449]()

## Permission Integration

Entry types integrate with Legion's permission system through the `ComponentAccess` type:

```mermaid
graph TD
    CA["ComponentAccess<'a>"]
    AR["allows_read(ComponentTypeId)"]
    AW["allows_write(ComponentTypeId)"]
    
    ER["EntryRef"] -.->|"uses"| CA
    EM["EntryMut"] -.->|"uses"| CA
    
    CA --> AR
    CA --> AW
    
    AR -->|"true"| RO["Read Operation Allowed"]
    AR -->|"false"| RD["ComponentError::Denied"]
    
    AW -->|"true"| WO["Write Operation Allowed"] 
    AW -->|"false"| WD["ComponentError::Denied"]
```

Sources: [src/internals/entry.rs:47](), [src/internals/entry.rs:78-82](), [src/internals/entry.rs:108-112]()

## Performance Characteristics

The Entry API is optimized for individual entity access but has different performance characteristics compared to bulk query operations:

| Operation | Performance | Use Case |
|-----------|-------------|----------|
| Component read via Entry | O(1) lookup | Individual entity inspection |
| Component write via Entry | O(1) lookup | Individual entity modification |
| Add component via Entry | O(n) archetype transfer | Rare structural changes |
| Remove component via Entry | O(n) archetype transfer | Rare structural changes |
| Bulk query iteration | O(k) where k = matching entities | Processing many entities |

The documentation in [src/world.rs:84-85]() explicitly notes that creating entities with initial components via `push` or `extend` is significantly faster than adding components individually through the Entry API.

Sources: [src/world.rs:84-85](), [src/internals/entry.rs:452-513]()

---

# Page: Development and Testing

# Development and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/ci.yml
- .gitignore
- src/internals/systems/resources.rs
- src/systems.rs
- tests/query_api.rs
- tests/world_api.rs

</details>



This document provides an overview of Legion's development practices, testing infrastructure, and quality assurance processes. It covers the testing strategy, continuous integration pipeline, and build system configuration that ensures Legion's reliability and performance across different platforms and use cases.

For detailed information about specific testing approaches, see [Testing Strategy](#6.1). For performance validation and benchmarking details, see [Performance and Benchmarking](#6.2). For build configuration and CI setup, see [Build System and CI](#6.3).

## Development Philosophy

Legion follows a comprehensive testing strategy that emphasizes:

- **Cross-platform compatibility** - Testing on Windows, macOS, and Linux
- **Multi-toolchain validation** - Supporting stable, beta, and nightly Rust versions  
- **Feature-gated testing** - Ensuring optional features work correctly in isolation
- **Performance validation** - Stress testing and benchmarking critical operations
- **API contract validation** - Comprehensive testing of public interfaces

## Testing Infrastructure Overview

Legion's testing infrastructure is built around cargo's native testing framework, extended with feature-specific testing and parallel execution validation.

### Test Organization Structure

```mermaid
graph TB
    subgraph "Test Categories"
        UT["Unit Tests<br/>(inline in modules)"]
        IT["Integration Tests<br/>(tests/ directory)"]
        DT["Documentation Tests<br/>(embedded in docs)"]
    end
    
    subgraph "Integration Test Files"
        QA["query_api.rs<br/>Query System Tests"]
        WA["world_api.rs<br/>World Management Tests"]
        SA["systems_api.rs<br/>System Execution Tests"]
    end
    
    subgraph "Feature Testing"
        PF["parallel Feature Tests"]
        SF["serialize Feature Tests"] 
        EF["crossbeam-events Tests"]
        CF["codegen Macro Tests"]
    end
    
    IT --> QA
    IT --> WA  
    IT --> SA
    
    QA --> PF
    WA --> EF
    SA --> CF
    
    UT -.->|"validates"| "Component Storage"
    UT -.->|"validates"| "Resource Management"
    UT -.->|"validates"| "Query Logic"
    
    style PF fill:#e1f5fe
    style SF fill:#f3e5f5
    style EF fill:#e8f5e8
    style CF fill:#fff3e0
```

Sources: [tests/query_api.rs:1-512](), [tests/world_api.rs:1-351](), [src/internals/systems/resources.rs:444-483]()

## Continuous Integration Pipeline

Legion uses GitHub Actions to provide comprehensive CI/CD validation across multiple dimensions.

### CI Pipeline Architecture

```mermaid
graph TD
    subgraph "Trigger Events"
        PR["Pull Request"]
        PM["Push to main/master"]  
        BS["Bors Staging/Trying"]
    end
    
    subgraph "Build Matrix"
        subgraph "Operating Systems"
            UB["ubuntu-latest"]
            WIN["windows-latest"] 
            MAC["macos-latest"]
        end
        
        subgraph "Rust Toolchains"
            ST["stable"]
            BT["beta"]
            NT["nightly"]
        end
    end
    
    subgraph "Validation Steps"
        TC["Toolchain Installation"]
        FC["Format Check<br/>(rustfmt)"]
        CC["Clippy Linting"]
        FT["Feature Testing<br/>(cargo hack)"]
    end
    
    subgraph "Test Execution"
        WT["Workspace Tests"]
        EF["Each Feature Tests"]
        PT["Parallel Tests"]
    end
    
    PR --> TC
    PM --> TC
    BS --> TC
    
    TC --> FC
    FC --> CC
    CC --> FT
    FT --> WT
    WT --> EF
    EF --> PT
    
    UB -.->|"runs on"| TC
    WIN -.->|"runs on"| TC
    MAC -.->|"runs on"| TC
    
    ST -.->|"tested with"| TC
    BT -.->|"tested with"| TC
    NT -.->|"tested with"| TC
```

Sources: [.github/workflows/ci.yml:1-76]()

The CI pipeline implements several key validation stages:

| Stage | Command | Purpose |
|-------|---------|---------|
| Format Check | `cargo +nightly fmt --all -- --check` | Ensures consistent code formatting |
| Linting | `cargo +nightly clippy -Z unstable-options --workspace --all-targets --all-features` | Static analysis and code quality |
| Feature Testing | `cargo hack test --workspace --each-feature` | Validates each feature in isolation |
| Build Matrix | 3 OS × 3 toolchains = 9 combinations | Cross-platform compatibility |

Sources: [.github/workflows/ci.yml:52-60]()

## Test Component Ecosystem

Legion's tests use a standardized set of component types that represent common game development patterns:

### Standard Test Components

```mermaid
graph LR
    subgraph "Transform Components"
        POS["Pos(f32, f32, f32)<br/>Position"]
        ROT["Rot(f32, f32, f32)<br/>Rotation"] 
        SCL["Scale(f32, f32, f32)<br/>Scale"]
    end
    
    subgraph "Physics Components"
        VEL["Vel(f32, f32, f32)<br/>Velocity"]
        ACC["Accel(f32, f32, f32)<br/>Acceleration"]
    end
    
    subgraph "Metadata Components"
        MOD["Model(u32)<br/>Model ID"]
        STC["Static<br/>Marker Component"]
    end
    
    subgraph "Test Scenarios"
        QT["Query Tests"]
        WT["World Tests"] 
        ST["System Tests"]
    end
    
    POS --> QT
    ROT --> QT
    VEL --> WT
    MOD --> ST
    STC --> ST
    
    QT -.->|"validates"| "Read/Write Operations"
    WT -.->|"validates"| "Entity Lifecycle"
    ST -.->|"validates"| "System Execution"
```

Sources: [tests/query_api.rs:10-23](), [tests/world_api.rs:5-18]()

## Feature-Gated Testing Strategy

Legion extensively uses Cargo features to provide optional functionality, and the testing strategy reflects this modular approach:

### Feature Test Matrix

| Feature | Test Coverage | Key Validations |
|---------|---------------|-----------------|
| `parallel` | Parallel query execution, atomic operations | `par_for_each_chunk_mut`, `AtomicUsize` coordination |
| `crossbeam-events` | Event system integration | Entity removal notifications, channel communication |
| `serialize` | World state persistence | Component serialization, entity ID stability |
| `extended-tuple-impls` | Extended tuple support | Resource access with large tuple sizes |

The parallel feature testing demonstrates sophisticated validation of concurrent operations:

```rust
// Example from parallel testing
#[cfg(feature = "parallel")]
let count = AtomicUsize::new(0);
query.par_for_each_chunk_mut(&mut world, |chunk| {
    for (entity, pos) in chunk.into_iter_entities() {
        count.fetch_add(1, Ordering::SeqCst);
    }
});
```

Sources: [tests/query_api.rs:115-143](), [tests/world_api.rs:280-308]()

## Quality Assurance Practices

### Code Quality Tools

Legion employs multiple static analysis tools to maintain code quality:

- **rustfmt** - Automated code formatting with nightly toolchain features
- **clippy** - Comprehensive linting with all features enabled
- **cargo hack** - Feature combination testing to prevent feature interaction bugs

### Performance and Stress Testing

The test suite includes stress testing scenarios designed to validate performance under load:

```rust
// Stress test example - lots_of_deletes
#[test]
fn lots_of_deletes() {
    for _ in 0..10000 {
        let mut world = World::default();
        world.extend(components).to_vec();
        // World automatically dropped, testing cleanup performance
    }
}
```

Sources: [tests/world_api.rs:313-324]()

### Change Detection Validation

Legion includes comprehensive testing of its change detection system, ensuring that systems only process entities when their components have actually changed:

```rust
// Change detection testing
let mut query = <(Entity, Write<Pos>)>::query()
    .filter(maybe_changed::<Pos>());
    
// First iteration processes all entities
// Second iteration processes none (no changes)
```

Sources: [tests/query_api.rs:355-388](), [tests/query_api.rs:390-425]()

This comprehensive testing strategy ensures Legion maintains high reliability and performance across all supported platforms and feature combinations, providing confidence for production game development scenarios.

---

# Page: Testing Strategy

# Testing Strategy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- tests/query_api.rs
- tests/systems_basic.rs
- tests/systems_failures.rs
- tests/systems_for_each.rs
- tests/systems_par_for_each.rs
- tests/world_api.rs

</details>



This document explains the comprehensive testing approach used in the Legion ECS library, covering unit tests, integration tests, feature-specific tests, and compilation failure validation. The testing strategy ensures correctness, performance, and safety of the ECS APIs across different usage patterns and feature combinations.

For information about performance benchmarking, see [Performance and Benchmarking](#6.2). For build system configuration that enables conditional testing, see [Build System and CI](#6.3).

## Testing Architecture Overview

Legion employs a multi-layered testing strategy that validates functionality at different levels of abstraction, from individual API methods to complete system integration scenarios.

```mermaid
graph TD
    subgraph "Test Categories"
        UT["Unit Tests"]
        IT["Integration Tests"] 
        FT["Feature Tests"]
        CT["Compilation Tests"]
        PT["Property Tests"]
    end
    
    subgraph "Core API Testing"
        QT["Query API Tests"]
        WT["World API Tests"]
        ST["System Tests"]
        ET["Entry API Tests"]
    end
    
    subgraph "Advanced Feature Testing"
        PAR["Parallel Tests"]
        SER["Serialization Tests"]
        EV["Event Tests"]
        MAC["Macro Tests"]
    end
    
    subgraph "Test Infrastructure"
        TB["trybuild"]
        CR["criterion"]
        AT["AtomicUsize Counters"]
        HM["HashMap Validation"]
    end
    
    UT --> QT
    UT --> WT
    UT --> ST
    
    IT --> ST
    IT --> ET
    
    FT --> PAR
    FT --> SER
    FT --> EV
    FT --> MAC
    
    CT --> TB
    PT --> AT
    PT --> HM
    
    QT -.-> CR
    ST -.-> AT
    MAC -.-> TB
```

**Testing Architecture Components**
- **Unit Tests**: Validate individual API methods and core functionality
- **Integration Tests**: Test interactions between different ECS components
- **Feature Tests**: Validate optional features enabled by Cargo feature flags
- **Compilation Tests**: Ensure certain code patterns fail to compile correctly
- **Property Tests**: Verify invariants and expected behaviors hold across operations

Sources: [tests/query_api.rs:1-512](), [tests/world_api.rs:1-351](), [tests/systems_basic.rs:1-207]()

## Query API Testing Strategy

The query system receives extensive testing coverage due to its central role in ECS data access patterns. Tests validate both sequential and parallel query execution.

```mermaid
graph LR
    subgraph "Query Test Types"
        RT["Read Tests"]
        WT["Write Tests"]
        TRT["TryRead Tests"]
        TWT["TryWrite Tests"]
        MT["Mixed Tests"]
        CT["Changed Tests"]
    end
    
    subgraph "Query Execution Modes"
        SEQ["Sequential Iteration"]
        PAR["Parallel Processing"]
        CHUNK["Chunk Processing"]
        FOREACH["ForEach Pattern"]
    end
    
    subgraph "Test Components"
        POS["Pos(f32,f32,f32)"]
        ROT["Rot(f32,f32,f32)"]
        SCALE["Scale(f32,f32,f32)"]
        VEL["Vel(f32,f32,f32)"]
    end
    
    RT --> SEQ
    RT --> PAR
    WT --> SEQ
    WT --> PAR
    TRT --> SEQ
    TWT --> SEQ
    MT --> SEQ
    CT --> SEQ
    
    PAR --> CHUNK
    PAR --> FOREACH
    
    RT -.-> POS
    RT -.-> ROT
    WT -.-> POS
    WT -.-> ROT
    TRT -.-> ROT
    TWT -.-> ROT
```

**Key Query Testing Patterns:**

| Test Pattern | Function | Validation Method |
|--------------|----------|-------------------|
| `query_read_entity_data` | Basic read access | HashMap expected vs actual comparison |
| `query_try_read_entity_data` | Optional component access | None/Some result validation |
| `query_write_entity_data` | Mutable component access | Direct mutation verification |
| `query_cached_read_entity_data` | Cached query performance | Count and value verification |
| `query_read_entity_data_par` | Parallel iteration | AtomicUsize counter validation |

The tests use a consistent pattern of creating test components, storing expected results in `HashMap<Entity, (Component, Component)>`, then validating actual query results match expectations.

Sources: [tests/query_api.rs:25-51](), [tests/query_api.rs:115-143](), [tests/query_api.rs:172-199]()

## World API Testing Strategy  

World API tests focus on entity lifecycle management, component manipulation, and world state consistency across various operations.

```mermaid
graph TD
    subgraph "Entity Lifecycle Tests"
        INS["insert"]
        GET["get_component"] 
        REM["remove"]
        CLR["delete_all"]
        MRG["merge"]
    end
    
    subgraph "Component Mutation Tests"
        ADD["mutate_add_component"]
        REMCOMP["mutate_remove_component"]
        MOD["component_modification"]
    end
    
    subgraph "World State Validation"
        CNT["contains()"]
        QRY["query().iter().count()"]
        ENT["entry_ref().get_component()"]
        HST["HashSet<Entity>"]
    end
    
    subgraph "Advanced Operations"
        EVT["delete_entities_on_drop"]
        STRESS["lots_of_deletes"]
        ITER["iter_entities"]
    end
    
    INS --> CNT
    GET --> ENT
    REM --> CNT
    CLR --> QRY
    MRG --> ENT
    
    ADD --> QRY
    REMCOMP --> QRY
    
    EVT --> HST
    STRESS --> INS
    ITER --> HST
```

**Critical World API Test Patterns:**

- **Entity Validation**: `world.contains(entity)` checks after insertions and deletions
- **Component Access**: `world.entry_ref(entity).get_component::<T>()` for type-safe access
- **Query Consistency**: Query result counts must match expected entity counts
- **Stress Testing**: `lots_of_deletes` runs 10,000 iterations to catch memory leaks

Sources: [tests/world_api.rs:20-28](), [tests/world_api.rs:70-91](), [tests/world_api.rs:313-324]()

## System Definition Testing

System tests validate the procedural macro system that generates system implementations from user-defined functions.

```mermaid
graph LR
    subgraph "System Macro Tests"
        EMPTY["empty()"]
        RES["with_resource()"]
        MUTRES["with_mut_resource()"]
        WORLD["with_world()"]
        CMD["with_cmd()"]
        COMP["with_components()"]
        GEN["with_generics()"]
        STATE["with_state()"]
        QUERY["with_query()"]
    end
    
    subgraph "System Types"
        BASIC["#[system]"]
        FOREACH["#[system(for_each)]"]
        PARFOREACH["#[system(par_for_each)]"]
    end
    
    subgraph "Generated Code"
        SCHEDBUILDER["Schedule::builder()"]
        ADDSYSTEM["add_system()"]
        ADDTHREADLOCAL["add_thread_local()"]
        BUILD["build()"]
    end
    
    EMPTY --> BASIC
    RES --> BASIC
    MUTRES --> BASIC
    WORLD --> BASIC
    CMD --> BASIC
    COMP --> BASIC
    GEN --> BASIC
    STATE --> BASIC
    QUERY --> BASIC
    
    BASIC --> SCHEDBUILDER
    FOREACH --> SCHEDBUILDER
    PARFOREACH --> SCHEDBUILDER
    
    SCHEDBUILDER --> ADDSYSTEM
    SCHEDBUILDER --> ADDTHREADLOCAL
    ADDSYSTEM --> BUILD
    ADDTHREADLOCAL --> BUILD
```

**System Test Categories:**

| Test Function | Validates | System Signature |
|---------------|-----------|------------------|
| `empty` | Minimal system compilation | `fn basic() {}` |
| `with_resource` | Resource parameter handling | `fn basic(#[resource] _: &usize)` |
| `with_components` | Component access attributes | `#[read_component(f32)] #[write_component(usize)]` |
| `with_generics` | Generic type parameters | `fn basic<T: Component + Debug>` |
| `with_two_queries` | Multiple query parameter handling | Two `Query<T>` parameters |

Sources: [tests/systems_basic.rs:16-22](), [tests/systems_basic.rs:103-115](), [tests/systems_basic.rs:177-205]()

## Feature-Gated Testing

Legion uses Cargo feature flags to enable optional functionality. Tests are conditionally compiled to match available features.

```mermaid
graph TD
    subgraph "Feature Flags"
        PAR["parallel"]
        SER["serialize"] 
        EV["crossbeam-events"]
        CG["codegen"]
    end
    
    subgraph "Parallel Tests"
        PARQUERY["query_read_entity_data_par"]
        PARFOREACH["query_read_entity_data_par_foreach"]
        ATOMICCOUNT["AtomicUsize::new(0)"]
    end
    
    subgraph "Event Tests"
        DROP["delete_entities_on_drop"]
        CHANNEL["crossbeam_channel::unbounded"]
        SUBSCRIBE["world.subscribe()"]
    end
    
    subgraph "Codegen Tests"
        SYSMACRO["#[system] macro tests"]
        COMPILE["Schedule::builder()"]
    end
    
    PAR --> PARQUERY
    PAR --> PARFOREACH
    PAR --> ATOMICCOUNT
    
    EV --> DROP
    EV --> CHANNEL
    EV --> SUBSCRIBE
    
    CG --> SYSMACRO
    CG --> COMPILE
    
    PARQUERY -.-> ATOMICCOUNT
    PARFOREACH -.-> ATOMICCOUNT
    DROP -.-> CHANNEL
```

**Feature-Specific Test Patterns:**

- **Parallel Testing**: Uses `AtomicUsize` counters to verify parallel execution occurs
- **Event Testing**: Validates entity removal events are properly published to channels
- **Codegen Testing**: Ensures system macros generate correct `Schedule` configurations

Sources: [tests/query_api.rs:4-5](), [tests/world_api.rs:280-308](), [tests/systems_basic.rs:1-2]()

## Compilation Failure Testing

Legion uses `trybuild` to ensure certain invalid code patterns fail to compile with helpful error messages.

```mermaid
graph LR
    subgraph "Failure Testing"
        TB["trybuild::TestCases"]
        CF["compile_fail()"]
        FAILDIR["tests/failures/*.rs"]
    end
    
    subgraph "Expected Failures"
        BORROW["Borrow Checker Violations"]
        TYPE["Type Safety Violations"] 
        MACRO["Macro Usage Errors"]
        PERM["Permission Violations"]
    end
    
    TB --> CF
    CF --> FAILDIR
    
    FAILDIR -.-> BORROW
    FAILDIR -.-> TYPE
    FAILDIR -.-> MACRO
    FAILDIR -.-> PERM
```

The `systems_failures` test ensures that invalid system definitions are caught at compile time rather than runtime, providing better developer experience.

Sources: [tests/systems_failures.rs:3-8]()

## Test Data and Validation Patterns

Legion tests employ consistent patterns for test data creation and result validation across different test suites.

**Common Test Components:**
```rust
// Standard test components used across test files
struct Pos(f32, f32, f32);    // Position component
struct Rot(f32, f32, f32);    // Rotation component  
struct Scale(f32, f32, f32);  // Scale component
struct Vel(f32, f32, f32);    // Velocity component
struct Model(u32);            // Model ID component
struct Static;                // Marker component
```

**Validation Strategies:**
- **HashMap Comparison**: Expected vs actual entity-component mappings
- **Count Verification**: Query result counts match expected entity counts  
- **Atomic Counters**: Parallel execution verification using `AtomicUsize`
- **Entity Containment**: `world.contains(entity)` for lifecycle validation
- **Component Access**: Type-safe component retrieval through Entry API

The testing strategy ensures Legion provides a reliable, performant, and safe ECS implementation suitable for production game development while maintaining excellent developer ergonomics through comprehensive validation of all API surfaces.

Sources: [tests/query_api.rs:10-23](), [tests/world_api.rs:5-18](), [tests/systems_basic.rs:11-14]()

---

# Page: Performance and Benchmarking

# Performance and Benchmarking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- benches/benchmarks.rs
- benches/insertion.rs
- benches/parallel_query.rs
- benches/transform.rs
- src/internals/entry.rs
- tests/codegen.rs

</details>



This section documents Legion's performance characteristics and benchmarking infrastructure. It covers the benchmarking setup using Criterion, performance analysis of core ECS operations, and optimization strategies for different usage patterns.

For information about testing strategies and validation approaches, see [Testing Strategy](#6.1). For details about the build system and CI pipeline configuration, see [Build System and CI](#6.3).

## Benchmarking Infrastructure

Legion uses [Criterion.rs](https://crates.io/crates/criterion) as its primary benchmarking framework to measure performance across different ECS operations. The benchmarking suite is organized into several focused benchmark modules that test specific aspects of the ECS performance.

### Benchmark Architecture

```mermaid
graph TB
    subgraph "Benchmark Organization"
        CR["criterion"]
        
        subgraph "Core Benchmarks"
            BM["benches/benchmarks.rs"]
            PQ["benches/parallel_query.rs"] 
            TR["benches/transform.rs"]
            IN["benches/insertion.rs"]
        end
        
        subgraph "Test Scenarios"
            CD["create-delete"]
            IS["iter-simple"]
            IC["iter-complex"]
            ICS["iter-chunks-simple"]
            ICX["iter-chunks-complex"]
            PQS["concurrent queries"]
            TUP["update transform"]
            INS["insertion patterns"]
        end
        
        subgraph "Performance Targets"
            SEQ["Sequential Processing"]
            PAR["Parallel Processing"]
            ID["Ideal Baseline"]
            BC["Batch vs Individual"]
        end
    end
    
    CR --> BM
    CR --> PQ
    CR --> TR
    CR --> IN
    
    BM --> CD
    BM --> IS
    BM --> IC
    BM --> ICS
    BM --> ICX
    
    PQ --> PQS
    TR --> TUP
    IN --> INS
    
    PQS --> SEQ
    PQS --> PAR
    TUP --> ID
    INS --> BC
```

**Sources:** [benches/benchmarks.rs:1-179](), [benches/parallel_query.rs:1-199](), [benches/transform.rs:1-109](), [benches/insertion.rs:1-66]()

### Component Test Types

The benchmarks use several standard component types to represent common game development scenarios:

| Component | Purpose | Usage Pattern |
|-----------|---------|---------------|
| `Position(f32)` | Spatial positioning | Read/Write in movement systems |
| `Rotation(f32)` | Orientation data | Read/Write in transform systems |
| `Transform(Matrix4<f32>)` | Computed transform matrix | Write-heavy, computed from other components |
| `A(f32)`, `B(f32)`, `C(f32)` | Generic test components | Various access patterns |

**Sources:** [benches/benchmarks.rs:27-31](), [benches/transform.rs:7-16](), [benches/parallel_query.rs:6-13]()

## Core ECS Operation Benchmarks

### Entity Lifecycle Performance

The entity creation and deletion benchmarks measure the performance of basic entity management operations:

```mermaid
graph LR
    subgraph "Entity Lifecycle Benchmarks"
        CD["create-delete"]
        
        subgraph "Operations"
            CR["world.extend()"]
            RM["world.remove()"]
        end
        
        subgraph "Test Sizes"
            S1["100 entities"]
            S2["200 entities"] 
            S3["...up to 1000"]
        end
        
        CD --> CR
        CD --> RM
        CD --> S1
        CD --> S2
        CD --> S3
    end
```

The benchmark creates entities with `Position` components and immediately removes them, testing the overhead of entity allocation and deallocation cycles.

**Sources:** [benches/benchmarks.rs:76-91]()

### Query Iteration Performance

Legion benchmarks different query iteration patterns to understand performance characteristics:

#### Simple Iteration
Tests basic query performance with minimal archetype fragmentation:
- 2,000 entities with `(Position, Rotation)` components
- 10,000 background entities with mixed component types
- Query: `<(Read<Position>, Write<Rotation>)>`

#### Complex Iteration  
Tests query performance with high archetype fragmentation:
- 200 batches of 2,000 entities each (400,000 total entities)
- Complex filtering with `!component::<A>()`
- Tests performance degradation with many archetypes

**Sources:** [benches/benchmarks.rs:93-125]()

### Chunk-Based Access Patterns

Legion provides chunk-based iteration for performance-critical scenarios where direct slice access is beneficial:

```mermaid
graph TB
    subgraph "Chunk Access Performance"
        QIC["query.iter_chunks_mut()"]
        
        subgraph "Access Methods"
            CS["component_slice_mut()"]
            UC["get_unchecked_mut()"]
        end
        
        subgraph "Performance Benefits"
            VA["Vectorized Access"]
            CC["Cache Coherency"]
            BB["Branch Reduction"]
        end
        
        QIC --> CS
        CS --> UC
        
        UC --> VA
        UC --> CC  
        UC --> BB
    end
```

Chunk-based access bypasses iterator overhead and enables more efficient memory access patterns for bulk operations.

**Sources:** [benches/benchmarks.rs:127-169]()

## Parallel Query Performance Analysis

### Concurrent Query Execution

Legion's parallel query system enables multiple queries to execute concurrently when they access disjoint component sets. The parallel query benchmarks compare three execution strategies:

| Strategy | Implementation | Use Case |
|----------|---------------|----------|
| Sequential Ideal | Plain Vec operations | Theoretical performance ceiling |
| Sequential ECS | Standard query iteration | Single-threaded ECS processing |
| Parallel ECS | `rayon::join` with unsafe queries | Multi-threaded ECS processing |

**Sources:** [benches/parallel_query.rs:100-133]()

### Parallel Execution Flow

```mermaid
graph TD
    subgraph "Parallel Query Execution"
        RJ["rayon::join()"]
        
        subgraph "Query Branch A"
            QA["<(Write<B>, Read<A>)>::query()"]
            IUA["iter_unchecked()"]
        end
        
        subgraph "Query Branch B" 
            QB["<(Write<C>, Read<A>)>::query()"]
            IUB["iter_unchecked()"]
        end
        
        subgraph "Safety Requirements"
            DC["Disjoint Components"]
            UB["Unsafe Boundaries"]
            MC["Memory Coherency"]
        end
        
        RJ --> QA
        RJ --> QB
        QA --> IUA
        QB --> IUB
        
        IUA --> DC
        IUB --> DC
        DC --> UB
        DC --> MC
    end
```

The parallel implementation uses `iter_unchecked` to bypass borrow checking, relying on the component access patterns to ensure memory safety.

**Sources:** [benches/parallel_query.rs:120-133]()

### Transform System Benchmarking

The transform benchmark simulates a common game development scenario where transform matrices are computed from position, orientation, and scale components:

```mermaid
graph LR
    subgraph "Transform Pipeline Benchmark"
        subgraph "Input Components"
            POS["Position(Vector3)"]
            ORI["Orientation(Quaternion)"]
            SCA["Scale(Vector3)"]
        end
        
        subgraph "Processing"
            PROC["process()"]
        end
        
        subgraph "Output"
            TRA["Transform(Matrix4)"]
        end
        
        subgraph "Execution Modes"
            ID["Ideal Vec Processing"]
            SEQ["Sequential ECS"]
            PAR["par_for_each_mut()"]
        end
        
        POS --> PROC
        ORI --> PROC
        SCA --> PROC 
        PROC --> TRA
        
        PROC --> ID
        PROC --> SEQ
        PROC --> PAR
    end
```

This benchmark measures the overhead of ECS abstraction compared to direct Vec processing and evaluates the effectiveness of parallel processing for compute-heavy operations.

**Sources:** [benches/transform.rs:18-81]()

## Insertion Performance Patterns

### Batched vs Individual Insertion

Legion's insertion benchmarks compare different entity creation strategies:

| Pattern | Implementation | Performance Characteristics |
|---------|---------------|---------------------------|
| Individual | `world.extend(vec![(component,)])` per entity | High overhead per entity |
| Batched | `world.extend(components_vec)` | Amortized allocation costs |
| Baseline | Vec creation without ECS | Theoretical minimum |

The batched insertion approach significantly reduces allocation overhead by processing multiple entities in a single archetype operation.

**Sources:** [benches/insertion.rs:27-56]()

### Archetype Creation Overhead

```mermaid
graph TB
    subgraph "Insertion Performance Factors"
        subgraph "Archetype Management"
            AC["Archetype Creation"]
            AS["Storage Allocation"]
            AL["Layout Calculation"]
        end
        
        subgraph "Batch Benefits"
            AA["Amortized Allocation"]
            RC["Reduced Copies"]
            CI["Cache Improvement"]
        end
        
        subgraph "Individual Penalties"
            RA["Repeated Allocation"]
            MC["Multiple Copies"]
            CF["Cache Fragmentation"]
        end
        
        AC --> AS
        AS --> AL
        
        AC --> AA
        AA --> RC
        RC --> CI
        
        AC --> RA
        RA --> MC
        MC --> CF
    end
```

**Sources:** [benches/insertion.rs:40-56]()

## Performance Optimization Strategies

### Query Access Patterns

Based on benchmark results, Legion performance is optimized by:

1. **Minimizing Archetype Fragmentation**: Keep related components together to reduce query complexity
2. **Batch Operations**: Use `world.extend()` for multiple entities rather than individual insertion
3. **Parallel-Safe Queries**: Design component access patterns to enable safe parallelization
4. **Chunk-Based Processing**: Use chunk iteration for performance-critical bulk operations

### Memory Layout Considerations

The benchmarks demonstrate that Legion's archetype-based storage provides:
- **Cache Efficiency**: Components of the same type are stored contiguously
- **Parallel Safety**: Disjoint component access enables safe parallelization  
- **Scalability**: Performance scales well with entity count when properly batched

**Sources:** [benches/benchmarks.rs:52-66](), [benches/parallel_query.rs:135-165]()

---

# Page: Build System and CI

# Build System and CI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/ci.yml
- .gitignore
- Cargo.toml
- src/internals/systems/resources.rs
- src/systems.rs

</details>



This document covers the build configuration, feature flag system, and continuous integration pipeline for Legion ECS. It explains how the library is compiled with different feature combinations, how dependencies are managed conditionally, and how the automated testing ensures compatibility across platforms and Rust toolchains.

For information about the testing strategy and benchmarking methodology, see [Testing Strategy](#6.1) and [Performance and Benchmarking](#6.2).

## Feature Flag System

Legion uses Cargo's feature flag system to provide modular compilation, allowing users to include only the functionality they need. The library defines several optional features that control compilation of different subsystems.

### Default Features

The library enables four features by default: `parallel`, `serialize`, `crossbeam-events`, and `codegen`. This provides a full-featured experience while allowing users to opt out of specific functionality.

```mermaid
graph TD
    default["default"]
    parallel["parallel"]
    serialize["serialize"] 
    crossbeam_events["crossbeam-events"]
    codegen["codegen"]
    
    default --> parallel
    default --> serialize
    default --> crossbeam_events
    default --> codegen
```

**Default Features Configuration**
Sources: [Cargo.toml:14]()

### Feature Dependencies

Each feature controls specific dependencies and compilation paths:

```mermaid
graph TB
    subgraph "Core Features"
        parallel["parallel"] --> rayon["rayon"]
        serialize["serialize"] --> serde["serde"]
        serialize --> erased_serde["erased-serde"] 
        serialize --> uuid["uuid"]
        serialize --> scoped_tls["scoped-tls-hkt"]
        crossbeam_events["crossbeam-events"] --> crossbeam_channel["crossbeam-channel"]
        codegen["codegen"] --> legion_codegen["legion_codegen"]
    end
    
    subgraph "Platform Features"
        stdweb["stdweb"] --> uuid_stdweb["uuid/stdweb"]
        wasm_bindgen["wasm-bindgen"] --> uuid_wasm["uuid/wasm-bindgen"] 
    end
    
    subgraph "Codegen Control"
        reexport["reexport"] --> legion_codegen_reexport["legion_codegen/reexport"]
        no_reexport["no-reexport"] --> legion_codegen_no_reexport["legion_codegen/no-reexport"]
    end
    
    subgraph "Extended Support"
        extended_tuple["extended-tuple-impls"]
    end
```

**Feature Dependency Graph**
Sources: [Cargo.toml:13-23](), [Cargo.toml:25-40]()

| Feature | Purpose | Dependencies |
|---------|---------|--------------|
| `parallel` | Enables parallel query execution | `rayon` |
| `serialize` | Enables world serialization | `serde`, `erased-serde`, `uuid`, `scoped-tls-hkt` |
| `crossbeam-events` | Enables event system | `crossbeam-channel` |
| `codegen` | Enables procedural macros | `legion_codegen` |
| `extended-tuple-impls` | Extends tuple implementations beyond 8 elements | None |
| `stdweb` | WebAssembly support via stdweb | `uuid/stdweb` |
| `wasm-bindgen` | WebAssembly support via wasm-bindgen | `uuid/wasm-bindgen` |

### Core Dependencies

Legion has several core dependencies that are always included regardless of feature flags:

```mermaid
graph TB
    legion["legion"] --> smallvec["smallvec"]
    legion --> itertools["itertools"]
    legion --> downcast_rs["downcast-rs"]
    legion --> paste["paste"]
    legion --> parking_lot["parking_lot"]
    legion --> bit_set["bit-set"]
    legion --> thiserror["thiserror"]
    legion --> atomic_refcell["atomic_refcell"]
```

**Core Dependencies**
Sources: [Cargo.toml:27-33](), [Cargo.toml:40]()

## Build Targets

The build system defines multiple specialized targets for different purposes: benchmarks, tests, and feature-specific builds.

### Benchmark Targets

Legion includes several benchmark suites to measure performance across different scenarios:

```mermaid
graph TB
    subgraph "Benchmark Targets"
        benchmarks["benchmarks"]
        parallel_query["parallel_query"] 
        transform["transform"]
        insertion["insertion"]
        
        parallel_query --> parallel_feature["requires: parallel"]
        transform --> parallel_feature
    end
    
    subgraph "Benchmark Infrastructure"
        criterion["criterion"]
        cgmath["cgmath"]
        
        benchmarks --> criterion
        parallel_query --> criterion
        transform --> criterion
        insertion --> criterion
        
        transform --> cgmath
    end
```

**Benchmark Target Configuration**
Sources: [Cargo.toml:49-66]()

| Benchmark | Purpose | Requirements |
|-----------|---------|--------------|
| `benchmarks` | General ECS operation benchmarks | None |
| `parallel_query` | Parallel query performance | `parallel` feature |
| `transform` | Transform system benchmarks | `parallel` feature |
| `insertion` | Entity insertion performance | None |

### Test Targets

The build system includes specialized test targets with specific feature requirements:

```mermaid
graph TB
    subgraph "Test Targets"
        codegen_test["codegen test"]
        systems_par["systems_par_for_each test"]
        
        codegen_test --> codegen_req["requires: codegen"]
        systems_par --> parallel_req["requires: parallel"]
    end
```

**Test Target Configuration**
Sources: [Cargo.toml:67-74]()

## Continuous Integration Pipeline

The CI system uses GitHub Actions to ensure code quality and compatibility across multiple platforms and Rust toolchains.

### CI Matrix Strategy

```mermaid
graph TB
    subgraph "CI Matrix"
        subgraph "Operating Systems"
            macos["macos-latest"]
            windows["windows-latest"] 
            ubuntu["ubuntu-latest"]
        end
        
        subgraph "Rust Toolchains"
            stable["stable"]
            beta["beta"]
            nightly["nightly"]
        end
        
        subgraph "CI Jobs"
            job1["OS × Toolchain Matrix"]
            job1 --> test_job["Test Job"]
        end
    end
    
    macos --> job1
    windows --> job1
    ubuntu --> job1
    
    stable --> job1
    beta --> job1
    nightly --> job1
```

**CI Matrix Configuration**
Sources: [.github/workflows/ci.yml:20-28]()

### CI Workflow Steps

The CI pipeline executes a comprehensive testing workflow:

```mermaid
graph TD
    subgraph "CI Workflow"
        checkout["actions/checkout@v2"]
        install_toolchain["Install Target Toolchain"]
        install_nightly["Install Nightly Toolchain"]
        
        subgraph "Code Quality Checks"
            rustfmt["cargo +nightly fmt --check"]
            clippy["cargo +nightly clippy"]
        end
        
        subgraph "Testing"
            install_hack["cargo install cargo-hack"]
            test_features["cargo hack test --each-feature"]
        end
        
        checkout --> install_toolchain
        install_toolchain --> install_nightly
        install_nightly --> rustfmt
        rustfmt --> clippy
        clippy --> install_hack
        install_hack --> test_features
    end
```

**CI Workflow Steps**
Sources: [.github/workflows/ci.yml:29-61]()

### Environment Configuration

The CI environment is configured with specific settings to optimize build performance and reliability:

| Variable | Value | Purpose |
|----------|-------|---------|
| `RUSTFLAGS` | `-Cdebuginfo=0` | Disable debug info for faster builds |
| `CARGO_TERM_COLOR` | `always` | Force colored output |
| `CARGO_INCREMENTAL` | `0` | Disable incremental compilation |
| `RUST_BACKTRACE` | `1` | Enable backtraces for debugging |

**Environment Variables**
Sources: [.github/workflows/ci.yml:13-17]()

### Feature Testing Strategy

The CI pipeline uses `cargo-hack` to test each feature flag combination individually, ensuring that all feature combinations work correctly:

```mermaid
graph TB
    cargo_hack["cargo-hack"] --> workspace_test["--workspace"]
    workspace_test --> each_feature["--each-feature"]
    
    subgraph "Feature Test Matrix"
        default_only["default features"]
        no_default["--no-default-features"]
        individual["each feature individually"]
        combinations["feature combinations"]
    end
    
    each_feature --> default_only
    each_feature --> no_default
    each_feature --> individual
    each_feature --> combinations
```

**Feature Testing with cargo-hack**
Sources: [.github/workflows/ci.yml:59-60]()

## Development Workflow

### Build Environment Setup

Developers working on Legion need to install specific tools for the full development experience:

1. **Rust Toolchains**: Both stable and nightly for different purposes
2. **cargo-hack**: For testing feature combinations  
3. **Criterion**: For running benchmarks (dev dependency)

### Git Configuration

The repository excludes build artifacts and intermediate files:

```mermaid
graph TB
    subgraph "Ignored Files"
        target["target/"]
        backup["**/*.rs.bk"]
        lock["Cargo.lock"]
        book["docs/book/book"]
    end
    
    subgraph "Version Control"
        git[".gitignore"]
        git --> target
        git --> backup
        git --> lock
        git --> book
    end
```

**Git Ignore Configuration**
Sources: [.gitignore:1-4]()

### Conditional Compilation Patterns

Legion extensively uses conditional compilation to adapt behavior based on enabled features. This is particularly evident in the resource system where tuple implementations are conditionally expanded:

```rust
#[cfg(feature = "extended-tuple-impls")]
resource_tuple!(A, B, C, D, E, F, G, H, I, J, K, L, M, N, O, P, Q, R, S, T, U, V, W, X, Y, Z);

#[cfg(not(feature = "extended-tuple-impls"))]
resource_tuple!(A, B, C, D, E, F, G, H);
```

**Conditional Compilation Example**
Sources: [src/internals/systems/resources.rs:181-185]()

This pattern allows the library to provide extensive tuple support when needed while keeping compilation times reasonable for typical use cases.