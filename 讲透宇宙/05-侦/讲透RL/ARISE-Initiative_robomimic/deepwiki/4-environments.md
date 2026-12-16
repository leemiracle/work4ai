<!-- source: DeepWiki mcp.deepwiki.com · repo ARISE-Initiative/robomimic · page 4 Environments · fetched 2026-11-13 -->

# Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [robomimic/__init__.py](robomimic/__init__.py)
- [robomimic/envs/env_robosuite.py](robomimic/envs/env_robosuite.py)
- [robomimic/scripts/download_datasets.py](robomimic/scripts/download_datasets.py)
- [robomimic/utils/test_utils.py](robomimic/utils/test_utils.py)

</details>



The Environments module provides standardized wrappers for simulation platforms, enabling consistent environment interaction for training and dataset creation. The primary implementation is `EnvRobosuite`, which wraps robosuite environments with support for multiple versions (v0.3, v1.2, v1.4, v1.5+).

For information about how environments are created from dataset metadata, see [Environment Creation and Metadata](#4.3).

## Environment Architecture Overview

The environment system uses an abstract base class `EnvBase` (from `robomimic.envs.env_base`) that defines the standard interface. Concrete implementations wrap specific simulators while preserving simulator-specific features.

**Environment Class Hierarchy**

```mermaid
graph TD
    EnvBase["EnvBase<br/>(robomimic.envs.env_base)"] --> EnvRobosuite["EnvRobosuite<br/>(env_robosuite.py:45)"]
    EnvBase --> EnvGibsonMOMART["EnvGibsonMOMART<br/>(env_ig_momart.py)<br/>DEPRECATED"]
    
    EnvRobosuite --> robosuite["robosuite.make()"]
    EnvGibsonMOMART --> igibson["iGibson"]
    
    EnvBase --> methods["Interface Methods"]
    methods --> step["step(action)"]
    methods --> reset["reset()"]
    methods --> reset_to["reset_to(state)"]
    methods --> get_observation["get_observation()"]
    methods --> get_state["get_state()"]
    methods --> is_success["is_success()"]
    methods --> render["render(mode)"]
    methods --> serialize["serialize()"]
```

Sources: [robomimic/envs/env_robosuite.py:45-568]()

## Environment Types

Environments are identified by an `EnvType` enumeration (from `robomimic.envs.env_base.EB`):

| Type | Constant | Implementation | Status |
|------|----------|----------------|--------|
| Robosuite | `EB.EnvType.ROBOSUITE_TYPE` | `EnvRobosuite` | Active |
| iGibson MOMART | `EB.EnvType.IG_MOMART_TYPE` | `EnvGibsonMOMART` | Deprecated |

The `type` property returns the environment type identifier, used for environment deserialization and factory methods.

Sources: [robomimic/envs/env_robosuite.py:428-433]()

## EnvRobosuite Implementation

### Initialization and Version Handling

`EnvRobosuite.__init__()` creates environments with version-specific handling:

```mermaid
graph TD
    init["__init__()<br/>(env_robosuite.py:47)"] --> version_check["Version Check<br/>self._is_v1<br/>(line 80)"]
    version_check --> v1_check{"robosuite v1.x?"}
    
    v1_check -->|Yes| v15_check{"v1.5+?"}
    v1_check -->|No| v03["v0.3 Config<br/>(lines 108-111)"]
    
    v15_check -->|Yes| v15_config["v1.5+ Config<br/>renderer='mujoco'<br/>(lines 95-96)"]
    v15_check -->|No| v12_config["v1.2-v1.4 Config"]
    
    v15_config --> make_env["robosuite.make()<br/>(line 116)"]
    v12_config --> make_env
    v03 --> make_env
    
    make_env --> obs_setup["Setup Observables<br/>modify_observable()<br/>(lines 120-124)"]
```

**Constructor Parameters** ([robomimic/envs/env_robosuite.py:47-76]()):

| Parameter | Type | Description |
|-----------|------|-------------|
| `env_name` | str | Name of robosuite environment (e.g., "Lift", "Can") |
| `render` | bool | Enable on-screen rendering |
| `render_offscreen` | bool | Enable off-screen rendering (auto-enabled if `use_image_obs=True`) |
| `use_image_obs` | bool | Include RGB image observations in `step()` |
| `use_depth_obs` | bool | Include depth observations in `step()` |
| `lang` | str/None | Language description for environment (optional) |
| `**kwargs` | dict | Additional robosuite environment arguments |

The constructor performs version-specific configuration:
- **v1.5+**: Sets `renderer="mujoco"` for on-screen rendering ([line 96]())
- **v1.2-v1.4**: Uses EGL GPU device selection for offscreen rendering ([lines 100-106]())
- **v0.3**: Renames `camera_depths` to `camera_depth` ([lines 110-111]())

Sources: [robomimic/envs/env_robosuite.py:47-125]()

### Creating Environments for Data Processing

The `create_for_data_processing()` classmethod simplifies environment creation for dataset operations:

```python
env = EnvRobosuite.create_for_data_processing(
    env_name="Lift",
    camera_names=["agentview", "robot0_eye_in_hand"],
    camera_height=84,
    camera_width=84,
    reward_shaping=True,
    use_depth_obs=False,
)
```

This method ([robomimic/envs/env_robosuite.py:464-545]()):
1. Configures camera parameters based on robosuite version
2. Initializes `ObsUtils` with image/depth modality specifications
3. Returns a configured `EnvRobosuite` instance

Sources: [robomimic/envs/env_robosuite.py:464-545]()

## Core Environment Methods

### step() - Environment Step

**Method**: `step(action)` ([robomimic/envs/env_robosuite.py:126-142]())

Takes an action and advances the environment by one timestep.

```python
obs, reward, done, info = env.step(action)
```

**Returns**:
- `obs` (dict): Observation dictionary from `get_observation()`
- `reward` (float): Reward value from `env.env.reward()`
- `done` (bool): Always `False` for robosuite (fixed horizon rollouts)
- `info` (dict): Contains `"is_success"` from `is_success()` method

Sources: [robomimic/envs/env_robosuite.py:126-142]()

### reset() - Environment Reset

**Method**: `reset(unset_ep_meta=True)` ([robomimic/envs/env_robosuite.py:144-160]())

Resets environment to initial state.

```python
obs = env.reset()
```

**Parameters**:
- `unset_ep_meta` (bool): For v1.5+, whether to clear previously set episode metadata

For robosuite v1.5+, calls `env.unset_ep_meta()` if `unset_ep_meta=True` to reset any episode-specific metadata.

Sources: [robomimic/envs/env_robosuite.py:144-160]()

### reset_to() - State Restoration

**Method**: `reset_to(state)` ([robomimic/envs/env_robosuite.py:162-212]())

Resets environment to a specific saved state. Critical for dataset replay and deterministic evaluation.

```python
state = env.get_state()  # Save current state
# ... later ...
obs = env.reset_to(state)  # Restore exact state
```

**State Dictionary Keys**:
- `"model"` (str): MuJoCo XML model definition
- `"states"` (np.ndarray): Flattened simulator state
- `"ep_meta"` (str): JSON-encoded episode metadata (v1.5+ only)
- `"goal"` (dict): Goal specification (optional)

The method handles version-specific XML postprocessing:
- **v1.2-v1.3**: Uses `postprocess_model_xml()` ([line 192]())
- **v1.4+**: Uses `edit_model_xml()` ([line 195]())

Sources: [robomimic/envs/env_robosuite.py:162-212]()

### render() - Visualization

**Method**: `render(mode="human", height=None, width=None, camera_name=None)` ([robomimic/envs/env_robosuite.py:214-239]())

Renders environment visualization.

**Modes**:
- `"human"`: On-screen rendering via `env.render()`
- `"rgb_array"`: Off-screen rendering, returns `(height, width, 3)` RGB array

Images are flipped vertically (`::-1`) to correct MuJoCo's coordinate convention ([line 237]()).

Sources: [robomimic/envs/env_robosuite.py:214-239]()

### is_success() - Task Success Checking

**Method**: `is_success()` ([robomimic/envs/env_robosuite.py:401-411]())

Returns success status dictionary with at least a `"task"` key indicating overall success.

```python
success_dict = env.is_success()
# Returns: {"task": True/False, ...}
```

Sources: [robomimic/envs/env_robosuite.py:401-411]()

## Observation Processing

### get_observation() - Observation Dictionary Construction

**Method**: `get_observation(di=None)` ([robomimic/envs/env_robosuite.py:241-287]())

Constructs standardized observation dictionary from raw robosuite observations.

**Observation Processing Pipeline**:

```mermaid
graph LR
    raw["Raw robosuite obs<br/>env._get_observations()"] --> process["get_observation()"]
    
    process --> rgb_check{"RGB key in<br/>ObsUtils?"}
    process --> depth_check{"Depth key in<br/>ObsUtils?"}
    process --> robot_obs["Robot observations"]
    
    rgb_check -->|Yes| rgb_flip["Flip vertically<br/>di[k][::-1]<br/>(line 255)"]
    depth_check -->|Yes| depth_proc["Process depth<br/>(lines 256-263)"]
    
    depth_proc --> depth_flip["Flip vertically"]
    depth_proc --> add_channel["Add channel dim<br/>if needed"]
    depth_proc --> scale_depth["get_real_depth_map()<br/>(line 263)"]
    
    rgb_flip --> output["Observation dict"]
    scale_depth --> output
    robot_obs --> output
```

**Observation Types** ([robomimic/envs/env_robosuite.py:241-287]()):

| Category | Keys | Processing |
|----------|------|------------|
| RGB Images | `*_image` (e.g., `agentview_image`) | Vertical flip (line 255) |
| Depth Images | `*_depth` (e.g., `agentview_depth`) | Vertical flip + channel handling + depth scaling (lines 256-263) |
| Objects | `"object"` | From `di["object-state"]` (line 267) |
| Proprioception (v1.x) | Robot-specific (e.g., `robot0_joint_pos`) | Extracted per robot (lines 270-277) |
| Proprioception (v0.3) | `"proprio"`, `"eef_pos"`, `"eef_quat"`, `"gripper_qpos"` | Direct from robot state (lines 279-283) |
| Language | `LangUtils.LANG_EMB_OBS_KEY` | Language embedding (lines 285-286) |

Sources: [robomimic/envs/env_robosuite.py:241-287]()

### Depth Image Processing

**Method**: `get_real_depth_map(depth_map)` ([robomimic/envs/env_robosuite.py:289-300]())

Converts normalized MuJoCo depth values `[0, 1]` to real-world depth in meters using the formula:

```
real_depth = near / (1.0 - depth_map * (1.0 - near / far))
```

Where:
- `near = sim.model.vis.map.znear * extent`
- `far = sim.model.vis.map.zfar * extent`
- `extent = sim.model.stat.extent`

This is required because older robosuite versions return normalized depth values instead of real distances.

Sources: [robomimic/envs/env_robosuite.py:289-300]()

## Camera Utilities

`EnvRobosuite` provides camera intrinsic and extrinsic matrix computation for 3D vision tasks.

### Camera Intrinsic Matrix

**Method**: `get_camera_intrinsic_matrix(camera_name, camera_height, camera_width)` ([robomimic/envs/env_robosuite.py:302-316]())

Computes the 3×3 camera intrinsic matrix **K** using the pinhole camera model:

```
K = [[f,  0,  cx],
     [0,  f,  cy],
     [0,  0,  1 ]]
```

Where:
- `f = 0.5 * camera_height / tan(fovy * π / 360)` (focal length)
- `cx = camera_width / 2` (principal point x)
- `cy = camera_height / 2` (principal point y)
- `fovy` is extracted from `sim.model.cam_fovy[cam_id]`

Sources: [robomimic/envs/env_robosuite.py:302-316]()

### Camera Extrinsic Matrix

**Method**: `get_camera_extrinsic_matrix(camera_name)` ([robomimic/envs/env_robosuite.py:318-341]())

Returns 4×4 homogeneous transformation matrix representing camera pose in world frame.

Applies axis correction ([lines 337-340]()) to align with standard camera convention:
- x-axis: along camera view
- y-axis: perpendicular to view
- z-axis: along viewpoint direction

Sources: [robomimic/envs/env_robosuite.py:318-341]()

### Camera Transform Matrix

**Method**: `get_camera_transform_matrix(camera_name, camera_height, camera_width)` ([robomimic/envs/env_robosuite.py:343-361]())

Computes combined transformation matrix for projecting 3D world coordinates to 2D pixel coordinates:

```python
transform = K_4x4 @ pose_inv(extrinsic)
```

This transforms points from world frame → camera frame → image plane.

Sources: [robomimic/envs/env_robosuite.py:343-361]()

## Environment Serialization and Metadata

### serialize() - Environment Metadata

**Method**: `serialize()` ([robomimic/envs/env_robosuite.py:451-462]())

Returns environment metadata dictionary containing all information needed to reconstruct the environment:

```python
metadata = env.serialize()
# Returns:
# {
#     "env_name": "Lift",
#     "env_version": "1.5.0",
#     "type": EB.EnvType.ROBOSUITE_TYPE,
#     "env_kwargs": {...}  # All kwargs from __init__
# }
```

This metadata is stored in HDF5 datasets (see [Dataset Structure](#3.2)) and used to recreate environments during training/evaluation.

**Metadata Structure**:

| Field | Description | Source |
|-------|-------------|--------|
| `env_name` | Environment name (e.g., "Lift") | `self.name` property |
| `env_version` | Robosuite version string | `self.version` property |
| `type` | Environment type enum | `self.type` property |
| `env_kwargs` | Initialization kwargs | `self._init_kwargs` |

Sources: [robomimic/envs/env_robosuite.py:451-462]()

### Environment Properties

**Property**: `name` ([robomimic/envs/env_robosuite.py:420-425]()) - Returns environment name string

**Property**: `version` ([robomimic/envs/env_robosuite.py:444-449]()) - Returns robosuite version (e.g., "1.5.0")

**Property**: `type` ([robomimic/envs/env_robosuite.py:427-433]()) - Returns `EB.EnvType.ROBOSUITE_TYPE`

**Property**: `action_dimension` ([robomimic/envs/env_robosuite.py:413-418]()) - Returns action space dimension

**Property**: `is_v15_or_higher` ([robomimic/envs/env_robosuite.py:435-442]()) - Version check for v1.5+ features

Sources: [robomimic/envs/env_robosuite.py:413-462]()

## Common Use Cases

### Integration with Training

Environments are typically created at the beginning of a training run and used for both training and evaluation:

```python
# Create environment from configuration
env = EnvRobosuite(env_name="Lift", **config.environment)

# Use for algorithm training
for episode in range(num_episodes):
    obs = env.reset()
    done = False
    while not done:
        action = policy(obs)
        obs, reward, done, info = env.step(action)
        # Update policy...
```

### Dataset Creation

Environments are also used for creating and processing datasets:

```python
# Create environment for dataset processing
env = EnvRobosuite.create_for_data_processing(
    env_name="Lift",
    camera_names=["agentview"],
    camera_height=84,
    camera_width=84,
    reward_shaping=True
)

# Use for recording demonstrations or processing existing ones
# ...
```

Sources: [robomimic/envs/env_robosuite.py:454-536](), [robomimic/envs/env_ig_momart.py:331-372]()

## Available Environments

The following environments are available through the robomimic wrappers:

### Robosuite Environments

All robosuite environments (e.g., Lift, Can, Square, Transport, Tool Hang) are supported. Additional environments from extensions like MimicGen and RoboCasa are also supported when those packages are installed.

Sources: [robomimic/scripts/download_datasets.py:53](), [robomimic/envs/env_robosuite.py:12-26]()

### iGibson MOMART Environments

Currently, the `SemanticOrganizeAndFetch` environment from iGibson used in the MOMART paper is supported.

Sources: [robomimic/envs/env_ig_momart.py:24-26]()

---

