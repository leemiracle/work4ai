<!-- source: DeepWiki mcp.deepwiki.com · repo learnsyslab/gym-pybullet-drones · page 3 Flight Control · fetched 2026-12-07 -->

# Flight Control

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gym_pybullet_drones/control/BaseControl.py](gym_pybullet_drones/control/BaseControl.py)
- [gym_pybullet_drones/control/__init__.py](gym_pybullet_drones/control/__init__.py)

</details>



The flight control subsystem provides the logic necessary to translate high-level setpoints (position, velocity, orientation) into low-level actuator commands (motor RPMs). It is designed to be modular, allowing users to swap between classical PID controllers, geometric controllers, and adaptive control schemes.

## BaseControl Architecture

All controllers in the repository inherit from the `BaseControl` abstract class [gym_pybullet_drones/control/BaseControl.py:8-14](). This base class handles the extraction of physical parameters from URDF files, such as mass, gravity, and thrust/torque coefficients ($k_f, k_m$) [gym_pybullet_drones/control/BaseControl.py:32-40]().

### Integration with Simulation
Controllers typically interface with the simulation via the `computeControlFromState` method [gym_pybullet_drones/control/BaseControl.py:55-93](). This method accepts the standard 20-element state vector returned by the environment and maps it to the internal `computeControl` implementation by unpacking the state into position, quaternion, velocity, and angular velocity [gym_pybullet_drones/control/BaseControl.py:84-93]().

### Control Loop Diagram
The following diagram illustrates how the `BaseControl` interface bridges the environment state to specific controller implementations.

**Controller Inheritance and Data Flow**
```mermaid
graph TD
    subgraph "Environment Space"
        Env["BaseAviary.step()"] -- "obs['state'] (20,)" --> State["State Vector"]
    end

    subgraph "Code Entity: BaseControl"
        State --> BCFS["computeControlFromState()"]
        BCFS -- "Unpack State" --> CC["computeControl() <br/> (Abstract Interface)"]
    end

    subgraph "Implementation Space"
        CC --> DSL["DSLPIDControl"]
        CC --> CTBR["CTBRControl"]
        CC --> MRAC["MRAC"]
    end

    DSL -- "Return" --> RPM["Motor RPMs"]
    CTBR -- "Return" --> RPM
    MRAC -- "Return" --> RPM

    RPM --> Env
```
**Sources:** [gym_pybullet_drones/control/BaseControl.py:8-134](), [gym_pybullet_drones/control/BaseControl.py:55-93]()

---

## Controller Implementations

### DSLPIDControl: Nested PID Control
The `DSLPIDControl` is the default controller for Crazyflie models (`CF2X`, `CF2P`). It implements a nested loop architecture that uses a rotation matrix error approach for attitude control. It includes a mixer to convert thrust and torques into motor RPMs using model-specific constants like `KF` and `KM` [gym_pybullet_drones/control/BaseControl.py:37-40]().

For details, see [DSLPIDControl: Nested PID Controller](#3.1).

### CTBRControl: Geometric Controller for SITL
The `CTBRControl` (Constant Thrust Body Rate) is primarily used in Software-In-The-Loop (SITL) scenarios involving the `BetaAviary`. It focuses on generating body rates and thrust commands that can be mapped to RC channels for external firmware consumption.

For details, see [CTBRControl: Geometric Controller for SITL](#3.2).

### MRAC: Model Reference Adaptive Controller
The `MRAC` implementation provides an adaptive control strategy that adjusts its gains online to match a reference model's behavior. It utilizes Lyapunov-based adaptive gain update laws to handle model uncertainties.

For details, see [MRAC: Model Reference Adaptive Controller](#3.3).

---

## Summary of Controller Features

| Feature | DSLPIDControl | CTBRControl | MRAC |
| :--- | :--- | :--- | :--- |
| **Primary Target** | CF2X / CF2P | Betaflight SITL | Adaptive Research |
| **Output Type** | RPM | Body Rates / Thrust | RPM |
| **Gains** | Fixed PID | PD | Adaptive (Lyapunov-based) |
| **Interface** | `computeControl` | `computeControl` | `computeControl` |

**Control System Mapping**
```mermaid
graph LR
    subgraph "Natural Language Space"
        Target["Target Setpoint"]
        Physics["Drone Dynamics"]
        ControlLogic["Control Algorithm"]
    end

    subgraph "Code Entity Space"
        Target --> SP["target_pos / target_rpy"]
        Physics --> URDF["_getURDFParameter()"]
        ControlLogic --> CC["computeControl()"]
        
        URDF -- "kf / km / m" --> BC["BaseControl.__init__"]
        SP & BC --> CC
    end
```
**Sources:** [gym_pybullet_drones/control/BaseControl.py:18-41](), [gym_pybullet_drones/control/BaseControl.py:97-134](), [gym_pybullet_drones/control/BaseControl.py:171-188]()

---

