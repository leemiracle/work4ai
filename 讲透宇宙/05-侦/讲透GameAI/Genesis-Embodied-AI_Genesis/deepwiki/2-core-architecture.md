<!-- source: DeepWiki mcp.deepwiki.com · repo Genesis-Embodied-AI/Genesis · page 2 Core Architecture · fetched 2026-11-12 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- genesis/engine/scene.py
- genesis/engine/simulator.py
- genesis/engine/solvers/base_solver.py

</details>



## Purpose and Scope

This document explains the fundamental architecture of the Genesis physics simulation platform, detailing its layered design, core components, and their interactions. The focus is on providing a high-level overview of the system's structure, including scene management, multi-solver coordination, entity representation, visualization pipeline, and configuration flow.

For detailed information regarding specific subsystems, please refer to the corresponding child pages:
- [System Initialization](#2.1) — Document the Genesis initialization process, backend selection, dtype configuration, and Quadrants setup.
- [Scene Management and Orchestration](#2.2) — Explain the `Scene` class as the top-level orchestrator, including entity management, lifecycle phases, parallel environments, serialization and the interactive scene / CLI entrypoint.
- [Simulation Loop and State Management](#2.3) — Detail the simulation step process, substep coordination, checkpointing, state containers, and gradient computation for differentiable physics.
- [Multi-Solver Architecture](#2.4) — Describe how multiple physics solvers (`RigidSolver`, `FEMSolver`, `MPMSolver`, `SPHSolver`, `PBDSolver`, `SFSolver`, `KinematicSolver`) coexist and interact through the `Simulator`.
- [Configuration System](#2.5) — Document the hierarchical options system (`SimOptions`, `SolverOptions`, `CouplerOptions`) and how configuration flows through the framework.

---

## Layered Architecture

Genesis's architecture is organized into four primary layers, bridging high-level user applications down to hardware-accelerated execution via Quadrants.

```mermaid
graph TB
    subgraph "Layer 1: User Interface"
        UserApp["User Application Code"]
        API["Public API genesis/__init__.py"]
    end
    
    subgraph "Layer 2: Core Management"
        Scene["Scene genesis/engine/scene.py"]
        Simulator["Simulator genesis/engine/simulator.py"]
        Visualizer["Visualizer genesis/vis/visualizer.py"]
        RecorderManager["RecorderManager genesis/recorders/"]
    end
    
    subgraph "Layer 3: Simulation Components"
        EntitySystem["Entity System genesis/engine/entities/"]
        Solvers["Physics Solvers genesis/engine/solvers/"]
        Coupler["Inter-Solver Coupler genesis/engine/couplers/"]
        SensorManager["SensorManager genesis/engine/sensors/"]
        RenderBackends["Rendering Backends genesis/vis/"]
    end
    
    subgraph "Layer 4: Compute Infrastructure"
        Quadrants["Quadrants JIT Backend quadrants/"]
        HardwareAbstraction["Hardware Support CPU/CUDA/Metal"]
    end
    
    UserApp --> API
    API --> Scene
    Scene --> Simulator
    Scene --> Visualizer
    Scene --> RecorderManager
    
    Simulator --> Solvers
    Simulator --> Coupler
    Simulator --> SensorManager
    Simulator --> EntitySystem
    
    Visualizer --> RenderBackends
    
    Solvers --> Quadrants
    Coupler --> Quadrants
    RenderBackends --> Quadrants
    Quadrants --> HardwareAbstraction
```

### Layer Responsibilities

| Layer | Components | Responsibilities |
|-------|------------|------------------|
| **User Interface** | `gs.Scene`, `gs.Entity`, `gs.materials.*`, `gs.morphs.*` | Provides Python API for scene construction, entity creation, and configuration |
| **Core Management** | `Scene`, `Simulator`, `Visualizer`, `RecorderManager` | Orchestrate lifecycle, coordinate components, and manage global state |
| **Simulation Components** | Solvers, Entities, Sensors, Coupler, Render Backends | Implement physics computation, manage entity states, sensor data acquisition, coupling and graphics rendering |
| **Compute Infrastructure** | Quadrants, Hardware Abstraction | Perform JIT compilation and provide cross-platform hardware acceleration |

Sources: [genesis/engine/scene.py:1-210](), [genesis/engine/simulator.py:1-154]()

---

## Scene as Central Orchestrator

The `Scene` class acts as the top-level container and orchestrator for the entire simulation stack [genesis/engine/scene.py:137-171](). It manages the overall lifecycle of the simulation—initialization, configuration, building, stepping, resetting, and destruction—while integrating all subcomponents.

```mermaid
graph TB
    Scene["Scene genesis/engine/scene.py"]
    
    Simulator["Simulator genesis/engine/simulator.py"]
    Visualizer["Visualizer genesis/vis/visualizer.py"]
    RecorderManager["RecorderManager genesis/recorders/"]
    
    Options["Configuration Options genesis/options/"]
    SimOptions["SimOptions"]
    CouplerOptions["BaseCouplerOptions"]
    SolverOptions["RigidOptions / MPMOptions"]
    VisOptions["VisOptions"]
    ViewerOptions["ViewerOptions"]
    
    Methods["Core Methods"]
    AddEntity["add_entity()"]
    AddCamera["add_camera()"]
    AddSensor["add_sensor()"]
    Build["build()"]
    Step["step()"]
    Reset["reset()"]
    
    Scene --> Simulator
    Scene --> Visualizer
    Scene --> RecorderManager
    Scene --> Options
    Scene --> Methods
    
    Options --> SimOptions
    Options --> CouplerOptions
    Options --> SolverOptions
    Options --> VisOptions
    Options --> ViewerOptions
    
    Methods --> AddEntity
    Methods --> AddCamera
    Methods --> AddSensor
    Methods --> Build
    Methods --> Step
    Methods --> Reset
```

### Key Responsibilities

- **Component Initialization**: Creates and configures `Simulator`, `Visualizer`, and `RecorderManager` orchestrators [genesis/engine/scene.py:171-198]().
- **Entity Management**: Routes entity creation to appropriate solvers based on material type [genesis/engine/simulator.py:125-158]().
- **Lifecycle Control**: Oversees `build()`, `step()`, and `reset()` phases [genesis/engine/scene.py]().
- **State Access**: Unified interface for querying simulation state.
- **Configuration Merging**: Propagates common simulation parameters from `SimOptions` to individual solver options [genesis/engine/scene.py:156-163]().

For details, see [Scene Management and Orchestration](#2.2).

Sources: [genesis/engine/scene.py:57-210](), [genesis/engine/simulator.py:125-158]()

---

## Simulator and Multi-Solver Management

The `Simulator` class is the core manager of physics computations [genesis/engine/simulator.py:42-54](). It internally instantiates all supported physics solvers and selects the inter-solver coupler based on configuration options [genesis/engine/simulator.py:78-115](). It also handles sensors and maintains a unified entity list [genesis/engine/simulator.py:117-123]().

```mermaid
graph TB
    Simulator["Simulator genesis/engine/simulator.py"]
    
    subgraph "Solver Pool genesis/engine/solvers/"
        ToolSolver["ToolSolver"]
        RigidSolver["RigidSolver"]
        KinematicSolver["KinematicSolver"]
        MPMSolver["MPMSolver"]
        SPHSolver["SPHSolver"]
        PBDSolver["PBDSolver"]
        FEMSolver["FEMSolver"]
        SFSolver["SFSolver"]
    end
    
    Coupler["CouplerSelector genesis/engine/couplers/"]
    SensorManager["SensorManager genesis/engine/sensors/"]
    Entities["EntityList"]
    ActiveSolvers["ActiveSolversList"]
    
    Simulator --> ToolSolver
    Simulator --> RigidSolver
    Simulator --> KinematicSolver
    Simulator --> MPMSolver
    Simulator --> SPHSolver
    Simulator --> PBDSolver
    Simulator --> FEMSolver
    Simulator --> SFSolver
    
    Simulator --> Coupler
    Simulator --> SensorManager
    Simulator --> Entities
    Simulator --> ActiveSolvers
```

### Solver Activation Pattern

- All available solvers are instantiated unconditionally during simulator construction [genesis/engine/simulator.py:78-99]().
- During `Simulator.build()`, solvers with no entities are excluded from active processing [genesis/engine/simulator.py]().
- This design enables a uniform API while keeping inactive solvers lightweight.

For details, see [Multi-Solver Architecture](#2.4) and [Simulation Loop and State Management](#2.3).

Sources: [genesis/engine/simulator.py:42-124]()

---

## Entity System Integration

Entities are the fundamental objects in Genesis representing physical actors within the simulation. They mediate communication between the user-friendly API and the underlying physics solvers.

```mermaid
graph TB
    BaseEntity["Entity genesis/engine/entities/base_entity.py"]
    
    RigidEntity["RigidEntity"]
    FEMEntity["FEMEntity"]
    MPMEntity["MPMEntity"]
    SPHEntity["SPHEntity"]
    PBDEntity["PBDEntity"]
    
    DroneEntity["DroneEntity"]
    HybridEntity["HybridEntity genesis/engine/entities/hybrid_entity.py"]
    
    BaseEntity --> RigidEntity
    BaseEntity --> FEMEntity
    BaseEntity --> MPMEntity
    BaseEntity --> SPHEntity
    BaseEntity --> PBDEntity
    
    RigidEntity --> DroneEntity
    BaseEntity --> HybridEntity
```

Sources: [genesis/engine/simulator.py:125-158]()

---

## Visualization Pipeline Integration

Genesis manages visualization independently from simulation, accommodating interactive viewers, offscreen cameras, and multiple rendering backends [genesis/vis/visualizer.py]().

```mermaid
graph TB
    Visualizer["Visualizer genesis/vis/visualizer.py"]
    RasterizerContext["RasterizerContext"]
    Viewer["Viewer"]
    Cameras["CamerasList"]
    Rasterizer["RasterizerBackend"]
    RayTracer["RayTracerBackend"]
    BatchRenderer["BatchRendererBackend"]
    
    Visualizer --> RasterizerContext
    Visualizer --> Viewer
    Visualizer --> Cameras
    
    RasterizerContext --> Rasterizer
    RasterizerContext --> RayTracer
    RasterizerContext --> BatchRenderer
    
    Viewer --> Rasterizer
    Cameras --> Rasterizer
    Cameras --> RayTracer
    Cameras --> BatchRenderer
```

Sources: [genesis/engine/scene.py:103-123]()

---

## Configuration System Flow

Genesis employs a structured hierarchical options system that ensures coherent configuration propagation from global simulation parameters down to solver-specific options [genesis/engine/scene.py:89-168]().

```mermaid
graph TB
    SceneInit["Scene.__init__() genesis/engine/scene.py"]
    SimOptions["SimOptions genesis/options/"]
    CouplerOptions["BaseCouplerOptions"]
    SolverOptions["RigidOptions / FEMOptions"]
    VisOptions["VisOptions"]
    ViewerOptions["ViewerOptions"]
    Merge["Options Merging & Propagation"]
    Components["Component Instantiation"]
    
    SceneInit --> SimOptions
    SceneInit --> CouplerOptions
    SceneInit --> SolverOptions
    SceneInit --> VisOptions
    SceneInit --> ViewerOptions
    
    SimOptions --> Merge
    SolverOptions --> Merge
    
    Merge --> Components
    CouplerOptions --> Components
    VisOptions --> Components
    ViewerOptions --> Components
```

For details, see [Configuration System](#2.5) and [System Initialization](#2.1).

Sources: [genesis/engine/scene.py:89-168]()

---

## Lifecycle Phases

Genesis enforces a strict lifecycle for consistency and efficiency, utilizing decorators like `@gs.assert_built` and `@gs.assert_unbuilt` [genesis/engine/scene.py:136]() to validate execution state.

```mermaid
stateDiagram-v2
    [*] --> Construction: SceneInit
    Construction --> Configuration: add_entity()
    Configuration --> Built: Scene.build()
    Built --> Simulation: Scene.step()
    Simulation --> Simulation: Scene.step()
    Simulation --> Reset: Scene.reset()
    Reset --> Simulation: Scene.step()
    Built --> Destroyed: Cleanup
    Simulation --> Destroyed: Cleanup
    Reset --> Destroyed: Cleanup
    Destroyed --> [*]
```

Sources: [genesis/engine/scene.py:136-138]()

---

## Key Architectural Principles

1. **Separation of Concerns**: The architecture clearly separates lifecycle management (`Scene`), physics and solver coordination (`Simulator`), rendering (`Visualizer`), and solver algorithm implementations.
2. **Lazy Solver Activation**: All solvers are instantiated initially, but only those with active entities participate in simulation steps [genesis/engine/simulator.py]().
3. **Hierarchical Configuration**: Simulation-wide options dynamically propagate into solver options with option overriding support [genesis/engine/scene.py:156-163]().
4. **Phase-Based Initialization**: Simulation phases are strictly separated to avoid runtime inconsistencies and enable low-level optimizations such as JIT compilation and GPU memory allocation.
5. **Material-Based Routing**: Entities are dispatched to solvers based on their associated material types [genesis/engine/simulator.py:138-154]() to maintain a user-friendly interface and internal modularity.

Sources: [genesis/engine/scene.py:1-200](), [genesis/engine/simulator.py:1-183]()

---

