<!-- source: DeepWiki mcp.deepwiki.com · repo mujocolab/mjlab · extra page Glossary · fetched 2026-12-07 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CITATION.cff](CITATION.cff)
- [docs/source/changelog.rst](docs/source/changelog.rst)
- [docs/source/metrics.rst](docs/source/metrics.rst)
- [docs/source/randomization.rst](docs/source/randomization.rst)
- [pyproject.toml](pyproject.toml)
- [src/mjlab/actuator/__init__.py](src/mjlab/actuator/__init__.py)
- [src/mjlab/actuator/actuator.py](src/mjlab/actuator/actuator.py)
- [src/mjlab/actuator/builtin_actuator.py](src/mjlab/actuator/builtin_actuator.py)
- [src/mjlab/actuator/dc_actuator.py](src/mjlab/actuator/dc_actuator.py)
- [src/mjlab/actuator/pd_actuator.py](src/mjlab/actuator/pd_actuator.py)
- [src/mjlab/actuator/xml_actuator.py](src/mjlab/actuator/xml_actuator.py)
- [src/mjlab/entity/data.py](src/mjlab/entity/data.py)
- [src/mjlab/entity/entity.py](src/mjlab/entity/entity.py)
- [src/mjlab/envs/manager_based_rl_env.py](src/mjlab/envs/manager_based_rl_env.py)
- [src/mjlab/envs/mdp/dr/__init__.py](src/mjlab/envs/mdp/dr/__init__.py)
- [src/mjlab/envs/mdp/dr/_core.py](src/mjlab/envs/mdp/dr/_core.py)
- [src/mjlab/envs/mdp/dr/_types.py](src/mjlab/envs/mdp/dr/_types.py)
- [src/mjlab/envs/mdp/dr/geom.py](src/mjlab/envs/mdp/dr/geom.py)
- [src/mjlab/envs/mdp/dr/material.py](src/mjlab/envs/mdp/dr/material.py)
- [src/mjlab/envs/mdp/dr/pair.py](src/mjlab/envs/mdp/dr/pair.py)
- [src/mjlab/managers/metrics_manager.py](src/mjlab/managers/metrics_manager.py)
- [src/mjlab/sim/sim.py](src/mjlab/sim/sim.py)
- [src/mjlab/utils/random.py](src/mjlab/utils/random.py)
- [src/mjlab/viewer/model_sync.py](src/mjlab/viewer/model_sync.py)
- [tests/fixtures/tendon_finger.xml](tests/fixtures/tendon_finger.xml)
- [tests/test_builtin_sensor.py](tests/test_builtin_sensor.py)
- [tests/test_domain_randomization.py](tests/test_domain_randomization.py)
- [tests/test_entity.py](tests/test_entity.py)
- [tests/test_entity_data.py](tests/test_entity_data.py)
- [tests/test_metrics_manager.py](tests/test_metrics_manager.py)
- [tests/test_sim.py](tests/test_sim.py)
- [tests/test_xml_actuator.py](tests/test_xml_actuator.py)
- [uv.lock](uv.lock)

</details>



This page provides definitions for codebase-specific terminology, jargon, and abstractions used within `mjlab`. It covers the integration between MuJoCo and NVIDIA Warp, Reinforcement Learning (RL) framework concepts, and robot-specific hardware abstractions.

## Core Simulation & Physics

### MJWarp / MuJoCo-Warp
The underlying simulation engine that combines MuJoCo's physics algorithms with NVIDIA Warp's GPU kernel JIT compilation. It allows running thousands of MuJoCo environments in parallel on a single GPU [pyproject.toml:39-41]().

### CUDA Graph Capture
A performance optimization where a sequence of GPU kernels (physics steps, sensor updates, resets) is recorded into a "graph" and replayed as a single operation. This eliminates CPU-side kernel dispatch overhead [src/mjlab/sim/sim.py:202-205]().
*   **Implementation**: Managed by the `Simulation` class. Captured graphs hold pointers to GPU arrays; if arrays are replaced (e.g., via field expansion), the graph must be re-captured [src/mjlab/sim/sim.py:205-215]().

