<!-- source: DeepWiki mcp.deepwiki.com · repo mujocolab/mjlab · extra page Actuator API · fetched 2026-12-07 -->

# Actuator API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/actuators.rst](docs/source/actuators.rst)
- [docs/source/api/actuator.rst](docs/source/api/actuator.rst)
- [docs/source/migration_isaac_lab.rst](docs/source/migration_isaac_lab.rst)
- [src/mjlab/actuator/__init__.py](src/mjlab/actuator/__init__.py)
- [src/mjlab/actuator/actuator.py](src/mjlab/actuator/actuator.py)
- [src/mjlab/actuator/builtin_actuator.py](src/mjlab/actuator/builtin_actuator.py)
- [src/mjlab/actuator/builtin_group.py](src/mjlab/actuator/builtin_group.py)
- [src/mjlab/actuator/dc_actuator.py](src/mjlab/actuator/dc_actuator.py)
- [src/mjlab/actuator/fused_group.py](src/mjlab/actuator/fused_group.py)
- [src/mjlab/actuator/learned_actuator.py](src/mjlab/actuator/learned_actuator.py)
- [src/mjlab/actuator/pd_actuator.py](src/mjlab/actuator/pd_actuator.py)
- [src/mjlab/actuator/xml_actuator.py](src/mjlab/actuator/xml_actuator.py)
- [src/mjlab/envs/mdp/dr/actuator.py](src/mjlab/envs/mdp/dr/actuator.py)
- [src/mjlab/rl/exporter_utils.py](src/mjlab/rl/exporter_utils.py)
- [tests/test_actuator_builtin_group.py](tests/test_actuator_builtin_group.py)
- [tests/test_builtin_dcmotor_actuator.py](tests/test_builtin_dcmotor_actuator.py)
- [tests/test_builtin_group.py](tests/test_builtin_group.py)
- [tests/test_builtin_pd_actuator.py](tests/test_builtin_pd_actuator.py)
- [tests/test_encoder_bias.py](tests/test_encoder_bias.py)
- [tests/test_fused_group.py](tests/test_fused_group.py)
- [tests/test_learned_actuator.py](tests/test_learned_actuator.py)
- [tests/test_rl_exporter.py](tests/test_rl_exporter.py)
- [tests/test_xml_actuator.py](tests/test_xml_actuator.py)

</details>



