<!-- source: DeepWiki mcp.deepwiki.com · repo skypjack/entt · page 3 Entity Component System (ECS) · fetched 2026-11-12 -->

# Entity Component System (ECS)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- TODO
- docs/md/entity.md
- src/entt/entity/group.hpp
- src/entt/entity/registry.hpp
- src/entt/entity/sparse_set.hpp
- src/entt/entity/storage.hpp
- src/entt/entity/view.hpp
- test/entt/entity/group.cpp
- test/entt/entity/registry.cpp
- test/entt/entity/sparse_set.cpp
- test/entt/entity/storage.cpp
- test/entt/entity/view.cpp

</details>



## Purpose and Scope

This document provides an overview of EnTT's Entity Component System architecture, design patterns, and core concepts. It covers the high-level organization of entities, components, and the systems that manage them. For detailed information about specific subsystems, see:

- Registry operations and lifecycle: [Registry](#3.1)
- Component storage implementation: [Storage and Sparse Sets](#3.2)
- Component queries and iteration: [Views and Groups](#3.3)
- Dynamic queries and utilities: [Runtime Views and Helpers](#3.4)
- Event-driven component updates: [Signals and Component Lifecycle](#3.5)
- State persistence: [Snapshot and Serialization](#3.6)

## Core Architecture

EnTT implements a sparse set-based ECS where entities are lightweight identifiers, components are plain data structures, and systems are functions that operate on components. The architecture centers around `basic_registry` as the primary manager coordinating all ECS operations.

### ECS Component Hierarchy

```mermaid
graph TB
    Entity["entt::entity<br/>(32-bit identifier)"]
    Registry["basic_registry<br/>(Central Manager)"]
    Storage["basic_storage<Type><br/>(Component Data)"]
    SparseSet["basic_sparse_set<br/>(Entity Index)"]
    View["basic_view<br/>(Component Query)"]
    Group["basic_group<br/>(Cached Query)"]
    
    Entity -->|"managed by"| Registry
    Registry -->|"owns"| Storage
    Storage -->|"inherits from"| SparseSet
    Registry -->|"creates"| View
    Registry -->|"creates"| Group
    View -->|"queries"| Storage
    Group -->|"queries"| Storage
    
    SparseSet -->|"sparse array"| SparseArray["Paged Sparse Array<br/>(entity → index)"]
    SparseSet -->|"packed array"| PackedArray["Dense Packed Array<br/>(entities)"]
    Storage -->|"payload array"| PayloadArray["Component Data<br/>(parallel to packed)"]
```

**Sources:** [src/entt/entity/registry.hpp:238-332](), [src/entt/entity/storage.hpp:228-444](), [src/entt/entity/sparse_set.hpp:158-440]()

### Primary Classes and Responsibilities

| Class | Location | Primary Responsibility |
|-------|----------|----------------------|
| `basic_registry<Entity, Allocator>` | [src/entt/entity/registry.hpp:238]() | Central ECS coordinator managing entity lifecycle and component pools |
| `basic_sparse_set<Entity, Allocator>` | [src/entt/entity/sparse_set.hpp:158]() | Base storage providing O(1) entity-to-index mapping |
| `basic_storage<Type, Entity, Allocator>` | [src/entt/entity/storage.hpp:228]() | Component storage inheriting sparse set with typed payload data |
| `basic_view<Get, Exclude>` | [src/entt/entity/view.hpp:432]() | Non-owning compile-time query over component sets |
| `basic_group<Owned, Get, Exclude>` | [src/entt/entity/group.hpp:281]() | Owning cached query with optimized iteration |

**Sources:** [src/entt/entity/registry.hpp:238](), [src/entt/entity/storage.hpp:228](), [src/entt/entity/sparse_set.hpp:158](), [src/entt/entity/view.hpp:432](), [src/entt/entity/group.hpp:281]()

## Design Principles

### Type-less and Bitset-free

EnTT does not require compile-time declaration of component types. The registry is instantiated simply as `entt::registry` without template parameters listing all possible components. Component types are registered automatically on first use.

```cpp
// No need to declare: entt::registry<Position, Velocity, ...>
entt::registry registry;  // Works with any component types
```

**Sources:** [docs/md/entity.md:77-95]()

### Sparse Set Foundation

All component storage is built on the sparse set data structure, providing O(1) entity lookup and cache-friendly iteration. Each component type maintains its own storage instance.

```mermaid
graph LR
    subgraph "Entity e1"
        E1["Entity ID: 3"]
    end
    
    subgraph "Sparse Set Storage"
        Sparse["sparse[3] = 0"]
        Packed0["packed[0] = Entity(3)"]
        Component0["component[0] = {...}"]
    end
    
    E1 -->|"lookup"| Sparse
    Sparse -->|"index"| Packed0
    Packed0 -->|"parallel index"| Component0
```

**Sources:** [src/entt/entity/sparse_set.hpp:138-147](), [docs/md/entity.md:79-95]()

### Pay Per Use

Features are optional and incur cost only when used. Signal support can be disabled, storage can be customized, and query types provide different performance tradeoffs.

**Sources:** [docs/md/entity.md:108-122]()

## Entity Model

### Entity Structure

Entities are represented by `entt::entity`, which combines an entity ID and a version number in a single 32-bit value.

```mermaid
graph LR
    EntityBits["entt::entity (32 bits)"]
    EntityID["Entity ID<br/>(20 bits)"]
    Version["Version<br/>(12 bits)"]
    
    EntityBits --> EntityID
    EntityBits --> Version
    
    EntityID -->|"identifies"| Slot["Entity Slot"]
    Version -->|"tracks"| Recycling["Recycling Count"]
```

**Sources:** [src/entt/entity/entity.hpp](), [docs/md/entity.md:155-158]()

### Entity Lifecycle

Entities follow a create-use-destroy lifecycle managed by `basic_registry`.

```mermaid
stateDiagram-v2
    [*] --> Created: registry.create()
    Created --> Active: registry.emplace<T>()
    Active --> Active: registry.patch<T>()<br/>registry.replace<T>()
    Active --> Modified: registry.remove<T>()
    Modified --> Active: registry.emplace<T>()
    Active --> Destroyed: registry.destroy()
    Destroyed --> Recycled: version++
    Recycled --> Created: reuse with new version
    Modified --> Destroyed: registry.destroy()
```

**Sources:** [src/entt/entity/registry.hpp:503-551](), [docs/md/entity.md:160-168]()

## Component Management

### Component Operations

The registry provides several operations for component manipulation:

| Operation | Method | Purpose |
|-----------|--------|---------|
| Create | `emplace<Type>(entity, args...)` | Construct and assign component |
| Update | `patch<Type>(entity, func)` | Modify existing component |
| Replace | `replace<Type>(entity, args...)` | Reconstruct component in-place |
| Upsert | `emplace_or_replace<Type>(entity, args...)` | Create or update component |
| Remove | `erase<Type>(entity)` | Remove component (fails if missing) |
| Try Remove | `remove<Type>(entity)` | Remove component if present |
| Query | `get<Type>(entity)` | Access component reference |
| Check | `all_of<Types...>(entity)` | Test component presence |

**Sources:** [src/entt/entity/registry.hpp:607-726](), [docs/md/entity.md:214-321]()

### Storage Pool Management

Each component type gets its own storage pool, created on-demand and managed through a type-erased map.

```mermaid
graph TB
    Registry["basic_registry"]
    PoolMap["pools<br/>(dense_map)"]
    
    Storage1["storage<Position>"]
    Storage2["storage<Velocity>"]
    Storage3["storage<Health>"]
    
    Registry -->|"owns"| PoolMap
    PoolMap -->|"type_hash<Position>()"| Storage1
    PoolMap -->|"type_hash<Velocity>()"| Storage2
    PoolMap -->|"type_hash<Health>()"| Storage3
    
    Storage1 -->|"inherits"| SparseSet1["basic_sparse_set"]
    Storage2 -->|"inherits"| SparseSet2["basic_sparse_set"]
    Storage3 -->|"inherits"| SparseSet3["basic_sparse_set"]
```

**Sources:** [src/entt/entity/registry.hpp:243-277](), [src/entt/entity/registry.hpp:454-468]()

## Query Systems

EnTT provides two query mechanisms: views and groups.

### View Architecture

Views provide compile-time queries without data reorganization.

```mermaid
graph TB
    UserCode["User Code"]
    Registry["registry"]
    View["basic_view<get_t<Position, Velocity>>"]
    
    StoragePos["storage<Position>"]
    StorageVel["storage<Velocity>"]
    
    UserCode -->|"registry.view<Position, Velocity>()"| Registry
    Registry -->|"creates"| View
    View -->|"points to"| StoragePos
    View -->|"points to"| StorageVel
    
    View -->|"iterate"| ViewIterator["view_iterator"]
    ViewIterator -->|"validates entities"| StoragePos
    ViewIterator -->|"validates entities"| StorageVel
```

**Sources:** [src/entt/entity/view.hpp:432-510](), [src/entt/entity/registry.hpp:1023-1042]()

### Group Architecture

Groups maintain cached entity lists for faster iteration, particularly with owned components.

```mermaid
graph TB
    UserCode["User Code"]
    Registry["registry"]
    Group["basic_group<owned_t<Position>, get_t<Velocity>>"]
    Handler["group_handler"]
    
    UserCode -->|"registry.group<Position>(entt::get<Velocity>)"| Registry
    Registry -->|"creates"| Group
    Group -->|"references"| Handler
    
    Handler -->|"maintains prefix"| StoragePos["storage<Position>"]
    Handler -->|"observes"| StorageVel["storage<Velocity>"]
    
    StoragePos -->|"on_construct signal"| Handler
    StorageVel -->|"on_construct signal"| Handler
    Handler -->|"swaps entities"| StoragePos
```

**Sources:** [src/entt/entity/group.hpp:281-330](), [src/entt/entity/group.hpp:103-179](), [src/entt/entity/registry.hpp:1044-1181]()

### Query Comparison

| Feature | Views | Groups |
|---------|-------|--------|
| Performance | Validates each entity during iteration | Pre-validated contiguous prefix |
| Memory | No additional storage | Maintains entity list (non-owning) or reorders storage (owning) |
| Setup Cost | Zero | Signal connections and initial scan |
| Maintenance | None | Updates on component add/remove |
| Use Case | General queries | Performance-critical hot paths |

**Sources:** [src/entt/entity/view.hpp:221-427](), [src/entt/entity/group.hpp:259-280]()

## Data Flow

### Component Add Operation

```mermaid
sequenceDiagram
    participant User
    participant Registry as "basic_registry"
    participant Storage as "basic_storage<T>"
    participant SparseSet as "basic_sparse_set"
    participant Signal as "sigh (on_construct)"
    
    User->>Registry: emplace<T>(entity, args...)
    Registry->>Registry: assure<T>()
    Note over Registry: Creates storage if needed
    Registry->>Storage: emplace(entity, args...)
    Storage->>SparseSet: try_emplace(entity)
    SparseSet->>SparseSet: Update sparse/packed arrays
    Storage->>Storage: Construct component in payload
    Storage->>Signal: publish(registry, entity)
    Signal-->>User: Notify observers
    Storage-->>Registry: Return component reference
    Registry-->>User: Return component reference
```

**Sources:** [src/entt/entity/registry.hpp:607-611](), [src/entt/entity/storage.hpp:263-277](), [src/entt/entity/sparse_set.hpp:344-379]()

### Component Query Flow

```mermaid
sequenceDiagram
    participant User
    participant View as "basic_view"
    participant Iterator as "view_iterator"
    participant Storage1 as "storage<Position>"
    participant Storage2 as "storage<Velocity>"
    
    User->>View: for (entity : view)
    View->>Iterator: begin()
    Note over Iterator: Selects leading storage (smallest)
    
    loop Each entity in leading storage
        Iterator->>Storage1: contains(entity)?
        Storage1-->>Iterator: true/false
        Iterator->>Storage2: contains(entity)?
        Storage2-->>Iterator: true/false
        
        alt All storages contain entity
            Iterator-->>User: yield entity
        else Skip
            Iterator->>Iterator: ++it (seek next)
        end
    end
```

**Sources:** [src/entt/entity/view.hpp:69-98](), [src/entt/entity/view.hpp:344-354]()

## Storage Policies

### Deletion Policies

Components support three deletion policies defined by `component_traits<T>::in_place_delete`:

| Policy | Value | Behavior | Use Case |
|--------|-------|----------|----------|
| `swap_and_pop` | `false` | Swaps with last, then removes | Default, best iteration performance |
| `in_place` | `true` | Marks as tombstone, keeps position | Pointer-stable components |
| `swap_only` | N/A | Used by sparse_set base | Special internal use |

**Sources:** [src/entt/entity/sparse_set.hpp:423-438](), [src/entt/entity/storage.hpp:432](), [src/entt/entity/component.hpp]()

### Paged Memory Allocation

Storage uses paged allocation to avoid reallocation and support large entity counts.

```mermaid
graph TB
    Storage["basic_storage<T>"]
    PayloadVector["payload (vector of pages)"]
    
    Page0["Page 0<br/>(ENTT_PACKED_PAGE elements)"]
    Page1["Page 1<br/>(ENTT_PACKED_PAGE elements)"]
    PageN["Page N<br/>(ENTT_PACKED_PAGE elements)"]
    
    Storage -->|"contains"| PayloadVector
    PayloadVector -->|"[0]"| Page0
    PayloadVector -->|"[1]"| Page1
    PayloadVector -->|"[N]"| PageN
    
    Page0 -->|"element 0"| Comp0["Component 0"]
    Page0 -->|"element 1"| Comp1["Component 1"]
    Page1 -->|"element 0"| Comp2["Component 2"]
```

**Sources:** [src/entt/entity/storage.hpp:232-261](), [src/entt/entity/storage.hpp:237-239]()

## Integration Points

### Signal System

Storage classes integrate with EnTT's signal system to emit events on component lifecycle changes.

```mermaid
graph LR
    Storage["basic_storage<T>"]
    Mixin["signal_mixin"]
    
    OnConstruct["on_construct()<br/>sigh<void(registry&, entity)>"]
    OnUpdate["on_update()<br/>sigh<void(registry&, entity)>"]
    OnDestroy["on_destroy()<br/>sigh<void(registry&, entity)>"]
    
    Storage -.->|"via mixin"| Mixin
    Mixin -->|"provides"| OnConstruct
    Mixin -->|"provides"| OnUpdate
    Mixin -->|"provides"| OnDestroy
    
    OnConstruct -->|"emitted by"| EmplaceOp["emplace()"]
    OnUpdate -->|"emitted by"| PatchOp["patch()"]
    OnDestroy -->|"emitted by"| EraseOp["erase()"]
```

For detailed information on signal usage, see [Signals and Component Lifecycle](#3.5).

**Sources:** [src/entt/entity/mixin.hpp](), [src/entt/entity/storage.hpp:228]()

### Context Variables

The registry provides a context system for storing global state accessed via `registry.ctx()`.

**Sources:** [src/entt/entity/registry.hpp:159-227](), [docs/md/entity.md:420-477]()

## Performance Characteristics

### Operation Complexity

| Operation | Time Complexity | Notes |
|-----------|----------------|-------|
| Entity creation | O(1) amortized | May allocate from free list |
| Entity destruction | O(n) where n = component count | Removes from all storages |
| Component add | O(1) amortized | May allocate page |
| Component remove | O(1) | Swap-and-pop or mark tombstone |
| Component access | O(1) | Direct sparse set lookup |
| View iteration | O(n) | n = entities in smallest storage |
| Group iteration | O(n) | n = matching entities (pre-filtered) |

**Sources:** [src/entt/entity/sparse_set.hpp:172-194](), [src/entt/entity/view.hpp:239-254]()

### Memory Layout

Components are stored in paged arrays parallel to entity arrays, providing:
- Cache-friendly iteration (components stored contiguously)
- Stable page pointers (pages never reallocate)
- Memory efficiency (allocate only needed pages)

**Sources:** [src/entt/entity/storage.hpp:236-261]()

## Usage Patterns

### Basic Entity-Component Operations

```cpp
// Registry manages all ECS state
entt::registry registry;

// Create entity
auto entity = registry.create();

// Add components
registry.emplace<Position>(entity, 0.0f, 0.0f);
registry.emplace<Velocity>(entity, 1.0f, 1.0f);

// Query components
auto [pos, vel] = registry.get<Position, Velocity>(entity);

// Update component
registry.patch<Position>(entity, [](auto& pos) {
    pos.x += 1.0f;
});

// Remove component
registry.erase<Velocity>(entity);

// Destroy entity
registry.destroy(entity);
```

**Sources:** [docs/md/entity.md:160-321](), [test/entt/entity/registry.cpp:100-249]()

### Querying Entities

Views and groups provide different query patterns:

```cpp
// View: flexible, no setup cost
auto view = registry.view<Position, Velocity>();
for (auto entity : view) {
    auto& pos = view.get<Position>(entity);
    // Process entity
}

// Group: cached, faster iteration
auto group = registry.group<Position>(entt::get<Velocity>);
for (auto entity : group) {
    auto [pos, vel] = group.get<Position, Velocity>(entity);
    // Process entity (faster iteration)
}
```

**Sources:** [docs/md/entity.md:578-687](), [test/entt/entity/view.cpp:15-213](), [test/entt/entity/group.cpp:18-80]()

## Thread Safety

EnTT's ECS is not thread-safe by default. Concurrent operations require external synchronization. However, certain patterns are safe:

- Multiple threads can read the same const registry
- Multiple threads can iterate the same view/group without modification
- Separate registries can be used independently across threads

For detailed multithreading information, see the main documentation.

**Sources:** [docs/md/entity.md:1038-1066]()

---