### Decimation
The ratio between the physics simulation frequency and the RL agent's control frequency. If `sim.mujoco.timestep` is 2ms and `decimation` is 10, the environment `step()` covers 20ms of simulated time [src/mjlab/envs/manager_based_rl_env.py:65-67]().

### NaN Guard
A safety mechanism that monitors simulation state for `NaN` (Not a Number) or `Inf` values. If detected, it can trigger automatic environment resets to prevent numerical instability from corrupting the entire batch [src/mjlab/sim/sim.py:17-18]().

### Variant / Heterogeneous Worlds
A feature allowing each world in a batched simulation to use different mesh assets for the same logical entity (e.g., world 0 has a cube, world 1 has a sphere). Mesh-derived constants are compiled per-variant and stored as per-world arrays [src/mjlab/sim/sim.py:14-16]().

**Sources:** [src/mjlab/sim/sim.py:14-18](), [src/mjlab/sim/sim.py:202-215](), [src/mjlab/envs/manager_based_rl_env.py:65-67](), [pyproject.toml:39-41]()

---

## Entity System

### Entity
The fundamental physical object abstraction in `mjlab`. Entities are compiled from MuJoCo XML/MJCF and can be robots, props, or terrains [src/mjlab/entity/entity.py:117-145]().

| Term | Definition | Code Reference |
| :--- | :--- | :--- |
| **Articulated** | An entity with internal joints (e.g., a robot arm) [src/mjlab/entity/entity.py:130-130](). | `Entity.is_articulated` |
| **Floating Base** | An entity not welded to the world, typically starting with a `freejoint` [src/mjlab/entity/entity.py:126-126](). | `Entity.is_fixed_base == False` |
| **Fixed Base** | An entity welded to the world body [src/mjlab/entity/entity.py:125-125](). | `Entity.is_fixed_base == True` |
| **Mocap Body** | A fixed-base entity whose pose is driven directly by script rather than physics [src/mjlab/entity/entity.py:132-135](). | `Entity.is_mocap` |

### Write-Forward-Read Pattern
The standard data flow for interacting with the simulation state:
1.  **Write**: Update simulation state (e.g., `write_joint_state`) [src/mjlab/entity/data.py:135-141]().
2.  **Forward**: Execute physics/kinematics via `sim.forward()` or `sim.step()`.
3.  **Read**: Access updated data via `EntityData` (e.g., `entity.data.root_link_pose_w`) [src/mjlab/entity/data.py:35-42]().

### Entity Indexing
A mapping system that translates entity-local element names (bodies, joints, geoms) into global indices and addresses within the batched MuJoCo model [src/mjlab/entity/entity.py:30-32]().
*   **Class**: `EntityIndexing` [src/mjlab/entity/entity.py:30-63]().

**Sources:** [src/mjlab/entity/entity.py:117-145](), [src/mjlab/entity/entity.py:30-63](), [src/mjlab/entity/data.py:35-42]()

---

## Manager System (MDP Components)

The `ManagerBasedRlEnv` delegates specific RL logic to specialized "Managers" [src/mjlab/envs/manager_based_rl_env.py:166-175]().

### Observation Manager
Handles the computation of features for the policy (Actor) and value function (Critic). Supports concatenation of observation terms into "groups" [src/mjlab/envs/manager_based_rl_env.py:30-30]().

### Event Manager
Manages non-periodic logic such as environment resets and **Domain Randomization (DR)** [src/mjlab/envs/manager_based_rl_env.py:24-24]().
*   **Reset Mode**: Events that run when an environment resets (e.g., `reset_scene_to_default`) [src/mjlab/envs/manager_based_rl_env.py:82-89]().

### Termination Manager
Defines conditions under which an episode ends (e.g., robot falling or timing out) [src/mjlab/envs/manager_based_rl_env.py:37-37]().

### Command Manager
Generates time-varying targets for the agent, such as desired walking velocities or end-effector goals [src/mjlab/envs/manager_based_rl_env.py:14-18]().

