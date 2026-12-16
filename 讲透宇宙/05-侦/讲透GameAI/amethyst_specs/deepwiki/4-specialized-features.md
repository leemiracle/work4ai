<!-- source: DeepWiki mcp.deepwiki.com · repo amethyst/specs · page 4 Specialized Features · fetched 2026-11-12 -->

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

