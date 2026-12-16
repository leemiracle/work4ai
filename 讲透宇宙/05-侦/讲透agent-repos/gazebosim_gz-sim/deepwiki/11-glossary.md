<!-- source: DeepWiki mcp.deepwiki.com · repo gazebosim/gz-sim · page 11 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ci/after_make.sh](.github/ci/after_make.sh)
- [.github/ci/before_cmake.sh](.github/ci/before_cmake.sh)
- [.github/ci/packages.apt](.github/ci/packages.apt)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/package_xml.yml](.github/workflows/package_xml.yml)
- [CMakeLists.txt](CMakeLists.txt)
- [Changelog.md](Changelog.md)
- [Migration.md](Migration.md)
- [README.md](README.md)
- [docker/Dockerfile.nightly](docker/Dockerfile.nightly)
- [examples/standalone/entity_creation/CMakeLists.txt](examples/standalone/entity_creation/CMakeLists.txt)
- [examples/standalone/joy_to_twist/CMakeLists.txt](examples/standalone/joy_to_twist/CMakeLists.txt)
- [examples/standalone/joystick/CMakeLists.txt](examples/standalone/joystick/CMakeLists.txt)
- [examples/standalone/keyboard/CMakeLists.txt](examples/standalone/keyboard/CMakeLists.txt)
- [examples/standalone/scene_requester/CMakeLists.txt](examples/standalone/scene_requester/CMakeLists.txt)
- [include/gz/sim/Server.hh](include/gz/sim/Server.hh)
- [include/gz/sim/comms/Broker.hh](include/gz/sim/comms/Broker.hh)
- [include/gz/sim/comms/ICommsModel.hh](include/gz/sim/comms/ICommsModel.hh)
- [include/gz/sim/components/Component.hh](include/gz/sim/components/Component.hh)
- [include/gz/sim/components/Factory.hh](include/gz/sim/components/Factory.hh)
- [package.xml](package.xml)
- [src/CMakeLists.txt](src/CMakeLists.txt)
- [src/ComponentFactory.cc](src/ComponentFactory.cc)
- [src/ComponentFactory_TEST.cc](src/ComponentFactory_TEST.cc)
- [src/Component_TEST.cc](src/Component_TEST.cc)
- [src/EntityComponentManager.cc](src/EntityComponentManager.cc)
- [src/EntityComponentManager_TEST.cc](src/EntityComponentManager_TEST.cc)
- [src/SdfEntityCreator.cc](src/SdfEntityCreator.cc)
- [src/Server.cc](src/Server.cc)
- [src/ServerConfig.cc](src/ServerConfig.cc)
- [src/ServerPrivate.cc](src/ServerPrivate.cc)
- [src/ServerPrivate.hh](src/ServerPrivate.hh)
- [src/Server_TEST.cc](src/Server_TEST.cc)
- [src/SimulationRunner.cc](src/SimulationRunner.cc)
- [src/SimulationRunner.hh](src/SimulationRunner.hh)
- [src/SimulationRunner_TEST.cc](src/SimulationRunner_TEST.cc)
- [src/systems/CMakeLists.txt](src/systems/CMakeLists.txt)
- [src/systems/physics/Physics.cc](src/systems/physics/Physics.cc)
- [src/systems/scene_broadcaster/SceneBroadcaster.cc](src/systems/scene_broadcaster/SceneBroadcaster.cc)
- [test/integration/CMakeLists.txt](test/integration/CMakeLists.txt)
- [test/integration/mesh_uri.cc](test/integration/mesh_uri.cc)
- [test/integration/physics_system.cc](test/integration/physics_system.cc)
- [test/integration/scene_broadcaster_system.cc](test/integration/scene_broadcaster_system.cc)
- [test/worlds/CMakeLists.txt](test/worlds/CMakeLists.txt)
- [test/worlds/bounding_boxes.sdf.in](test/worlds/bounding_boxes.sdf.in)
- [tutorials.md.in](tutorials.md.in)
- [tutorials/detachable_joints.md](tutorials/detachable_joints.md)
- [tutorials/distributed_simulation.md](tutorials/distributed_simulation.md)
- [tutorials/levels.md](tutorials/levels.md)
- [tutorials/log.md](tutorials/log.md)
- [tutorials/migrating_ardupilot_plugin.md](tutorials/migrating_ardupilot_plugin.md)
- [tutorials/migration_plugins.md](tutorials/migration_plugins.md)
- [tutorials/migration_sdf.md](tutorials/migration_sdf.md)
- [tutorials/pause_run_simulation.md](tutorials/pause_run_simulation.md)
- [tutorials/reset_simulation.md](tutorials/reset_simulation.md)
- [tutorials/resources.md](tutorials/resources.md)
- [tutorials/terminology.md](tutorials/terminology.md)

</details>



This glossary defines codebase-specific terms, jargon, and abbreviations used within `gz-sim`. It serves as a technical reference for onboarding engineers to understand the implementation details and data flow of the simulation engine.

## Core Simulation Entities

### Entity
The fundamental unit in the simulation, represented as a unique 64-bit integer. Entities represent physical or logical objects like worlds, models, links, joints, and sensors.
*   **Implementation**: `gz::sim::Entity` (alias for `uint64_t`).
*   **Management**: Handled by the `EntityComponentManager` [src/EntityComponentManager.cc:148-166]().

### Component
A data structure attached to an entity that stores specific state or properties (e.g., `Pose`, `Name`, `Inertial`).
*   **Implementation**: Classes inheriting from `gz::sim::components::Component` [src/EntityComponentManager_TEST.cc:50-87]().
*   **Storage**: Managed by the ECM, which tracks created component types and their values [src/EntityComponentManager.cc:143-145]().

