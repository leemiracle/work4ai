<!-- source: DeepWiki mcp.deepwiki.com · repo mujocolab/mjlab · extra page Domain Randomization · fetched 2026-12-07 -->

# Domain Randomization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/actuators.rst](docs/source/actuators.rst)
- [docs/source/api/actuator.rst](docs/source/api/actuator.rst)
- [docs/source/migration_isaac_lab.rst](docs/source/migration_isaac_lab.rst)
- [docs/source/randomization.rst](docs/source/randomization.rst)
- [src/mjlab/envs/mdp/dr/__init__.py](src/mjlab/envs/mdp/dr/__init__.py)
- [src/mjlab/envs/mdp/dr/_core.py](src/mjlab/envs/mdp/dr/_core.py)
- [src/mjlab/envs/mdp/dr/_types.py](src/mjlab/envs/mdp/dr/_types.py)
- [src/mjlab/envs/mdp/dr/actuator.py](src/mjlab/envs/mdp/dr/actuator.py)
- [src/mjlab/envs/mdp/dr/body.py](src/mjlab/envs/mdp/dr/body.py)
- [src/mjlab/envs/mdp/dr/geom.py](src/mjlab/envs/mdp/dr/geom.py)
- [src/mjlab/envs/mdp/dr/material.py](src/mjlab/envs/mdp/dr/material.py)
- [src/mjlab/envs/mdp/dr/pair.py](src/mjlab/envs/mdp/dr/pair.py)
- [src/mjlab/envs/mdp/events.py](src/mjlab/envs/mdp/events.py)
- [src/mjlab/managers/event_manager.py](src/mjlab/managers/event_manager.py)
- [src/mjlab/viewer/model_sync.py](src/mjlab/viewer/model_sync.py)
- [tests/test_builtin_dcmotor_actuator.py](tests/test_builtin_dcmotor_actuator.py)
- [tests/test_builtin_pd_actuator.py](tests/test_builtin_pd_actuator.py)
- [tests/test_domain_randomization.py](tests/test_domain_randomization.py)
- [tests/test_events.py](tests/test_events.py)

</details>



## Purpose and Scope

This page documents mjlab's domain randomization (DR) system for improving sim-to-real transfer by varying simulation parameters across parallel environments. The system uses a GPU-accelerated engine to modify MuJoCo model fields, actuator properties, and initial states. By exposing policies to diverse physical conditions (e.g., varying friction, mass, or PD gains), the framework produces agents robust to modeling errors and real-world variation.

For information about event scheduling, see [Manager System](3.5). For terrain-specific randomization, see [Working with Terrains](4.7).

---

## System Architecture

Domain randomization in mjlab operates through the `EventManager`, which schedules typed functions from the `dr` module at `startup`, `reset`, `interval`, or `step` modes [src/mjlab/managers/event_manager.py:124-141](). The system leverages MuJoCo Warp's ability to expand model fields into per-environment arrays, allowing each parallel world to have unique physical properties.

**Architecture: Domain Randomization Flow**

```mermaid
graph TB
    subgraph "Configuration Space"
        EventCfg["EventTermCfg<br/>mode='reset'"]
        DRFunc["dr.geom_friction<br/>@requires_model_fields"]
    end

    subgraph "Manager Space"
        EventMgr["EventManager<br/>tracks domain_randomization_fields"]
        Expand["Simulation.expand_model_fields<br/>allocates per-env GPU memory"]
    end

    subgraph "Physics Space"
        WpModel["sim.model (Warp Model)<br/>expanded fields"]
        Recompute["sim.recompute_constants<br/>updates mass matrix/invweight"]
    end

    EventCfg --> EventMgr
    DRFunc --> EventMgr
    EventMgr -- "on init" --> Expand
    Expand --> WpModel
    EventMgr -- "on event" --> DRFunc
    DRFunc -- "write" --> WpModel
    WpModel --> Recompute

    style Expand stroke-dasharray: 5 5
    style Recompute stroke-dasharray: 5 5
```

Sources: [src/mjlab/managers/event_manager.py:70-97](), [src/mjlab/managers/event_manager.py:159](), [docs/source/randomization.rst:17-36]()

---

## Model Field Expansion and Recomputation

### Per-Environment Parameter Support
By default, MuJoCo Warp shares model parameters across all environments. To support DR, fields must be expanded into shape `(num_envs, ...)` [docs/source/randomization.rst:33-36](). The `EventManager` automatically identifies which fields to expand by inspecting the `model_fields` attribute on functions decorated with `@requires_model_fields` [src/mjlab/managers/event_manager.py:70-87]().

### Recomputation Levels
Modifying certain fields (like `body_mass` or `body_pos`) invalidates derived quantities such as the mass matrix or inverse inertia weights. The system uses `RecomputeLevel` to handle this [src/mjlab/managers/event_manager.py:25-51]():

| Level | MuJoCo Fields Modified | Derived Fields Updated |
|:---|:---|:---|
| `none` | `geom_friction`, `dof_damping` | None |
| `set_const_fixed` | `body_gravcomp` | `body_subtreemass` |
| `set_const_0` | `dof_armature`, `body_pos`, `qpos0` | `dof_invweight0`, `body_invweight0`, `tendon_length0` |
| `set_const` | `body_mass`, `body_ipos` | Full recompute (superset of all above) |

Sources: [src/mjlab/managers/event_manager.py:53-67](), [docs/source/randomization.rst:89-152]()

