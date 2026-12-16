<!-- source: DeepWiki mcp.deepwiki.com · repo PKU-MARL/DexterousHands · page 6 Customization and Extension · fetched 2026-12-07 -->

# Customization and Extension

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/Add-a-robotic-arm-drive-to-the-dexterous-hand.md](docs/Add-a-robotic-arm-drive-to-the-dexterous-hand.md)
- [docs/Change-the-type-of-dexterous-hand.md](docs/Change-the-type-of-dexterous-hand.md)
- [docs/customize-the-environment.md](docs/customize-the-environment.md)

</details>



This document explains how to extend the Bi-DexHands framework with custom components and environments. The framework is designed to be modular, allowing researchers to add new hand types, robotic arms, and create entirely new manipulation tasks.

For information about using existing environments, see [Task Environments](#4). For details on the training system, see [Training System](#3).

## Overview of Extension Points

The Bi-DexHands framework supports three main types of customization:

1. **Adding new dexterous hand types** - Replace the default Shadow Hand with other hand models like Allegro Hand
2. **Adding robotic arms** - Attach robotic arms to drive the dexterous hands for more realistic simulation
3. **Creating custom environments** - Design new manipulation tasks with custom objects and reward functions

```mermaid
flowchart TD
    subgraph "Customization Entry Points"
        HandType["Hand Type Customization"]
        RoboticArm["Robotic Arm Integration"]
        CustomEnv["Custom Environment Creation"]
    end
    
    subgraph "Implementation Steps"
        URDF["1. Prepare URDF/MJCF Model"]
        ActionSpace["2. Modify Action Space"]
        ObsSpace["3. Update Observation Space"]
        RewardFunc["4. Define Reward Function"]
        InitPos["5. Set Initial Positions"]
        Config["6. Create Configuration File"]
        Register["7. Register in Task Registry"]
    end
    
    HandType --> URDF
    HandType --> ActionSpace
    HandType --> ObsSpace
    HandType --> InitPos
    
    RoboticArm --> URDF
    RoboticArm --> ActionSpace
    RoboticArm --> ObsSpace
    RoboticArm --> InitPos
    
    CustomEnv --> URDF
    CustomEnv --> ActionSpace
    CustomEnv --> ObsSpace
    CustomEnv --> RewardFunc
    CustomEnv --> InitPos
    CustomEnv --> Config
    CustomEnv --> Register
    
    style HandType fill:#f9f9f9
    style RoboticArm fill:#f9f9f9
    style CustomEnv fill:#f9f9f9
```

Sources: 
- [docs/Change-the-type-of-dexterous-hand.md]()
- [docs/Add-a-robotic-arm-drive-to-the-dexterous-hand.md]()
- [docs/customize-the-environment.md]()

## Adding New Hand Types

The default dexterous hand in the framework is the Shadow Hand. You can replace it with other hand models such as Allegro Hand, TriFinger, or custom designs.

### Implementation Process

```mermaid
flowchart LR
    subgraph "Hand Type Customization Process"
        direction LR
        URDF["Prepare URDF/MJCF Model"] --> LoadModel["Load Model in Environment"]
        LoadModel --> ActionDim["Modify Action Dimensions"]
        ActionDim --> ObsDim["Update Observation Dimensions"]
        ObsDim --> DoFIndex["Adjust DoF Indices"]
        DoFIndex --> InitPos["Set Initial Positions"]
    end
    
    style URDF fill:#f9f9f9
    style LoadModel fill:#f9f9f9
    style ActionDim fill:#f9f9f9
    style ObsDim fill:#f9f9f9
    style DoFIndex fill:#f9f9f9
    style InitPos fill:#f9f9f9
```

Sources:
- [docs/Change-the-type-of-dexterous-hand.md:10-62]()

### Step 1: Prepare the Hand Model

First, prepare the URDF or MJCF model file for your dexterous hand. The model should include proper joint definitions, collision meshes, and visual meshes.

```python
# Example from AllegroHandOver
allegro_hand_asset_file = "urdf/allegro_hand_model/urdf/allegro_hand_r.urdf"
allegro_hand_another_asset_file = "urdf/allegro_hand_model/urdf/allegro_hand_r.urdf"
```

Sources:
- [docs/Change-the-type-of-dexterous-hand.md:11-15]()

### Step 2: Modify Action Dimensions

Update the action dimensions based on the degrees of freedom (DoF) of your hand model. For example, the Allegro Hand has 16 DoFs per hand compared to Shadow Hand's 24 DoFs.

```python
# Example from AllegroHandOver
if self.is_multi_agent:
    self.num_agents = 2
    self.cfg["env"]["numActions"] = 16  # 16 DoFs per hand
else:
    self.num_agents = 1
    self.cfg["env"]["numActions"] = 32  # 16 DoFs × 2 hands
```

Sources:
- [docs/Change-the-type-of-dexterous-hand.md:16-25]()

### Step 3: Update Observation Space

Modify the observation space to match the new hand's DoF structure. This includes updating action observation indices and object observation indices.

```python
# Example from AllegroHandOver
self.obs_buf[:, action_obs_start:action_obs_start + 16] = self.actions[:, :16]

# another_hand
another_hand_start = action_obs_start + 16
# ...
self.obs_buf[:, action_another_obs_start:action_another_obs_start + 16] = self.actions[:, 16:]

obj_obs_start = action_another_obs_start + 16  # 144
```

Sources:
- [docs/Change-the-type-of-dexterous-hand.md:26-36]()

### Step 4: Adjust DoF Indices and Limits

Update the target DoF positions and apply appropriate scaling and clamping based on the new hand's joint limits.

```python
# Example from AllegroHandOver
self.cur_targets[:, self.actuated_dof_indices] = scale(
    self.actions[:, :16],
    self.allegro_hand_dof_lower_limits[self.actuated_dof_indices], 
    self.allegro_hand_dof_upper_limits[self.actuated_dof_indices]
)
# Apply moving average for smoother motion
self.cur_targets[:, self.actuated_dof_indices] = self.act_moving_average * self.cur_targets[:,
                                                                                        self.actuated_dof_indices] + (1.0 - self.act_moving_average) * self.prev_targets[:, self.actuated_dof_indices]
# Clamp to joint limits
self.cur_targets[:, self.actuated_dof_indices] = tensor_clamp(
    self.cur_targets[:, self.actuated_dof_indices],
    self.allegro_hand_dof_lower_limits[self.actuated_dof_indices], 
    self.allegro_hand_dof_upper_limits[self.actuated_dof_indices]
)

# Repeat for the second hand
# ...
```

Sources:
- [docs/Change-the-type-of-dexterous-hand.md:37-52]()

### Step 5: Set Initial Positions

Define appropriate initial positions and orientations for the hands in the environment.

```python
# Example from AllegroHandOver
allegro_hand_start_pose = gymapi.Transform()
allegro_hand_start_pose.p = gymapi.Vec3(*get_axis_params(0.5, self.up_axis_idx))
allegro_hand_start_pose.r = gymapi.Quat().from_euler_zyx(1.571, -1.571, 0)

allegro_another_hand_start_pose = gymapi.Transform()
allegro_another_hand_start_pose.p = gymapi.Vec3(0, -0.4, 0.5)
allegro_another_hand_start_pose.r = gymapi.Quat().from_euler_zyx(-1.571, -1.571, 0)
```

Sources:
- [docs/Change-the-type-of-dexterous-hand.md:53-62]()

### Example Implementation

The framework includes an example implementation of Allegro Hand for the Hand Over task. You can run it with:

```
--task=AllegroHandOver --algo=ppo
```

Sources:
- [docs/Change-the-type-of-dexterous-hand.md:4]()

## Adding Robotic Arms

Adding a robotic arm to drive the dexterous hand makes the environment more realistic and is an important step for sim2real transfer. The framework supports attaching robotic arms like X-Arm 6 to the base of dexterous hands.

### Implementation Process

```mermaid
flowchart LR
    subgraph "Robotic Arm Integration Process"
        direction LR
        CombineModel["Combine Arm & Hand Models"] --> LoadModel["Load Combined Model"]
        LoadModel --> ActionDim["Expand Action Space"]
        ActionDim --> ControlMethod["Implement Control Method"]
        ControlMethod --> DoFLimits["Set DoF Limits"]
        DoFLimits --> InitPos["Configure Initial Positions"]
    end
    
    style CombineModel fill:#f9f9f9
    style LoadModel fill:#f9f9f9
    style ActionDim fill:#f9f9f9
    style ControlMethod fill:#f9f9f9
    style DoFLimits fill:#f9f9f9
    style InitPos fill:#f9f9f9
```

Sources:
- [docs/Add-a-robotic-arm-drive-to-the-dexterous-hand.md:10-46]()

### Step 1: Combine Model Files

Combine the URDF/MJCF model of the robotic arm with the dexterous hand model and load it in the environment.

```python
# Example from AllegroHandCatchUnderarm with X-Arm 6
allegro_hand_asset_file = "urdf/xarm_description/urdf/xarm6.urdf"
allegro_hand_another_asset_file = "urdf/xarm_description/urdf/xarm6.urdf"
```

Sources:
- [docs/Add-a-robotic-arm-drive-to-the-dexterous-hand.md:11-15]()

### Step 2: Implement Control Method

Choose a control method for the robotic arm. The example uses DoF velocity as the action, but other methods like inverse kinematics (IK) can also be implemented.

```python
# Example from AllegroHandCatchUnderarm with X-Arm 6
# x-arm control using velocity
targets = self.prev_targets[:, :6] + self.allegro_hand_dof_speed_scale * self.dt * self.actions[:, :6]
self.cur_targets[:, :6] = tensor_clamp(
    targets,
    self.allegro_hand_dof_lower_limits[:6], 
    self.allegro_hand_dof_upper_limits[:6]
)

# Allegro hand control (position control)
self.cur_targets[:, self.actuated_dof_indices + 6] = scale(
    self.actions[:, 6:22],
    self.allegro_hand_dof_lower_limits[self.actuated_dof_indices + 6], 
    self.allegro_hand_dof_upper_limits[self.actuated_dof_indices + 6]
)
self.cur_targets[:, self.actuated_dof_indices + 6] = tensor_clamp(
    self.cur_targets[:, self.actuated_dof_indices + 6],
    self.allegro_hand_dof_lower_limits[self.actuated_dof_indices + 6], 
    self.allegro_hand_dof_upper_limits[self.actuated_dof_indices + 6]
)

# Repeat for second arm and hand
# ...
```

Sources:
- [docs/Add-a-robotic-arm-drive-to-the-dexterous-hand.md:17-37]()

### Step 3: Set Initial DoF Positions

Configure the initial DoF positions for the robotic arm to ensure it starts in a suitable pose.

```python
# Example from AllegroHandCatchUnderarm with X-Arm 6
# create some wrapper tensors for different slices
self.allegro_hand_default_dof_pos = torch.zeros(self.num_allegro_hand_dofs, dtype=torch.float, device=self.device)
self.allegro_hand_default_dof_pos[:6] = torch.tensor([0, 0, -1, 3.14, 0.57, 3.14], dtype=torch.float, device=self.device)
```

Sources:
- [docs/Add-a-robotic-arm-drive-to-the-dexterous-hand.md:41-46]()

### Example Implementation

The framework includes an example implementation of an Allegro Hand with X-Arm 6 for the Catch Underarm task. You can run it with:

```
--task=AllegroHandCatchUnderarm --algo=ppo
```

Sources:
- [docs/Add-a-robotic-arm-drive-to-the-dexterous-hand.md:4]()

## Creating Custom Environments

You can create entirely new manipulation tasks with custom objects, reward functions, and success criteria. The framework provides a flexible architecture for defining new tasks.

### Implementation Process

```mermaid
flowchart TD
    subgraph "Custom Environment Creation Process"
        CreatePy["1. Create Task .py File"] --> CreateYaml["2. Create Config .yaml File"]
        CreateYaml --> RegisterTask["3. Register Task in parse_task.py"]
        RegisterTask --> ImportTask["4. Import Task Class"]
        ImportTask --> ImplementTask["5. Implement Task Logic"]
    end
    
    subgraph "Task Implementation Details"
        ObjectModel["Select/Create Object Models"]
        RewardDesign["Design Reward Function"]
        ObsSpace["Define Observation Space"]
        ActionSpace["Configure Action Space"]
        ResetLogic["Implement Reset Logic"]
        SuccessCriteria["Define Success Criteria"]
    end
    
    ImplementTask --> ObjectModel
    ImplementTask --> RewardDesign
    ImplementTask --> ObsSpace
    ImplementTask --> ActionSpace
    ImplementTask --> ResetLogic
    ImplementTask --> SuccessCriteria
    
    style CreatePy fill:#f9f9f9
    style CreateYaml fill:#f9f9f9
    style RegisterTask fill:#f9f9f9
    style ImportTask fill:#f9f9f9
    style ImplementTask fill:#f9f9f9
```

Sources:
- [docs/customize-the-environment.md:111-134]()

### Step 1: Create Task Python File

Create a new Python file in the `bidexhands/tasks/` directory that defines your task class, inheriting from `BaseTask`.

```python
# Example: bidexhands/tasks/shadow_hand_custom_task.py
class ShadowHandCustomTask(BaseTask):
    def __init__(self, cfg, sim_params, physics_engine, device_type, device_id, headless, agent_index=[[[0, 1], [2, 3]], [[0, 1], [2, 3]]], is_multi_agent=False):
        super().__init__(cfg, sim_params, physics_engine, device_type, device_id, headless, agent_index, is_multi_agent)
        # Task-specific initialization
        # ...
```

Sources:
- [docs/customize-the-environment.md:113-117]()

### Step 2: Create Configuration File

Create a YAML configuration file in the `bidexhands/cfg/` directory for your task.

```yaml
# Example: bidexhands/cfg/shadow_hand_custom_task.yaml
# Task-specific parameters
env:
  numEnvs: 4096
  envSpacing: 1.5
  episodeLength: 200
  enableDebugVis: False
  # ...
```

Sources:
- [docs/customize-the-environment.md:118-121]()

### Step 3: Register Task in Task Registry

Add your task name to the list of supported tasks in `bidexhands/utils/parse_task.py`.

```python
# In bidexhands/utils/parse_task.py
if args.task in ["ShadowHandOver", "ShadowHandCatchUnderarm", "ShadowHandTwoCatchUnderarm",
                "ShadowHandCatchAbreast", "ShadowHandReOrientation",
                "ShadowHandLiftUnderarm", "ShadowHandCatchOver2Underarm", 
                "ShadowHandBottleCap", "ShadowHandDoorCloseInward", 
                "ShadowHandDoorOpenInward", "ShadowHandDoorOpenOutward", 
                "ShadowHandKettle", "ShadowHandPen", "ShadowHandBlockStack", 
                "ShadowHandSwitch", "ShadowHandPushBlock", "ShadowHandSwingCup", 
                "ShadowHandGraspAndPlace", "ShadowHandScissors", "ShadowHandCustomTask"]:
    # ...
```

Sources:
- [docs/customize-the-environment.md:122-129]()

### Step 4: Import Task Class

Import your task class in `bidexhands/utils/parse_task.py`.

```python
# In bidexhands/utils/parse_task.py
from bidexhands.tasks.shadow_hand_custom_task import ShadowHandCustomTask
```

Sources:
- [docs/customize-the-environment.md:130-133]()

### Step 5: Implement Task Logic

Implement the core logic of your task, including:

#### Object Selection and Integration

You can use objects from the YCB dataset or Sapien dataset, or create custom objects.

For YCB dataset objects (suitable for catching tasks):

```python
# Add object path to asset_files_dict
self.asset_files_dict = {
    "block": "urdf/objects/cube_multicolor.urdf",
    "egg": "mjcf/open_ai_assets/hand/egg.xml",
    "pen": "mjcf/open_ai_assets/hand/pen.xml",
    "ycb/banana": "urdf/ycb/011_banana/011_banana.urdf",
    "ycb/can": "urdf/ycb/010_potted_meat_can/010_potted_meat_can.urdf",
    # ...
}
```

For Sapien dataset objects (suitable for manipulation tasks):

```python
# Handle multiple DoFs and auxiliary grasping points
# Get body poses for auxiliary points
self.handle_pos = self.rigid_body_states[:, 26 * 2 + 3, 0:3]
self.handle_rot = self.rigid_body_states[:, 26 * 2 + 3, 3:7]

# Define auxiliary grasping points relative to the body
self.handle_pos = self.handle_pos + quat_apply(
    self.handle_rot, 
    to_torch([0, 1, 0], device=self.device).repeat(self.num_envs, 1) * -0.5
)
```

Sources:
- [docs/customize-the-environment.md:8-109]()

#### Observation Space

Define the observation space for your task, including hand state, object state, and goal information.

```python
# Example observation space setup
def compute_observations(self):
    self.obs_buf[:, 0:self.num_shadow_hand_dofs] = self.shadow_hand_dof_pos
    self.obs_buf[:, self.num_shadow_hand_dofs:2*self.num_shadow_hand_dofs] = self.shadow_hand_dof_vel
    
    # Add object pose and velocity
    self.obs_buf[:, 3*self.num_shadow_hand_dofs:3*self.num_shadow_hand_dofs + 7] = self.object_pose
    self.obs_buf[:, 3*self.num_shadow_hand_dofs + 7:3*self.num_shadow_hand_dofs + 10] = self.object_linvel
    
    # Add goal information
    # ...
    
    return self.obs_buf
```

#### Reward Function

Design a reward function that guides the agent toward successful task completion.

```python
# Example reward function
def compute_reward(self, actions):
    # Distance from hand to object
    self.rew_buf[:], self.reset_buf[:] = compute_hand_reward(
        self.object_pos,
        self.target_pos,
        self.object_rot,
        self.target_rot,
        self.shadow_hand_ff_pos,
        self.shadow_hand_mf_pos,
        self.shadow_hand_rf_pos,
        self.shadow_hand_lf_pos,
        self.shadow_hand_th_pos,
        self.reset_buf,
        self.progress_buf,
        self.rewards,
        self.max_episode_length,
        self.object_scale,
        self.target_scale,
        self.success_tolerance,
        self.reach_goal_bonus,
        self.fall_dist,
        self.fall_penalty,
        self.rotation_weight,
        self.distance_weight,
        self.action_penalty_weight,
        self.finger_distance_weight,
        self.finger_close_weight,
        self.device
    )
    
    return self.rew_buf
```

#### Reset Logic

Implement the reset logic for your environment, handling object placement and state initialization.

```python
# Example reset logic
def reset_target_pose(self, env_ids):
    # Reset target and object positions
    pos = torch.zeros((len(env_ids), 3), device=self.device)
    pos[:, 0] = 0.55 + 0.1 * torch.rand(len(env_ids), device=self.device)
    pos[:, 1] = 0.0 + 0.2 * torch.rand(len(env_ids), device=self.device)
    pos[:, 2] = 0.65 + 0.1 * torch.rand(len(env_ids), device=self.device)
    
    self.target_pos[env_ids, :] = pos
    self.target_rot[env_ids, :] = quat_from_euler_xyz(
        torch.zeros(len(env_ids), device=self.device),
        torch.zeros(len(env_ids), device=self.device),
        torch.zeros(len(env_ids), device=self.device)
    )
    
    # Reset object DoFs if applicable
    if hasattr(self, 'object_dof_pos'):
        self.object_dof_pos[env_ids, :] = torch.zeros((len(env_ids), self.num_object_dofs), device=self.device)
        self.object_dof_vel[env_ids, :] = torch.zeros((len(env_ids), self.num_object_dofs), device=self.device)
```

Sources:
- [docs/customize-the-environment.md:96-109]()

### Handling Special Cases

#### Object Size Adjustment

If an object is too large for the hand to manipulate, you can adjust its scale:

```python
self.gym.set_actor_scale(env_ptr, object_handle, 0.3)
```

#### Initial Position Adjustment

Adjust the initial positions of objects and targets to ensure they're reachable:

```python
object_start_pose = gymapi.Transform()
object_start_pose.p = gymapi.Vec3()
object_start_pose.r = gymapi.Quat().from_euler_zyx(0, -0.7, 0)
pose_dx, pose_dy, pose_dz = -0, 0.45, -0.0

object_start_pose.p.x = shadow_hand_start_pose.p.x + pose_dx
object_start_pose.p.y = shadow_hand_start_pose.p.y + pose_dy
object_start_pose.p.z = shadow_hand_start_pose.p.z + pose_dz
```

#### Handling Multiple DoFs

For objects with multiple joints, handle aggregate body errors and DoF force acquisition:

```python
# Compute aggregate size
max_agg_bodies = self.num_shadow_hand_bodies * 2 + 2
max_agg_shapes = self.num_shadow_hand_shapes * 2 + 2

# Handle DoF force tensor for objects with additional DoFs
dof_force_tensor = self.gym.acquire_dof_force_tensor(self.sim)
self.dof_force_tensor = gymtorch.wrap_tensor(dof_force_tensor).view(self.num_envs, self.num_shadow_hand_dofs * 2 + 4)
self.dof_force_tensor = self.dof_force_tensor[:, :48]  # Exclude object DoFs if needed
```

Sources:
- [docs/customize-the-environment.md:47-59]()

## Debugging Custom Environments

The framework provides debugging visualization tools to help with environment development.

### Enabling Debug Visualization

Enable debug visualization in your task's configuration file:

```yaml
# In bidexhands/cfg/your_task.yaml
env:
  enableDebugVis: True
```

This allows you to visualize auxiliary points, target positions, and other important elements in the environment.

Sources:
- [docs/customize-the-environment.md:88-91]()

### Visualizing Auxiliary Points

You can visualize auxiliary points like grasping targets to fine-tune their positions:

```python
# In your task's compute_observations method
if self.cfg["env"]["enableDebugVis"]:
    # Draw debug visualization for auxiliary points
    self.gym.clear_lines(self.viewer)
    self.gym.add_lines(
        self.viewer,
        self.envs[0],
        self.num_envs,
        self.debug_pos.cpu().numpy(),
        self.debug_colors,
        1.0
    )
```

Sources:
- [docs/customize-the-environment.md:92-96]()

## Summary

The Bi-DexHands framework provides a flexible architecture for customization and extension. By following the guidelines in this document, you can:

1. Add new dexterous hand types by replacing the default Shadow Hand with other models
2. Integrate robotic arms to drive the dexterous hands for more realistic simulation
3. Create entirely new manipulation tasks with custom objects and reward functions

These extension capabilities allow researchers to explore a wide range of dexterous manipulation scenarios and advance the state of the art in reinforcement learning for robotic manipulation.

---

