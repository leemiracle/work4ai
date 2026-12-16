<!-- source: DeepWiki mcp.deepwiki.com · repo SanderMertens/flecs · page 6 Observers and Events · fetched 2026-11-12 -->

# Observers and Events

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- distr/flecs.c
- distr/flecs.h
- distr/flecs_no_addons.c
- distr/flecs_no_addons.h
- src/observable.c
- src/observer.c
- src/storage/sparse_storage.c
- test/core/project.json
- test/core/src/Observer.c
- test/core/src/Sparse.c
- test/core/src/main.c

</details>



This page documents the observer and event system in Flecs, which provides event-driven reactive programming capabilities. Observers are callbacks that execute in response to specific ECS events such as adding or removing components. For information about the lifecycle hooks (ctor, dtor, copy, move) that execute during component operations, see [Lifecycle Hooks and Triggers](#6.3). For information about systems that execute on a schedule, see [Systems and Pipeline](#5).

## Overview

The Flecs observer system enables reactive programming by allowing applications to register callbacks that execute when specific events occur. The implementation is optimized for fast event emission with minimal overhead when no observers are registered for an event/id combination.

**Key components:**
- **Observers** (`ecs_observer_t`): Callbacks registered to respond to events.
- **Events**: Lifecycle events like `EcsOnAdd`, `EcsOnRemove`, `EcsOnSet`, and custom events.
- **Observable** (`ecs_observable_t`): Registry that maps events and component IDs to observers.
- **Event Propagation**: Mechanism for forwarding events through entity hierarchies.

The observer system integrates with the core ECS storage through event id records (`ecs_event_id_record_t`) that track which component IDs have observers registered for specific events.

Sources: [src/observer.c:1-10](), [src/observable.c:1-12]()

## Core Architecture

```mermaid
graph TB
    subgraph "Observable Registry"
        Observable["ecs_observable_t<br/>Event Registry"]
        EventRecord["ecs_event_record_t<br/>Per-Event Storage"]
        EventIdRecord["ecs_event_id_record_t<br/>Per-Event+ID Storage"]
        ObserverMaps["Observer Maps<br/>self, up, self_up"]
    end
    
    subgraph "Observers"
        Observer["ecs_observer_t<br/>Observer Definition"]
        ObserverImpl["ecs_observer_impl_t<br/>Internal Data"]
        ObserverQuery["ecs_query_t<br/>Optional Filter"]
    end
    
    subgraph "Event Sources"
        TableOps["Table Operations<br/>add/remove/set"]
        EmitEntity["ecs_emit<br/>Entity Events"]
        EmitTable["flecs_emit_propagate<br/>Table Events"]
    end
    
    subgraph "Component Index"
        ComponentRecord["ecs_component_record_t<br/>Component Metadata"]
        IdFlags["flags: EcsIdHasOnAdd<br/>EcsIdHasOnRemove<br/>EcsIdHasOnSet"]
    end
    
    Observable --> EventRecord
    EventRecord --> EventIdRecord
    EventIdRecord --> ObserverMaps
    ObserverMaps --> Observer
    Observer --> ObserverImpl
    Observer --> ObserverQuery
    
    TableOps --> EmitEntity
    EmitEntity --> Observable
    EmitTable --> Observable
    
    ComponentRecord --> IdFlags
    IdFlags -.->|"Fast check"| TableOps
    
    Observer -.->|"Registers with"| EventIdRecord
```

**Diagram: Observer and Event System Architecture**

The `ecs_observable_t` maintains separate event records (`ecs_event_record_t`) for each event type. Each event record contains event id records (`ecs_event_id_record_t`) that map component IDs to collections of observers. Observers can filter on entity sources (`self`), inherited components (`up`), or both (`self_up`).

Sources: [src/observer.c:145-206](), [src/observable.c:56-88](), [src/observable.c:116-150]()

## Event Types

Flecs defines several built-in event types that correspond to ECS lifecycle operations:

| Event | Description | When Triggered |
|-------|-------------|----------------|
| `EcsOnAdd` | Component added | After component is added to entity table [src/observer.c:32-34]() |
| `EcsOnRemove` | Component removed | Before component is removed from entity table [src/observer.c:35-37]() |
| `EcsOnSet` | Component value set | After component data is modified [src/observer.c:38-40]() |
| `EcsOnTableCreate` | Table created | When new archetype table is created [src/observer.c:41-43]() |
| `EcsOnTableDelete` | Table deleted | Before archetype table is deleted [src/observer.c:44-46]() |
| `EcsWildcard` | Any event | Matches all event types [src/observer.c:47-50]() |

Custom events can also be defined and emitted using the `ecs_emit` API.

**Event ID Flags**: When observers are registered for a component ID, flags are set on the component record to enable fast early-out checks during component operations.

Sources: [src/observer.c:29-52](), [src/observer.c:76-95]()

## Observer Types

### Single-Term Observers

Single-term observers match on a single component or ID pattern. They are the most common and performant type of observer. They are registered directly in the event id record maps based on their source flags.

Sources: [src/observer.c:208-239]()

### Multi-Term Observers

Multi-term observers match on multiple components using a query. They are implemented by creating a single-term observer for a "pivot" term. When the pivot term matches, the observer evaluates the full query to determine if all conditions are met before invoking the user callback.

Sources: [src/observer.c:530-649]()

## Observer Registration

```mermaid
sequenceDiagram
    participant App as "Application"
    participant World as "ecs_world_t"
    participant Observer as "flecs_observer_init"
    participant Register as "flecs_uni_observer_register"
    participant EventRec as "ecs_event_record_t"
    participant EventIdRec as "ecs_event_id_record_t"
    participant CompRec as "ecs_component_record_t"
    
    App->>World: ecs_observer()
    World->>Observer: Initialize observer
    Observer->>Observer: Create observer entity
    Observer->>Observer: Compile query (if multi-term)
    
    Observer->>Register: Register for events
    
    loop For each event
        Register->>EventRec: Get/create event record
        Register->>EventIdRec: Get/create event+id record
        Register->>EventIdRec: Insert into observer map<br/>(self/up/self_up)
        Register->>EventIdRec: Increment observer_count
        
        alt observer_count == 1
            EventIdRec->>CompRec: Set flags EcsIdHasOn*
            EventIdRec->>World: Notify tables (EcsTableTriggersForId)
        end
    end
    
    Register-->>Observer: Registration complete
    Observer-->>App: Return observer entity
```

**Diagram: Observer Registration Flow**

The registration process involves:
1. **Event Record Lookup**: Get or create the `ecs_event_record_t` using `flecs_event_record_ensure` [src/observable.c:76-92]().
2. **Event ID Record Lookup**: Get or create the `ecs_event_id_record_t` for the component ID [src/observable.c:154-178]().
3. **Observer Map Insertion**: Insert the observer into the appropriate map (`self`, `up`, or `self_up`) [src/observer.c:190-194]().
4. **Observer Count Tracking**: Increment the count using `flecs_inc_observer_count` [src/observer.c:54-153]().

Sources: [src/observer.c:170-201](), [src/observable.c:76-92](), [src/observable.c:154-178]()

## Event Emission and Propagation

### Direct Event Emission

```mermaid
graph TB
    subgraph "Event Emission Entry Points"
        TableAppend["flecs_table_append<br/>on_add=true"]
        TableDelete["flecs_table_delete<br/>destruct=true"]
        SetOperation["ecs_set_id<br/>Component data modified"]
        EmitAPI["ecs_emit<br/>Custom events"]
    end
    
    subgraph "Event Emission Logic"
        NotifyTable["flecs_notify_on_add/remove/set"]
        GetObservers["flecs_event_observers_get<br/>Find matching observers"]
        InvokeLoop["Loop over observer maps"]
    end
    
    subgraph "Observer Invocation"
        UniObserver["flecs_uni_observer_invoke<br/>Single-term"]
        MultiObserver["flecs_multi_observer_invoke<br/>Multi-term query eval"]
        UserCallback["User callback<br/>ecs_iter_t"]
    end
    
    TableAppend --> NotifyTable
    TableDelete --> NotifyTable
    SetOperation --> NotifyTable
    EmitAPI --> NotifyTable
    
    NotifyTable --> GetObservers
    GetObservers --> InvokeLoop
    
    InvokeLoop --> UniObserver
    InvokeLoop --> MultiObserver
    
    UniObserver --> UserCallback
    MultiObserver --> UserCallback
```

**Diagram: Event Emission Flow**

When a component operation occurs, the system looks up matching observers via `flecs_event_observers_get` [src/observable.c:206-240]() and invokes them.

Sources: [src/observable.c:206-240](), [src/observer.c:386-502]()

### Hierarchical Event Propagation

Events can propagate through entity hierarchies when observers use the `Up` source flag. This is triggered by relationship changes (like `ChildOf`) and uses internal reachable caches to speed up propagation.

Sources: [src/observable.c:5-9](), [src/observer.c:141-152]()

## Implementation Details

### Observable Data Structures

The `ecs_observable_t` struct manages the event registry [src/observable.c:13-23](). It uses a `ecs_sparse_t` for user-defined events and specialized records for built-in events like `EcsOnAdd` [src/observable.c:65-70]().

### Observer Count Management

`flecs_inc_observer_count` tracks the number of observers for a specific ID and event [src/observer.c:54-153](). When the count for a component ID reaches 1, the system sets flags like `EcsIdHasOnAdd` on the `ecs_component_record_t` [src/observer.c:92-98]().

### Sparse Component Events

Sparse components use `flecs_component_sparse_remove` to handle component destruction, which involves invoking `on_remove` lifecycle hooks and removing the entity from the sparse storage [src/storage/sparse_storage.c:122-157]().

Sources: [src/storage/sparse_storage.c:122-157](), [src/observer.c:54-153]()

For detailed information on specific topics, see:
- [Observer System](#6.1)
- [Event Propagation](#6.2)
- [Lifecycle Hooks and Triggers](#6.3)

---