### System
A class that implements simulation logic by operating on entities and their components. Systems are categorized into `PreUpdate`, `Update`, and `PostUpdate` phases.
*   **Implementation**: `gz::sim::systems::System` [src/systems/physics/Physics.cc:100-101]().
*   **Lifecycle**: Loaded by `SystemLoader` [src/SimulationRunner.cc:148-151]() and managed by `SystemManager` [src/SimulationRunner.hh:58-59]().

### ECM (Entity-Component Manager)
The central repository for all simulation state. It tracks entity hierarchies, component values, and state changes (one-time vs. periodic).
*   **Key Class**: `gz::sim::EntityComponentManager` [src/EntityComponentManager.cc:51-170]().
*   **Key Method**: `Each<...>()` used to iterate over entities matching a specific component signature.

## Simulation Infrastructure

### SimulationRunner
The class responsible for driving the simulation loop for a single world. It orchestrates system updates, physics stepping, and state synchronization.
*   **Implementation**: `gz::sim::SimulationRunner` [src/SimulationRunner.cc:147-152]().
*   **Data Flow**: Owns the `EntityComponentManager`, `SystemManager`, and `LevelManager` for its world [src/SimulationRunner.hh:49-58]().

### Server
The top-level entry point that manages multiple `SimulationRunner` instances (one per world).
*   **Implementation**: `gz::sim::Server` [src/Server.cc:43-45]().
*   **Configuration**: Uses `ServerConfig` to define initial worlds and plugin loading [src/Server.cc:64-70]().

### Physics System
A system plugin that bridges `gz-sim` with the `gz-physics` library. It translates ECM entities into physics engine objects and steps the world forward.
*   **Implementation**: `gz::sim::systems::Physics` [src/systems/physics/Physics.cc:171-195]().
*   **Features**: Requires a `MinimumFeatureList` including `ForwardStep` and `ConstructSdfWorld` [src/systems/physics/Physics.cc:177-188]().

## Architecture Diagrams

### From Natural Language to Code Entity Space: Simulation Loop
The following diagram maps high-level simulation concepts to the specific C++ classes and functions that implement them.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["'The Simulation Loop'"]
        B["'Loading a World'"]
        C["'Running Physics'"]
    end

    subgraph "CodeEntitySpace"
        A --> Runner["SimulationRunner::Step()"]
        Runner --> Pre["ISystemPreUpdate"]
        Runner --> Up["ISystemUpdate"]
        Runner --> Post["ISystemPostUpdate"]
        
        B --> Server["Server::Run()"]
        Server --> SPrivate["ServerPrivate::Run()"]
        SPrivate --> SRunner["SimulationRunner::Run()"]
        
        C --> Phys["systems::Physics::Update()"]
        Phys --> Step["gz::physics::ForwardStep::Step()"]
    end
```
**Sources**: [src/SimulationRunner.cc:112-113](), [src/systems/physics/Physics.cc:177-188](), [src/ServerPrivate.cc:155-205](), [src/Server.cc:154-185]()

### State Management and Synchronization
This diagram illustrates how data flows from the internal ECM to external observers like the GUI or loggers.

```mermaid
graph LR
    subgraph "InternalState"
        ECM["EntityComponentManager"]
        Runner["SimulationRunner"]
    end

    subgraph "CommunicationLayer"
        Broadcaster["SceneBroadcaster"]
        Transport["gz-transport"]
    end

    subgraph "Consumers"
        GUI["gz-sim-gui"]
        Recorder["LogRecord"]
    end

    ECM -- "SerializedStateMap" --> Broadcaster
    Broadcaster -- "gz-transport" --> Transport
    Transport -- "Topic: /world/.../state" --> GUI
    Transport -- "Topic: /world/.../changed_state" --> Recorder
```
**Sources**: [src/EntityComponentManager.cc:108-111](), [src/ServerPrivate.cc:69-84](), [src/SimulationRunner.cc:146-147]()

## Technical Terms & Jargon

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **RTF** | Real Time Factor. Ratio of simulation time to real-world time. | [src/SimulationRunner.cc:183-207]() |
| **SDF** | Simulation Description Format. XML format used to describe worlds and models. | [src/SimulationRunner.cc:147-151]() |
| **Step Size** | The fixed time increment for each simulation iteration. | [src/SimulationRunner.cc:175-181]() |
| **Periodic Change** | A component change that happens every step (e.g., Pose). | [src/EntityComponentManager.cc:153-155]() |
| **One-Time Change** | A component change that happens once or infrequently (e.g., Name). | [src/EntityComponentManager.cc:159-161]() |
| **GZ_DISTRIBUTION** | The release name for the current Gazebo distribution (e.g., "Rotary"). | [CMakeLists.txt:7-7]() |
| **Performer** | An entity (usually a model) that triggers level loading in large-scale worlds. | [src/SimulationRunner.cc:67-68]() |

## Data Serialization Formats

### SerializedStateMap
A protobuf message format used to transmit the delta or full state of the ECM over the network.
*   **Usage**: Primary format for state synchronization.
*   **Code Reference**: `gz::msgs::SerializedStateMap` [src/EntityComponentManager.cc:108-111]().

### SerializedEntity
A sub-message within the state map containing all components and their data for a specific entity.
*   **Code Reference**: `gz::msgs::SerializedEntity` [src/EntityComponentManager.cc:94-96]().

**Sources**:
*   `SimulationRunner`: [src/SimulationRunner.cc:147-220](), [src/SimulationRunner.hh:76-143]()
*   `EntityComponentManager`: [src/EntityComponentManager.cc:51-170]()
*   `Physics System`: [src/systems/physics/Physics.cc:170-195]()
*   `Server`: [src/Server.cc:43-141](), [src/ServerPrivate.cc:95-152]()
*   `Build System`: [CMakeLists.txt:1-60]()