### Logic Flow Diagram: Manager Integration

```mermaid
graph TD
    subgraph "ManagerBasedRlEnv.step()"
        A["ActionManager.apply_action()"] --> B["Simulation.step()"]
        B --> C["ObservationManager.compute()"]
        B --> D["RewardManager.compute()"]
        B --> E["TerminationManager.compute()"]
        E -- "if env_done" --> F["EventManager.apply_reset()"]
    end

    subgraph "Code Entities"
        A_CODE["mjlab.managers.action_manager.ActionManager"]
        B_CODE["mjlab.sim.sim.Simulation"]
        C_CODE["mjlab.managers.observation_manager.ObservationManager"]
        F_CODE["mjlab.envs.mdp.events.reset_scene_to_default"]
    end

    A --- A_CODE
    B --- B_CODE
    C --- C_CODE
    F --- F_CODE
```

**Sources:** [src/mjlab/envs/manager_based_rl_env.py:166-175](), [src/mjlab/envs/mdp/events.py:12-13]()

---

## Domain Randomization (DR) Terms

### Operation
Defines how a randomized value is applied to the default simulation parameter [tests/test_domain_randomization.py:92-93]().
*   **Abs**: Replaces the value with the sample [tests/test_domain_randomization.py:95-107]().
*   **Scale**: Multiplies the default value by the sample [tests/test_domain_randomization.py:114-129]().
*   **Add**: Adds the sample to the default value [tests/test_domain_randomization.py:137-152]().

### Field Expansion
By default, MuJoCo parameters like friction are shared across all environments. "Expanding" a field creates a per-environment copy of that parameter in GPU memory, allowing each parallel environment to have different physical properties [src/mjlab/sim/randomization.py:16-17]().
*   **Function**: `Simulation.expand_model_fields()` [src/mjlab/sim/sim.py:16-17]().

**Sources:** [tests/test_domain_randomization.py:95-160](), [src/mjlab/sim/sim.py:16-17]()

---

## Robot & Task Specifics

### Actuator Types
`mjlab` supports several actuator models ranging from ideal physics to high-fidelity motor models.

| Actuator | Description | Code Pointer |
| :--- | :--- | :--- |
| **BuiltinPosition** | Native MuJoCo `<position>` element with implicit stiffness/damping [src/mjlab/actuator/builtin_actuator.py:36-42](). | `BuiltinPositionActuator` |
| **BuiltinPd** | Paired `<position>` and `<velocity>` elements for stable PD control [src/mjlab/actuator/builtin_actuator.py:98-110](). | `BuiltinPdActuator` |
| **BuiltinMotor** | Native MuJoCo `<motor>` element with gear and effort limits [src/mjlab/actuator/builtin_actuator.py:194-200](). | `BuiltinMotorActuator` |

### Env Origins
A grid of 3D positions where each parallel environment is located. This prevents robots in different environments from colliding with each other [src/mjlab/envs/manager_based_rl_env.py:69-71]().

### System Architecture: Entity to Simulation

```mermaid
graph LR
    subgraph "Natural Language"
        ROBOT["Robot Definition"]
        WORLD["World Scene"]
        PHYSICS["Physics Engine"]
    end

    subgraph "Code Entity Space"
        ROBOT_CFG["mjlab.entity.entity.EntityCfg"]
        SCENE["mjlab.scene.scene.Scene"]
        SIM["mjlab.sim.sim.Simulation"]
        MJ_MODEL["mujoco.MjModel"]
        WP_MODEL["mjwarp.Model"]
    end

    ROBOT --> ROBOT_CFG
    WORLD --> SCENE
    PHYSICS --> SIM

    ROBOT_CFG --> SCENE
    SCENE -- "compile()" --> MJ_MODEL
    MJ_MODEL -- "Simulation(model)" --> WP_MODEL
    SIM -- "manages" --> WP_MODEL
```

**Sources:** [src/mjlab/entity/entity.py:70-109](), [src/mjlab/envs/manager_based_rl_env.py:69-71](), [src/mjlab/actuator/builtin_actuator.py:36-200]()