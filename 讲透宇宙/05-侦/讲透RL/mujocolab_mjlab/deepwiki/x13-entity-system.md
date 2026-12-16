<!-- source: DeepWiki mcp.deepwiki.com · repo mujocolab/mjlab · extra page Entity System · fetched 2026-12-07 -->

# Entity System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/entity/index.rst](docs/source/entity/index.rst)
- [docs/source/entity/per_world_mesh.rst](docs/source/entity/per_world_mesh.rst)
- [src/mjlab/entity/__init__.py](src/mjlab/entity/__init__.py)
- [src/mjlab/entity/data.py](src/mjlab/entity/data.py)
- [src/mjlab/entity/entity.py](src/mjlab/entity/entity.py)
- [src/mjlab/entity/variants.py](src/mjlab/entity/variants.py)
- [src/mjlab/scene/scene.py](src/mjlab/scene/scene.py)
- [src/mjlab/utils/spec.py](src/mjlab/utils/spec.py)
- [tests/test_entity.py](tests/test_entity.py)
- [tests/test_entity_data.py](tests/test_entity_data.py)
- [tests/test_scene.py](tests/test_scene.py)
- [tests/test_variants.py](tests/test_variants.py)

</details>



## Purpose and Scope

The Entity System provides abstractions for representing physical objects in the simulation. An `Entity` is a configurable object that can be compiled into MuJoCo's simulation model and queried/modified at runtime through a structured data interface.

This page covers entity types, the entity lifecycle (compilation vs runtime phases), configuration options, indexing mechanisms, and the write-forward-read pattern for state access.

**Sources:** [src/mjlab/entity/entity.py:117-145]()

---

## Entity Type Matrix

Entities in mjlab are categorized along two dimensions:

1. **Base Type**: Fixed (welded to world) or Floating (6-DOF freejoint) [src/mjlab/entity/entity.py:124-127]()
2. **Articulation**: Non-articulated (no joints) or Articulated (has joints) [src/mjlab/entity/entity.py:128-130]()

Fixed non-articulated entities can optionally be **mocap bodies**, allowing their pose to be set directly each timestep rather than being determined by physics. This is achieved via `auto_wrap_fixed_base_mocap` which wraps fixed bases in a mocap body to allow per-environment placement [src/mjlab/utils/spec.py:151-165]().

### Entity Type Matrix

| Type | Example | `is_fixed_base` | `is_articulated` | `is_actuated` |
|------|---------|-----------------|------------------|---------------|
| Fixed Non-articulated | Table, wall | `True` | `False` | `False` |
| Fixed Articulated | Robot arm, door | `True` | `True` | `True`/`False` |
| Floating Non-articulated | Box, ball, mug | `False` | `False` | `False` |
| Floating Articulated | Humanoid, quadruped | `False` | `True` | `True`/`False` |

**Sources:** [src/mjlab/entity/entity.py:137-145](), [docs/source/entity/index.rst:23-52]()

---

## Entity Lifecycle

Entities progress through two distinct phases:

### Compilation Phase

```mermaid
graph LR
    EntityCfg["EntityCfg"] --> Build["Entity.__init__()"]
    Build --> SpecFn["spec_fn()"]
    SpecFn --> MjSpec["MjSpec"]
    MjSpec --> Editors["Apply Spec Editors<br/>(lights, cameras, etc)"]
    Editors --> AddAct["Add Actuators"]
    AddAct --> AddKey["Add Initial State Keyframe"]
    AddKey --> Compile["Entity.compile()"]
    Compile --> MjModel["MjModel"]
```

**Compilation Phase Diagram**

During compilation, the entity configuration is transformed into a MuJoCo specification (`MjSpec`) and then compiled into an `MjModel`. This phase:

1. Calls `spec_fn()` to obtain the base `MjSpec`. If it is a `VariantEntityCfg`, it calls `build_merged_variant_spec` instead [src/mjlab/entity/entity.py:157-163]().
2. Applies spec editors (lights, cameras, textures, materials, collisions) [src/mjlab/entity/entity.py:189-198]().
3. Adds actuators to the spec based on `EntityArticulationInfoCfg` [src/mjlab/entity/entity.py:199-225]().
4. Creates an initial state keyframe [src/mjlab/entity/entity.py:227-231]().
5. Compiles to `MjModel` via `self._spec.compile()` [src/mjlab/entity/entity.py:421-422]().

**Sources:** [src/mjlab/entity/entity.py:147-231](), [src/mjlab/entity/variants.py:12-18]()

### Runtime Phase

