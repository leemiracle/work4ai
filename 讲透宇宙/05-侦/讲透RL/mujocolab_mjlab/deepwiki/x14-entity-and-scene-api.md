<!-- source: DeepWiki mcp.deepwiki.com · repo mujocolab/mjlab · extra page Entity and Scene API · fetched 2026-12-07 -->

# Entity and Scene API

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



This page documents the core Entity and Scene API, which provides the foundational abstractions for representing physical objects and composing simulation environments in mjlab.

**Scope**: This page covers `Entity`, `EntityCfg`, `EntityData`, `EntityIndexing`, `Scene`, and `SceneCfg`. For actuator-related APIs, see [Actuator API](). For manager-based environment configuration, see [Environment Configuration API]().

---

## Overview

The Entity and Scene system implements a two-phase initialization pattern where configuration objects are declarative specifications that get compiled into runtime instances.

### Entity and Scene Lifecycle

The diagram below maps the transition from configuration (Natural Language/User Space) to runtime instances (Code Entity Space).

| User Space Concept | Code Entity | Implementation Detail |
| :--- | :--- | :--- |
| **Asset Config** | `EntityCfg` | Stores `spec_fn` and `init_state`. [src/mjlab/entity/entity.py:70-109]() |
| **Entity Instance** | `Entity` | Manages the `mujoco.MjSpec` lifecycle. [src/mjlab/entity/entity.py:116-144]() |
| **Scene Layout** | `SceneCfg` | Defines `num_envs` and `entities` map. [src/mjlab/scene/scene.py:25-50]() |
| **Physics Engine** | `Simulation` | Holds the compiled `MjModel`. [src/mjlab/sim/sim.py:22-45]() |
| **GPU State** | `EntityData` | Direct access to `mjwarp.Data`. [src/mjlab/entity/data.py:35-48]() |

Title: Configuration to Runtime Lifecycle
```mermaid
graph LR
    EntityCfg["EntityCfg<br/>(Configuration)"]
    Entity["Entity<br/>(Spec Builder)"]
    MjSpec["mujoco.MjSpec<br/>(In-memory Model)"]
    MjModel["mujoco.MjModel<br/>(Compiled Model)"]
    EntityData["EntityData<br/>(Runtime State)"]
    
    SceneCfg["SceneCfg<br/>(Configuration)"]
    Scene["Scene<br/>(Composition)"]
    Simulation["Simulation<br/>(Physics Engine)"]
    
    EntityCfg -->|"build()"| Entity
    Entity -->|"spec property"| MjSpec
    Entity -->|"compile()"| MjModel
    Entity -->|"initialize()"| EntityData
    
    SceneCfg -->|"Scene(cfg)"| Scene
    Scene -->|"entities dict"| Entity
    Scene -->|"compile()"| MjModel
    MjModel --> Simulation
    Simulation -->|"model, data"| EntityData
```

**Sources**: [src/mjlab/entity/entity.py:1-110](), [src/mjlab/scene/scene.py:1-243](), [src/mjlab/entity/data.py:35-48]()

---

## EntityCfg

`EntityCfg` is a dataclass that declaratively specifies how to build an Entity. It contains the factory function for creating the MuJoCo specification, initial state configuration, actuator configuration, and spec editors.

### EntityCfg Structure

| Field | Type | Description |
|-------|------|-------------|
| `spec_fn` | `Callable[[], mujoco.MjSpec]` | Factory function that returns a MuJoCo spec. [src/mjlab/entity/entity.py:85-87]() |
| `init_state` | `InitialStateCfg` | Initial pose, velocity, and joint configuration. [src/mjlab/entity/entity.py:84]() |
| `articulation` | `EntityArticulationInfoCfg \| None` | Actuator configuration and joint limits. [src/mjlab/entity/entity.py:88]() |
| `sort_actuators` | `bool` | If True, reorders `model.ctrl` to match joint order. [src/mjlab/entity/entity.py:89-93]() |
| `lights` | `tuple[LightCfg, ...]` | Light specifications to add to the entity. [src/mjlab/entity/entity.py:96]() |
| `cameras` | `tuple[CameraCfg, ...]` | Camera specifications to add to the entity. [src/mjlab/entity/entity.py:97]() |
| `textures` | `tuple[TextureCfg, ...]` | Texture specifications to apply. [src/mjlab/entity/entity.py:98]() |
| `materials` | `tuple[MaterialCfg, ...]` | Material specifications to apply. [src/mjlab/entity/entity.py:99]() |
| `collisions` | `tuple[CollisionCfg, ...]` | Collision pair specifications. [src/mjlab/entity/entity.py:101]() |

