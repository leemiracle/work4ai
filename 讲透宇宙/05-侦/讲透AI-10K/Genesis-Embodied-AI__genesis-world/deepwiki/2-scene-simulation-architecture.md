<!-- source: DeepWiki mcp.deepwiki.com · repo Genesis-Embodied-AI/genesis-world · page 2 Scene & Simulation Architecture · fetched 2026-11-19 -->

# Scene & Simulation Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [genesis/engine/scene.py](genesis/engine/scene.py)
- [genesis/engine/simulator.py](genesis/engine/simulator.py)
- [genesis/engine/solvers/base_solver.py](genesis/engine/solvers/base_solver.py)
- [genesis/engine/states/solvers.py](genesis/engine/states/solvers.py)

</details>



This page provides a high-level overview of the Genesis simulation hierarchy. The architecture is designed around a centralized `Scene` object that orchestrates a `Simulator`, which in turn manages multiple specialized physics solvers and their interactions.

## Hierarchy Overview

The Genesis architecture follows a strictly nested structure where the `gs.Scene` serves as the entry point for all simulation, visualization, and sensor management.

### System Component Diagram
The following diagram illustrates the relationship between the high-level API and the underlying code entities.

```mermaid
graph TD
    subgraph "Natural Language Space"
        SceneObj["Scene"]
        SimOrch["Simulator Orchestrator"]
        PhysSolv["Physics Solvers"]
        Coup["Multi-Physics Coupler"]
        SensMan["Sensor Manager"]
    end

    subgraph "Code Entity Space"
        Scene["gs.Scene"]
        Simulator["gs.engine.simulator.Simulator"]
        Coupler["gs.engine.couplers.BaseCoupler"]
        Sensors["gs.engine.sensors.SensorManager"]
        
        subgraph "Solvers (gs.engine.solvers)"
            Rigid["RigidSolver"]
            Kinematic["KinematicSolver"]
            MPM["MPMSolver"]
            PBD["PBDSolver"]
            FEM["FEMSolver"]
            SPH["SPHSolver"]
            Tool["ToolSolver"]
            SF["SFSolver"]
        end
    end

    SceneObj --> Scene
    SimOrch --> Simulator
    PhysSolv --> Rigid & Kinematic & MPM & PBD & FEM & SPH & Tool & SF
    Coup --> Coupler
    SensMan --> Sensors

    Scene -- "owns" --> Simulator [genesis/engine/scene.py:171-180]()
    Simulator -- "manages" --> Rigid & Kinematic & MPM & PBD & FEM & SPH & Tool & SF [genesis/engine/simulator.py:73-93]()
    Simulator -- "uses" --> Coupler [genesis/engine/simulator.py:98-108]()
    Simulator -- "coordinates" --> Sensors [genesis/engine/simulator.py:117]()
```
**Sources:** [genesis/engine/scene.py:171-180](), [genesis/engine/simulator.py:73-93](), [genesis/engine/simulator.py:98-108](), [genesis/engine/simulator.py:117]()

---

## 1. Scene Management (`gs.Scene`)
The `gs.Scene` is the primary interface for users [genesis/engine/scene.py:142-145](). It is responsible for:
- **Initialization**: Validating and storing simulation options such as `SimOptions`, `RigidOptions`, and `MPMOptions` [genesis/engine/scene.py:147-171]().
- **Entity Management**: Adding entities via `add_entity()`, which dispatches to the appropriate solver based on the material type [genesis/engine/simulator.py:119-152]().
- **Lifecycle Control**: Executing the `build()` phase for memory allocation and JIT compilation, `step()` for physics advancement, and `reset()` for state restoration.
- **Parallelization**: Managing multiple environments (`n_envs`) through the `Quadrants` backend.

