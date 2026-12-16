<!-- source: DeepWiki mcp.deepwiki.com · repo dimforge/rapier · page 5 Events and Physics Hooks · fetched 2026-11-12 -->

# Events and Physics Hooks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- crates/rapier3d/tests/contact_force_event_clustering.rs
- crates/rapier3d/tests/unsync_callbacks.rs
- examples2d/one_way_platforms2.rs
- examples3d/one_way_platforms3.rs
- src/pipeline/event_handler.rs
- src/pipeline/physics_hooks.rs
- src_testbed/physics/mod.rs

</details>



This page documents the event notification system and callback mechanisms that allow applications to respond to physics events and customize physics behavior. Events notify your code when collisions start/stop or when contact forces exceed thresholds, while callback hooks allow filtering and modifying physics computations in-flight.

For detailed information about collision detection itself, see [Narrow Phase and Contact Manifolds](#3.2). For customizing which objects can collide, see [Collision Filtering and Interaction Groups](#2.3).

---

## Overview

Rapier provides two primary extension mechanisms for interaction with the physics simulation:

1. **Event Notifications**: Asynchronous callbacks that inform your application *after* relevant physics events occur, such as collisions starting/stopping or strong impact forces detected.

2. **Customization Hooks (PhysicsHooks)**: Synchronous callbacks invoked *during* the physics timestep, allowing applications to filter potential collision pairs, modify contact manifolds before the solver runs, and thus alter physics behavior.

Both systems are optional:

- Colliders **do not generate any events by default** for performance reasons; event generation must be explicitly enabled.
- Hooks are called only if implemented by the user and enabled via collider flags.

---

## Collision Events

Collision events notify the application when two colliders begin or cease touching. Events fire on *state transitions* only — not continuously while the colliders remain in contact.

### Event Types

The `CollisionEvent` enum has two variants:

| Event                | Description                        | Trigger                                   |
|----------------------|----------------------------------|-------------------------------------------|
| `Started(h1, h2, flags)` | Colliders began touching this frame | Contact state changed from separated → touching |
| `Stopped(h1, h2, flags)` | Colliders stopped touching this frame | Contact state changed from touching → separated |

The flags provide context such as if either collider was a sensor or removed from the simulation.

### Event Generation Flow

```mermaid
sequenceDiagram
    participant NP as "NarrowPhase"
    participant CP as "ContactPair/IntersectionPair"
    participant EH as "EventHandler"
    participant App as "Application"
    
    Note over NP: During physics step
    NP->>NP: compute_contacts() or<br/>compute_intersections()
    
    alt Contact state changed
        NP->>CP: Check previous state
        alt New contact
            CP->>CP: record "started" event emitted
            CP->>EH: call handle_collision_event(Started)
        else Contact ended
            CP->>CP: record "stopped" event emitted
            CP->>EH: call handle_collision_event(Stopped)
        end
    end
    
    Note over EH: Event stored in channel
    
    Note over App: After physics step
    App->>EH: Poll collision_events channel
    EH-->>App: Receive CollisionEvent batch
```

Sources: [src/geometry/mod.rs:98-105](), [src/pipeline/event_handler.rs:52-117]()

---

## Contact Force Events

Contact force events notify when the summed magnitude of contact forces between two colliders exceeds a configurable threshold. These detect strong impacts useful for triggering effects like damage, breakable objects, or audio cues.

### ContactForceEvent Structure

```rust
pub struct ContactForceEvent {
    pub collider1: ColliderHandle,
    pub collider2: ColliderHandle,
    pub total_force: Vector,
    pub total_force_magnitude: Real,
    pub max_force_direction: Vector,
    pub max_force_magnitude: Real,
}
```

**Important:** `total_force_magnitude` is the *sum of magnitudes* of all individual forces, **not** the magnitude of `total_force` vector (which is their vector sum). Thus, opposing forces add up for the threshold.

Example:

- Two forces at contacts: `[0, 100, 0]` and `[0, -100, 0]`

- `total_force` = `[0, 0, 0]` (vector sum)

- `total_force_magnitude` = `200` (sum of individual magnitudes), used for threshold comparison.

### Configuring Contact Force Events

- Enable the `ActiveEvents::CONTACT_FORCE_EVENTS` flag on at least one collider.
- Set the per-collider contact force event threshold (`Collider::contact_force_event_threshold`).

The event triggers when the total force magnitude *exceeds* that threshold.

Sources: [src/geometry/mod.rs:180-212](), [src/pipeline/event_handler.rs:33-43]()

---

## EventHandler Trait

The `EventHandler` trait defines the interface your application implements to receive physics events during the simulation step.

### Trait Outline

```mermaid
classDiagram
    class EventHandler {
        <<trait>>
        +handle_collision_event(bodies, colliders, event, contact_pair)
        +handle_contact_force_event(dt, bodies, colliders, contact_pair, total_force_magnitude)
        +handle_soft_body_tear_event(soft_bodies, tear_event)
    }

    class ChannelEventCollector {
        -collision_event_sender: Sender
        -contact_force_event_sender: Sender
        +new()
        +handle_collision_event(...)
        +handle_contact_force_event(...)
    }
    
    EventHandler <|.. ChannelEventCollector: implements
    EventHandler <|.. CustomUserHandler: implements
```

- `handle_collision_event` is called when two colliders start or stop touching. Detailed contact info is optionally passed (`contact_pair`), but none for sensors.

- `handle_contact_force_event` is called when contact forces exceed thresholds.

- `handle_soft_body_tear_event` handles soft-body tearing events.

### Usage Example

```rust
struct MyEventHandler;

impl EventHandler for MyEventHandler {
    fn handle_collision_event(
        &self,
        bodies: &RigidBodySet,
        colliders: &ColliderSet,
        event: CollisionEvent,
        contact_pair: Option<&ContactPair>,
    ) {
        match event {
            CollisionEvent::Started(h1, h2, _) => {
                println!("Collision started between {:?} and {:?}", h1, h2);
            }
            CollisionEvent::Stopped(h1, h2, _) => {
                println!("Collision ended between {:?} and {:?}", h1, h2);
            }
        }
    }
    
    fn handle_contact_force_event(
        &self,
        _dt: Real,
        _bodies: &RigidBodySet,
        _colliders: &ColliderSet,
        _contact_pair: &ContactPair,
        _total_force_magnitude: Real,
    ) {
        // Handle contact force event here.
    }

    fn handle_soft_body_tear_event(&self, _soft_bodies: &SoftBodySet, _event: &SoftBodyTearEvent) {}
}
```

### ChannelEventCollector

Rapier provides a built-in `ChannelEventCollector` that collects events into channels for asynchronous processing after the physics step—recommended to avoid blocking.

```mermaid
graph TD
    A["Event Sources in Pipeline"] -->|Events Generated| B["ChannelEventCollector"]
    B -->|Send events to channels| C["CollisionEvent Receiver"]
    C -->|Polled by| D["Application Logic/Systems"]
```

Sources: [src/pipeline/event_handler.rs:52-174]()

---

## Enabling Events Per Collider

Event generation is *disabled by default* for performance. Enable events per collider by setting `ActiveEvents` bitflags:

| Flag                 | Description                          |
|----------------------|------------------------------------|
| `COLLISION_EVENTS`   | Enables `Started`/`Stopped` collision events |
| `CONTACT_FORCE_EVENTS` | Enables contact force events when above threshold |

```rust
let trigger = ColliderBuilder::cuboid(5.0, 5.0, 5.0)
    .sensor(true)
    .active_events(ActiveEvents::COLLISION_EVENTS)
    .build();

let glass = ColliderBuilder::cuboid(1.0, 2.0, 0.1)
    .active_events(ActiveEvents::CONTACT_FORCE_EVENTS)
    .contact_force_event_threshold(1000.0)
    .build();
```

Sources: [src/pipeline/event_handler.rs:10-44]()

---

## PhysicsHooks for Customization

`PhysicsHooks` trait allows users to customize collision filtering and contact modification *during* the physics step, before contacts are solved. This lets applications:

- Reject or modify potential collision pairs dynamically.
- Alter contact surfaces (friction, restitution, contact normal).
- Implement features such as one-way platforms.

### Key Hook Methods

- `filter_contact_pair`: Decide whether to compute contacts for a collider pair and what solver flags to use.

- `filter_intersection_pair`: Decide if intersection checks for sensors are allowed.

- `modify_solver_contacts`: Modify computed contact manifolds before constraint solving.

### Context Structures

```mermaid
classDiagram
    class PairFilterContext {
        +bodies: RigidBodySet
        +colliders: ColliderSet
        +collider1: ColliderHandle
        +collider2: ColliderHandle
        +rigid_body1: Option<RigidBodyHandle>
        +rigid_body2: Option<RigidBodyHandle>
    }

    class ContactModificationContext {
        +bodies: RigidBodySet
        +colliders: ColliderSet
        +collider1: ColliderHandle
        +collider2: ColliderHandle
        +contacts: ModifiableContacts
        +update_as_oneway_platform(allowed_local_n1, allowed_angle)
    }

    class ModifiableManifold {
        +manifold: ContactManifold
        +solver_contacts: &mut SolverContacts
        +normal: &mut Vector
        +friction: &mut Real
        +restitution: &mut Real
        +user_data: &mut u32
    }

    class PhysicsHooks {
        <<trait>>
        +filter_contact_pair(context) → Option<SolverFlags>
        +filter_intersection_pair(context) → bool
        +modify_solver_contacts(context)
    }
    
    PhysicsHooks ..> PairFilterContext
    PhysicsHooks ..> ContactModificationContext
```

### One-Way Platform Support

`ContactModificationContext` provides a helper method `update_as_oneway_platform` that uses the manifold's `user_data` to track the platform state and allows contacts only when the contact normal aligns (within a tolerance) to a given allowed direction.

This method must be called inside `modify_solver_contacts` every timestep for the desired contacts.

---

## Example: One-Way Platforms

The examples `examples2d/one_way_platforms2.rs` and `examples3d/one_way_platforms3.rs` demonstrate usage of the one-way platform helper.

```rust
impl PhysicsHooks for OneWayPlatformHook {
    fn modify_solver_contacts(&self, context: &mut ContactModificationContext) {
        // Determine allowed local contact normal based on platform identity.
        let mut allowed_local_n1 = Vector::ZERO;
        
        if context.collider1 == self.platform1 {
            allowed_local_n1 = Vector::Y;
        } else if context.collider2 == self.platform1 {
            allowed_local_n1 = -Vector::Y;
        }
        if context.collider1 == self.platform2 {
            allowed_local_n1 = -Vector::Y;
        } else if context.collider2 == self.platform2 {
            allowed_local_n1 = Vector::Y;
        }

        // Update the contacts to simulate one-way platform behavior.
        context.update_as_oneway_platform(allowed_local_n1, 0.1);

        // Optionally set surface velocity on contacts for moving platforms.
        if let Some(rigid) = context.rigid_mut() {
            for contact in rigid.solver_contacts.iter_mut() {
                contact.tangent_velocity.x = if context.collider1 == self.platform1 || context.collider2 == self.platform2 {
                    -12.0
                } else {
                    12.0
                };
            }
        }
    }
}
```

Sources: [src/pipeline/physics_hooks.rs:108-140](), [examples2d/one_way_platforms2.rs:4-56](), [examples3d/one_way_platforms3.rs:4-55]()

---

## ActiveHooks Configuration

Hooks are enabled on colliders using `ActiveHooks` flags:

| Flag                      | Enables Hook Method              |
|---------------------------|--------------------------------|
| `FILTER_CONTACT_PAIRS`     | `filter_contact_pair`           |
| `FILTER_INTERSECTION_PAIRS`| `filter_intersection_pair`      |
| `MODIFY_SOLVER_CONTACTS`   | `modify_solver_contacts`        |

At least one collider in the pair must have the flag enabled for the hook to be called.

Sources: [src/pipeline/physics_hooks.rs:142-154]()

---

## Unsync Callbacks Support

Rapier supports physics hooks and event handlers that are **not Sync** (thread-safe) through the `unsync-callbacks` feature.

This is useful for stateful or thread-affine handlers that carry non-Sync data (e.g., `Cell` counters).

Such callbacks still work correctly even when `parallel` feature is enabled, as they are run on the driver thread while physics solve happens in parallel worker threads.

### Example: Non-Sync Callbacks

```rust
#[derive(Default)]
struct UnsyncHooks {
    filtered: Cell<usize>,
}

impl PhysicsHooks for UnsyncHooks {
    fn filter_contact_pair(&self, _: &PairFilterContext) -> Option<SolverFlags> {
        self.filtered.set(self.filtered.get() + 1);
        Some(SolverFlags::COMPUTE_RIGID_IMPULSES)
    }
}

#[derive(Default)]
struct UnsyncEvents {
    collisions: Cell<usize>,
}

impl EventHandler for UnsyncEvents {
    fn handle_collision_event(&self, _bodies: &RigidBodySet, _colliders: &ColliderSet, _event: CollisionEvent, _pair: Option<&ContactPair>) {
        self.collisions.set(self.collisions.get() + 1);
    }
    // other methods omitted for brevity
}
```

Tests verify these callbacks are indeed invoked and do not deadlock or get ignored.

Sources: [crates/rapier3d/tests/unsync_callbacks.rs:3-140]()

---

## Summary: Events vs Hooks

| Feature             | Events (`EventHandler`)           | Hooks (`PhysicsHooks`)                 |
|---------------------|---------------------------------|--------------------------------------|
| **When Called**     | After the physics step           | During the physics step (synchronously) |
| **Purpose**         | Notify application of events     | Customize/filter physics behavior     |
| **Can Modify Physics** | No                             | Yes                                  |
| **Performance Impact** | Low (best when asynchronous)  | Medium to high (running in-step)      |
| **Typical Use Cases**| Game logic triggers, effects    | Collision filtering, one-way platforms, custom contact adjustment |

---

## Overall Flow Diagram

```mermaid
graph TD
    subgraph "Physics Step"
        A["Collision Detection"] --> B["Narrow Phase Contact Pair Generation"]
        B --> C{ActiveHooks?}
        C -->|filter_contact_pair| D["PhysicsHooks::filter_contact_pair"]
        D --> E["Contact Manifold Computed"]
        C -->|modify_solver_contacts| F["PhysicsHooks::modify_solver_contacts"]
        E --> F
        F --> G["Constraint Solver"]
        G --> H["Physics Step Complete"]
        
        H --> I{ActiveEvents?}
        I -->|Collision Events| J["EventHandler::handle_collision_event"]
        I -->|Contact Force Events| K["EventHandler::handle_contact_force_event"]
        J --> L["Event Channel/Queue"]
        K --> L
    
    end

    subgraph "Application Loop"
        L --> M["Poll Events from Channels"]
        M --> N["Process Events in Game Logic"]
        N -->|"Custom Logic & Responses"| A
    end
```

---

# Sources

- [src/pipeline/event_handler.rs:1-174]()
- [src/geometry/mod.rs:80-130,170-212]()
- [src/pipeline/physics_hooks.rs:1-152]()
- [examples2d/one_way_platforms2.rs:4-56]()
- [examples3d/one_way_platforms3.rs:4-55]()
- [crates/rapier3d/tests/unsync_callbacks.rs:1-140]()

---

