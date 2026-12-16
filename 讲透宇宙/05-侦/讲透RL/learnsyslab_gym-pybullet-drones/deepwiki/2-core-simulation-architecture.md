<!-- source: DeepWiki mcp.deepwiki.com · repo learnsyslab/gym-pybullet-drones · page 2 Core Simulation Architecture · fetched 2026-12-07 -->

# Core Simulation Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gym_pybullet_drones/__init__.py](gym_pybullet_drones/__init__.py)
- [gym_pybullet_drones/envs/BaseAviary.py](gym_pybullet_drones/envs/BaseAviary.py)
- [gym_pybullet_drones/envs/__init__.py](gym_pybullet_drones/envs/__init__.py)

</details>



The core simulation architecture of `gym-pybullet-drones` is built upon a hierarchical wrapping of the **PyBullet** physics engine within the **Gymnasium** interface. It provides a multi-drone environment where physics updates, aerodynamic models, and control loops are synchronized to facilitate both classical control research and Reinforcement Learning (RL).

### Simulation Hierarchy

The architecture is organized into three primary layers: the physics wrapper, the control/task interface, and the specialized firmware integration.

| Layer | Primary Class | Purpose |
| :--- | :--- | :--- |
| **Physics Wrapper** | `BaseAviary` | Handles PyBullet connection, URDF loading, and low-level physics stepping. |
| **Control Interface** | `CtrlAviary` | Provides a standard interface for multi-drone control using raw RPMs. |
| **RL Layer** | `BaseRLAviary` | Adapts the simulation for RL with specific observation and action spaces. |
| **SITL Layer** | `BetaAviary` / `CFAviary` | Integrates external flight controller firmware (Betaflight/Crazyflie). |

### Class Inheritance and Relationships

The following diagram illustrates how the core classes relate to each other and how they map to the underlying PyBullet engine.

**Aviary Class Hierarchy and Engine Mapping**
```mermaid
classDiagram
    class Gymnasium_Env["gymnasium.Env"] {
        <<interface>>
    }
    class BaseAviary["BaseAviary"] {
        -int CLIENT
        -int NUM_DRONES
        -Physics PHYSICS
        +_parseURDFParameters()
        +_updateAndStoreDroneState()
    }
    class CtrlAviary["CtrlAviary"] {
        +_actionSpace()
        +_observationSpace()
    }
    class BaseRLAviary["BaseRLAviary"] {
        -ActionType ACTION_TYPE
        -ObservationType OBS_TYPE
    }
    
    Gymnasium_Env <|-- BaseAviary : [gym_pybullet_drones/envs/BaseAviary.py:18]()
    BaseAviary <|-- CtrlAviary : [gym_pybullet_drones/envs/CtrlAviary.py:7]()
    BaseAviary <|-- BaseRLAviary
    
    BaseAviary --> PyBullet : "p.connect() / p.stepSimulation()"
    BaseAviary --> URDF : "self._parseURDFParameters()"
```
**Sources:** [gym_pybullet_drones/envs/BaseAviary.py:18-113](), [gym_pybullet_drones/envs/CtrlAviary.py:7-70]()

---

### Physics Step Lifecycle

The simulation operates on two distinct frequencies: the **PyBullet frequency** (`pyb_freq`) and the **Control frequency** (`ctrl_freq`). This allows the physics engine to run at a higher resolution than the controller, improving numerical stability [gym_pybullet_drones/envs/BaseAviary.py:77-83]().

1.  **Action Pre-processing**: The environment receives an action (e.g., RPMs or high-level commands) and converts it into motor speeds.
2.  **Physics Sub-stepping**: For every control step, the environment performs `PYB_STEPS_PER_CTRL` iterations of the physics engine [gym_pybullet_drones/envs/BaseAviary.py:79-81]().
3.  **Aerodynamics**: During each sub-step, if specific physics modes are enabled (e.g., `Physics.PYB_DW` for downwash), custom forces are applied to the PyBullet bodies.
4.  **State Update**: The state vector (XYZ, Quaternion, RPY, Velocity, Angular Velocity, and RPMs) is updated and returned as an observation.

**Step Execution Flow**
```mermaid
sequenceDiagram
    participant U as "User/Agent"
    participant E as "BaseAviary::step()"
    participant P as "PyBullet::stepSimulation()"

    U->>E: step(action)
    E->>E: _preprocessAction(action)
    loop "PYB_STEPS_PER_CTRL"
        E->>E: _applyForces()
        E->>P: p.stepSimulation()
    end
    E->>E: _computeObs()
    E->>E: _computeReward()
    E-->>U: obs, reward, terminated, truncated, info
```
**Sources:** [gym_pybullet_drones/envs/BaseAviary.py:73-83](), [gym_pybullet_drones/envs/BaseAviary.py:189-218]()

---

### Key Components

#### BaseAviary: Physics Engine Wrapper
`BaseAviary` is the foundational class that abstracts the PyBullet engine. It handles the initialization of the simulation client, the loading of drone URDFs, and the management of multi-drone states [gym_pybullet_drones/envs/BaseAviary.py:25-147]().
For details, see [BaseAviary: Physics Engine Wrapper](#2.1).

#### RL Environment Layer
Building on `BaseAviary`, the RL layer introduces `BaseRLAviary` to handle the complexities of Reinforcement Learning, such as normalizing action spaces (RPM, PID, or Velocity) and defining observation types (Kinematic or Vision-based).
For details, see [RL Environment Layer: BaseRLAviary and Task Environments](#2.2).

#### Drone Models and Assets
The simulation supports various drone configurations (CF2X, CF2P, RACE) defined via URDF files. These files contain not only the visual and collision meshes but also custom `<properties>` tags for aerodynamic coefficients [gym_pybullet_drones/envs/BaseAviary.py:94-113]().
For details, see [Drone Models and URDF Assets](#2.3).

#### Multi-Drone Support
The architecture is natively multi-agent. The `NUM_DRONES` parameter determines the shape of observation and action buffers, allowing for the simulation of swarms and the calculation of adjacency matrices for local communication [gym_pybullet_drones/envs/BaseAviary.py:47-50](). Concrete environments like `MultiHoverAviary` leverage this for multi-agent tasks [gym_pybullet_drones/envs/MultiHoverAviary.py:12-25]().

**Sources:** [gym_pybullet_drones/envs/BaseAviary.py:25-72](), [gym_pybullet_drones/envs/MultiHoverAviary.py:12-25](), [gym_pybullet_drones/__init__.py:3-21]()

---