For details, see [Scene Management (gs.Scene)](#2.1).

**Sources:** [genesis/engine/scene.py:142-171](), [genesis/engine/simulator.py:119-152]()

---

## 2. Simulator & Solver Orchestration
The `Simulator` acts as the engine's heart, coordinating the execution of active solvers [genesis/engine/simulator.py:42-54](). Key responsibilities include:
- **Substepping**: Managing the relationship between the global time step (`dt`) and solver-specific `substeps` [genesis/engine/simulator.py:63-66]().
- **Coupling Pipeline**: Orchestrating the interaction between different physical regimes through specialized couplers like `IPCCoupler`, `LegacyCoupler`, or `SAPCoupler` [genesis/engine/simulator.py:98-108]().
- **State Serialization**: Managing checkpoints and state dumping across all solvers using the `BaseSolver` interface [genesis/engine/states/solvers.py:11-37]().
- **Differentiable Simulation**: Handling gradient flow if `requires_grad` is enabled in `SimOptions` [genesis/engine/simulator.py:67]().

For details, see [Simulator & Solver Orchestration](#2.2).

### Execution Pipeline Diagram
This diagram maps the simulation loop logic to the internal code execution flow.

```mermaid
sequenceDiagram
    participant S as gs.Scene
    participant SIM as Simulator
    participant C as Coupler
    participant SOL as Solvers (Rigid/MPM/etc.)

    S->>SIM: step()
    loop substeps
        SIM->>SOL: pre_coupling_substep()
        SIM->>C: couple()
        SIM->>SOL: post_coupling_substep()
    end
    SIM->>S: update_visualizer()
```
**Sources:** [genesis/engine/simulator.py:63-66](), [genesis/engine/simulator.py:98-108](), [genesis/engine/states/solvers.py:11-37]()

---

## 3. Morphs & Geometry Pipeline
Geometry in Genesis is defined via `Morph` objects [genesis/engine/scene.py:45](). Before simulation begins, the geometry pipeline processes these morphs into solver-ready data:
- **Loading**: Parsing meshes, URDFs, or MJCFs [genesis/engine/simulator.py:119-152]().
- **Processing**: Performing convex decomposition for rigid bodies or tetrahedralization for FEM using trimesh and geometry utility extensions [genesis/engine/scene.py:19-23]().
- **Coordinate Mapping**: Ensuring consistency between different asset conventions (e.g., Y-up vs Z-up).

For details, see [Morphs & Geometry Pipeline](#2.3).

**Sources:** [genesis/engine/scene.py:19-23](), [genesis/engine/scene.py:45](), [genesis/engine/simulator.py:119-152]()

---

## 4. Materials & Surfaces
Materials define the physical behavior of entities and determine which solver will handle them [genesis/engine/simulator.py:132-148]().
- **Rigid/Kinematic**: Handled by the `RigidSolver` or `KinematicSolver` [genesis/engine/simulator.py:74-75]().
- **Deformable/Particle**: Handled by `MPMSolver`, `PBDSolver`, `SPHSolver`, or `FEMSolver` [genesis/engine/simulator.py:76-79]().
- **Visuals**: `Surface` and `Texture` options define how the geometry appears in the `Visualizer` or rendering pipelines [genesis/engine/scene.py:48]().

For details, see [Materials & Surfaces](#2.4).

**Sources:** [genesis/engine/scene.py:48](), [genesis/engine/simulator.py:74-79](), [genesis/engine/simulator.py:132-148]()

---

## Core Simulation Lifecycle

| Phase | Code Entity | Description |
| :--- | :--- | :--- |
| **Initialization** | `gs.init()` | Sets the global backend (CUDA/CPU/Metal) and precision. |
| **Construction** | `gs.Scene()` | Configures options and initializes the `Simulator` [genesis/engine/scene.py:142-171](). |
| **Addition** | `scene.add_entity()` | Creates `Entity` objects and registers them with specific solvers [genesis/engine/simulator.py:119-152](). |
| **Compilation** | `scene.build()` | Triggers `Quadrants` JIT compilation and memory allocation [genesis/engine/simulator.py:158-162](). |
| **Execution** | `scene.step()` | Advances the physics state by `dt`. |
| **Reset** | `scene.reset()` | Restores solvers to their initial state using cached checkpoints. |

**Sources:** [genesis/engine/scene.py:142-171](), [genesis/engine/simulator.py:119-162]()

---

