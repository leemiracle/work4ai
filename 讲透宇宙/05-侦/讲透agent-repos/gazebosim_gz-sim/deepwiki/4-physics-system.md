<!-- source: DeepWiki mcp.deepwiki.com · repo gazebosim/gz-sim · page 4 Physics System · fetched 2026-11-19 -->

# Physics System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/package_xml.yml](.github/workflows/package_xml.yml)
- [CMakeLists.txt](CMakeLists.txt)
- [Changelog.md](Changelog.md)
- [package.xml](package.xml)
- [src/LevelManager.cc](src/LevelManager.cc)
- [src/LevelManager.hh](src/LevelManager.hh)
- [src/SdfEntityCreator.cc](src/SdfEntityCreator.cc)
- [src/systems/CMakeLists.txt](src/systems/CMakeLists.txt)
- [src/systems/physics/Physics.cc](src/systems/physics/Physics.cc)
- [test/integration/CMakeLists.txt](test/integration/CMakeLists.txt)
- [test/integration/level_manager.cc](test/integration/level_manager.cc)
- [test/integration/level_manager_runtime_performers.cc](test/integration/level_manager_runtime_performers.cc)
- [test/integration/physics_system.cc](test/integration/physics_system.cc)
- [test/worlds/CMakeLists.txt](test/worlds/CMakeLists.txt)
- [test/worlds/bounding_boxes.sdf.in](test/worlds/bounding_boxes.sdf.in)

</details>



The Physics System is a core system in `gz-sim` that handles physical interactions between entities in a simulation. It integrates with physics engine plugins to simulate gravity, collisions, joints, forces, and other physical phenomena. This system bridges the `EntityComponentManager`'s representation of a simulated world with an underlying physics engine that performs the actual physics calculations.

This section covers three related subsystems:

- **Physics Integration** (page 4.1) — The `Physics` system plugin: engine loading, feature detection, and the per-step update loop.
- **SDF Entity Creation** (page 4.2) — `SdfEntityCreator`: translating SDF descriptions into ECM entities and components.
- **Level Manager** (page 4.3) — `LevelManager`: dynamic loading and unloading of simulation levels as performers move through the world.

## Architecture Overview

The Physics System is physics-engine agnostic, using a plugin-based architecture. It uses a feature-based approach (`gz::physics::FeatureList`) to define capabilities required from physics engines, with both minimum required features and optional extended features.

**Component relationships:**

```mermaid
classDiagram
    class Physics["gz::sim::systems::Physics"] {
        "+Configure(entity, sdf, ecm, eventMgr)"
        "+ConfigurePriority() PriorityType"
        "+Reset(info, ecm)"
        "+Update(info, ecm)"
    }
    class PhysicsPrivate["gz::sim::systems::PhysicsPrivate"] {
        "+MinimumFeatureList"
        "+engine EnginePtrType"
        "+entityWorldMap WorldEntityMap"
        "+entityModelMap ModelEntityMap"
        "+entityLinkMap EntityLinkMap"
        "+entityJointMap EntityJointMap"
        "+entityCollisionMap EntityCollisionMap"
        "+entityFreeGroupMap EntityFreeGroupMap"
        "+CreatePhysicsEntities(ecm)"
        "+UpdatePhysics(ecm)"
        "+Step(dt)"
        "+UpdateSim(ecm, linkFrameData)"
        "+RemovePhysicsEntities(ecm)"
    }
    class SdfEntityCreator["gz::sim::SdfEntityCreator"] {
        "+CreateEntities(world)"
        "+CreateEntities(model)"
        "+CreateEntities(link)"
        "+CreateEntities(joint)"
        "+CreateEntities(actor)"
        "+CreateEntities(light)"
        "+CreateEntities(sensor)"
        "+CreateEntities(collision)"
    }
    class LevelManager["gz::sim::LevelManager"] {
        "+ReadLevelPerformerInfo(world)"
        "+ConfigureDefaultLevel()"
        "+UpdateLevelsState()"
    }
    class EntityComponentManager["gz::sim::EntityComponentManager"] {
    }
    class PhysicsEnginePlugin["gz-physics-plugin"] {
        "<<gz-physics>>"
        "e.g. gz-physics-dartsim-plugin"
    }
    Physics *-- PhysicsPrivate
    Physics --> EntityComponentManager : "reads/writes components"
    PhysicsPrivate --> PhysicsEnginePlugin : "loads via gz::plugin::Loader"
    PhysicsPrivate --> EntityComponentManager : "maps ECM entities to physics entities"
    SdfEntityCreator --> EntityComponentManager : "creates entities and components"
    LevelManager --> SdfEntityCreator : "uses to load/unload entities"
    LevelManager --> EntityComponentManager : "reads performer positions"
```

Sources: [src/systems/physics/Physics.cc:171-200](), [src/LevelManager.hh:77-183](), [src/LevelManager.cc:69-91]()

## Physics Engine Integration

The `Physics` system loads a physics engine plugin at runtime based on configuration. By default, it uses the DART physics engine (`gz-physics-dartsim-plugin`), but this can be overridden via SDF or command line. Plugin loading is done through `gz::plugin::Loader` [src/systems/physics/Physics.cc:82](), with search paths from the `GZ_SIM_PHYSICS_ENGINE_PATH` environment variable.

### Required Features

All physics engine plugins must implement the `MinimumFeatureList` defined in `PhysicsPrivate` [src/systems/physics/Physics.cc:177-188]():

