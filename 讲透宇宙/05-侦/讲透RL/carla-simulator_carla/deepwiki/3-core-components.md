<!-- source: DeepWiki mcp.deepwiki.com · repo carla-simulator/carla · page 3 Core Components · fetched 2026-11-13 -->

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Docs/core_actors.md](Docs/core_actors.md)
- [Docs/core_concepts.md](Docs/core_concepts.md)
- [Docs/core_map.md](Docs/core_map.md)
- [Docs/core_sensors.md](Docs/core_sensors.md)
- [Docs/core_world.md](Docs/core_world.md)
- [Docs/index.md](Docs/index.md)
- [LibCarla/source/carla/client/Actor.cpp](LibCarla/source/carla/client/Actor.cpp)
- [LibCarla/source/carla/client/Actor.h](LibCarla/source/carla/client/Actor.h)
- [LibCarla/source/carla/client/Client.h](LibCarla/source/carla/client/Client.h)
- [LibCarla/source/carla/client/Vehicle.cpp](LibCarla/source/carla/client/Vehicle.cpp)
- [LibCarla/source/carla/client/Vehicle.h](LibCarla/source/carla/client/Vehicle.h)
- [LibCarla/source/carla/client/World.cpp](LibCarla/source/carla/client/World.cpp)
- [LibCarla/source/carla/client/World.h](LibCarla/source/carla/client/World.h)
- [LibCarla/source/carla/client/detail/Client.cpp](LibCarla/source/carla/client/detail/Client.cpp)
- [LibCarla/source/carla/client/detail/Client.h](LibCarla/source/carla/client/detail/Client.h)
- [LibCarla/source/carla/client/detail/Simulator.cpp](LibCarla/source/carla/client/detail/Simulator.cpp)
- [LibCarla/source/carla/client/detail/Simulator.h](LibCarla/source/carla/client/detail/Simulator.h)
- [LibCarla/source/carla/rpc/Command.h](LibCarla/source/carla/rpc/Command.h)
- [mkdocs.yml](mkdocs.yml)

</details>



This page documents the fundamental building blocks of the CARLA simulator. These components form the foundation upon which all simulation activities are built: the world environment, actors that populate it, the map defining navigable space, and the physics systems that govern behavior.

The core components covered here include:
- **World and Episode Management**: The simulation container and lifecycle.
- **Actor System**: Vehicles, pedestrians, sensors, and static objects.
- **Blueprint Library**: Templates for spawning actors.
- **Map and Road Network**: OpenDRIVE-based navigation structure.
- **Physics and Control**: Vehicle dynamics and input structures.

