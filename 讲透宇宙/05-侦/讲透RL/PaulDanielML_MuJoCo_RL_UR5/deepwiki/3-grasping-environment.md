<!-- source: DeepWiki mcp.deepwiki.com · repo PaulDanielML/MuJoCo_RL_UR5 · page 3 Grasping Environment · fetched 2026-12-07 -->

# Grasping Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [gym_grasper/envs/GraspingEnv.py](gym_grasper/envs/GraspingEnv.py)

</details>



## Purpose and Scope

The Grasping Environment provides a reinforcement learning compatible interface for training agents to perform robotic pick and place tasks using visual observations. This page documents the `GraspEnv` class, which is a custom Gym environment that handles the observation-action loop, reward calculation, and interaction with the MuJoCo physics simulation through the MJ_Controller. For information about the low-level control mechanisms, see [MuJoCo Controller](#3.1).

## Overview

The Grasping Environment is the bridge between reinforcement learning agents and the simulated robotic arm. It provides an interface consistent with OpenAI Gym standards while abstracting the complexities of robotic control.

```mermaid
graph TD
    subgraph "GraspEnv Class Components"
        Init["__init__()"]
        Step["step()"]
        Reset["reset_model()"]
        GetObs["get_observation()"]
        MoveGrasp["move_and_grasp()"]
        ActionSpace["_set_action_space()"]
    end

    subgraph "External Components"
        Agent["RL Agent"]
        MJController["MJ_Controller"]
        MuJocoSim["MuJoCo Simulation"]
    end

    Agent --"action (pixel coordinates + rotation)"--> Step
    Step --"move robot to grasp position"--> MoveGrasp
    MoveGrasp --"control commands"--> MJController
    MJController --"low-level control"--> MuJocoSim
    MuJocoSim --"simulation state"--> MJController
    Step --"request observation"--> GetObs
    GetObs --"capture camera images"--> MJController
    Reset --"reset simulation state"--> MuJocoSim
    Reset --"request initial observation"--> GetObs
    Step --"observation, reward, done, info"--> Agent
    Init --"initialize"--> ActionSpace
    Init --"create controller"--> MJController
```

Sources: [gym_grasper/envs/GraspingEnv.py:24-57](gym_grasper/envs/GraspingEnv.py:24-57)

## Environment Configuration

The Grasping Environment can be configured with various parameters to suit different experimental needs.

### Initialization Parameters

| Parameter | Description | Default |
|-----------|-------------|---------|
| `file` | XML model file path for MuJoCo simulation | `/UR5+gripper/UR5gripper_2_finger_many_objects.xml` |
| `image_width` | Width of observation images (pixels) | 200 |
| `image_height` | Height of observation images (pixels) | 200 |
| `show_obs` | Whether to display observations in a window | True |
| `demo` | Run in demo mode (affects waiting times) | False |
| `render` | Whether to render the simulation | False |

The `file` parameter specifies which MuJoCo XML model to load, determining the robot configuration and objects present in the scene. The image dimensions affect both the observation space and the precision of the action space.

Sources: [gym_grasper/envs/GraspingEnv.py:28-37](gym_grasper/envs/GraspingEnv.py:28-37)

## Observation Space

The environment provides RGB-D (color + depth) observations representing a top-down view of the workspace.

```mermaid
graph LR
    subgraph "Observation Dictionary"
        RGB["rgb: [height, width, 3]<br>RGB image array"]
        Depth["depth: [height, width]<br>Depth image array in meters"]
    end

    GetObs["get_observation()"] --"captures images"--> Controller["controller.get_image_data()"]
    Controller --"returns raw images"--> Process["Process images"]
    Process --"rgb and depth values"--> RGB
    Process --"processed depth values"--> Depth
    RGB --"combined into observation"--> ObsDict["Observation Dictionary"]
    Depth --"combined into observation"--> ObsDict
```

The observation is a dictionary with two keys:
- `rgb`: A numpy array of shape `(image_height, image_width, 3)` containing RGB pixel values
- `depth`: A numpy array of shape `(image_height, image_width)` containing depth values in meters

The depth values are converted from normalized MuJoCo depth values to meters using the `depth_2_meters` method of the MJ_Controller.

Sources: [gym_grasper/envs/GraspingEnv.py:389-406](gym_grasper/envs/GraspingEnv.py:389-406)

## Action Space

The environment supports two types of action spaces:

1. **Discrete Action Space**: A single integer representing a pixel coordinate in the observation image.
   - Size: `image_width * image_height` (e.g., 40,000 for 200×200 images)
   - The integer is converted to x-y coordinates using modulo and division operations

2. **Multidiscrete Action Space**: A tuple of two values:
   - First value: Pixel coordinate (as in the discrete case)
   - Second value: Rotation angle selection from the predefined set: 0°, 30°, 60°, 90°, -30°, -60°

The action space is set using the `_set_action_space` method:

```mermaid
graph TD
    subgraph "Action Space Configuration"
        ActionSpace["_set_action_space()"]
        DiscreteAS["spaces.Discrete<br>(width * height)"]
        MultiDiscreteAS["spaces.MultiDiscrete<br>([width * height, num_rotations])"]
    end

    ActionSpace --"if action_space_type == 'discrete'"--> DiscreteAS
    ActionSpace --"if action_space_type == 'multidiscrete'"--> MultiDiscreteAS
    
    subgraph "Step Method Processing"
        Action["Agent Action"]
        ProcessDiscrete["x = action % width<br>y = action // width"]
        ProcessMulti["x = action[0] % width<br>y = action[0] // width<br>rotation = action[1]"]
        WorldCoords["Convert to World Coordinates<br>pixel_2_world(x, y, depth)"]
    end
    
    Action --"if discrete"--> ProcessDiscrete
    Action --"if multidiscrete"--> ProcessMulti
    ProcessDiscrete --"get x,y coordinates"--> WorldCoords
    ProcessMulti --"get x,y coordinates and rotation"--> WorldCoords
```

Sources: [gym_grasper/envs/GraspingEnv.py:158-167](gym_grasper/envs/GraspingEnv.py:158-167), [gym_grasper/envs/GraspingEnv.py:90-97](gym_grasper/envs/GraspingEnv.py:90-97)

## Reward Structure

The Grasping Environment uses a binary reward structure:

- **0**: Given when the grasp attempt fails (no object is successfully grasped and lifted)
- **1**: Given when the grasp attempt succeeds (an object is successfully grasped and lifted)

The success of a grasp is determined by checking if an object remains between the gripper fingers after executing the grasp sequence and moving to the drop location.

Sources: [gym_grasper/envs/GraspingEnv.py:142-142](gym_grasper/envs/GraspingEnv.py:142-142), [gym_grasper/envs/GraspingEnv.py:323-327](gym_grasper/envs/GraspingEnv.py:323-327)

## Core Functionality

### Step Method Workflow

The `step` method is the central function of the environment that processes actions and returns the next observation, reward, done flag, and information dictionary.

```mermaid
flowchart TD
    Start["step(action)"] --> CheckInit{"Is environment<br>initialized?"}
    CheckInit --"No"--> ReturnZeros["Return zero observation<br>and reward"]
    CheckInit --"Yes"--> ProcessAction["Process action into<br>pixel coordinates and rotation"]
    ProcessAction --> GetDepth["Get depth value at<br>selected pixel"]
    GetDepth --> PixelToWorld["Convert pixel to<br>world coordinates"]
    PixelToWorld --> CheckDepth{"Check if depth<br>value is valid"}
    CheckDepth --"Invalid"--> ReturnZero["Return 0 reward"]
    CheckDepth --"Valid"--> MoveGrasp["Execute move_and_grasp<br>with coordinates and rotation"]
    MoveGrasp --> CheckGrasp{"Was grasp<br>successful?"}
    CheckGrasp --"Yes"--> ReturnOne["Return 1 reward"]
    CheckGrasp --"No"--> ReturnZeroR["Return 0 reward"]
    ReturnOne --> GetNewObs["Get new observation"]
    ReturnZeroR --> GetNewObs
    ReturnZero --> GetNewObs
    GetNewObs --> Return["Return observation,<br>reward, done, info"]
```

The step method:
1. Processes the action into pixel coordinates (and rotation if multidiscrete)
2. Extracts the depth value at the selected pixel
3. Converts the pixel coordinates to world coordinates
4. Checks if the depth value is valid for grasping
5. Executes the move and grasp sequence with the specified coordinates and rotation
6. Determines if the grasp was successful
7. Returns the new observation, reward, done flag, and info dictionary

Sources: [gym_grasper/envs/GraspingEnv.py:62-156](gym_grasper/envs/GraspingEnv.py:62-156)

### Move and Grasp Procedure

The `move_and_grasp` method implements the full grasping sequence:

```mermaid
flowchart TD
    Start["move_and_grasp(coordinates, rotation)"] --> MoveAbove["Move above target<br>coordinates_1 = [x, y, 1.1]"]
    MoveAbove --"Success"--> RotateGripper["Rotate gripper to<br>specified angle"]
    MoveAbove --"Failure"--> MoveCenter["Move to center position<br>[0.0, -0.6, 1.1]"]
    MoveCenter --> RotateGripper
    RotateGripper --> OpenGripper["Open gripper halfway"]
    OpenGripper --> MoveToGrasp["Move to grasp height<br>z = max(TABLE_HEIGHT, z - 0.01)"]
    MoveToGrasp --"Success"--> Wait["Stay for 100 steps"]
    MoveToGrasp --"Failure"--> SetGraspFail["Set grasp_result = False"]
    Wait --> CloseGripper["Close gripper (grasp)"]
    CloseGripper --> MoveBackCenter["Move back to center<br>[0.0, -0.6, 1.1]"]
    SetGraspFail --> MoveBackCenter
    MoveBackCenter --> MoveToDrop["Move to drop position<br>[0.6, 0.0, 1.15]"]
    MoveToDrop --> CheckGrasp{"Check if object<br>in gripper"}
    CheckGrasp --"Object present"--> SetGraspSuccess["Set grasped_something = True"]
    CheckGrasp --"No object"--> SetGraspFailure["Set grasped_something = False"]
    SetGraspSuccess --> OpenGripperAgain["Open gripper"]
    SetGraspFailure --> OpenGripperAgain
    OpenGripperAgain --> RotateBack["Rotate back to 0 degrees"]
    RotateBack --> Return["Return grasped_something"]
```

This method executes a complete pick and place sequence:
1. Move above the target position
2. Rotate the gripper to the specified angle
3. Open the gripper halfway
4. Move down to the grasping height
5. Attempt to grasp by closing the gripper
6. Move to the center and then to the drop position
7. Check if an object was successfully grasped
8. Open the gripper to release the object (if any)
9. Return the gripper to its default rotation

Sources: [gym_grasper/envs/GraspingEnv.py:205-386](gym_grasper/envs/GraspingEnv.py:205-386)

### Reset Method

The `reset_model` method resets the environment to a new episode state:

1. Sets the robot arm to a default position (typically up and away from the workspace)
2. Randomizes the positions of objects in the workspace
3. Simulates physics for a number of steps to let objects settle
4. Returns an initial observation

Objects are placed at random positions on the table with random orientations to create varied training scenarios.

Sources: [gym_grasper/envs/GraspingEnv.py:408-477](gym_grasper/envs/GraspingEnv.py:408-477)

## Integration with MJ_Controller

The Grasping Environment relies on the MJ_Controller for all low-level robot control and image processing. The controller is initialized in the environment's constructor and provides methods for:

- Moving the end effector to specific positions
- Performing inverse kinematics
- Opening and closing the gripper
- Capturing RGB-D images from the virtual camera
- Converting between pixel coordinates and world coordinates

The environment provides a high-level interface to these functions, handling the decision-making logic about when and how to use them based on the agent's actions.

```mermaid
graph TD
    subgraph "GraspEnv"
        Step["step()"]
        MoveGrasp["move_and_grasp()"]
        GetObs["get_observation()"]
        Reset["reset_model()"]
    end

    subgraph "MJ_Controller"
        MoveEE["move_ee()"]
        IK["ik()"]
        GraspMethod["grasp()"]
        OpenGripper["open_gripper()"]
        GetImage["get_image_data()"]
        Pixel2World["pixel_2_world()"]
    end

    Step --"uses"--> MoveGrasp
    MoveGrasp --"calls"--> MoveEE
    MoveGrasp --"calls"--> GraspMethod
    MoveGrasp --"calls"--> OpenGripper
    Step --"uses"--> Pixel2World
    GetObs --"calls"--> GetImage
    Reset --"calls"--> MJ_Controller
    MoveEE --"uses"--> IK
```

Sources: [gym_grasper/envs/GraspingEnv.py:51-51](gym_grasper/envs/GraspingEnv.py:51-51), [gym_grasper/envs/GraspingEnv.py:205-386](gym_grasper/envs/GraspingEnv.py:205-386)

## Usage Example

The environment follows the standard Gym interface:

```python
import gym
import gym_grasper  # This registers the custom environment

# Create the environment
env = gym.make('Grasper-v0')

# Reset to get initial observation
observation = env.reset()

# Main interaction loop
for _ in range(episodes):
    action = agent.choose_action(observation)  # Agent provides action
    observation, reward, done, info = env.step(action)  # Environment processes action
    agent.learn(observation, reward, done)  # Agent learns from outcome
```

In this environment:
- The agent receives RGB-D images as observations
- The agent selects a pixel location (and possibly rotation) as its action
- The environment converts this to a real-world grasp attempt
- The agent receives a reward of 1 for successful grasps, 0 otherwise

Sources: [README.md:60-67](README.md:60-67)

## Performance Considerations

The Grasping Environment is computationally intensive due to:

1. Physics simulation with many objects
2. Rendering for RGB-D observations
3. Inverse kinematics calculations
4. Multi-step grasp sequences

For faster training, consider:
- Setting `render=False` during training
- Adjusting image resolution (smaller `image_width` and `image_height`)
- Running multiple environments in parallel for data collection

Sources: [gym_grasper/envs/GraspingEnv.py:47-50](gym_grasper/envs/GraspingEnv.py:47-50), [README.md:74-74](README.md:74-74)

---

