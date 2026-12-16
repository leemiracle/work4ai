<!-- source: DeepWiki mcp.deepwiki.com · repo mujocolab/mjlab · extra page Manipulation Tasks · fetched 2026-12-07 -->

# Manipulation Tasks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/sensors/rgbd_camera.rst](docs/source/sensors/rgbd_camera.rst)
- [src/mjlab/asset_zoo/robots/i2rt_yam/yam_constants.py](src/mjlab/asset_zoo/robots/i2rt_yam/yam_constants.py)
- [src/mjlab/sensor/camera_sensor.py](src/mjlab/sensor/camera_sensor.py)
- [src/mjlab/sensor/sensor_context.py](src/mjlab/sensor/sensor_context.py)
- [src/mjlab/tasks/manipulation/config/yam/__init__.py](src/mjlab/tasks/manipulation/config/yam/__init__.py)
- [src/mjlab/tasks/manipulation/config/yam/env_cfgs.py](src/mjlab/tasks/manipulation/config/yam/env_cfgs.py)
- [src/mjlab/tasks/manipulation/config/yam/rl_cfg.py](src/mjlab/tasks/manipulation/config/yam/rl_cfg.py)
- [src/mjlab/tasks/manipulation/mdp/commands.py](src/mjlab/tasks/manipulation/mdp/commands.py)
- [src/mjlab/tasks/manipulation/mdp/observations.py](src/mjlab/tasks/manipulation/mdp/observations.py)
- [src/mjlab/tasks/manipulation/mdp/rewards.py](src/mjlab/tasks/manipulation/mdp/rewards.py)
- [src/mjlab/tasks/manipulation/rl/__init__.py](src/mjlab/tasks/manipulation/rl/__init__.py)
- [src/mjlab/tasks/manipulation/rl/runner.py](src/mjlab/tasks/manipulation/rl/runner.py)
- [src/mjlab/utils/actuator.py](src/mjlab/utils/actuator.py)
- [src/mjlab/viewer/viser/camera_viewer.py](src/mjlab/viewer/viser/camera_viewer.py)
- [tests/test_camera_sensor.py](tests/test_camera_sensor.py)
- [tests/test_manipulation_observations.py](tests/test_manipulation_observations.py)

</details>



Manipulation tasks in `mjlab` focus on interaction between robotic end-effectors and objects. The primary reference implementation is the **Lift-Cube** task using the **YAM** (Yet Another Manipulator) robot. These tasks demonstrate complex MDP configurations including multi-modal observations (proprioception + vision), staged rewards, and specialized gripper control.

## Task Configuration

Manipulation tasks are defined using the `ManagerBasedRlEnvCfg` pattern. The `yam_lift_cube_env_cfg` function serves as the entry point for configuring the robot, the object to be manipulated, and the associated managers [src/mjlab/tasks/manipulation/config/yam/env_cfgs.py:45-90]().

### Scene Composition
The scene typically consists of the articulated robot and one or more floating objects (cubes).
- **Robot**: Configured via `get_yam_robot_cfg()`, which includes the robot asset, PD actuators, and collision settings [src/mjlab/tasks/manipulation/config/yam/env_cfgs.py:51-51]().
- **Object**: Cubes are generated dynamically using `get_cube_spec`, allowing for randomization of size, mass, and appearance [src/mjlab/tasks/manipulation/config/yam/env_cfgs.py:27-42]().

### Command System: LiftingCommand
The task uses a `LiftingCommand` (or `MultiCubeLiftingCommand`) to define the goal. The command generates a target 3D position in the world frame that the cube must reach [src/mjlab/tasks/manipulation/mdp/commands.py:21-35]().

- **Target Sampling**: Goals are sampled within a workspace volume above the table.
- **Difficulty Levels**: Supports "fixed" (constant height) or "dynamic" (moving target) modes [src/mjlab/tasks/manipulation/mdp/commands.py:65-76]().
- **Success Metrics**: Success is latched in `episode_success` once the object comes within `success_threshold` of the target [src/mjlab/tasks/manipulation/mdp/commands.py:46-47]().

**Task Entity Mapping**
The following table bridges the high-level task concepts to their specific code implementations.

| Concept | Code Entity | File |
| :--- | :--- | :--- |
| Robot Configuration | `get_yam_robot_cfg` | [src/mjlab/asset_zoo/robots/i2rt_yam/yam_constants.py:205]() |
| Cube Generation | `get_cube_spec` | [src/mjlab/tasks/manipulation/config/yam/env_cfgs.py:27]() |
| Goal Command | `LiftingCommand` | [src/mjlab/tasks/manipulation/mdp/commands.py:21]() |
| Multi-Cube Logic | `MultiCubeLiftingCommand` | [src/mjlab/tasks/manipulation/mdp/commands.py:118]() |
| Staged Reward | `staged_position_reward` | [src/mjlab/tasks/manipulation/mdp/rewards.py:20]() |

Sources: [src/mjlab/tasks/manipulation/config/yam/env_cfgs.py:45-90](), [src/mjlab/tasks/manipulation/mdp/commands.py:21-116](), [src/mjlab/asset_zoo/robots/i2rt_yam/yam_constants.py:205-211]()

## Gripper Control and Constraints

The YAM robot utilizes a gripper mechanism where the `left_finger` is the primary actuated joint and the `right_finger` is coupled via MuJoCo equality constraints [src/mjlab/asset_zoo/robots/i2rt_yam/yam_constants.py:122-129]().

