<!-- source: DeepWiki mcp.deepwiki.com · repo mujocolab/mjlab · extra page Actuator System · fetched 2026-12-07 -->

# Actuator System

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
- [tests/fixtures/biped.xml](tests/fixtures/biped.xml)
- [tests/fixtures/floating_base_articulated.xml](tests/fixtures/floating_base_articulated.xml)
- [tests/test_actuator.py](tests/test_actuator.py)
- [tests/test_actuator_builtin_group.py](tests/test_actuator_builtin_group.py)
- [tests/test_builtin_dcmotor_actuator.py](tests/test_builtin_dcmotor_actuator.py)
- [tests/test_builtin_group.py](tests/test_builtin_group.py)
- [tests/test_builtin_pd_actuator.py](tests/test_builtin_pd_actuator.py)
- [tests/test_dc_actuator.py](tests/test_dc_actuator.py)
- [tests/test_delayed_actuator.py](tests/test_delayed_actuator.py)
- [tests/test_encoder_bias.py](tests/test_encoder_bias.py)
- [tests/test_fused_group.py](tests/test_fused_group.py)
- [tests/test_learned_actuator.py](tests/test_learned_actuator.py)
- [tests/test_pd_actuator.py](tests/test_pd_actuator.py)
- [tests/test_rl_exporter.py](tests/test_rl_exporter.py)
- [tests/test_xml_actuator.py](tests/test_xml_actuator.py)

</details>



## Purpose and Scope

The Actuator System provides the interface between high-level control commands and low-level physics simulation. It defines how targets (position, velocity, effort) are converted into actuator control signals that drive the MuJoCo physics engine. This system supports multiple actuator types ranging from ideal PD controllers to realistic motor models, as well as wrappers for XML-defined actuators and a specialized batch-processing system for performance.

For information about how entities use actuators, see [Entity System](3.2). For how actions are processed through the Manager System before reaching actuators, see [Manager System](3.5).

## Actuator Class Hierarchy

The following diagram shows the inheritance structure of the primary actuator types. All actuators inherit from the base `Actuator` class [src/mjlab/actuator/actuator.py:180-180]().

```mermaid
classDiagram
    class ActuatorCfg {
        <<abstract>>
        +target_names_expr: tuple[str, ...]
        +transmission_type: TransmissionType
        +armature: float
        +frictionloss: float
        +build(entity, target_ids, target_names) Actuator*
    }
    
    class Actuator {
        <<abstract>>
        +entity: Entity
        +target_ids: Tensor
        +ctrl_ids: Tensor
        +command_field: CommandField
        +edit_spec(spec, target_names)*
        +initialize(mj_model, model, data, device)
        +compute(cmd: ActuatorCmd) Tensor*
    }
    
    class IdealPdActuatorCfg {
        +stiffness: float
        +damping: float
        +effort_limit: float
    }
    
    class IdealPdActuator {
        +stiffness: Tensor
        +damping: Tensor
        +force_limit: Tensor
        +set_gains(env_ids, kp, kd)
    }
    
    class BuiltinPositionActuatorCfg {
        +stiffness: float
        +damping: float
    }
    
    class BuiltinMotorActuatorCfg {
        +effort_limit: float
        +gear: float
    }

    class XmlActuatorCfg {
        +command_field: CommandField
    }
    
    class DcMotorActuatorCfg {
        +saturation_effort: float
        +velocity_limit: float
    }

    class LearnedMlpActuatorCfg {
        +model_path: str
        +network_input_order: list[str]
    }
    
    ActuatorCfg <|-- IdealPdActuatorCfg
    ActuatorCfg <|-- BuiltinPositionActuatorCfg
    ActuatorCfg <|-- BuiltinMotorActuatorCfg
    ActuatorCfg <|-- XmlActuatorCfg
    ActuatorCfg <|-- LearnedMlpActuatorCfg
    IdealPdActuatorCfg <|-- DcMotorActuatorCfg
    
    Actuator <|-- IdealPdActuator
    IdealPdActuator <|-- DcMotorActuator
    Actuator <|-- BuiltinPositionActuator
    Actuator <|-- XmlActuator
    Actuator <|-- LearnedMlpActuator
    
    IdealPdActuatorCfg ..> IdealPdActuator : builds
    BuiltinPositionActuatorCfg ..> BuiltinPositionActuator : builds
    LearnedMlpActuatorCfg ..> LearnedMlpActuator : builds
```