**Sources**: [src/mjlab/entity/entity.py:70-101]()

### EntityCfg.InitialStateCfg

Specifies the initial state of the entity at environment reset.

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `pos` | `tuple[float, float, float]` | `(0.0, 0.0, 0.0)` | Root position (x, y, z) in world frame. [src/mjlab/entity/entity.py:74]() |
| `rot` | `tuple[float, float, float, float]` | `(1.0, 0.0, 0.0, 0.0)` | Root orientation as quaternion (w, x, y, z). [src/mjlab/entity/entity.py:75]() |
| `lin_vel` | `tuple[float, float, float]` | `(0.0, 0.0, 0.0)` | Root linear velocity (floating base only). [src/mjlab/entity/entity.py:77]() |
| `ang_vel` | `tuple[float, float, float]` | `(0.0, 0.0, 0.0)` | Root angular velocity (floating base only). [src/mjlab/entity/entity.py:78]() |
| `joint_pos` | `dict[str, float] \| None` | `{".*": 0.0}` | Joint positions by name or regex. [src/mjlab/entity/entity.py:81]() |
| `joint_vel` | `dict[str, float]` | `{".*": 0.0}` | Joint velocities by name or regex. [src/mjlab/entity/entity.py:82]() |

**Notes**:
- For fixed-base entities, `pos` and `rot` are applied to an auto-generated `mocap_base` body via `auto_wrap_fixed_base_mocap`. [src/mjlab/utils/spec.py:151-200]()
- When `joint_pos=None`, the entity uses the model's existing keyframe. [src/mjlab/entity/entity.py:80-81]()

**Sources**: [src/mjlab/entity/entity.py:72-84](), [src/mjlab/utils/spec.py:151-200]()

---

## Entity

The `Entity` class represents a physical object in the simulation. It builds a MuJoCo specification from configuration and manages actuators.

### Entity Type Matrix

Entities are categorized along two dimensions based on their base and articulation.

| Type | Example | `is_fixed_base` | `is_articulated` | `is_actuated` |
| :--- | :--- | :--- | :--- | :--- |
| **Fixed Non-articulated** | Table, wall | `True` | `False` | `False` |
| **Fixed Articulated** | Robot arm | `True` | `True` | `True/False` |
| **Floating Non-articulated** | Box, mug | `False` | `False` | `False` |
| **Floating Articulated** | Humanoid | `False` | `True` | `True/False` |

**Sources**: [src/mjlab/entity/entity.py:117-145](), [tests/test_entity.py:173-221]()

### Entity Initialization Flow

**Phase 1: Construction (Spec Building)**
During `__init__`, the entity builds the `mujoco.MjSpec`.

Title: Spec Building Phase
```mermaid
graph TB
    Init["Entity.__init__(cfg)"]
    LoadSpec["_build_spec()<br/>auto_wrap_fixed_base_mocap"]
    DetectJoints["_identify_joints()<br/>Find free_joint"]
    ApplyEditors["_apply_spec_editors()<br/>lights, cameras, materials"]
    AddActuators["_add_actuators()<br/>Create Actuator instances"]
    AddKeyframe["_add_initial_state_keyframe()"]
    
    Init --> LoadSpec
    LoadSpec --> DetectJoints
    DetectJoints --> ApplyEditors
    ApplyEditors --> AddActuators
    AddActuators --> AddKeyframe
```

**Sources**: [src/mjlab/entity/entity.py:147-156](), [src/mjlab/utils/spec.py:151-200]()

**Phase 2: Runtime Initialization**
During `initialize()`, the entity maps spec elements to global indices in the compiled model.

Title: Runtime Initialization Phase
```mermaid
graph TB
    Initialize["Entity.initialize()"]
    ComputeIndexing["_compute_indexing()<br/>Create EntityIndexing"]
    InitActuators["Actuator.initialize()"]
    ProcessBuiltin["BuiltinActuatorGroup.process()"]
    CreateEntityData["self._data = EntityData(...)"]
    
    Initialize --> ComputeIndexing
    ComputeIndexing --> InitActuators
    InitActuators --> ProcessBuiltin
    ProcessBuiltin --> CreateEntityData
```

**Sources**: [src/mjlab/entity/entity.py:424-469]()

---

## Heterogeneous Worlds and Mesh Variants

mjlab supports running a single batched simulation where different environments use different mesh assets for the same logical entity. This is managed via `VariantEntityCfg`.