This page provides complete API reference documentation for the actuator system in mjlab. For conceptual overview and usage patterns, see [Actuator System](#3.4). For practical examples of configuring actuators in tasks, see [Creating Custom Tasks](#4.3).

The actuator API defines interfaces for converting high-level control commands (position, velocity, effort targets) into low-level control signals for MuJoCo simulation. The system supports custom actuator models (PD, DC motor, learned MLP), wrappers around MuJoCo's built-in actuators, and optimized batch processing for native types.

---

## Core Types and Base Classes

### TransmissionType

An enum defining how actuators transmit force to the simulation.

[src/mjlab/actuator/actuator.py:26-31]()

| Value | Description |
|-------|-------------|
| `JOINT` | Actuator acts directly on joints (most common) |
| `TENDON` | Actuator acts through tendons |
| `SITE` | Actuator applies force at sites |

**Sources:** [src/mjlab/actuator/actuator.py:26-31]()

---

### ActuatorCfg

Abstract base configuration class for all actuators.

[src/mjlab/actuator/actuator.py:34-129]()

#### Configuration Fields

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `target_names_expr` | `tuple[str, ...]` | Required | Target names or regex patterns to match joints/tendons/sites |
| `transmission_type` | `TransmissionType` | `JOINT` | How actuator transmits force |
| `armature` | `float \| None` | `None` | Reflected rotor inertia (None preserves XML) |
| `frictionloss` | `float \| None` | `None` | Dry friction force limit (None preserves XML) |
| `viscous_damping` | `float \| None` | `None` | Passive viscous damping coefficient |
| `delay_min_lag` | `int` | `0` | Minimum command delay in physics steps |
| `delay_max_lag` | `int` | `0` | Maximum command delay in physics steps |

#### Abstract Method

| Method | Returns | Description |
|--------|---------|-------------|
| `build(entity, target_ids, target_names)` | `Actuator` | Instantiate actuator for given targets |

**Notes:**
- `armature`, `frictionloss`, and `viscous_damping` are not supported for `SITE` transmission [src/mjlab/actuator/actuator.py:96-105]().
- Delay parameters model communication and bus latency between policy and motor [src/mjlab/actuator/actuator.py:67-74]().

**Sources:** [src/mjlab/actuator/actuator.py:34-129]()

---

### ActuatorCmd

Data structure containing command targets and current state for actuator computation.

[src/mjlab/actuator/actuator.py:132-149]()

#### Fields

All fields are tensors with shape `(num_envs, num_targets)`.

| Field | Type | Description |
|-------|------|-------------|
| `position_target` | `torch.Tensor` | Desired positions (joint angles, tendon lengths, or site positions) |
| `velocity_target` | `torch.Tensor` | Desired velocities |
| `effort_target` | `torch.Tensor` | Feedforward effort (torques or forces) |
| `pos` | `torch.Tensor` | Current positions |
| `vel` | `torch.Tensor` | Current velocities |

**Sources:** [src/mjlab/actuator/actuator.py:132-149]()

---

### Actuator

Abstract base class for all actuator implementations.

[src/mjlab/actuator/actuator.py:180-264]()

#### Properties

| Property | Type | Description |
|----------|------|-------------|
| `target_ids` | `torch.Tensor` | Local indices of controlled targets [src/mjlab/actuator/actuator.py:202-206]() |
| `target_names` | `list[str]` | Names of controlled targets [src/mjlab/actuator/actuator.py:208-211]() |
| `transmission_type` | `TransmissionType` | Transmission type [src/mjlab/actuator/actuator.py:213-216]() |
| `ctrl_ids` | `torch.Tensor` | Local indices of control inputs within the entity [src/mjlab/actuator/actuator.py:218-222]() |
| `global_ctrl_ids` | `torch.Tensor` | Global indices of control inputs in MuJoCo model [src/mjlab/actuator/actuator.py:224-228]() |
| `command_field` | `CommandField` | Primary command field (position, velocity, effort) [src/mjlab/actuator/actuator.py:193-200]() |

#### Standard Methods

| Method | Parameters | Description |
|--------|------------|-------------|
| `edit_spec` | `spec: MjSpec, target_names: list[str]` | Add actuators to MjSpec [src/mjlab/actuator/actuator.py:233-235]() |
| `initialize` | `mj_model, model, data, device` | Initialize after compilation [src/mjlab/actuator/actuator.py:237-251]() |
| `compute` | `cmd: ActuatorCmd` | Compute control signals from command [src/mjlab/actuator/actuator.py:261-264]() |
| `reset` | `env_ids` | Reset actuator state (e.g. delay buffers) [src/mjlab/actuator/actuator.py:253-259]() |

**Sources:** [src/mjlab/actuator/actuator.py:180-264]()

---

## Actuator Type Hierarchy

Actuator Logic to Code Entity Space:
```mermaid
classDiagram
    class ActuatorCfg {
        <<abstract>>
        +target_names_expr: tuple[str]
        +transmission_type: TransmissionType
        +delay_max_lag: int
        +build() Actuator
    }
    
    class Actuator {
        <<abstract>>
        +target_ids: Tensor
        +ctrl_ids: Tensor
        +edit_spec(spec, target_names)
        +compute(cmd) Tensor
    }
    
    class IdealPdActuatorCfg {
        +stiffness: float
        +damping: float
        +effort_limit: float
    }
    
    class IdealPdActuator {
        +stiffness: Tensor
        +damping: Tensor
        +set_gains(env_ids, kp, kd)
    }
    
    class DcMotorActuatorCfg {
        +saturation_effort: float
        +velocity_limit: float
    }
    
    class DcMotorActuator {
        +saturation_effort: Tensor
        +velocity_limit_motor: Tensor
    }

    class LearnedMlpActuatorCfg {
        +network_file: str
        +history_length: int
    }

    class LearnedMlpActuator {
        +network: ScriptModule
        +history_buffers: CircularBuffer
    }
    
    class BuiltinPositionActuatorCfg {
        +stiffness: float
        +damping: float
    }
    
    class XmlActuatorCfg {
        +command_field: CommandField
    }
    
    ActuatorCfg <|-- IdealPdActuatorCfg
    IdealPdActuatorCfg <|-- DcMotorActuatorCfg
    DcMotorActuatorCfg <|-- LearnedMlpActuatorCfg
    
    ActuatorCfg <|-- BuiltinPositionActuatorCfg
    ActuatorCfg <|-- XmlActuatorCfg
    
    Actuator <|-- IdealPdActuator
    IdealPdActuator <|-- DcMotorActuator
    DcMotorActuator <|-- LearnedMlpActuator
```

**Sources:** [src/mjlab/actuator/actuator.py:180-264](), [src/mjlab/actuator/pd_actuator.py:36-151](), [src/mjlab/actuator/dc_actuator.py:54-190](), [src/mjlab/actuator/learned_actuator.py:70-209](), [src/mjlab/actuator/builtin_actuator.py:36-280]()

---

## Custom Actuator Implementations

### IdealPdActuator

Ideal PD control actuator implementation. It uses a shared `pd_torque` function to calculate control signals.

[src/mjlab/actuator/pd_actuator.py:52-164]()

#### Control Law
```python
torque = stiffness * (cmd.position_target - cmd.pos) + damping * (cmd.velocity_target - cmd.vel) + cmd.effort_target
output = torch.clamp(torque, -force_limit, force_limit)
```
[src/mjlab/actuator/pd_actuator.py:21-32](), [src/mjlab/actuator/pd_actuator.py:65-68]()

#### Key Methods
- `set_gains(env_ids, kp, kd)`: Update PD gains per environment [src/mjlab/actuator/pd_actuator.py:124-149]().
- `set_effort_limit(env_ids, effort_limit)`: Update force limits per environment [src/mjlab/actuator/pd_actuator.py:150-164]().

**Sources:** [src/mjlab/actuator/pd_actuator.py:21-164]()

---

### DcMotorActuator

DC motor actuator with velocity-based torque saturation.

[src/mjlab/actuator/dc_actuator.py:105-190]()

#### Torque-Speed Model
Implements a linear torque-speed curve where maximum torque is `saturation_effort` (stall torque) at zero velocity and reduces linearly to zero at `velocity_limit` (no-load speed) [src/mjlab/actuator/dc_actuator.py:25-50]().

#### Control Law
Extends `IdealPdActuator` by incorporating the `dc_motor_clip` logic into the `control_law` [src/mjlab/actuator/dc_actuator.py:127-135]().

**Sources:** [src/mjlab/actuator/dc_actuator.py:25-190]()

---

### LearnedMlpActuator

MLP-based learned actuator that captures complex non-linear dynamics and history effects.

[src/mjlab/actuator/learned_actuator.py:70-209]()

#### Configuration
- `network_file`: Path to a TorchScript file containing the trained MLP [src/mjlab/actuator/learned_actuator.py:34-35]().
- `history_length`: Number of previous timesteps to use as input [src/mjlab/actuator/learned_actuator.py:53-58]().

#### Behavior
Maintains `CircularBuffer` instances for history. During `compute`, it stacks history and runs inference. It can also apply a `DcMotorActuator` torque-speed curve if configured [src/mjlab/actuator/learned_actuator.py:145-209]().

**Sources:** [src/mjlab/actuator/learned_actuator.py:34-209]()

---

## MuJoCo Built-in Actuator Wrappers

These actuators use MuJoCo's native implementations created programmatically via `MjSpec` API.

### Builtin Actuators
- **BuiltinPositionActuator**: Creates `<position>` actuators. Returns `position_target` [src/mjlab/actuator/builtin_actuator.py:65-94]().
- **BuiltinPdActuator**: Creates paired `<position>` and `<velocity>` elements for implicit integration stability [src/mjlab/actuator/builtin_actuator.py:135-191]().
- **BuiltinMotorActuator**: Creates `<motor>` actuators. Returns `effort_target` [src/mjlab/actuator/builtin_actuator.py:211-240]().
- **BuiltinVelocityActuator**: Creates `<velocity>` actuators. Returns `velocity_target` [src/mjlab/actuator/builtin_actuator.py:270-299]().

### XmlActuator
Wraps actuators already defined in MJCF/XML files. It auto-detects the `command_field` from the MuJoCo spec element during `edit_spec` [src/mjlab/actuator/xml_actuator.py:46-123]().

**Sources:** [src/mjlab/actuator/builtin_actuator.py:36-299](), [src/mjlab/actuator/xml_actuator.py:1-132]()

---

## Batch Processing System

### BuiltinActuatorGroup

Optimized batch processing for built-in actuators to avoid per-actuator overhead.

[src/mjlab/actuator/builtin_group.py:67-193]()

#### Purpose
Built-in actuators typically have identity `compute()` methods. `BuiltinActuatorGroup` classifies these actuators and performs a single batched `write_ctrl` operation per actuator type [src/mjlab/actuator/builtin_group.py:1-7]().

#### Shared Delay Buffers
Delayed built-in actuators with matching configurations are fused into a shared `DelayBuffer` group to minimize memory and computation overhead [src/mjlab/actuator/builtin_group.py:111-121]().

Builtin Actuator Grouping Logic:
```mermaid
graph TD
    subgraph "BuiltinActuatorGroup.process()"
        Input["List[Actuator]"] --> CheckType{"Is BuiltinActuatorType?"}
        CheckType -- No --> Custom["Custom Actuators"]
        CheckType -- Yes --> CheckDelay{"Has Delay?"}
        CheckDelay -- No --> IndexGroup["Index Groups<br/>(Direct Write)"]
        CheckDelay -- Yes --> FusedGroup["Fused Delay Groups<br/>(Shared Buffer)"]
    end
    
    subgraph "Runtime: apply_controls()"
        IndexGroup --> Write1["data.write_ctrl(target_tensor[ids], ctrl_ids)"]
        FusedGroup --> Buffer["Shared DelayBuffer.append()"]
        Buffer --> Write2["data.write_ctrl(buffer.compute(), ctrl_ids)"]
    end
```

**Sources:** [src/mjlab/actuator/builtin_group.py:1-193]()

---

## Actuator Processing Flow

Actuator Processing to Code Entity Space:
```mermaid
flowchart TD
    subgraph "Entity Compilation"
        Cfg["ActuatorCfg"] --> Build["actuator.build()"]
        Build --> Edit["actuator.edit_spec(spec)"]
        Edit --> Comp["mujoco.MjSpec.compile()"]
    end
    
    subgraph "Entity Initialization"
        Comp --> Init["actuator.initialize()"]
        Init --> Group["BuiltinActuatorGroup.process()"]
    end
    
    subgraph "Simulation Step (write_data_to_sim)"
        Group --> Batch["builtin_group.apply_controls()"]
        Batch --> Direct["Batch Write Ctrl"]
        
        Group --> CustomLoop["for act in custom_actuators:"]
        CustomLoop --> GetCmd["act.get_command()"]
        GetCmd --> Delay["Apply Delay (if configured)"]
        Delay --> Compute["act.compute(cmd)"]
        Compute --> IndivWrite["data.write_ctrl()"]
    end
```

**Sources:** [src/mjlab/actuator/actuator.py:180-264](), [src/mjlab/actuator/builtin_group.py:67-193]()

---

## Summary Table: Actuator Types

| Actuator | Purpose | Key Parameters | Batch Optimized |
|----------|---------|----------------|-----------------|
| `IdealPdActuator` | Standard PD control | `stiffness`, `damping`, `effort_limit` | No |
| `DcMotorActuator` | Realistic motor model | `saturation_effort`, `velocity_limit` | No |
| `LearnedMlpActuator` | Learned dynamics | `network_file`, `history_length` | No |
| `BuiltinPositionActuator` | Native position control | `stiffness`, `damping` | Yes |
| `BuiltinPdActuator` | Stable implicit PD | `stiffness`, `damping` | No |
| `BuiltinMotorActuator` | Native torque control | `effort_limit`, `gear` | Yes |
| `BuiltinVelocityActuator` | Native velocity control | `damping` | Yes |
| `XmlActuator` | Wrap existing XML actuators | `command_field` (optional) | No |

**Sources:** [src/mjlab/actuator/__init__.py:1-63]()

---