```mermaid
graph TB
    MjModel["MjModel"] --> SimInit["Simulation.__init__()"]
    SimInit --> WarpModel["mjwarp.Model"]
    SimInit --> WarpData["mjwarp.Data"]
    
    MjModel --> EntInit["Entity.initialize()"]
    WarpModel --> EntInit
    WarpData --> EntInit
    
    EntInit --> Indexing["EntityIndexing<br/>body_ids, joint_ids<br/>q_adr, v_adr, ctrl_ids"]
    EntInit --> EntData["EntityData<br/>Read/Write Interface"]
    
    Indexing --> EntData
    WarpModel --> EntData
    WarpData --> EntData
    
    EntData --> ReadProps["Read Properties<br/>root_link_pose_w<br/>joint_pos, joint_vel<br/>body_link_pose_w"]
    
    EntData --> WriteMethods["Write Methods<br/>write_root_state<br/>write_root_pose<br/>write_root_velocity"]
```

**Runtime Phase Diagram**

The runtime phase initializes the entity with the simulation via `Entity.initialize()`, creating:

1. **`EntityIndexing`**: Maps entity-local names/indices to global simulation arrays (e.g., `body_ids`, `joint_q_adr`) [src/mjlab/entity/entity.py:29-67]().
2. **`EntityData`**: Provides structured read/write access to simulation state [src/mjlab/entity/data.py:34-75]().

**Sources:** [src/mjlab/entity/entity.py:424-583](), [src/mjlab/entity/data.py:34-75]()

---

## Entity Configuration

### EntityCfg

The `EntityCfg` dataclass defines how to construct an entity:

```python
@dataclass
class EntityCfg:
    @dataclass
    class InitialStateCfg:
        pos: tuple[float, float, float] = (0.0, 0.0, 0.0)
        rot: tuple[float, float, float, float] = (1.0, 0.0, 0.0, 0.0)
        lin_vel: tuple[float, float, float] = (0.0, 0.0, 0.0)
        ang_vel: tuple[float, float, float] = (0.0, 0.0, 0.0)
        joint_pos: dict[str, float] | None = field(default_factory=lambda: {".*": 0.0})
        joint_vel: dict[str, float] = field(default_factory=lambda: {".*": 0.0})
    
    init_state: InitialStateCfg = field(default_factory=InitialStateCfg)
    spec_fn: Callable[[], mujoco.MjSpec] = field(...)
    articulation: EntityArticulationInfoCfg | None = None
    sort_actuators: bool = False
    
    # Spec editors
    lights: tuple[spec_cfg.LightCfg, ...] = field(default_factory=tuple)
    cameras: tuple[spec_cfg.CameraCfg, ...] = field(default_factory=tuple)
    textures: tuple[spec_cfg.TextureCfg, ...] = field(default_factory=tuple)
    materials: tuple[spec_cfg.MaterialCfg, ...] = field(default_factory=tuple)
    collisions: tuple[spec_cfg.CollisionCfg, ...] = field(default_factory=tuple)
```

**Key Configuration Fields:**

| Field | Purpose |
|-------|---------|
| `spec_fn` | Function returning `MjSpec` (loads XML, creates procedural spec) [src/mjlab/entity/entity.py:85-87]() |
| `init_state` | Initial pose, velocity, and joint configuration [src/mjlab/entity/entity.py:72-83]() |
| `articulation` | Actuator definitions and joint limit factors [src/mjlab/entity/entity.py:112-115]() |
| `sort_actuators` | If True, reorders `model.ctrl` to follow joint definition order [src/mjlab/entity/entity.py:89-93]() |

**Sources:** [src/mjlab/entity/entity.py:70-101]()

---

## Entity Indexing

`EntityIndexing` maps entity elements to global simulation indices and addresses:

### EntityIndexing Structure

