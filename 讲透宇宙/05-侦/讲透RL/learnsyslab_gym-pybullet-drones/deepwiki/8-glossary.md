<!-- source: DeepWiki mcp.deepwiki.com · repo learnsyslab/gym-pybullet-drones · page 8 Glossary · fetched 2026-12-07 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [gym_pybullet_drones/assets/clone_bfs.sh](gym_pybullet_drones/assets/clone_bfs.sh)
- [gym_pybullet_drones/assets/racer.urdf](gym_pybullet_drones/assets/racer.urdf)
- [gym_pybullet_drones/control/DSLPIDControl.py](gym_pybullet_drones/control/DSLPIDControl.py)
- [gym_pybullet_drones/envs/BaseAviary.py](gym_pybullet_drones/envs/BaseAviary.py)
- [gym_pybullet_drones/envs/HoverAviary.py](gym_pybullet_drones/envs/HoverAviary.py)
- [gym_pybullet_drones/utils/enums.py](gym_pybullet_drones/utils/enums.py)

</details>



This page provides a comprehensive reference for terms, class names, and technical concepts used throughout the `gym-pybullet-drones` repository.

## Core Simulation Entities

### Aviary
The top-level simulation environment class. It encapsulates the PyBullet physics client, drone models, and world objects. It inherits from `gymnasium.Env` [gym_pybullet_drones/envs/BaseAviary.py:18-19]().

*   **BaseAviary**: The fundamental class handling PyBullet initialization, URDF parsing, and the simulation step loop [gym_pybullet_drones/envs/BaseAviary.py:18-40](). It manages parameters like `M` (mass), `L` (arm length), and inertia `J` [gym_pybullet_drones/envs/BaseAviary.py:97-100]().
*   **BaseRLAviary**: A specialized subclass for Reinforcement Learning that introduces action buffers and configurable observation/action spaces [gym_pybullet_drones/envs/BaseRLAviary.py:11-29]().
*   **HoverAviary**: A concrete implementation of `BaseRLAviary` for a single-agent hover task at a target position [gym_pybullet_drones/envs/HoverAviary.py:6-7]().

### Drone Models
The physical configuration of the quadcopters, defined in the `DroneModel` enum [gym_pybullet_drones/utils/enums.py:3-9]().
*   **CF2X**: Bitcraze Crazyflie 2.0 in "X" configuration [gym_pybullet_drones/utils/enums.py:6]().
*   **CF2P**: Bitcraze Crazyflie 2.0 in "+" configuration [gym_pybullet_drones/utils/enums.py:7]().
*   **RACE**: A larger "Racer" drone model [gym_pybullet_drones/utils/enums.py:8](). Its properties are defined in `racer.urdf` [gym_pybullet_drones/assets/racer.urdf:3-5]().

### Physics Modes
Implementations of different aerodynamic and physics behaviors defined in the `Physics` enum [gym_pybullet_drones/utils/enums.py:13-21]().
*   **PYB**: Standard PyBullet rigid body physics [gym_pybullet_drones/utils/enums.py:16]().
*   **DYN**: Explicit dynamics integration (non-PyBullet) [gym_pybullet_drones/utils/enums.py:17]().
*   **PYB_GND**: PyBullet with Ground Effect modeling [gym_pybullet_drones/utils/enums.py:18]().
*   **PYB_DRAG**: PyBullet with drag modeling [gym_pybullet_drones/utils/enums.py:19]().
*   **PYB_DW**: PyBullet with Downwash modeling for multi-drone interactions [gym_pybullet_drones/utils/enums.py:20]().

### Relationship Diagram: Aviary Hierarchy
The following diagram maps the natural language concept of "The Simulation Environment" to specific code entities and their inheritance.

Title: Aviary Class Hierarchy and Components
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Simulation World"]
        B["Physics Rules"]
        C["RL Task"]
    end

    subgraph "Code Entity Space"
        direction LR
        BaseAviary["BaseAviary (envs/BaseAviary.py)"]
        BaseRLAviary["BaseRLAviary (envs/BaseRLAviary.py)"]
        HoverAviary["HoverAviary (envs/HoverAviary.py)"]
        PhysicsEnum["Physics Enum (utils/enums.py)"]
        
        BaseAviary -->|Inherits| BaseRLAviary
        BaseRLAviary -->|Inherits| HoverAviary
        BaseAviary -->|Uses| PhysicsEnum
    end

    A --- BaseAviary
    B --- PhysicsEnum
    C --- HoverAviary