### Action Space
Actions are joint position targets. For the YAM robot, the action scale is defined by `YAM_ACTION_SCALE` [src/mjlab/tasks/manipulation/config/yam/env_cfgs.py:57-57](). This scale is derived from motor effort limits and stiffness to ensure normalized network outputs correspond to valid physical commands [src/mjlab/asset_zoo/robots/i2rt_yam/yam_constants.py:214-223]().

### Contact and Friction
To ensure robust grasping, fingertip friction parameters are applied to specific collision geoms [src/mjlab/asset_zoo/robots/i2rt_yam/yam_constants.py:151-167]().
- **Collision Sensing**: A `ContactSensor` named `ee_ground_collision` is configured to detect and penalize "illegal" contacts between the end-effector (specifically `link_6`) and the floor [src/mjlab/tasks/manipulation/config/yam/env_cfgs.py:72-76]().
- **Fingertip Geoms**: The system targets specific fingertip geoms `[lr]f_down(6|7|8|9|10|11)_collision` for friction randomization and contact logic [src/mjlab/tasks/manipulation/config/yam/env_cfgs.py:64-69]().

Sources: [src/mjlab/asset_zoo/robots/i2rt_yam/yam_constants.py:122-223](), [src/mjlab/tasks/manipulation/config/yam/env_cfgs.py:55-76]()

## Camera Observations

Manipulation tasks often require vision. `mjlab` provides a high-performance GPU-accelerated rendering pipeline via `mujoco_warp`.

### Configuration
Cameras are defined in the `SceneCfg` using `CameraSensorCfg`. They can be attached to the worldbody or a specific robot link (e.g., `robot/camera_d405`) [src/mjlab/tasks/manipulation/config/yam/env_cfgs.py:99-121]().

### Observation Processing
The `ObservationManager` uses specialized functions in `manipulation_mdp` to process raw camera data into tensors:
- **RGB**: Permuted to `(B, C, H, W)` and normalized to `[0, 1]` [src/mjlab/tasks/manipulation/mdp/observations.py:95-101]().
- **Depth**: Clipped to a `cutoff_distance` and normalized [src/mjlab/tasks/manipulation/mdp/observations.py:104-116]().
- **Segmentation**: Provides per-pixel object IDs and types, used for goal-conditioning in multi-object tasks [src/mjlab/tasks/manipulation/mdp/observations.py:119-128]().

**Vision Data Flow**
This diagram shows how camera data flows from MuJoCo to the RL Policy.

```mermaid
graph TD
    subgraph "Simulation_Space"
        ["A: MuJoCo Scene (MjModel)"] --> ["B: mjwarp.RenderContext"]
        ["B: mjwarp.RenderContext"] --> ["C: SensorContext (GPU VRAM)"]
    end

    subgraph "Code_Entity_Space"
        ["C: SensorContext (GPU VRAM)"] -- "get_rgb / get_depth" --> ["D: CameraSensor.data (CameraSensorData)"]
        ["D: CameraSensor.data (CameraSensorData)"] --> ["E: manipulation_mdp.camera_rgb / camera_depth"]
        ["E: manipulation_mdp.camera_rgb / camera_depth"] --> ["F: ObservationManager"]
        ["F: ObservationManager"] --> ["G: RslRlVecEnvWrapper"]
    end

    subgraph "Policy_Space"
        ["G: RslRlVecEnvWrapper"] --> ["H: SpatialSoftmaxCNNModel (Actor/Critic)"]
    end
```

Sources: [src/mjlab/sensor/camera_sensor.py:25-95](), [src/mjlab/sensor/sensor_context.py:123-202](), [src/mjlab/tasks/manipulation/mdp/observations.py:95-128]()

## Multi-Cube and Segmentation

In multi-cube tasks, the agent must identify a specific "target" cube among distractors.

1.  **Target Selection**: The `MultiCubeLiftingCommand` selects one cube as the target for the current episode via `target_selection` [src/mjlab/tasks/manipulation/mdp/commands.py:191-193]().
2.  **Segmentation Mask**: The observation function `camera_target_cube_mask` filters the `segmentation` buffer to produce a binary mask of the target object based on its `target_geom_ids` [src/mjlab/tasks/manipulation/mdp/observations.py:130-154]().
3.  **Goal Conditioning**: This mask is concatenated with the visual input, allowing the CNN to attend to the correct object.

### Training with Vision
Vision-based tasks use the `SpatialSoftmaxCNNModel`. The configuration specifies `obs_groups` to map different observation streams (e.g., "actor" proprioception and "camera" pixels) to the model inputs [src/mjlab/tasks/manipulation/config/yam/rl_cfg.py:59-104]().

**Multi-Cube Logic Mapping**

| Logic Step | Implementation Entity | File |
| :--- | :--- | :--- |
| Random Target Selection | `MultiCubeLiftingCommand._resample_command` | [src/mjlab/tasks/manipulation/mdp/commands.py:187]() |
| Target Identification | `MultiCubeLiftingCommand.target_geom_ids` | [src/mjlab/tasks/manipulation/mdp/commands.py:162]() |
| Visual Masking | `manipulation_mdp.camera_target_cube_mask` | [src/mjlab/tasks/manipulation/mdp/observations.py:130]() |
| Multi-Cube Reward | `multi_cube_staged_position_reward` | [src/mjlab/tasks/manipulation/mdp/rewards.py:59]() |

Sources: [src/mjlab/tasks/manipulation/config/yam/env_cfgs.py:175-230](), [src/mjlab/tasks/manipulation/mdp/commands.py:118-200](), [src/mjlab/tasks/manipulation/mdp/observations.py:130-154]()

---