```mermaid
graph TB
    subgraph "MjSpec Elements"
        Bodies["bodies: tuple[MjsBody, ...]"]
        Joints["joints: tuple[MjsJoint, ...]"]
        Geoms["geoms: tuple[MjsGeom, ...]"]
        Sites["sites: tuple[MjsSite, ...]"]
        Tendons["tendons: tuple[MjsTendon, ...]"]
        Actuators["actuators: tuple[MjsActuator, ...] | None"]
    end
    
    subgraph "Global Indices"
        BodyIDs["body_ids: torch.Tensor"]
        GeomIDs["geom_ids: torch.Tensor"]
        SiteIDs["site_ids: torch.Tensor"]
        TendonIDs["tendon_ids: torch.Tensor"]
        JointIDs["joint_ids: torch.Tensor"]
        CtrlIDs["ctrl_ids: torch.Tensor"]
        MocapID["mocap_id: int | None"]
    end
    
    subgraph "Array Addresses"
        JointQAdr["joint_q_adr: torch.Tensor<br/>(qpos addresses)"]
        JointVAdr["joint_v_adr: torch.Tensor<br/>(qvel addresses)"]
        FreeQAdr["free_joint_q_adr: torch.Tensor<br/>(root qpos)"]
        FreeVAdr["free_joint_v_adr: torch.Tensor<br/>(root qvel)"]
    end
    
    Bodies --> BodyIDs
    Joints --> JointIDs
    Joints --> JointQAdr
    Joints --> JointVAdr
    Geoms --> GeomIDs
    Sites --> SiteIDs
    Tendons --> TendonIDs
    Actuators --> CtrlIDs
```

**EntityIndexing Structure Diagram**

The indexing is computed during `Entity.initialize()` and enables efficient batch operations. It specifically handles `free_joint_q_adr` and `free_joint_v_adr` for floating base entities [src/mjlab/entity/entity.py:59-62]().

**Sources:** [src/mjlab/entity/entity.py:29-67](), [src/mjlab/entity/entity.py:911-974]()

---

## EntityData and State Access

`EntityData` provides the runtime interface for reading and writing entity state. It wraps `mjwarp.Data` and `mjwarp.Model` with entity-specific indexing.

### EntityData Structure

```mermaid
graph TB
    subgraph "Core References"
        Indexing["indexing: EntityIndexing"]
        Data["data: mjwarp.Data"]
        Model["model: mjwarp.Model"]
    end
    
    subgraph "Default States"
        DefRoot["default_root_state"]
        DefJointPos["default_joint_pos"]
        DefJointVel["default_joint_vel"]
        DefLimits["default_joint_pos_limits"]
    end
    
    subgraph "Target Buffers (num_envs × dim)"
        JPosTarget["joint_pos_target"]
        JVelTarget["joint_vel_target"]
        JEffortTarget["joint_effort_target"]
        TendonTarget["tendon_len/vel/effort_target"]
        SiteTarget["site_effort_target"]
    end
    
    subgraph "Read Properties (from mjwarp.Data)"
        RootProps["root_link_pose_w<br/>root_link_vel_w<br/>root_com_pose_w"]
        BodyProps["body_link_pose_w<br/>body_link_vel_w<br/>body_com_pose_w"]
        JointProps["joint_pos<br/>joint_vel<br/>joint_acc"]
        GeomSite["geom_pose_w<br/>site_pose_w"]
    end
    
    subgraph "Write Methods (to mjwarp.Data)"
        WriteRoot["write_root_state<br/>write_root_pose<br/>write_root_velocity"]
        WriteJoint["write_joint_state<br/>write_joint_position<br/>write_joint_velocity"]
        WriteCtrl["write_ctrl"]
        WriteWrench["write_external_wrench"]
        WriteMocap["write_mocap_pose"]
    end
    
    Indexing --> RootProps
    Indexing --> BodyProps
    Indexing --> JointProps
    Indexing --> WriteRoot
    Indexing --> WriteJoint
    Indexing --> WriteCtrl
    
    Data --> RootProps
    Data --> WriteRoot
    Model --> RootProps
```

**EntityData Architecture Diagram**

**Sources:** [src/mjlab/entity/data.py:35-74]()

### Read Properties vs Write Methods

| Category | Read Properties | Write Methods |
|----------|----------------|---------------|
| **Root** | `root_link_pose_w`, `root_link_vel_w`, `root_com_pose_w`, `root_com_vel_w` | `write_root_state()`, `write_root_pose()`, `write_root_velocity()`, `write_root_com_velocity()` |
| **Body** | `body_link_pose_w`, `body_link_vel_w`, `body_com_pose_w`, `body_com_vel_w` | `write_external_wrench()` |
| **Joint** | `joint_pos`, `joint_vel`, `joint_acc`, `joint_pos_biased` | `write_joint_state()`, `write_joint_position()`, `write_joint_velocity()` |
| **Geom** | `geom_pose_w`, `geom_vel_w` | N/A |
| **Site** | `site_pose_w`, `site_vel_w` | N/A |
| **Tendon** | `tendon_len`, `tendon_vel` | N/A |
| **Control** | `actuator_force`, `generalized_force` | `write_ctrl()` |
| **Mocap** | N/A | `write_mocap_pose()` |