**Sources:** [src/mjlab/actuator/actuator.py:35-212](), [src/mjlab/actuator/pd_actuator.py:36-52](), [src/mjlab/actuator/builtin_actuator.py:36-192](), [src/mjlab/actuator/xml_actuator.py:28-46](), [src/mjlab/actuator/dc_actuator.py:54-105](), [src/mjlab/actuator/learned_actuator.py:15-37]()

## Core Data Structures

### ActuatorCmd

The `ActuatorCmd` dataclass [src/mjlab/actuator/actuator.py:132-132]() encapsulates all information needed for actuator computation:

| Field | Type | Description |
|-------|------|-------------|
| `position_target` | `torch.Tensor` | Desired positions (joint, tendon, or site) |
| `velocity_target` | `torch.Tensor` | Desired velocities |
| `effort_target` | `torch.Tensor` | Feedforward effort (torques or forces) |
| `pos` | `torch.Tensor` | Current positions from simulation |
| `vel` | `torch.Tensor` | Current velocities from simulation |

**Sources:** [src/mjlab/actuator/actuator.py:132-149]()

### ActuatorCfg Base Class

All actuator configurations inherit from `ActuatorCfg` [src/mjlab/actuator/actuator.py:35-35]() and provide matching patterns for targets:

| Field | Type | Description |
|-------|------|-------------|
| `target_names_expr` | `tuple[str, ...]` | Names or regex patterns to match targets |
| `transmission_type` | `TransmissionType` | `JOINT`, `TENDON`, or `SITE` [src/mjlab/actuator/actuator.py:26-31]() |
| `delay_min_lag` | `int` | Minimum command delay in physics steps |
| `delay_max_lag` | `int` | Maximum command delay; > 0 enables delay buffer |

**Sources:** [src/mjlab/actuator/actuator.py:36-88]()

## Actuator Types

### Ideal PD Actuator
`IdealPdActuator` [src/mjlab/actuator/pd_actuator.py:52-52]() implements a software-based PD controller. It computes torques using:
`τ = stiffness * (pos_target - pos) + damping * (vel_target - vel) + effort_target` [src/mjlab/actuator/pd_actuator.py:21-32](). It uses `<motor>` actuators in the MuJoCo spec [src/mjlab/actuator/pd_actuator.py:85-97]().

### Builtin Actuators
These use MuJoCo's native actuator types (`<position>`, `<velocity>`, `<motor>`, `<muscle>`, `<dcmotor>`) [src/mjlab/actuator/builtin_actuator.py:1-5]().
- **BuiltinPositionActuator**: Maps `position_target` directly to MuJoCo `ctrl` [src/mjlab/actuator/builtin_actuator.py:93-94]().
- **BuiltinMotorActuator**: Maps `effort_target` directly to MuJoCo `ctrl` [src/mjlab/actuator/builtin_actuator.py:228-229]().
- **BuiltinPdActuator**: Uses paired `<position>` and `<velocity>` elements to leverage MuJoCo's implicit integration for stability [src/mjlab/actuator/builtin_actuator.py:98-110]().

### XML Actuator
`XmlActuator` [src/mjlab/actuator/xml_actuator.py:46-46]() wraps actuators already defined in the MJCF XML. It auto-detects the `command_field` (position, velocity, or effort) by inspecting the `MjSpec` elements [src/mjlab/actuator/xml_actuator.py:107-116]().

### DC Motor Actuator
`DcMotorActuator` [src/mjlab/actuator/dc_actuator.py:105-105]() implements a realistic torque-speed curve. Torque is limited based on current velocity via `dc_motor_clip`, where max torque occurs at zero velocity and reduces linearly to zero at `velocity_limit` [src/mjlab/actuator/dc_actuator.py:25-50]().

### Learned Actuator
`LearnedMlpActuator` [src/mjlab/actuator/learned_actuator.py:37-37]() uses a pre-trained MLP model to predict actuator efforts. This is typically used for modeling complex actuator dynamics. It takes `ActuatorCmd` inputs and passes them through a TorchScript model [src/mjlab/actuator/learned_actuator.py:84-100]().

## Command Delay System

Actuators support command latency modeling via `DelayBuffer` [src/mjlab/utils/buffers.py](). Targets (position, velocity, and effort) are stacked and travel through the same delayed channel [src/mjlab/actuator/actuator.py:151-177]().

