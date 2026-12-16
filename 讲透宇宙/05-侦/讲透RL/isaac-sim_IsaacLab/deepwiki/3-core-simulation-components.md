<!-- source: DeepWiki mcp.deepwiki.com · repo isaac-sim/IsaacLab · page 3 Core Simulation Components · fetched 2026-11-13 -->

# Core Simulation Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [source/isaaclab/isaaclab/app/app_launcher.py](source/isaaclab/isaaclab/app/app_launcher.py)
- [source/isaaclab/isaaclab/sim/simulation_cfg.py](source/isaaclab/isaaclab/sim/simulation_cfg.py)
- [source/isaaclab/isaaclab/sim/simulation_context.py](source/isaaclab/isaaclab/sim/simulation_context.py)
- [source/isaaclab/test/sim/test_simulation_render_config.py](source/isaaclab/test/sim/test_simulation_render_config.py)

</details>



This page provides an overview of the fundamental building blocks of Isaac Lab simulations: simulation launch configurations, lifecycle management via `SimulationContext`, USD stage utilities and frame views, scene cloning, backend-neutral physical assets, actuators, sensors, and asset spawners. These components form the unified foundation supporting multi-backend simulation execution across PhysX, OVPhysX, and Newton.

For detailed technical documentation, refer to the child pages linked at the end of each section.

## Core Component Architecture

The following diagram illustrates how user scripts, application launch routines, the `SimulationContext`, configuration structures, and scene entities interact during initialization and execution.

### Simulation Component Interactions
```mermaid
graph TB
    subgraph "Launch & Context"
        UserScript["User Script<br/>(train.py, play.py)"]
        LaunchSim["launch_simulation<br/>(isaaclab.app.sim_launcher)"]
        SimContext["SimulationContext<br/>(isaaclab.sim.SimulationContext)"]
    end

    subgraph "Configuration & Stage"
        SimCfg["SimulationCfg<br/>(isaaclab.sim.SimulationCfg)"]
        PhysicsCfg["PhysicsCfg / PhysxCfg<br/>(isaaclab.physics.PhysicsCfg)"]
        Stage["USD Stage<br/>(isaaclab.sim.utils.stage)"]
    end

    subgraph "Scene & Assets"
        InteractiveScene["InteractiveScene<br/>(isaaclab.scene.InteractiveScene)"]
        Articulations["Articulation & RigidObject<br/>(isaaclab.assets)"]
        Sensors["SensorSuite<br/>(isaaclab.sensors)"]
    end

    UserScript --> LaunchSim
    UserScript --> SimCfg
    SimCfg --> PhysicsCfg
    LaunchSim --> SimContext
    SimCfg --> SimContext
    SimContext --> Stage
    Stage --> InteractiveScene
    InteractiveScene --> Articulations
    InteractiveScene --> Sensors
```

Sources: [source/isaaclab/isaaclab/app/app_launcher.py:41-67](), [source/isaaclab/isaaclab/sim/simulation_context.py:54-164](), [source/isaaclab/isaaclab/sim/simulation_cfg.py:35-151]()

---

## 3.1. Simulation Launch (launch_simulation and AppLauncher)

Isaac Lab provides a robust launch infrastructure separating application lifecycle initialization from script execution. The modern approach uses `launch_simulation` alongside CLI and environment-variable argument parsing, while `AppLauncher` remains as a deprecated adapter for legacy workflows [source/isaaclab/isaaclab/app/app_launcher.py:41-67]().

For details, see [Simulation Launch (launch_simulation and AppLauncher)](#3.1).

Sources: [source/isaaclab/isaaclab/app/app_launcher.py:41-67]()

---

## 3.2. Simulation Context and Lifecycle

The `SimulationContext` is a singleton class responsible for coordinating physics stepping, rendering intervals, stage creation, and reset callbacks [source/isaaclab/isaaclab/sim/simulation_context.py:54-164](). It consumes `SimulationCfg` and `PhysicsCfg` declarations to instantiate backend resource managers [source/isaaclab/isaaclab/sim/simulation_cfg.py:35-151]().

For details, see [Simulation Context and Lifecycle](#3.2).

Sources: [source/isaaclab/isaaclab/sim/simulation_context.py:54-164](), [source/isaaclab/isaaclab/sim/simulation_cfg.py:35-151]()

---

## 3.3. USD Stage Utilities and Frame Views

`isaaclab.sim.utils` exposes stage manipulation, prim creation, transform standardization, and semantic labeling helpers. Batched transform read and write operations are exposed through `UsdFrameView` and backend-specific frame view adapters.

For details, see [USD Stage Utilities and Frame Views](#3.3).

Sources: [source/isaaclab/isaaclab/sim/simulation_context.py:54-164]()

---

## 3.4. Interactive Scene and Cloning

The scene composition layer (`InteractiveScene`) integrates multiple assets, sensors, and environment clones. The cloner subsystem manages clone plans, replication sessions, USD cloning, and backend-specific replication for PhysX and Newton engines.

For details, see [Interactive Scene and Cloning](#3.4).

Sources: [source/isaaclab/isaaclab/sim/simulation_context.py:119-121]()

---

## 3.5. Assets: Articulation and RigidObject

Physical assets such as `Articulation`, `RigidObject`, `RigidObjectCollection`, and deformables abstract backend-specific physics buffers into unified data classes and tensor views, supporting multi-backend execution [source/isaaclab/isaaclab/sim/simulation_cfg.py:35-151]().

For details, see [Assets: Articulation and RigidObject](#3.5).

Sources: [source/isaaclab/isaaclab/sim/simulation_cfg.py:35-151]()

---

## 3.6. Actuators and Controllers

Actuator models encompass implicit drives, ideal PD controllers, DC motors, and neural network-based actuator policies (`use_newton_actuators` support) [source/isaaclab/isaaclab/sim/simulation_cfg.py:100-116](). These are complemented by operational space controllers, differential IK, Pink IK, and RMPFlow implementations.

For details, see [Actuators and Controllers](#3.6).

Sources: [source/isaaclab/isaaclab/sim/simulation_cfg.py:100-116]()

---

## 3.7. Sensors

The sensor framework centers on `SensorBase` and provides cameras, tiled cameras, ray casters, contact sensors, IMUs, frame transformers, and joint wrench sensors with per-backend implementations.

For details, see [Sensors](#3.7).

Sources: [source/isaaclab/isaaclab/sim/simulation_context.py:54-164]()

---

## 3.8. Spawners, Schemas and Asset Converters

`sim.spawners` provides declarative factories for shapes, lights, meshes, materials, and sensors [source/isaaclab/isaaclab/sim/simulation_cfg.py:43-69](). This is accompanied by composable schema fragments and asset converters for URDF, MJCF, and mesh formats.

For details, see [Spawners, Schemas and Asset Converters](#3.8).

Sources: [source/isaaclab/isaaclab/sim/simulation_cfg.py:43-69]()

---

