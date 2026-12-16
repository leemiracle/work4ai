<!-- source: DeepWiki mcp.deepwiki.com · repo amethyst/specs · page 3 Advanced Features · fetched 2026-11-12 -->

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

