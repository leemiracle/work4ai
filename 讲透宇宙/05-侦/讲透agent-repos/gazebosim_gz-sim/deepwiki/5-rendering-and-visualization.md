<!-- source: DeepWiki mcp.deepwiki.com · repo gazebosim/gz-sim · page 5 Rendering and Visualization · fetched 2026-11-19 -->

# Rendering and Visualization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/standalone/marker/CMakeLists.txt](examples/standalone/marker/CMakeLists.txt)
- [examples/standalone/marker/README.md](examples/standalone/marker/README.md)
- [examples/standalone/marker/marker.cc](examples/standalone/marker/marker.cc)
- [examples/worlds/advanced_lift_drag_system.sdf](examples/worlds/advanced_lift_drag_system.sdf)
- [include/gz/sim/rendering/SceneManager.hh](include/gz/sim/rendering/SceneManager.hh)
- [src/Conversions.cc](src/Conversions.cc)
- [src/Conversions_TEST.cc](src/Conversions_TEST.cc)
- [src/rendering/CMakeLists.txt](src/rendering/CMakeLists.txt)
- [src/rendering/MarkerManager.cc](src/rendering/MarkerManager.cc)
- [src/rendering/RenderUtil.cc](src/rendering/RenderUtil.cc)
- [src/rendering/SceneManager.cc](src/rendering/SceneManager.cc)
- [src/systems/advanced_lift_drag/AdvancedLiftDrag.cc](src/systems/advanced_lift_drag/AdvancedLiftDrag.cc)
- [src/systems/advanced_lift_drag/AdvancedLiftDrag.hh](src/systems/advanced_lift_drag/AdvancedLiftDrag.hh)
- [src/systems/advanced_lift_drag/CMakeLists.txt](src/systems/advanced_lift_drag/CMakeLists.txt)
- [src/systems/sensors/CMakeLists.txt](src/systems/sensors/CMakeLists.txt)
- [src/systems/sensors/Sensors.cc](src/systems/sensors/Sensors.cc)
- [src/systems/sensors/Sensors.hh](src/systems/sensors/Sensors.hh)
- [test/integration/added_mass.cc](test/integration/added_mass.cc)
- [test/integration/components.cc](test/integration/components.cc)

</details>



This page documents the rendering and visualization architecture in Gazebo Sim. It covers how simulation state is transformed into rendered visuals for sensors and GUI displays, including the separation between headless rendering (for sensors) and GUI visualization, the multi-threaded rendering pipeline, and scene state synchronization mechanisms.

The four main subsystems are each documented in a child page: **page 5.1** covers `RenderUtil` and `SceneManager`, **page 5.2** covers the `Sensors` system and render thread, **page 5.3** covers `SceneBroadcaster`, and **page 5.4** covers `MarkerManager`. For GUI plugin development, see page 8.4.

---

## Overview

The rendering and visualization system in Gazebo Sim is designed with several key architectural principles:

- **Decoupled rendering**: The simulation core (ECM) is independent of rendering, allowing headless operation.
- **Multi-threaded execution**: Rendering occurs in a separate thread to avoid blocking simulation.
- **Dual rendering modes**: Sensors render on the server side; GUI can connect locally or remotely.
- **Lazy synchronization**: Visual state updates only when changes occur in the ECM.
- **Multiple backends**: Support for different rendering engines (OGRE2, etc.) via `gz-rendering`.

The system consists of three major subsystems: the **RenderUtil** (coordination layer), the **SceneManager** (scene graph management), and the **Sensors System** (render thread orchestration).

Sources: [src/rendering/RenderUtil.cc:111-146](), [src/systems/sensors/Sensors.cc:133-210]()

---

## Architecture Overview