For detailed information on specific subsystems, see:
- [Client-Server Architecture](#3.1) — Explain the RPC and streaming communication protocols, episode management, synchronous/asynchronous modes, and batch command system.
- [World, Actors, and Blueprints](#3.2) — Document the World object, actor lifecycle, blueprint library system, spawning mechanisms, and actor management.
- [Map and Road Network](#3.3) — Explain OpenDRIVE map structure, MapBuilder, waypoint navigation, road topology graph, R-tree spatial indexing, and lane marking system.
- [Vehicle Physics and Control](#3.4) — Document vehicle control systems (VehicleControl, VehicleAckermannControl), physics configuration, wheel physics, and sticky control optimization.
- [Traffic and Pedestrian Systems](#3.5) — Explain the Traffic Manager, NPC vehicle behavior, pedestrian AI controllers, navigation mesh, and traffic generation scripts.

---

## Core Component Architecture

The following diagram illustrates the relationship between the primary C++ classes that define the simulation state and its entities.

### Code Entity Relationship
```mermaid
graph TD
    subgraph "Client-Side Logic"
        Client["carla::client::Client"]
        Sim["carla::client::detail::Simulator"]
        EpProxy["carla::client::detail::EpisodeProxy"]
    end

    subgraph "Simulation Entities"
        World["carla::client::World"]
        Map["carla::client::Map"]
        Actor["carla::client::Actor"]
        Vehicle["carla::client::Vehicle"]
        Sensor["carla::client::Sensor"]
    end

    subgraph "State & Data"
        Snapshot["carla::client::WorldSnapshot"]
        BPLib["carla::client::BlueprintLibrary"]
    end

    Client -->|"owns"| Sim
    Sim -->|"manages"| EpProxy
    World -->|"uses"| EpProxy
    World -->|"gets"| Map
    World -->|"spawns"| Actor
    Actor <|-- Vehicle
    Actor <|-- Sensor
    Sim -->|"polls"| Snapshot
    World -->|"queries"| BPLib
```
**Sources:**
- [LibCarla/source/carla/client/Client.h:178-180]()
- [LibCarla/source/carla/client/World.h:45-48]()
- [LibCarla/source/carla/client/detail/Simulator.h:49-52]()
- [LibCarla/source/carla/client/Vehicle.h:32-32]()

---

## World and Episode Management

The `carla::client::World` class is the primary interface for interacting with the simulation [LibCarla/source/carla/client/World.h:45](). It acts as a wrapper around a `carla::client::detail::EpisodeProxy`, which points to the current simulation session or "episode" [LibCarla/source/carla/client/World.h:168-170]().

An episode represents a single run of a map. When a user calls `LoadWorld` or `ReloadWorld` on the `Client`, a new episode is created with a unique ID [LibCarla/source/carla/client/detail/Simulator.cpp:88-114]().

### Key World Functions
| Function | Description |
|----------|-------------|
| `GetMap()` | Returns the `carla::client::Map` based on OpenDRIVE [LibCarla/source/carla/client/World.cpp:24-26](). |
| `GetBlueprintLibrary()` | Provides access to all spawnable actor templates [LibCarla/source/carla/client/World.cpp:36-38](). |
| `Tick()` | Signals the simulator to advance one frame (Synchronous Mode) [LibCarla/source/carla/client/World.cpp:157-161](). |
| `ApplySettings()` | Configures synchronous mode, fixed delta seconds, and substepping [LibCarla/source/carla/client/World.cpp:56-84](). |

**Sources:**
- [LibCarla/source/carla/client/World.cpp:24-161]()
- [LibCarla/source/carla/client/detail/Simulator.cpp:88-114]()

---

## Actor System and Blueprints

Actors are the dynamic objects within the CARLA world. All actors inherit from `carla::client::Actor` [LibCarla/source/carla/client/Actor.h:18-21]().

### Actor Lifecycle
1.  **Discovery**: Retrieve a `carla::client::ActorBlueprint` from the `carla::client::BlueprintLibrary` [LibCarla/source/carla/client/World.cpp:36-38]().
2.  **Spawning**: Call `World::SpawnActor` with a blueprint and a `carla::geom::Transform` [LibCarla/source/carla/client/World.cpp:122-128]().
3.  **Manipulation**: Use methods like `SetLocation`, `SetTargetVelocity`, or `ApplyControl` [LibCarla/source/carla/client/Actor.h:76-85]().
4.  **Destruction**: Call `Actor::Destroy()` to remove the entity from the simulation [LibCarla/source/carla/client/Actor.h:152]().

### Natural Language to Code Entity Mapping
```mermaid
graph LR
    subgraph "Natural Language Concepts"
        A["'The Car'"]
        B["'The Camera'"]
        C["'The Map'"]
        D["'The Rules'"]
    end

    subgraph "Code Entities"
        V["carla::client::Vehicle"]
        S["carla::client::Sensor"]
        M["carla::client::Map"]
        W["carla::rpc::EpisodeSettings"]
    end

    A --- V
    B --- S
    C --- M
    D --- W
```
**Sources:**
- [LibCarla/source/carla/client/Vehicle.h:32]()
- [LibCarla/source/carla/client/Actor.h:18]()
- [LibCarla/source/carla/rpc/EpisodeSettings.h:1-20]()

---

## Physics and Control

CARLA provides granular control over vehicle and pedestrian physics. Vehicles can be controlled via standard `carla::rpc::VehicleControl` (throttle, steer, brake) or the more precise `carla::rpc::VehicleAckermannControl` [LibCarla/source/carla/client/Vehicle.h:35-36]().

### Vehicle Control Comparison
| Feature | `VehicleControl` | `VehicleAckermannControl` |
|---------|------------------|---------------------------|
| **Inputs** | Throttle (0-1), Steer (-1 to 1), Brake (0-1) | Speed (m/s), Steer Angle (rad), Acceleration |
| **Use Case** | General driving, AI, manual control | Precise robotics research, control theory |
| **Physics** | UE5 PhysX/Chaos | Ackermann geometry constraints |

Vehicles also support "sticky control". If enabled, the simulator persists the last received control command until a new one arrives [LibCarla/source/carla/client/Vehicle.cpp:25-32]().

**Sources:**
- [LibCarla/source/carla/client/Vehicle.h:35-78]()
- [LibCarla/source/carla/client/Vehicle.cpp:51-61]()

---

## Simulation State: Snapshots

Because CARLA operates in a distributed client-server environment, the client's view of the world is updated via `carla::client::WorldSnapshot`. This snapshot contains the `carla::client::Timestamp` and the state of every actor in the simulation at a specific frame [LibCarla/source/carla/client/WorldSnapshot.h:17-20]().

Users can access the snapshot through `World::GetSnapshot()` or by waiting for a tick [LibCarla/source/carla/client/World.cpp:98-100]().

**Sources:**
- [LibCarla/source/carla/client/World.cpp:98-100]()
- [LibCarla/source/carla/client/World.h:17-17]()

---