### Variant Realization Pattern

The system uses a template model with "slots" that are filled with variant-specific data at runtime.

| Concept | Code Entity | Role |
| :--- | :--- | :--- |
| **Variant Config** | `VariantEntityCfg` | Defines the mapping of variants to worlds. [src/mjlab/entity/variants.py:96-110]() |
| **Slot Identity** | `SlotKey` | Uniquely identifies a mesh slot by `(body_path, role, ordinal)`. [src/mjlab/entity/variants.py:150-156]() |
| **Warp Realization** | `build_variant_model` | Produces per-world `geom_dataid` and physics fields. [src/mjlab/entity/variants.py:19-26]() |

Title: Mesh Variant Data Flow
```mermaid
graph TD
    V_Cfg["VariantEntityCfg<br/>(variants, assignment)"]
    Merge["build_merged_variant_spec"]
    Metadata["VariantMetadata<br/>(Slot mapping)"]
    Template["Template MjSpec<br/>(mjlab/pad/ geoms)"]
    
    Build["build_variant_model"]
    WarpModel["mjwarp.Model<br/>(Heterogeneous)"]
    
    V_Cfg --> Merge
    Merge --> Metadata
    Merge --> Template
    Metadata --> Build
    Template -->|"Scene.compile()"| Build
    Build --> WarpModel
```

**Sources**: [src/mjlab/entity/variants.py:1-110](), [docs/source/entity/per_world_mesh.rst:1-115]()

---

## EntityData

`EntityData` provides structured access to an entity's runtime state. It reads from GPU tensors (`mjwarp.Data`).

### Key Properties

| Property | Frame | Description |
| :--- | :--- | :--- |
| `root_link_pose_w` | World | Position (3) + Quaternion (4). [src/mjlab/entity/data.py:369-371]() |
| `root_link_vel_w` | World | Linear (3) + Angular (3) velocity. [src/mjlab/entity/data.py:382-388]() |
| `root_com_pos_w` | World | Center of Mass position. [src/mjlab/entity/data.py:392-394]() |
| `joint_pos` | - | Joint positions (entity-local). [src/mjlab/entity/data.py:333-335]() |
| `joint_vel` | - | Joint velocities (entity-local). [src/mjlab/entity/data.py:337-339]() |
| `projected_gravity_b` | Body | Gravity vector in root body frame. [src/mjlab/entity/data.py:501-506]() |

### Write Methods
- `write_root_pose(pose, env_ids)`: [src/mjlab/entity/data.py:95-104]()
- `write_root_velocity(velocity, env_ids)`: Converts world-frame angular velocity to body-frame for MuJoCo. [src/mjlab/entity/data.py:105-117]()
- `write_root_com_velocity(velocity, env_ids)`: Adjusts for COM offset using `body_ipos`. [src/mjlab/entity/data.py:118-134]()

**Note**: Read properties require `sim.forward()` to be called after any writes to ensure derived quantities (like world-frame velocities) are updated. [src/mjlab/entity/data.py:38-42]()

**Sources**: [src/mjlab/entity/data.py:35-531](), [tests/test_entity_data.py:68-154]()

---

## Scene

The `Scene` class composes multiple entities, terrain, and sensors into a unified simulation environment.

### Scene Configuration

`SceneCfg` defines the layout and content of the parallel environments.

| Field | Description |
| :--- | :--- |
| `num_envs` | Number of parallel worlds. [src/mjlab/scene/scene.py:28]() |
| `env_spacing` | Distance between environment origins. [src/mjlab/scene/scene.py:31]() |
| `entities` | Dict mapping names to `EntityCfg`. [src/mjlab/scene/scene.py:37]() |
| `terrain` | Optional `TerrainEntityCfg`. [src/mjlab/scene/scene.py:34]() |

### Scene Methods

- `initialize(mj_model, model, data)`: Propagates initialization to all entities and sensors. [src/mjlab/scene/scene.py:162-175]()
- `reset(env_ids)`: Resets all entities and sensors. [src/mjlab/scene/scene.py:190-194]()
- `write_data_to_sim()`: Flushes actuator targets and entity state to the simulation data. [src/mjlab/scene/scene.py:202-204]()
- `write(output_dir, zip)`: Exports the scene XML and assets (meshes) to disk. [src/mjlab/scene/scene.py:74-86]()

**Sources**: [src/mjlab/scene/scene.py:25-243](), [tests/test_scene.py:133-184]()

---