Title: Rendering and Visualization Architecture
```mermaid
graph TB
    subgraph "Simulation Core"
        ECM["EntityComponentManager<br/>(ECS data)"]
        SimRunner["SimulationRunner<br/>(main simulation loop)"]
    end
    
    subgraph "Rendering Coordination Layer"
        RenderUtil["RenderUtil<br/>UpdateFromECM()<br/>Update()"]
        UpdateMutex["updateMutex<br/>(protects rendering data)"]
    end
    
    subgraph "Scene Management"
        SceneManager["SceneManager<br/>CreateVisual()<br/>CreateModel()"]
        Scene["rendering::ScenePtr<br/>(gz-rendering scene)"]
        Visuals["std::unordered_map<br/>Entity → VisualPtr"]
    end
    
    subgraph "Sensors System (Separate Thread)"
        SensorsSystem["Sensors System<br/>PostUpdate()"]
        RenderThread["RenderThread<br/>RunOnce()"]
        SensorManager["sensors::Manager<br/>RunOnce()"]
        RenderCv["renderCv<br/>(condition variable)"]
    end
    
    subgraph "gz-rendering Backend"
        RenderingScene["rendering::Scene<br/>PreRender() / PostRender()"]
        OGRE2["OGRE2 Engine<br/>(GPU rendering)"]
    end
    
    SimRunner --> ECM
    ECM --> |"UpdateFromECM()"| RenderUtil
    RenderUtil --> UpdateMutex
    UpdateMutex --> SceneManager
    SceneManager --> Scene
    SceneManager --> Visuals
    
    SensorsSystem --> |"signals"| RenderCv
    RenderCv --> RenderThread
    RenderThread --> |"Update()"| RenderUtil
    RenderThread --> SensorManager
    RenderThread --> RenderingScene
    
    Scene --> RenderingScene
    RenderingScene --> OGRE2
```

**Rendering Architecture Flow**

The diagram shows the flow of data from the simulation's `EntityComponentManager` through the rendering coordination layer to the final GPU rendering. The key separation is between the main simulation thread (which updates `RenderUtil` via `UpdateFromECM()`) and the render thread (which calls `Update()` to apply changes to the scene).

Sources: [src/rendering/RenderUtil.cc:111-146](), [src/systems/sensors/Sensors.cc:133-210](), [src/rendering/SceneManager.cc:86-150]()

---

## Core Rendering Components

> Complete documentation for `RenderUtil` and `SceneManager`—including all entity creation flows, pose update mechanics, and `UpdateECM` write-back—is in **page 5.1**.

### RenderUtil

The `RenderUtil` class serves as the bridge between the Entity-Component-System (ECM) and the rendering scene. It operates in two phases:

**Phase 1: Collect Changes from ECM (main thread)**
- `CreateRenderingEntities()` is called to handle initial and runtime entity creation via `_ecm.Each` and `_ecm.EachNew`. [src/rendering/RenderUtil.cc:120-137]()
- Gathers new/modified/removed entities from the ECM. [src/rendering/RenderUtil.cc:139-142]()
- Stores pending changes in thread-safe containers.

**Phase 2: Apply Changes to Scene (render thread)**
- `UpdateRenderingEntities()` is called from the render thread. [src/rendering/RenderUtil.cc:145-146]()
- Creates/updates/removes rendering objects in the scene graph. [src/rendering/RenderUtil.cc:139-141]()
- Delegates to `SceneManager` for actual scene modifications.

Sources: [src/rendering/RenderUtil.cc:111-146]()

### SceneManager

The `SceneManager` maintains the mapping between simulation entities and rendering objects. It provides factory methods for creating visual elements and manages the scene graph hierarchy.

**Core Responsibilities:**
- Create rendering visuals, lights, actors, and other scene objects. [src/rendering/SceneManager.cc:97-120]()
- Maintain entity-to-visual mappings (`std::unordered_map<Entity, rendering::VisualPtr> visuals`). [src/rendering/SceneManager.cc:97-98]()
- Handle geometry loading (boxes, spheres, meshes, heightmaps, etc.). [src/rendering/SceneManager.cc:24-35]()
- Manage parent-child relationships in the scene graph. [src/rendering/SceneManager.cc:203-213]()

**Key Methods:**

| Method | Returns | Purpose |
|--------|---------|---------|
| `CreateModel()` | `rendering::VisualPtr` | Create a model visual node [src/rendering/SceneManager.cc:187-213]() |
| `CreateLink()` | `rendering::VisualPtr` | Create a link visual node |
| `CreateVisual()` | `rendering::VisualPtr` | Create a visual with geometry |
| `CreateLight()` | `rendering::LightPtr` | Create a light source [src/rendering/SceneManager.cc:109-110]() |