```mermaid
sequenceDiagram
    participant ActionManager
    participant EntityData
    participant DelayBuffer
    participant Actuator
    
    ActionManager->>EntityData: set_joint_position_target(target)
    EntityData->>DelayBuffer: append(target)
    Note over DelayBuffer: Samples lag from [min, max]
    DelayBuffer->>Actuator: compute(delayed_target)
    Actuator->>EntityData: write_ctrl(signal)
```

**Sources:** [src/mjlab/actuator/actuator.py:151-177](), [src/mjlab/actuator/builtin_group.py:187-193](), [tests/test_delayed_actuator.py:69-93]()

## BuiltinActuatorGroup Optimization

To maximize GPU throughput, `BuiltinActuatorGroup` [src/mjlab/actuator/builtin_group.py:67-67]() batches control writes for all builtin actuators. Instead of iterating through individual actuators, it performs a single vectorized write per actuator type.

### Batch Processing Flow

1. **Classification**: `BuiltinActuatorGroup.process()` splits actuators into "builtin" (batchable) and "custom" (require `compute()`) [src/mjlab/actuator/builtin_group.py:77-101]().
2. **Fusion**: Delayed builtin actuators with identical delay configurations are fused into a `_FusedDelayGroup` sharing a single `DelayBuffer` [src/mjlab/actuator/builtin_group.py:112-120]().
3. **Application**: `apply_controls()` writes to the simulation's `ctrl` array using pre-computed index mappings [src/mjlab/actuator/builtin_group.py:175-193]().

```mermaid
graph TB
    subgraph "Entity.write_data_to_sim()"
        A["BuiltinActuatorGroup.apply_controls()"]
        B["Custom Actuators"]
    end

    subgraph "BuiltinActuatorGroup"
        A --> C["Non-Delayed Batch"]
        A --> D["Delayed Batch (Fused)"]
        
        C --> E["data.write_ctrl(target_tensor[:, target_ids], ctrl_ids)"]
        D --> F["DelayBuffer.append()"]
        F --> G["data.write_ctrl(buffer.compute(), ctrl_ids)"]
    end

    subgraph "EntityData Tensors"
        H["joint_pos_target"]
        I["joint_vel_target"]
        J["joint_effort_target"]
    end

    E -.-> H
    E -.-> I
    G -.-> H
```

**Sources:** [src/mjlab/actuator/builtin_group.py:37-47](), [src/mjlab/actuator/builtin_group.py:77-156](), [src/mjlab/actuator/builtin_group.py:175-193]()

## Actuator Lifecycle

The following sequence diagram illustrates the initialization and runtime flow:

```mermaid
sequenceDiagram
    participant Entity
    participant Actuator
    participant MjSpec
    participant BuiltinActuatorGroup
    participant Simulation
    
    Entity->>Actuator: edit_spec(spec)
    Actuator->>MjSpec: create_motor_actuator() / create_position_actuator()
    
    Entity->>Actuator: initialize(mj_model, mjw_data)
    Actuator->>Actuator: Create target_ids/ctrl_ids tensors
    
    Entity->>BuiltinActuatorGroup: initialize(num_envs)
    BuiltinActuatorGroup->>BuiltinActuatorGroup: Create fused DelayBuffers
    
    loop Physics Step
        Entity->>BuiltinActuatorGroup: apply_controls(EntityData)
        BuiltinActuatorGroup->>Simulation: write_ctrl (Batched)
        
        Entity->>Actuator: compute(ActuatorCmd) (Custom only)
        Actuator->>Simulation: write_ctrl (Individual)
    end
```

**Sources:** [src/mjlab/actuator/actuator.py:180-212](), [src/mjlab/actuator/builtin_group.py:158-174](), [src/mjlab/entity/entity.py]()

## Deployment Metadata

When exporting models (e.g., to ONNX), the actuator system provides critical metadata for sim-to-real consistency. `get_base_metadata` [src/mjlab/rl/exporter_utils.py:40-40]() extracts parameters like `joint_stiffness` and `joint_damping` from the MuJoCo model, ensuring they are mapped to the correct joint names [src/mjlab/rl/exporter_utils.py:68-83]().

**Sources:** [src/mjlab/rl/exporter_utils.py:40-83](), [tests/test_rl_exporter.py:128-183]()

---

