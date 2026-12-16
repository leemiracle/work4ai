<!-- source: DeepWiki mcp.deepwiki.com · repo nicrusso7/rex-gym · page 4 Robot Model · fetched 2026-12-07 -->

# Robot Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rex_gym/envs/gym/poses_env.py](rex_gym/envs/gym/poses_env.py)
- [rex_gym/model/gait_planner.py](rex_gym/model/gait_planner.py)
- [rex_gym/model/kinematics.py](rex_gym/model/kinematics.py)
- [rex_gym/model/motor.py](rex_gym/model/motor.py)
- [rex_gym/model/rex.py](rex_gym/model/rex.py)

</details>



This page covers the **model layer** of rex-gym: the five Python modules that together simulate Rex as a physical quadruped robot inside PyBullet. It describes what each module is responsible for, how they compose inside a running environment, and where to find the detail for each component.

This page is scoped to the simulation model only. For how Gym environments use the model, see [Gym Environments](#3). For the URDF asset files themselves, see [URDF and Simulation Assets](#4.6).

---

## Overview

The model layer sits between the Gym environment layer and the PyBullet physics engine. Every `RexGymEnv` instance owns a `Rex` object, which in turn drives `MotorModel` and interacts with the loaded URDF. Locomotion environments additionally instantiate `GaitPlanner` and `Kinematics` to compute foot trajectories and joint angles. `Terrain` is managed by the base environment to generate the ground surface.

**Component map:**

| Class | File | Role |
|---|---|---|
| `Rex` | `rex_gym/model/rex.py` | Top-level robot simulator. Loads URDF, runs step/reset lifecycle, dispatches motor commands. |
| `MotorModel` | `rex_gym/model/motor.py` | DC motor physics. Converts position commands to torques via PD + back-EMF model. |
| `Kinematics` | `rex_gym/model/kinematics.py` | Closed-form 3-DOF inverse kinematics. Converts 4-leg foot positions to 12 joint angles. |
| `GaitPlanner` | `rex_gym/model/gait_planner.py` | Bezier-curve gait trajectory. Produces per-leg foot-position offsets each timestep. |
| `Terrain` | `rex_gym/model/terrain.py` | Heightfield generation. Loads random, CSV, or PNG terrain into PyBullet. |

Sources: [rex_gym/model/rex.py:1-10](), [rex_gym/model/motor.py:1-15](), [rex_gym/model/kinematics.py:1-27](), [rex_gym/model/gait_planner.py:1-21]()

---

## Composition Inside a Running Environment

**Diagram: Model Layer Ownership and Call Flow**

```mermaid
graph TD
    subgraph "RexGymEnv (rex_gym_env.py)"
        bc["BulletClient"]
        terrain["Terrain\n(model/terrain.py)"]
        rex["Rex\n(model/rex.py)"]
    end

    subgraph "Rex internals"
        motor["MotorModel\n(model/motor.py)"]
        urdf["rex.urdf\n(util/pybullet_data/assets/urdf/)"]
    end

    subgraph "Locomotion env (per-environment)"
        gait["GaitPlanner\n(model/gait_planner.py)"]
        kin["Kinematics\n(model/kinematics.py)"]
    end

    pybullet["PyBullet physics engine"]

    bc -->|"loadURDF / stepSimulation"| pybullet
    bc --> terrain
    bc --> rex
    rex --> motor
    rex --> urdf
    urdf -->|"loaded into"| pybullet
    pybullet -->|"getJointState / getBasePositionAndOrientation"| rex

    gait -->|"4x3 foot frames"| kin
    kin -->|"12 joint angles"| rex
```

Sources: [rex_gym/model/rex.py:44-154](), [rex_gym/model/gait_planner.py:96-134](), [rex_gym/model/kinematics.py:104-142]()

---

## Step Lifecycle

Every `env.step(action)` call ultimately drives the following sequence inside the model layer:

**Diagram: Per-Step Data Flow Through the Model**

```mermaid
sequenceDiagram
    participant "Gym Env" as env
    participant "GaitPlanner.loop()" as gait
    participant "Kinematics.solve()" as kin
    participant "Rex.Step()" as rex
    participant "MotorModel.convert_to_torque()" as motor
    participant "PyBullet" as pb

    env->>gait: "v, angle, w_rot, t, direction"
    gait-->>kin: "4x3 foot position frames"
    kin-->>env: "12 joint angles"
    env->>rex: "Step(motor_commands)"
    rex->>motor: "convert_to_torque(commands, q, qdot)"
    motor-->>rex: "actual_torque, observed_torque"
    rex->>pb: "setJointMotorControl2 (torque)"
    pb-->>rex: "stepSimulation"
    rex->>pb: "getJointState / getBasePositionAndOrientation"
    pb-->>rex: "ReceiveObservation()"
    rex-->>env: "GetBasePosition, GetMotorAngles, etc."
```

> **Note:** `GaitPlanner` and `Kinematics` are only used in IK-mode locomotion environments. Open-loop environments pass sinusoidal signals directly to `Rex.Step()`. The `MotorModel` path is only active when `accurate_motor_model_enabled=True`.

Sources: [rex_gym/model/rex.py:158-163](), [rex_gym/model/rex.py:568-641](), [rex_gym/model/rex.py:726-733](), [rex_gym/model/gait_planner.py:96-134](), [rex_gym/model/kinematics.py:104-142]()

---

## Component Summaries

### Rex (`rex_gym/model/rex.py`)

The `Rex` class is the root of the model layer. It is constructed by `RexGymEnv` and holds every simulation handle needed to control and observe the physical robot body.

Key responsibilities:
- Loads the correct URDF variant via `mark` parameter and `mark_constants.MARK_DETAILS` [rex_gym/model/rex.py:103-108]()
- Builds internal joint/link ID tables: `_BuildJointNameToIdDict`, `_BuildUrdfIds`, `_BuildMotorIdList` [rex_gym/model/rex.py:197-241]()
- Drives PyBullet at each step: `Step()` → `ApplyAction()` → `stepSimulation()` → `ReceiveObservation()` [rex_gym/model/rex.py:158-163]()
- Maintains a 100-entry observation history deque for latency simulation [rex_gym/model/rex.py:122]()
- Tracks overheat counters per motor when `motor_overheat_protection=True` [rex_gym/model/rex.py:601-608]()

See [Rex Simulation Model](#4.1) for full detail.

---

### MotorModel (`rex_gym/model/motor.py`)

`MotorModel` models a DC servo as a current-driven actuator. It is instantiated inside `Rex` only when `accurate_motor_model_enabled=True`.

Key parameters:

| Parameter | Value | Meaning |
|---|---|---|
| `MOTOR_VOLTAGE` | 32.0 V | Supply voltage |
| `MOTOR_RESISTANCE` | 0.186 Ω | Winding resistance |
| `MOTOR_TORQUE_CONSTANT` | 0.0954 | N·m/A |
| `VOLTAGE_CLIPPING` | 50 V | Diode clamp on controller |
| `OBSERVED_TORQUE_LIMIT` | 5.7 N·m | Sensor saturation |

The central method is `convert_to_torque()` [rex_gym/model/motor.py:76-114](), which:
1. Computes a PWM signal from position error via PD control (or passes through a raw PWM in torque-control mode).
2. Clips PWM to `[-1, 1]`.
3. Converts to torque via `_convert_to_torque_from_pwm()`, accounting for back-EMF, viscous damping, and a current→torque lookup table.

See [Motor Model](#4.2) for full detail.

---

### Kinematics (`rex_gym/model/kinematics.py`)

`Kinematics` provides the geometric model of the robot body and a closed-form 3-DOF IK solver for each leg.

Physical constants stored at construction [rex_gym/model/kinematics.py:6-13]():

| Attribute | Value (m) | Meaning |
|---|---|---|
| `_l` | 0.23 | Body length |
| `_w` | 0.075 | Body width |
| `_hip` | 0.055 | Hip link length |
| `_leg` | 0.10652 | Upper leg link length |
| `_foot` | 0.145 | Lower leg link length |
| `height` | 0.2 | Default standing height |

The `solve(orientation, position, frames)` method [rex_gym/model/kinematics.py:104-142]() takes a body orientation/position and a 4×3 matrix of target foot positions, then returns four 3-element angle arrays (shoulder, leg, foot joint) — 12 angles total.

See [Kinematics](#4.3) for full detail.

---

### GaitPlanner (`rex_gym/model/gait_planner.py`)

`GaitPlanner` generates foot trajectories that implement a trot (gallop) or walk gait. It is constructed with a `mode` string (`"walk"` or `"gallop"`) that sets the per-leg phase offsets [rex_gym/model/gait_planner.py:8-20]().

| Mode | Phase offsets (`_offset`) |
|---|---|
| `"walk"` | `[0.0, 0.5, 0.5, 0.0]` |
| `"gallop"` | `[0.0, 0.0, 0.8, 0.8]` |

The `loop(v, angle, w_rot, t, direction, frames)` method [rex_gym/model/gait_planner.py:96-134]() is called each step. It:
1. Advances an internal phase clock `_phi` based on wall time and cycle period `t`.
2. Calls `step_trajectory()` for each of the four legs, computing an (x, y, z) offset.
3. Returns a 4×3 `_frame` matrix of absolute foot positions for the current timestep.

Internally, the swing phase is a Bezier curve (`calculate_bezier_swing`) and the stance phase is a linear push (`calculate_stance`).

See [Gait Planner](#4.4) for full detail.

---

### Terrain (`rex_gym/model/terrain.py`)

`Terrain` generates the ground surface loaded into PyBullet at environment reset. It supports multiple terrain types and is owned by `RexGymEnv`.

The `ROBOT_INIT_POSITION` lookup table (referenced in `Rex.__init__` at [rex_gym/model/rex.py:149]()) maps terrain type strings to the robot's starting Z height, so Rex spawns at the correct elevation above the surface.

See [Terrain Generation](#4.5) for full detail.

---

## Diagram: Class Relationships With Code Identifiers

```mermaid
classDiagram
    class Rex {
        +mark: str
        +num_motors: int
        +quadruped: int
        +_motor_model: MotorModel
        +_observation_history: deque
        +_overheat_counter: ndarray
        +Step(action)
        +ApplyAction(motor_commands)
        +ReceiveObservation()
        +Reset(reload_urdf, default_motor_angles, reset_time)
        +GetBasePosition()
        +GetMotorAngles()
        +GetTrueBaseRollPitchYaw()
    }

    class MotorModel {
        +_kp: float
        +_kd: float
        +_voltage: float
        +_resistance: float
        +_torque_constant: float
        +_strength_ratios: list
        +convert_to_torque(motor_commands, motor_angle, motor_velocity, true_motor_velocity)
        +set_strength_ratios(ratios)
        +set_motor_gains(kp, kd)
    }

    class Kinematics {
        +_l: float
        +_w: float
        +_hip: float
        +_leg: float
        +_foot: float
        +height: float
        +solve(orientation, position, frames)
        +get_RT(orientation, position)
        +_solve_IK(coord, hip, leg, foot, right_side)
    }

    class GaitPlanner {
        +_phi: float
        +_offset: ndarray
        +step_offset: float
        +loop(v, angle, w_rot, t, direction, frames)
        +step_trajectory(phi, v, angle, w_rot, center_to_foot, direction)
        +calculate_bezier_swing(phi_sw, v, angle, direction)
        +calculate_stance(phi_st, v, angle)
    }

    class Terrain {
        +generate_terrain(env)
        +update_terrain()
    }

    Rex --> MotorModel : "owns when accurate_motor_model_enabled"
    GaitPlanner --> Kinematics : "passes frames to solve()"
    Kinematics ..> Rex : "returns 12 joint angles"
    Terrain ..> Rex : "ROBOT_INIT_POSITION sets init_position"
```

Sources: [rex_gym/model/rex.py:44-154](), [rex_gym/model/motor.py:16-50](), [rex_gym/model/kinematics.py:4-27](), [rex_gym/model/gait_planner.py:7-21]()

---

## Control Mode and Motor Model Selection

Two flags on `Rex.__init__` govern how motor commands are ultimately applied to PyBullet joints:

| Flag | Effect |
|---|---|
| `accurate_motor_model_enabled=True` | Instantiates `MotorModel`; `ApplyAction` calls `convert_to_torque()` and then `setJointMotorControl2(TORQUE_CONTROL, ...)` |
| `pd_control_enabled=True` | No `MotorModel`; `ApplyAction` computes `torque = -kp*(q-cmd) - kd*qdot` directly |
| Neither | `ApplyAction` calls `setJointMotorControl2(POSITION_CONTROL, ...)` directly |

[rex_gym/model/rex.py:595-641]()

The base environment `RexGymEnv` passes `accurate_motor_model_enabled=True` and `motor_overheat_protection=True` when constructing `Rex` for most task environments (e.g. `RexPosesEnv` [rex_gym/envs/gym/poses_env.py:89-90]()).

---

## Detailed Sub-Pages

| Page | Contents |
|---|---|
| [Rex Simulation Model](#4.1) | Constructor parameters, URDF loading, mark variants, full step/reset lifecycle, observation history, overheat protection |
| [Motor Model](#4.2) | DC motor physics, `convert_to_torque`, PD vs torque control, strength ratios |
| [Kinematics](#4.3) | Body geometry, homogeneous transforms (`get_Rx/Ry/Rz/Rxyz/RT`), closed-form IK solver, four-leg `solve()` pipeline |
| [Gait Planner](#4.4) | Bezier swing phase, stance phase, per-leg phase offsets, `loop()` output |
| [Terrain Generation](#4.5) | Heightfield sources, `FLAG_TO_FILENAME`, `ROBOT_INIT_POSITION`, `generate_terrain` / `update_terrain` |
| [URDF and Simulation Assets](#4.6) | `rex.urdf` kinematic tree, 12 revolute joints, STL meshes, `cube_small.urdf` goal marker |

---