| Feature | Purpose |
|---|---|
| `FindFreeGroupFeature` | Locate free-moving groups of links |
| `SetFreeGroupWorldPose` | Teleport free groups to a world pose |
| `FreeGroupFrameSemantics` | Frame math for free groups |
| `LinkFrameSemantics` | Frame math for links |
| `ForwardStep` | Step the simulation forward in time |
| `RemoveModelFromWorld` | Remove models from the physics world |
| `sdf::ConstructSdfModel` | Create a model from an SDF description |
| `sdf::ConstructSdfWorld` | Create a world from an SDF description |
| `GetLinkFromModel` | Access links belonging to a model |
| `GetShapeFromLink` | Access collision shapes of a link |

For details, see [Physics Integration](#4.1).

Sources: [src/systems/physics/Physics.cc:177-188]()

## Entity Mapping

`PhysicsPrivate` maintains internal maps that associate ECM `Entity` IDs with their counterpart objects in the physics engine. These maps allow the system to synchronize state between the ECS and the physics engine.

**ECM-to-physics entity maps:**

| Member in `PhysicsPrivate` | Physics object type |
|---|---|
| `entityWorldMap` | `physics::World` |
| `entityModelMap` | `physics::Model` |
| `entityLinkMap` | `physics::Link` |
| `entityJointMap` | `physics::Joint` |
| `entityCollisionMap` | `physics::Shape` |
| `entityFreeGroupMap` | `physics::FreeGroup` |

Sources: [src/systems/physics/Physics.cc:161-200]()

## Physics Update Cycle

The `Update(info, ecm)` method is called once per simulation step by `SimulationRunner`. It implements a specific sequence to synchronize the ECM with the physics engine state.

**Physics::Update() step sequence:**

```mermaid
sequenceDiagram
    participant SR as "SimulationRunner"
    participant Phys as "gz::sim::systems::Physics::Update()"
    participant Priv as "gz::sim::systems::PhysicsPrivate"
    participant PE as "gz-physics::Engine"

    SR->>Phys: "Update(info, ecm)"
    Phys->>Priv: "CreatePhysicsEntities(ecm)"
    Note over Priv: "Creates physics engine objects\nfor new ECM entities"
    Phys->>Priv: "UpdatePhysics(ecm)"
    Note over Priv: "Applies PoseCmd, JointForceCmd, etc.\nfrom ECM to physics engine"
    Phys->>Priv: "Step(dt)"
    Priv->>PE: "world->Step(input, state, output)"
    PE-->>Priv: "ForwardStep::Output"
    Phys->>Priv: "UpdateSim(ecm, linkFrameData)"
    Note over Priv: "Writes WorldPose, Velocities,\nand Contacts back to ECM"
    Phys->>Priv: "RemovePhysicsEntities(ecm)"
    Note over Priv: "Removes physics objects for\ndeleted ECM entities"
```

For details on the loop implementation, see [Physics Integration](#4.1).

Sources: [src/systems/physics/Physics.cc:171-200]()

## SDF Entity Creation

The `SdfEntityCreator` class [src/SdfEntityCreator.cc]() is responsible for the translation of SDFormat objects into ECM entities and components. It is used during world initialization and when the `LevelManager` loads new entities into the simulation.

Key responsibilities:
- Parsing `sdf::World`, `sdf::Model`, `sdf::Link`, and `sdf::Joint` descriptions.
- Creating the hierarchical entity structure in the `EntityComponentManager`.
- Attaching fundamental components like `components::Pose`, `components::Name`, and `components::Inertial`.

For details, see [SDF Entity Creation](#4.2).

Sources: [src/SdfEntityCreator.cc:29-100](), [src/LevelManager.cc:78-81]()

## Level Manager

The `LevelManager` [src/LevelManager.cc]() handles dynamic level loading and unloading to support large-scale simulations. It monitors "performers" (entities that trigger level loading) and determines which "levels" (spatial regions) should be active based on proximity and buffer zones.

**`LevelManager` logic flow:**

```mermaid
flowchart TD
    Update["LevelManager::UpdateLevelsState()"]
    ReadPos["Read Performer Positions\n(components::Pose)"]
    CheckInt["Check Intersections with Levels\n(components::Level / components::LevelBuffer)"]
    MarkLoad["Mark Entities for Loading\n(activeLevels set)"]
    MarkUnload["Mark Entities for Unloading"]
    Load["LoadActiveEntities()\nvia SdfEntityCreator"]
    Unload["UnloadInactiveEntities()\nvia ecm.RequestErase()"]

    Update --> ReadPos --> CheckInt --> CheckDiff{"State Changed?"}
    CheckDiff -- "Yes" --> MarkLoad --> Load --> MarkUnload --> Unload
    CheckDiff -- "No" --> End["Done"]
```

For details, see [Level Manager](#4.3).

Sources: [src/LevelManager.cc:89-118](), [src/LevelManager.hh:85-98]()

## Configuration

The `Physics` system is configured via SDF. The system can be prioritized using `ISystemConfigurePriority` to ensure physics calculations occur before other system updates.

**Engine plugin selection priority:**

```mermaid
flowchart TD
    A["Physics::Configure()"]
    B{"components::PhysicsEnginePlugin\nexists on world entity?"}
    C["Use plugin from component\n(ServerConfig/CLI)"]
    D{"SDF has <engine><filename>?"}
    E["Use plugin from SDF element"]
    F["Use default: gz-physics-dartsim-plugin"]
    G["Load via gz::plugin::Loader"]

    A --> B
    B -- "yes" --> C
    B -- "no" --> D
    D -- "yes" --> E
    D -- "no" --> F
    C --> G
    E --> G
    F --> G
```

Sources: [src/systems/physics/Physics.cc:82-155](), [src/systems/physics/Physics.cc:171-200]()

---

