<!-- source: DeepWiki mcp.deepwiki.com · repo qgallouedec/panda-gym · page 3 Architecture · fetched 2026-11-13 -->

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/PickAndPlace.ipynb](examples/PickAndPlace.ipynb)
- [panda_gym/envs/core.py](panda_gym/envs/core.py)
- [panda_gym/pybullet.py](panda_gym/pybullet.py)

</details>



## Purpose and Scope

This document describes the overall system architecture of panda-gym, explaining how the major components fit together and interact. It covers the layered design, composition patterns, and data flow through the system. For detailed information about specific components, see:
- Core abstractions (`PyBulletRobot`, `Task`, `RobotTaskEnv`): [Core Abstractions](#3.1)
- PyBullet simulation wrapper: [PyBullet Wrapper](#3.2)
- Environment registration and variants: [Environment Registration System](#3.3)

---

## Layered Architecture

The system follows a four-layer architecture that separates simulation, abstractions, implementations, and external interfaces.

### System Layers

```mermaid
graph TB
    subgraph "Layer 4: External Interface"
        GYM["gymnasium.make()"]
        REGISTRY["Environment Registry<br/>__init__.py"]
    end
    
    subgraph "Layer 3: Environment Implementations"
        REACH["PandaReachEnv<br/>panda_gym/envs/panda/reach.py"]
        PUSH["PandaPushEnv<br/>panda_gym/envs/panda/push.py"]
        SLIDE["PandaSlideEnv<br/>panda_gym/envs/panda/slide.py"]
        PICK["PandaPickAndPlaceEnv<br/>panda_gym/envs/panda/pick_and_place.py"]
        STACK["PandaStackEnv<br/>panda_gym/envs/panda/stack.py"]
        FLIP["PandaFlipEnv<br/>panda_gym/envs/panda/flip.py"]
    end
    
    subgraph "Layer 2: Core Abstractions"
        RTE["RobotTaskEnv<br/>panda_gym/envs/core.py:197-347"]
        ROBOT["PyBulletRobot<br/>panda_gym/envs/core.py:12-157"]
        TASK["Task<br/>panda_gym/envs/core.py:159-195"]
    end
    
    subgraph "Layer 1: Simulation"
        PB["PyBullet<br/>panda_gym/pybullet.py:13-670"]
        ENGINE["pybullet physics engine"]
    end
    
    GYM --> REGISTRY
    REGISTRY --> REACH
    REGISTRY --> PUSH
    REGISTRY --> SLIDE
    REGISTRY --> PICK
    REGISTRY --> STACK
    REGISTRY --> FLIP
    
    REACH --> RTE
    PUSH --> RTE
    SLIDE --> RTE
    PICK --> RTE
    STACK --> RTE
    FLIP --> RTE
    
    RTE --> ROBOT
    RTE --> TASK
    
    ROBOT --> PB
    TASK --> PB
    
    PB --> ENGINE
```

**Sources:** [panda_gym/envs/core.py:1-347](), [panda_gym/pybullet.py:1-670](), [README.md:1-83]()

### Layer Responsibilities

| Layer | Components | Responsibilities |
|-------|-----------|------------------|
| **External Interface** | `gymnasium.make()`, environment registry | Register environments with gymnasium, handle variant generation (control/reward types) |
| **Environment Implementations** | `PandaReachEnv`, `PandaPushEnv`, etc. | Instantiate specific robot-task combinations, configure parameters |
| **Core Abstractions** | `RobotTaskEnv`, `PyBulletRobot`, `Task` | Define abstract interfaces, compose robot and task, implement gym.Env API |
| **Simulation** | `PyBullet` wrapper class, pybullet engine | Provide high-level physics simulation API, manage simulation state |

**Sources:** [panda_gym/envs/core.py:1-347](), [panda_gym/pybullet.py:13-670]()

---

## Component Composition

The system uses a composition pattern where `RobotTaskEnv` combines a robot and a task to create a complete environment. This design allows any robot to be paired with any task.

### Composition Pattern

```mermaid
graph LR
    subgraph "Concrete Components"
        PANDA["Panda<br/>panda_gym/envs/robots/panda.py"]
        REACH_TASK["Reach<br/>panda_gym/envs/tasks/reach.py"]
        PUSH_TASK["Push<br/>panda_gym/envs/tasks/push.py"]
        SLIDE_TASK["Slide<br/>panda_gym/envs/tasks/slide.py"]
        PICK_TASK["PickAndPlace<br/>panda_gym/envs/tasks/pick_and_place.py"]
        STACK_TASK["Stack<br/>panda_gym/envs/tasks/stack.py"]
        FLIP_TASK["Flip<br/>panda_gym/envs/tasks/flip.py"]
    end
    
    subgraph "Abstract Interfaces"
        ROBOT_ABC["PyBulletRobot<br/>core.py:12-157"]
        TASK_ABC["Task<br/>core.py:159-195"]
    end
    
    subgraph "Composition Framework"
        RTE["RobotTaskEnv<br/>core.py:197-347<br/>__init__(robot, task)"]
    end
    
    subgraph "Resulting Environments"
        ENV1["PandaReachEnv"]
        ENV2["PandaPushEnv"]
        ENV3["PandaSlideEnv"]
        ENV4["PandaPickAndPlaceEnv"]
        ENV5["PandaStackEnv"]
        ENV6["PandaFlipEnv"]
    end
    
    PANDA -.->|implements| ROBOT_ABC
    REACH_TASK -.->|implements| TASK_ABC
    PUSH_TASK -.->|implements| TASK_ABC
    SLIDE_TASK -.->|implements| TASK_ABC
    PICK_TASK -.->|implements| TASK_ABC
    STACK_TASK -.->|implements| TASK_ABC
    FLIP_TASK -.->|implements| TASK_ABC
    
    ROBOT_ABC --> RTE
    TASK_ABC --> RTE
    
    PANDA --> ENV1
    REACH_TASK --> ENV1
    RTE --> ENV1
    
    PANDA --> ENV2
    PUSH_TASK --> ENV2
    RTE --> ENV2
    
    PANDA --> ENV3
    SLIDE_TASK --> ENV3
    RTE --> ENV3
    
    PANDA --> ENV4
    PICK_TASK --> ENV4
    RTE --> ENV4
    
    PANDA --> ENV5
    STACK_TASK --> ENV5
    RTE --> ENV5
    
    PANDA --> ENV6
    FLIP_TASK --> ENV6
    RTE --> ENV6
```

**Sources:** [panda_gym/envs/core.py:197-264]()

### Key Abstract Methods

The abstract interfaces define contracts that concrete implementations must fulfill:

**`PyBulletRobot` interface:**
- `set_action(action)` - Apply action to robot ([core.py:60-65]())
- `get_obs()` - Return robot state observation ([core.py:68-73]())
- `reset()` - Reset robot to initial state ([core.py:76-77]())

**`Task` interface:**
- `reset()` - Sample new goal and reset task objects ([core.py:170-171]())
- `get_obs()` - Return task-specific observations ([core.py:174-175]())
- `get_achieved_goal()` - Return current achieved goal ([core.py:178-179]())
- `compute_reward(achieved_goal, desired_goal, info)` - Calculate reward ([core.py:193-194]())
- `is_success(achieved_goal, desired_goal, info)` - Check success condition ([core.py:189-190]())

**Sources:** [panda_gym/envs/core.py:12-195]()

---

## Data Flow and Lifecycle

### Environment Initialization

```mermaid
sequenceDiagram
    participant User
    participant gym_make as "gymnasium.make()"
    participant EnvClass as "PandaReachEnv<br/>(or other env)"
    participant RTE as "RobotTaskEnv<br/>__init__()"
    participant Panda as "Panda robot"
    participant Task as "Reach task"
    participant PB as "PyBullet sim"
    
    User->>gym_make: "gym.make('PandaReach-v3')"
    gym_make->>EnvClass: "Instantiate"
    EnvClass->>PB: "PyBullet(render_mode, n_substeps)"
    EnvClass->>Panda: "Panda(sim, ...)"
    Panda->>PB: "sim.loadURDF(body_name, fileName, ...)"
    Note over Panda,PB: "Load robot URDF"
    EnvClass->>Task: "Reach(sim, ...)"
    Task->>PB: "sim.create_table(), sim.create_box(), ..."
    Note over Task,PB: "Create scene objects"
    EnvClass->>RTE: "super().__init__(robot, task, ...)"
    RTE->>RTE: "self.robot = robot<br/>self.task = task"
    RTE->>RTE: "reset() - initialize observation spaces"
    RTE-->>User: "env instance"
```

**Sources:** [panda_gym/envs/core.py:215-264](), [panda_gym/pybullet.py:25-59]()

### Episode Execution (reset and step)

```mermaid
sequenceDiagram
    participant User
    participant RTE as "RobotTaskEnv"
    participant Robot as "PyBulletRobot"
    participant Task
    participant PB as "PyBullet"
    
    User->>RTE: "reset()"
    RTE->>Robot: "robot.reset()"
    Robot->>PB: "sim.set_joint_angles(...)"
    RTE->>Task: "task.reset()"
    Note over Task: "Sample new goal"
    Task->>PB: "sim.set_base_pose(body, position, orientation)"
    RTE->>RTE: "_get_obs()"
    RTE->>Robot: "robot.get_obs()"
    Robot->>PB: "sim.get_link_position/velocity/..."
    RTE->>Task: "task.get_obs()<br/>task.get_achieved_goal()<br/>task.get_goal()"
    Task->>PB: "sim.get_base_position/orientation/..."
    RTE-->>User: "observation, info"
    
    loop "Episode steps"
        User->>RTE: "step(action)"
        RTE->>Robot: "robot.set_action(action)"
        Note over Robot: "Compute target joint angles<br/>(IK for ee control)"
        Robot->>PB: "sim.control_joints(...) or<br/>sim.inverse_kinematics(...)"
        RTE->>PB: "sim.step()"
        Note over PB: "Advance physics<br/>n_substeps times"
        RTE->>RTE: "_get_obs()"
        RTE->>Task: "task.compute_reward(achieved, desired, info)"
        RTE->>Task: "task.is_success(achieved, desired)"
        RTE-->>User: "obs, reward, terminated, truncated, info"
    end
```

**Sources:** [panda_gym/envs/core.py:276-326](), [panda_gym/pybullet.py:66-69]()

---

## Shared Simulation Instance

All components share a single `PyBullet` simulation instance, which is created during environment initialization and passed to both the robot and task.

### Simulation Sharing Pattern

```mermaid
graph TB
    subgraph "Environment Initialization"
        ENV["PandaReachEnv.__init__()"]
    end
    
    subgraph "Shared Simulation"
        SIM["PyBullet instance<br/>panda_gym/pybullet.py:13"]
    end
    
    subgraph "Robot Component"
        PANDA["Panda(sim, ...)<br/>panda_gym/envs/robots/panda.py"]
        PANDA_METHODS["Methods:<br/>- set_action(action)<br/>- get_obs()<br/>- reset()"]
    end
    
    subgraph "Task Component"
        TASK["Reach(sim, ...)<br/>panda_gym/envs/tasks/reach.py"]
        TASK_METHODS["Methods:<br/>- reset()<br/>- get_obs()<br/>- compute_reward()"]
    end
    
    ENV -->|"PyBullet()"| SIM
    ENV -->|"Panda(sim, ...)"| PANDA
    ENV -->|"Reach(sim, ...)"| TASK
    
    SIM --> PANDA
    SIM --> TASK
    
    PANDA --> PANDA_METHODS
    TASK --> TASK_METHODS
    
    PANDA_METHODS -.->|"sim.get_link_position()<br/>sim.control_joints()<br/>sim.inverse_kinematics()"| SIM
    TASK_METHODS -.->|"sim.get_base_position()<br/>sim.set_base_pose()<br/>sim.create_box()"| SIM
```

The assertion `assert robot.sim == task.sim` at [core.py:227]() enforces that both components use the same simulation instance.

**Sources:** [panda_gym/envs/core.py:227-232]()

---

## Observation Space Structure

All environments use a goal-conditioned observation structure compatible with Hindsight Experience Replay (HER).

### Observation Dictionary Structure

```mermaid
graph TB
    subgraph "RobotTaskEnv._get_obs()"
        GET_OBS["_get_obs() method<br/>core.py:265-274"]
    end
    
    subgraph "Robot Observation"
        ROBOT_OBS["robot.get_obs()<br/>Returns: np.ndarray"]
        ROBOT_DETAILS["Examples:<br/>- End-effector position (3D)<br/>- End-effector velocity (3D)<br/>- Gripper state (1D or 2D)<br/>- Joint angles (7D, joints mode)"]
    end
    
    subgraph "Task Observation"
        TASK_OBS["task.get_obs()<br/>Returns: np.ndarray"]
        TASK_DETAILS["Examples:<br/>- Object position (3D)<br/>- Object rotation (4D quaternion)<br/>- Object velocity (3D)"]
    end
    
    subgraph "Goal Information"
        ACHIEVED["task.get_achieved_goal()<br/>Returns: np.ndarray"]
        DESIRED["task.get_goal()<br/>Returns: np.ndarray"]
        GOAL_DETAILS["Goal dimensions:<br/>- Reach: 3D position<br/>- Push/Slide: 3D position<br/>- PickAndPlace: 3D position<br/>- Stack: 6D (2 objects)<br/>- Flip: 4D quaternion"]
    end
    
    subgraph "Final Observation Dict"
        OBS_DICT["Dict observation:<br/>- 'observation': robot_obs + task_obs<br/>- 'achieved_goal': achieved_goal<br/>- 'desired_goal': desired_goal"]
    end
    
    GET_OBS --> ROBOT_OBS
    GET_OBS --> TASK_OBS
    GET_OBS --> ACHIEVED
    GET_OBS --> DESIRED
    
    ROBOT_OBS --> ROBOT_DETAILS
    TASK_OBS --> TASK_DETAILS
    ACHIEVED --> GOAL_DETAILS
    DESIRED --> GOAL_DETAILS
    
    ROBOT_OBS --> OBS_DICT
    TASK_OBS --> OBS_DICT
    ACHIEVED --> OBS_DICT
    DESIRED --> OBS_DICT
```

The observation space is defined as a `spaces.Dict` with three keys at [core.py:237-243]():
- `"observation"`: Concatenation of robot and task observations
- `"achieved_goal"`: Current achieved goal from task
- `"desired_goal"`: Target goal to reach

**Sources:** [panda_gym/envs/core.py:237-274]()

---

## Environment Configuration

Each environment is configured through parameters that control rendering, control mode, and reward type.

### Configuration Parameters

| Parameter | Location | Values | Purpose |
|-----------|----------|--------|---------|
| `render_mode` | `PyBullet.__init__()` | `"rgb_array"`, `"human"` | Rendering output mode |
| `control_type` | `Panda.__init__()` | `"ee"`, `"joints"` | End-effector or joint-level control |
| `reward_type` | Task implementations | `"sparse"`, `"dense"` | Sparse (-1/0) or dense (distance-based) rewards |
| `n_substeps` | `PyBullet.__init__()` | integer (default: 20) | Physics substeps per step() call |

**Sources:** [panda_gym/pybullet.py:25-31]()

### Environment Variants Generation

The 24 registered environment variants are generated from combinations of:
- 6 tasks (Reach, Push, Slide, PickAndPlace, Stack, Flip)
- 2 control types (`ee`, `joints`)
- 2 reward types (`sparse`, `dense`)

This results in naming patterns like:
- `PandaReach-v3` (default: ee control, sparse reward)
- `PandaReachJoints-v3` (joints control, sparse reward)
- `PandaReachDense-v3` (ee control, dense reward)
- `PandaReachJointsDense-v3` (joints control, dense reward)

**Sources:** [README.md:54-64]()

---

## State Management

The system supports saving and restoring simulation states for advanced control strategies and planning algorithms.

### State Save/Restore Methods

```mermaid
graph LR
    subgraph "RobotTaskEnv API"
        SAVE["save_state()<br/>core.py:288-296"]
        RESTORE["restore_state(state_id)<br/>core.py:298-305"]
        REMOVE["remove_state(state_id)<br/>core.py:307-314"]
    end
    
    subgraph "PyBullet State Management"
        PB_SAVE["sim.save_state()<br/>pybullet.py:76-83"]
        PB_RESTORE["sim.restore_state(state_id)<br/>pybullet.py:85-91"]
        PB_REMOVE["sim.remove_state(state_id)<br/>pybullet.py:93-99"]
    end
    
    subgraph "Goal Tracking"
        GOAL_DICT["_saved_goal dict<br/>core.py:246"]
    end
    
    SAVE --> PB_SAVE
    SAVE --> GOAL_DICT
    RESTORE --> PB_RESTORE
    RESTORE --> GOAL_DICT
    REMOVE --> PB_REMOVE
    REMOVE --> GOAL_DICT
```

State IDs are integers assigned by PyBullet. The environment tracks goal state separately in `_saved_goal` dictionary since goals are Python objects not managed by the physics engine.

**Sources:** [panda_gym/envs/core.py:288-314](), [panda_gym/pybullet.py:76-99]()

---

## Integration with External Libraries

The system integrates with the reinforcement learning ecosystem through standard interfaces.

### External Integration Points

```mermaid
graph TB
    subgraph "User Code"
        SCRIPT["Training script"]
    end
    
    subgraph "RL Libraries"
        SB3["stable-baselines3<br/>algorithms: DDPG, TQC, SAC, TD3"]
        HER["HerReplayBuffer<br/>goal-conditioned replay"]
        POLICY["MultiInputPolicy<br/>Dict observation support"]
    end
    
    subgraph "Gymnasium Interface"
        GYM["gymnasium.make('PandaReach-v3')"]
        ENV_METHODS["Standard gym.Env methods:<br/>- reset()<br/>- step(action)<br/>- render()<br/>- close()"]
    end
    
    subgraph "panda-gym Environments"
        ENVS["24 environment variants<br/>RobotTaskEnv instances"]
        OBS_SPACE["observation_space<br/>spaces.Dict"]
        ACTION_SPACE["action_space<br/>spaces.Box"]
    end
    
    SCRIPT --> SB3
    SB3 --> HER
    SB3 --> POLICY
    SB3 --> GYM
    GYM --> ENV_METHODS
    ENV_METHODS --> ENVS
    ENVS --> OBS_SPACE
    ENVS --> ACTION_SPACE
    OBS_SPACE -.->|"enables"| HER
    OBS_SPACE -.->|"requires"| POLICY
```

Key integration features:
- **Goal-conditioned observations**: Dict observation space with `achieved_goal` and `desired_goal` keys enables HER
- **Gymnasium compatibility**: All environments inherit from `gym.Env` and implement standard methods
- **Action/Observation spaces**: Defined using `gymnasium.spaces` for compatibility with RL algorithms

**Sources:** [panda_gym/envs/core.py:197-347](), [README.md:32-50]()

---