```
Sources: [gym_pybullet_drones/envs/BaseAviary.py:18-19](), [gym_pybullet_drones/envs/BaseRLAviary.py:11-12](), [gym_pybullet_drones/envs/HoverAviary.py:6-7](), [gym_pybullet_drones/utils/enums.py:13-21]().

---

## Control Subsystem Terms

### ActionType
Defines how the environment interprets the input `action` in `step()`. Defined in `ActionType` enum [gym_pybullet_drones/utils/enums.py:35-41]().
*   **RPM**: Direct motor speed control (4 values per drone) [gym_pybullet_drones/utils/enums.py:37]().
*   **PID**: Target position (X, Y, Z) converted to RPMs via internal `DSLPIDControl` [gym_pybullet_drones/utils/enums.py:38]().
*   **VEL**: Target velocity (Vx, Vy, Vz) [gym_pybullet_drones/utils/enums.py:39]().
*   **ONE_D_RPM**: Single RPM value applied to all 4 motors [gym_pybullet_drones/utils/enums.py:40]().

### Controllers
*   **DSLPIDControl**: A nested-loop PID controller implementing position and attitude control, based on work from UTIAS' DSL [gym_pybullet_drones/control/DSLPIDControl.py:9-20]().
*   **BaseControl**: The abstract base class for all controllers, requiring an implementation of `computeControl()` and `reset()` [gym_pybullet_drones/control/BaseControl.py:7-15]().

### Mixer Matrix
A matrix used to map desired thrust and torques (roll, pitch, yaw) to the 4 individual motor RPMs/PWMs. Implementation varies by drone model configuration (X vs +) [gym_pybullet_drones/control/DSLPIDControl.py:52-65]().

### Control Loop Data Flow
The following diagram illustrates how a target state is processed through the control stack into motor commands.

Title: Control Signal Flow
```mermaid
graph LR
    subgraph "Input"
        Target["Target (Pos/Vel)"]
    end

    subgraph "Controller Logic (DSLPIDControl.py)"
        PosCtrl["_dslPIDPositionControl()"]
        AttCtrl["_dslPIDAttitudeControl()"]
        Mixer["MIXER_MATRIX Application"]
    end

    subgraph "Actuation"
        RPM["Motor RPMs"]
    end

    Target --> PosCtrl
    PosCtrl -->|Desired RPY| AttCtrl
    AttCtrl -->|Thrust + Torques| Mixer
    Mixer --> RPM
```
Sources: [gym_pybullet_drones/control/DSLPIDControl.py:137-151](), [gym_pybullet_drones/control/DSLPIDControl.py:52-65]().

---

## SITL (Software-In-The-Loop) Concepts

### Betaflight SITL
Running the actual Betaflight firmware as a Linux executable that communicates with the simulation via UDP sockets.
*   **clone_bfs.sh**: A bash script to clone, patch, and build multiple Betaflight SITL instances with unique UDP ports [gym_pybullet_drones/assets/clone_bfs.sh:3-12]().
*   **UDP Ports**: SITL uses four primary ports: `PORT_PWM_RAW` (90x1), `PORT_PWM` (90x2), `PORT_STATE` (90x3), and `PORT_RC` (90x4) [gym_pybullet_drones/assets/clone_bfs.sh:53-61]().

---

## Technical Definitions Table

| Term | Definition | Source File |
| :--- | :--- | :--- |
| **KF** | Thrust coefficient: converts $RPM^2$ to Newtons. | [gym_pybullet_drones/envs/BaseAviary.py:102]() |
| **KM** | Torque coefficient: converts $RPM^2$ to $N \cdot m$. | [gym_pybullet_drones/envs/BaseAviary.py:103]() |
| **PWM2RPM** | Scale and constant to convert 16-bit PWM (0-65535) to RPM. | [gym_pybullet_drones/control/DSLPIDControl.py:48-49]() |
| **GND_EFF_COEFF** | Coefficient for the ground effect model. | [gym_pybullet_drones/envs/BaseAviary.py:108]() |
| **DW_COEFF** | Coefficients (1, 2, 3) for the downwash model. | [gym_pybullet_drones/envs/BaseAviary.py:111-113]() |
| **pyb_freq** | Frequency (Hz) of the PyBullet physics engine updates. | [gym_pybullet_drones/envs/BaseAviary.py:32]() |
| **ctrl_freq** | Frequency (Hz) of the environment `step()` and control logic. | [gym_pybullet_drones/envs/BaseAviary.py:33]() |
| **ObservationType** | Enum defining if the agent sees Kinematics (KIN) or Vision (RGB/DEP). | [gym_pybullet_drones/utils/enums.py:45-50]() |

Sources: [gym_pybullet_drones/envs/BaseAviary.py:32-113](), [gym_pybullet_drones/control/DSLPIDControl.py:48-49](), [gym_pybullet_drones/utils/enums.py:45-50]().