---

## Unified Field Randomization Engine

The `dr` module provides specialized functions for different MuJoCo components (Geom, Body, Joint, etc.), all powered by a private `_randomize_model_field` engine [src/mjlab/envs/mdp/dr/_core.py:48-63]().

### Operations and Accumulation Prevention
To prevent parameters from drifting or exploding over multiple resets, the engine uses cached default values from the compiled model via `_select_default_values` [src/mjlab/envs/mdp/dr/_core.py:110-113]().

| Operation | Implementation | Use Case |
|:---|:---|:---|
| `abs` | `field = sample` | Set absolute values directly [tests/test_domain_randomization.py:95-112]() |
| `scale` | `field = default * sample` | Percentage variation (e.g., ±20%) [tests/test_domain_randomization.py:114-135]() |
| `add` | `field = default + sample` | Additive offsets [tests/test_domain_randomization.py:137-158]() |

Sources: [tests/test_domain_randomization.py:163-190](), [src/mjlab/envs/mdp/dr/_core.py:136]()

### Distributions
Sampling is controlled via the `Distribution` class [src/mjlab/envs/mdp/dr/_types.py:15-18]():
* **Uniform**: Linear sampling between `[min, max]` [docs/source/randomization.rst:25-31]().
* **Log-Uniform**: Samples uniformly in log-space, useful for multiplicative scales [tests/test_domain_randomization.py:195-214]().
* **Gaussian**: Interprets ranges as `(mean, std)` [tests/test_domain_randomization.py:217-234]().

---

## Specialized Randomization Functions

### Actuator Randomization
The system provides high-level wrappers for complex actuator structures that abstract away the underlying MuJoCo field layout:
* **`dr.pd_gains`**: Randomizes PD stiffness and damping. It supports `BuiltinPositionActuator`, `XmlActuator`, `BuiltinDcMotorActuator`, and `IdealPdActuator` by correctly mapping samples to `actuator_gainprm`, `actuator_biasprm`, or internal class properties [src/mjlab/envs/mdp/dr/actuator.py:30-122]().
* **`dr.effort_limits`**: Randomizes `actuator_forcerange` or `jnt_actfrcrange` depending on the actuator transmission [src/mjlab/envs/mdp/dr/actuator.py:124-205]().

### Material and Visual Randomization
Visual properties can be randomized to improve robustness to lighting and texture changes:
* **`dr.mat_rgba`**: Randomizes material color, which acts as a multiplier if a texture is assigned [src/mjlab/envs/mdp/dr/material.py:20-42]().
* **`dr.mat_emission`**: Randomizes self-illumination for the MuJoCo Warp RGB renderer [src/mjlab/envs/mdp/dr/material.py:72-86]().

### Reset State Initialization (RSI)
RSI functions vary the starting state of the robot to improve coverage:
* **`reset_root_state_uniform`**: Randomizes position and orientation for floating-base or mocap entities [src/mjlab/envs/mdp/events.py:111-191]().
* **`reset_scene_to_default`**: Resets all entities to default poses, applying `env_origins` offset [src/mjlab/envs/mdp/events.py:71-109]().

---

## Configuration and Usage

Domain randomization is defined within the `EventManager` configuration using `EventTermCfg` [src/mjlab/managers/event_manager.py:101-141]().

**Entity Selection with `SceneEntityCfg`:**
Users can target specific components using regex or names. The `resolve` method ensures consistency between names and IDs [src/mjlab/managers/scene_entity_config.py:129-144]().

```python
# Example: Randomize foot friction only
foot_friction = EventTermCfg(
    mode="reset",
    func=dr.geom_friction,
    params={
        "asset_cfg": SceneEntityCfg("robot", geom_names=[".*_foot.*"]),
        "ranges": (0.3, 1.2),
        "operation": "abs",
    },
)
```

**Entity Mapping Diagram**

```mermaid
classDiagram
    class SceneEntityCfg {
        +str name
        +str joint_names
        +list joint_ids
        +resolve(scene)
    }
    class Entity {
        +EntityIndexing indexing
        +list actuators
    }
    class dr_core {
        +_randomize_model_field()
        +_get_entity_indices()
    }
    
    SceneEntityCfg --> Entity : "resolves against"
    dr_core --> SceneEntityCfg : "uses selection"
    dr_core --> Entity : "reads indexing"
```

Sources: [src/mjlab/managers/scene_entity_config.py:55-61](), [src/mjlab/envs/mdp/dr/_core.py:199-230](), [docs/source/randomization.rst:23-31]()

---

## Summary of Key DR Functions

| Function | MuJoCo Field | Entity Type | Source |
|:---|:---|:---|:---|
| `dr.geom_friction` | `geom_friction` | geom | [src/mjlab/envs/mdp/dr/geom.py:118]() |
| `dr.body_mass` | `body_mass` | body | [src/mjlab/envs/mdp/dr/body.py:113]() |
| `dr.joint_damping` | `dof_damping` | dof | [src/mjlab/envs/mdp/dr/joint.py:17]() |
| `dr.pd_gains` | `actuator_gainprm` | actuator | [src/mjlab/envs/mdp/dr/actuator.py:30]() |
| `dr.mat_rgba` | `mat_rgba` | material | [src/mjlab/envs/mdp/dr/material.py:20]() |

Sources: [src/mjlab/envs/mdp/dr/__init__.py:1-89](), [docs/source/randomization.rst:48-248]()

---

