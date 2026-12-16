<!-- source: DeepWiki mcp.deepwiki.com · repo arrival-ltd/catalyst-rl-tutorial · page 3 Environment · fetched 2026-12-07 -->

# Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [simulation/UR5.ttt](simulation/UR5.ttt)
- [src/env.py](src/env.py)

</details>



This page provides an overview of the simulation environment used for training and testing the reinforcement learning agent in the Catalyst RL Tutorial. The environment simulates a UR5 robotic arm performing a simple positioning task, where the goal is to move a peg to a target location.

For specific implementation details about the environment wrapper interface, see [CoppeliaSimEnvWrapper](#3.1).

## Environment Overview

The Catalyst RL Tutorial uses CoppeliaSim (formerly V-REP) as the underlying simulation platform, accessed through the PyRep Python library. This provides a physics-based virtual environment where a UR5 robotic arm can be controlled and trained using reinforcement learning techniques.

```mermaid
graph TD
    subgraph "Environment Architecture"
        CoppeliaSim["CoppeliaSim Simulator"]
        PyRep["PyRep Library"]
        SceneFile["UR5.ttt Scene File"]
        CoppeliaSim --- PyRep
        PyRep --- SceneFile
        PyRep --- EnvWrapper
    end
    
    subgraph "Environment Interface"
        EnvWrapper["CoppeliaSimEnvWrapper"]
        ObsSpace["Observation Space\n(Camera Images)"]
        ActionSpace["Action Space\n(3D Gripper Movement)"]
        EnvWrapper --- ObsSpace
        EnvWrapper --- ActionSpace
    end
    
    subgraph "Simulation Components"
        VisionSensor["Vision_sensor"]
        Gripper["UR5_target"]
        Goal["goal_target"]
        Peg["Peg"]
        Plane["Plane (Stacking Area)"]
        EnvWrapper --- VisionSensor
        EnvWrapper --- Gripper
        EnvWrapper --- Goal
        EnvWrapper --- Peg
        EnvWrapper --- Plane
    end
    
    EnvWrapper -->|"step(action)"| Agent["RL Agent"]
    Agent -->|"actions"| EnvWrapper
    EnvWrapper -->|"observations\nrewards\ndone signal"| Agent
```

Sources: [src/env.py:15-71]()

## Environment Components

The environment consists of several components defined in the CoppeliaSim scene:

| Component | Purpose | Implementation Reference |
|-----------|---------|--------------------------|
| UR5 Robot | The robotic arm controlled by the agent | [src/env.py:32-33]() |
| Vision Sensor | Provides visual observation of the scene | [src/env.py:31,39]() |
| Goal Target | Target location for the peg | [src/env.py:34-36]() |
| Peg | Object to be positioned at the goal | [src/env.py:37]() |
| Stacking Area | Surface where the task takes place | [src/env.py:38]() |

Sources: [src/env.py:31-39]()

The environment is designed as a standard reinforcement learning environment following the Gym interface, with customizations specific to the robotic manipulation task.

```mermaid
classDiagram
    class EnvironmentSpec {
        <<abstract>>
        +step(action)
        +reset()
        +observation_space
        +action_space
        +state_space
    }
    
    class CoppeliaSimEnvWrapper {
        -env: PyRep
        -vision_sensor: VisionSensor
        -gripper: Dummy
        -goal: Dummy
        -goal_STL: Shape
        -grasped_STL: Shape
        -stacking_area: Shape
        -step_counter: int
        -max_step_count: int
        -initial_distance: float
        +step(action)
        +reset()
        +distance_to_goal()
        +setup_goal()
        +setup_scene()
        +get_observation()
        +collision_check()
        +success_check()
        +apply_controls(action)
    }
    
    EnvironmentSpec <|-- CoppeliaSimEnvWrapper
```

Sources: [src/env.py:15-157]()

## Observation and Action Spaces

### Observation Space

The environment provides observations in the form of grayscale camera images from a fixed-position camera in the scene. These observations are structured as a dictionary with a single key `"cam_image"`.

- Image dimensions: 240 × 320 pixels (height × width)
- Image type: Grayscale (1 channel)
- Data type: Unsigned 8-bit integers (0-255)

```mermaid
graph TD
    VisionSensor["Vision_sensor"] -->|"RGB capture"| RGBImage["RGB Image\n(320 × 240 × 3)"]
    RGBImage -->|"Convert to grayscale"| GrayImage["Grayscale Image\n(320 × 240 × 1)"]
    GrayImage -->|"Package as dictionary"| Observation["{\"cam_image\": grayscale_image}"]
```

Sources: [src/env.py:49-52](), [src/env.py:140-144]()

### Action Space

The action space is a 3-dimensional continuous space representing the movement of the gripper in 3D Cartesian space:

- Type: Box(-1, 1, (3,))
- Dimensions: 3 (x, y, z)
- Range: -1 to 1 (normalized)

The action values are normalized between -1 and 1, and are scaled to physical units when applied to the gripper.

Sources: [src/env.py:54](), [src/env.py:157-161]()

## Reward Structure

The reward function is designed to guide the agent toward successfully positioning the peg at the target location. It consists of two components:

1. **Distance Reward**: Proportional to the reduction in distance to the goal achieved by the action
   - Calculated as: `(previous_distance - current_distance) / initial_distance`
   - Encourages the agent to move closer to the goal

2. **Success Reward**: A binary reward (1.0) for reaching the goal
   - Triggered when the distance to the goal is less than 0.01 units
   - Provides a strong signal for task completion

The total reward per step is the sum of these two components.

Sources: [src/env.py:83-87](), [src/env.py:150-155]()

## Episode Termination

An episode can terminate for several reasons:

1. **Timeout**: The episode exceeds the maximum number of steps (100)
2. **Out of Range**: The gripper moves too far from the target (distance > 0.8 units)
3. **Collision**: The peg collides with the stacking area or the goal object
4. **Success**: Implicitly, when the task is successfully completed

These termination conditions help the agent learn to complete the task efficiently without exploring unproductive regions of the state space.

Sources: [src/env.py:89-98](), [src/env.py:146-148]()

## Environment Initialization and Reset

### Initialization

When the environment is first created:

1. The CoppeliaSim simulator is launched with the UR5 scene file
2. The environment objects (vision sensor, gripper, goal, etc.) are initialized
3. The observation and action spaces are defined

Sources: [src/env.py:21-55]()

### Reset

Between episodes, the environment is reset by:

1. Stopping and restarting the simulator
2. Randomizing the goal position and color
3. Resetting the gripper to its initial position
4. Randomizing the color of the stacking area
5. Collecting and returning the initial observation

This randomization helps the agent generalize to different scenarios rather than overfitting to a specific configuration.

```mermaid
flowchart TD
    Reset["reset()"] --> StopSim["Stop simulator"]
    StopSim --> StartSim["Start simulator"]
    StartSim --> Step["Single simulator step"]
    Step --> SetupScene["setup_scene()"]
    SetupScene --> SetupGoal["setup_goal()\n- Randomize goal position\n- Randomize colors"]
    SetupGoal --> ResetGripper["Reset gripper position"]
    ResetGripper --> GetObs["Get initial observation"]
    GetObs --> ReturnObs["Return observation"]
```

Sources: [src/env.py:102-110](), [src/env.py:120-134](), [src/env.py:136-138]()

## Environment Step Cycle

Each environment step involves:

1. Applying the agent's action to the gripper
2. Advancing the simulation by one timestep
3. Calculating the reward based on goal proximity and success
4. Checking for termination conditions
5. Returning the observation, reward, done flag, and info dictionary

```mermaid
flowchart LR
    Agent["RL Agent"] -->|"action"| Step["step(action)"]
    
    subgraph "Environment Step"
        Step --> PrevDistance["Store previous distance"]
        PrevDistance --> ApplyControls["apply_controls(action)\nMove gripper"]
        ApplyControls --> SimStep["Advance simulation"]
        SimStep --> RewardCalc["Calculate rewards\n- Distance reward\n- Success reward"]
        RewardCalc --> TermCheck["Check termination\n- Timeout\n- Too far\n- Collision"]
        TermCheck --> GetObs["get_observation()\nCapture camera image"]
    end
    
    GetObs -->|"observation, reward, done, info"| Agent
```

Sources: [src/env.py:73-100]()

## Integration with Training Pipeline

The environment integrates with the broader training pipeline through the standard Gym interface, making it compatible with the Catalyst RL reinforcement learning framework. The `CoppeliaSimEnvWrapper` class inherits from the `EnvironmentSpec` abstract class, ensuring it provides all the necessary methods and properties for the training system.

For more information about how the environment interfaces with the training system, see [Data Flow & Training Process](#2.2).

Sources: [src/env.py:15]()

---