Sources: [src/rendering/SceneManager.cc:86-123](), [src/rendering/SceneManager.cc:187-213]()

---

## Sensor Rendering System

> See **page 5.2** for complete documentation of the `Sensors` system including all supported sensor types, battery integration, and SDF configuration parameters.

### Render Thread Architecture

The `Sensors` system runs rendering in a dedicated thread (`renderThread`) to prevent blocking the main simulation loop. This architecture allows sensors to render asynchronously at their own update rates.

Title: Sensor Render Thread Synchronization
```mermaid
sequenceDiagram
    participant Main as Main Thread<br/>(Simulation)
    participant Sensors as Sensors::PostUpdate()
    participant RT as Render Thread<br/>(renderThread)
    participant Scene as rendering::Scene
    participant SM as sensors::Manager

    Note over Main: Simulation step completes
    Main->>Sensors: PostUpdate()
    
    Sensors->>Sensors: Lock renderMutex
    
    alt Render not in progress
        Sensors->>Sensors: updateAvailable = true
        Sensors->>RT: notify renderCv
        Note over Sensors: Returns immediately
    else Render in progress
        Sensors->>Sensors: Wait on renderCv
        Sensors->>Sensors: updateAvailable = true
        Sensors->>RT: notify renderCv
    end
    
    Note over RT: Wait on renderCv
    RT->>RT: Lock renderUtilMutex
    RT->>RT: renderUtil.Update()
    RT->>RT: Unlock renderUtilMutex
    
    RT->>SM: RunOnce()
    Note over SM: Sensors capture data
    
    RT->>RT: Lock renderMutex
    RT->>RT: updateAvailable = false
    RT->>Sensors: notify renderCv
    RT->>RT: Unlock renderMutex
```

Sources: [src/systems/sensors/Sensors.cc:183-210](), [src/systems/sensors/Sensors.cc:133-137]()

---

## Scene State Synchronization

### SceneBroadcaster System

The `SceneBroadcaster` system publishes simulation state changes over `gz-transport` each `PostUpdate`, enabling remote visualization and monitoring. GUI clients subscribe to these topics and apply the serialized state to their local ECM copy. For complete documentation of all topics, services, and state formats, see **page 5.3**.

### Marker Manager

The `MarkerManager` class (`src/rendering/MarkerManager.cc`) manages runtime marker visualization—transient visual elements (arrows, boxes, spheres, cylinders, lines, text) that external processes can create or delete over `gz-transport` at runtime. It is owned by `RenderUtil` and receives the current simulation time each frame via `SetSimTime()`. [src/rendering/MarkerManager.cc:216-220]()

| Transport endpoint | Message type | Purpose |
|--------------------|--------------|---------|
| `/marker` | `gz.msgs.Marker` | Add, modify, or delete a single marker [src/rendering/MarkerManager.cc:188-193]() |
| `/marker_array` | `gz.msgs.Marker_V` | Batch marker operations [src/rendering/MarkerManager.cc:196-201]() |
| `/marker/list` | `gz.msgs.Marker_V` | List all active markers [src/rendering/MarkerManager.cc:180-185]() |

Each marker has an optional `lifetime`. A lifetime of zero means the marker persists indefinitely until explicitly deleted. [src/rendering/MarkerManager.cc:101-104]()

For complete documentation of marker actions, geometry types, and the `gz.msgs.Marker` message format, see **page 5.4**.

Sources: [src/rendering/MarkerManager.cc:48-133](), [src/rendering/MarkerManager.cc:163-207]()

---

## Data Management and Conversions

Gazebo Sim provides a robust conversion system to bridge between SDF, Gazebo Messages, and Rendering types. This is heavily utilized in `SceneManager` and `RenderUtil` to translate ECM components into rendering objects.

| From Type | To Type | Source |
|-----------|---------|--------|
| `sdf::Collision` | `msgs::Collision` | [src/Conversions.cc:141-151]() |
| `sdf::Geometry` | `msgs::Geometry` | [src/Conversions.cc:166-230]() |
| `msgs::Pose` | `math::Pose3d` | [src/Conversions.cc:124-138]() |
| `std::string` | `msgs::Entity_Type` | [src/Conversions.cc:86-121]() |

Sources: [src/Conversions.cc:1-230]()

---