**Sources:** [src/mjlab/entity/data.py:85-235](), [src/mjlab/entity/data.py:237-540]()

---

## Write-Forward-Read Pattern

`EntityData` follows a **write-forward-read** pattern: write methods modify `qpos`/`qvel` directly, but read properties come from derived quantities (`xpos`, `xquat`, etc.) that require `sim.forward()` to update.

### Write-Forward-Read Flow

```mermaid
sequenceDiagram
    participant Code
    participant EntityData
    participant WarpData as mjwarp.Data
    participant Simulation
    
    Code->>EntityData: write_root_pose(pose)
    EntityData->>WarpData: data.qpos[env_ids, q_adr] = pose
    Note over WarpData: qpos updated<br/>xpos STALE
    
    Code->>EntityData: root_link_pose_w (read)
    EntityData->>WarpData: data.xpos, data.xquat
    EntityData-->>Code: Returns STALE values
    Note over Code: Incorrect!
    
    Code->>Simulation: sim.forward()
    Simulation->>WarpData: Update xpos, xquat from qpos
    Note over WarpData: xpos CURRENT
    
    Code->>EntityData: root_link_pose_w (read)
    EntityData->>WarpData: data.xpos, data.xquat
    EntityData-->>Code: Returns CURRENT values
    Note over Code: Correct!
```

**Write-Forward-Read Sequence Diagram**

**Sources:** [src/mjlab/entity/data.py:38-42](), [tests/test_entity_data.py:205-220]()

---

## Heterogeneous Worlds

For scenes that need different mesh assets in different parallel worlds, mjlab uses `VariantEntityCfg`. This allows different worlds to use different meshes while sharing the same compiled scene and body/joint topology [docs/source/entity/per_world_mesh.rst:6-16]().

### Variant Assembly

mjlab merges every variant's mesh assets into a single `MjSpec` and provides enough mesh-geom slots to cover the maximum mesh count used by any variant for a given `(body, role)` bucket [docs/source/entity/per_world_mesh.rst:103-113]().

**Sources:** [src/mjlab/entity/variants.py:1-35](), [docs/source/entity/per_world_mesh.rst:1-113]()

---

## Target Buffers and Actuator Integration

For actuated entities, `EntityData` maintains **target buffers** that store desired actuator setpoints.

### Target Buffer Allocation

Target buffers are allocated during `Entity.initialize()` based on the transmission types present in the entity's actuators [src/mjlab/entity/entity.py:509-548]().

| Buffer | Transmission Type |
|--------|-------------------|
| `joint_pos_target` | `TransmissionType.JOINT` |
| `tendon_len_target` | `TransmissionType.TENDON` |
| `site_effort_target` | `TransmissionType.SITE` |

**Sources:** [src/mjlab/entity/entity.py:509-548](), [src/mjlab/actuator/actuator.py:14-16]()

### Actuator Control Flow

```mermaid
graph LR
    ActionMgr["ActionManager<br/>process_action()"] --> SetTargets["entity.set_joint_*_target()"]
    SetTargets --> TargetBuf["Target Buffers<br/>(joint_pos_target, etc)"]
    
    EnvStep["Environment.step()"] --> WriteData["entity.write_data_to_sim()"]
    WriteData --> ApplyCtrl["_apply_actuator_controls()"]
    
    ApplyCtrl --> Builtin["BuiltinActuatorGroup.apply_controls()"]
    ApplyCtrl --> Custom["Custom Actuators (loop)"]
    
    TargetBuf --> Builtin
    TargetBuf --> Custom
    
    Builtin --> WriteCtrl["write_ctrl()"]
    Custom --> WriteCtrl
    WriteCtrl --> MjData["mjwarp.Data.ctrl"]
```

**Actuator Control Flow Diagram**

**Sources:** [src/mjlab/entity/entity.py:595-596](), [src/mjlab/entity/entity.py:976-980]()

---

## Key Takeaways

1. **Two-phase lifecycle**: Compilation (config → spec → model) and runtime (model → indexing + data).
2. **Write-Forward-Read**: Derived quantities in `EntityData` require `sim.forward()` after writing `qpos`/`qvel`.
3. **EntityIndexing**: Centralizes global indices for bodies, joints, and actuators to enable batched GPU operations.
4. **Heterogeneous Worlds**: `VariantEntityCfg` allows per-world mesh variation within a single batched simulation.
5. **Target Buffers**: Actuators operate by reading from `EntityData` target buffers and writing to `mjwarp.Data.ctrl`.

**Sources:** All sections above.

---

