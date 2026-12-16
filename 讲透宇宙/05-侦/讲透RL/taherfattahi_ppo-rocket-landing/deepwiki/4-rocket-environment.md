<!-- source: DeepWiki mcp.deepwiki.com · repo taherfattahi/ppo-rocket-landing · page 4 Rocket Environment · fetched 2026-12-07 -->

# Rocket Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [__pycache__/rocket.cpython-311.pyc](__pycache__/rocket.cpython-311.pyc)

</details>



## Purpose and Overview

The Rocket Environment is a custom simulation environment that models rocket physics for training reinforcement learning agents to perform hovering or landing tasks. This environment provides a realistic yet computationally efficient simulation of rocket dynamics, allowing agents to learn complex control policies through trial and error.

This page covers the implementation details of the rocket environment itself. For information about how the environment integrates with the PPO algorithm, see [PPO Algorithm](#3).

Sources: [README.md:1-65]()

## Environment Architecture

The environment is implemented as a `Rocket` class that follows a gym-like interface, providing standard methods for interacting with reinforcement learning algorithms.

### Core Architecture Diagram

```mermaid
classDiagram
    class Rocket {
        +task: str
        +rocket_type: str
        +g: float
        +dt: float
        +state: dict
        +action_table: list
        +state_dims: int
        +action_dims: int
        +__init__(task, rocket_type, g, dt, path_to_bg_imgs)
        +reset()
        +step(action)
        +create_action_table()
        +create_random_state()
        +check_crash(state)
        +check_landing_success(state)
        +calculate_reward(state)
        +flatten(state)
        +render(window_name, wait_time, with_trajectory, with_camera_tracking)
    }
```

The `Rocket` class provides the foundation for the environment, handling physics simulation, state management, and visualization. The environment can be configured for different tasks (hover or landing) and can use different rocket types (falcon or starship).

Sources: [__pycache__/rocket.cpython-311.pyc:3-6]()

## Environment Interface

The environment follows a standard reinforcement learning interface with these key methods:

### Initialization
The `__init__` method configures the environment with parameters like:
- `task`: "hover" or "landing"
- `rocket_type`: "falcon" or "starship"
- `g`: Gravity constant (default: 9.8 m/s²)
- `dt`: Simulation time step (default: 0.1s)

### Reset
The `reset` method initializes or resets the environment to a starting state and returns the initial observation. For the hover task, it places the rocket at a random position near the target, while for the landing task, it places the rocket above the landing zone.

### Step
The `step` method takes an action as input, advances the simulation by one time step, and returns the new state, reward, and done flag:

```python
new_state, reward, done = env.step(action)
```

Sources: [__pycache__/rocket.cpython-311.pyc:143-197]()

## State and Action Space

### State Representation

The rocket's state is represented as an 8-dimensional vector:

| Component | Description | Units |
|-----------|-------------|-------|
| x | Horizontal position | meters |
| y | Vertical position | meters |
| vx | Horizontal velocity | meters/second |
| vy | Vertical velocity | meters/second |
| θ (theta) | Rocket angle relative to vertical | radians |
| vθ (vtheta) | Angular velocity | radians/second |
| t | Simulation time | steps |
| φ (phi) | Nozzle angle | radians |

The `flatten` method converts the internal state dictionary to this normalized vector representation, which is then passed to the learning agent.

### Action Space Diagram

```mermaid
graph TD
    subgraph "ActionSpace"
        thrustLevels["Thrust Levels"]
        nozzleAngVels["Nozzle Angular Velocities"]
        actionTable["action_table"]
        
        thrustLevels --> |"0.2g, 1.0g, 2.0g"| actionTable
        nozzleAngVels --> |"0, +30°/s, -30°/s"| actionTable
    end
    
    subgraph "Environment"
        step["step(action)"]
        physics["Physics Simulation"]
    end
    
    actionTable --> |"Maps index to controls"| step
    step --> physics
```

The environment uses a discrete action space with 9 possible actions, created by the `create_action_table` method:

| Action | Thrust | Nozzle Angular Velocity |
|--------|--------|-------------------------|
| 0      | 0.2g   | 0                       |
| 1      | 0.2g   | +30°/s                  |
| 2      | 0.2g   | -30°/s                  |
| 3      | 1.0g   | 0                       |
| 4      | 1.0g   | +30°/s                  |
| 5      | 1.0g   | -30°/s                  |
| 6      | 2.0g   | 0                       |
| 7      | 2.0g   | +30°/s                  |
| 8      | 2.0g   | -30°/s                  |

Sources: [README.md:10-36](), [__pycache__/rocket.cpython-311.pyc:43-47]()

## Tasks and Reward Functions

The environment supports two distinct tasks, each with its own reward function:

### Hover Task

In the hover task, the agent must maintain the rocket at a predefined target point while keeping it upright.

The reward function implemented in `calculate_reward` for hover considers:
1. Distance between the rocket and the target point (closer is better)
2. Angle of the rocket body (more upright is better)

### Landing Task

In the landing task, the agent must land the rocket safely at a designated landing point.

The reward function considers:
1. Distance between the rocket and the landing point
2. Angle of the rocket body
3. Speed and angle at touchdown

A successful landing (checked by `check_landing_success`) occurs when:
- The rocket touches the ground
- The touchdown speed is below a safe threshold
- The rocket is nearly upright

### Task Diagram

```mermaid
flowchart TD
    subgraph "RocketEnvironment"
        task["task parameter"]
        hover["Hover Task"]
        landing["Landing Task"]
        
        calcReward["calculate_reward()"]
        checkCrash["check_crash()"]
        checkLanding["check_landing_success()"]
        
        task --> hover
        task --> landing
        
        hover --> calcReward
        landing --> calcReward
        
        landing --> checkLanding
        hover --> checkCrash
        landing --> checkCrash
        
        checkCrash --> |"Done = True"| terminateEpisode["Terminate Episode"]
        checkLanding --> |"Done = True"| terminateEpisode
    end
    
    subgraph "RewardComponents"
        distReward["Distance Reward"]
        orientReward["Orientation Reward"]
        speedReward["Speed Reward (Landing Only)"]
        
        distReward --> totalReward["Total Reward"]
        orientReward --> totalReward
        speedReward --> totalReward
    end
    
    calcReward --> RewardComponents
```

Sources: [README.md:16-25](), [__pycache__/rocket.cpython-311.pyc:69-105]()

## Physics Simulation

The rocket environment implements a simplified physics model that captures the essential dynamics of a rocket while remaining computationally efficient.

### Key Components of the Physics Model

1. **Gravity**: Constant downward force (configurable via the `g` parameter)
2. **Thrust**: Variable force in the direction of the rocket's orientation
3. **Air Resistance**: Proportional to velocity
4. **Rotational Dynamics**: Angular acceleration from off-center thrust

### Physics Update Process

```mermaid
sequenceDiagram
    participant ActionTable as create_action_table()
    participant Step as step(action)
    participant Physics as Physics Update
    participant Reward as calculate_reward()
    participant Check as Termination Checks
    
    Step->>ActionTable: Get thrust and nozzle angular velocity
    Step->>Physics: Apply forces
    Physics->>Physics: Calculate accelerations
    Physics->>Physics: Update velocities
    Physics->>Physics: Update positions
    Physics->>Step: Return new state
    Step->>Reward: Compute reward
    Step->>Check: Check for crash or landing
    Check->>Step: Return done flag
    Step->>Agent: Return state, reward, done
```

The physics update happens in the `step` method:
1. The action index is converted to thrust and nozzle angular velocity values
2. Forces are calculated based on the current state and action
3. Accelerations are computed from the forces
4. Velocities and positions are updated using simple Euler integration
5. The new state is returned along with the reward and done flag

Sources: [__pycache__/rocket.cpython-311.pyc:126-141]()

## Visualization System

The environment includes a visualization system implemented through the `render` method, which displays the rocket, its trajectory, and environment information.

### Rendering Components

```mermaid
graph TD
    subgraph "render()"
        createPolygons["create_polygons()"]
        drawTrajectory["draw_trajectory()"]
        drawText["draw_text()"]
        cropCamera["crop_alongwith_camera()"]
    end
    
    subgraph "VisualElements"
        rocketBody["Rocket Body"]
        engineEffects["Engine Effects"]
        targetZone["Target/Landing Zone"]
        stateInfo["State Information"]
        trajectory["Trajectory (Optional)"]
    end
    
    createPolygons --> |"Creates"| rocketBody
    createPolygons --> |"Creates"| engineEffects
    createPolygons --> |"Creates"| targetZone
    drawTrajectory --> |"Creates"| trajectory
    drawText --> |"Creates"| stateInfo
    
    rocketBody --> finalImage["Final Rendered Image"]
    engineEffects --> finalImage
    targetZone --> finalImage
    stateInfo --> finalImage
    trajectory --> finalImage
    
    cropCamera --> |"Processes"| finalImage
```

The rendering system uses OpenCV for visualization and provides options for:
- Different rocket types (falcon, starship)
- Trajectory display
- Camera tracking
- Debug information

Sources: [__pycache__/rocket.cpython-311.pyc:198-337]()

## Integration with Training System

The Rocket environment integrates with the PPO training system through a standard interface:

```mermaid
flowchart LR
    subgraph "Training"
        train["train.py"]
    end
    
    subgraph "RLAlgorithm"
        ppo["PPO.py"]
        actor["Actor Network"]
        critic["Critic Network"]
    end
    
    subgraph "RocketEnvironment"
        reset["reset()"]
        step["step(action)"]
        render["render()"]
    end
    
    train --> ppo
    ppo --> actor
    ppo --> critic
    
    ppo --> |"1. Initialize"| reset
    reset --> |"2. Initial State"| ppo
    ppo --> |"3. Select Action"| step
    step --> |"4. State, Reward, Done"| ppo
    ppo --> |"5. Update Policy"| ppo
    
    train --> |"Visualization"| render
```

This standardized interface allows the PPO algorithm to interact with the environment in a consistent manner, collecting experiences for training the policy.

Sources: [README.md:114-151]()

## Conclusion

The Rocket Environment provides a realistic yet computationally efficient simulation for training reinforcement learning agents to control rockets. With support for both hovering and landing tasks, it offers a challenging testbed for developing control policies. The environment's modular design, standard interface, and visualization capabilities make it suitable for experimentation with different reinforcement learning algorithms.

For more detailed information about specific aspects of the environment, see:
- [State and Action Space](#4.1) for details on state representation and action definitions
- [Tasks: Hover and Landing](#4.2) for more about the specific tasks
- [Physics Simulation](#4.3) for in-depth coverage of the physics model

---

