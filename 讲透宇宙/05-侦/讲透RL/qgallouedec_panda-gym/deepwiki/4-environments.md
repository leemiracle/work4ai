<!-- source: DeepWiki mcp.deepwiki.com · repo qgallouedec/panda-gym · page 4 Environments · fetched 2026-11-13 -->

# Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/index.rst](docs/index.rst)
- [docs/usage/advanced_rendering.rst](docs/usage/advanced_rendering.rst)
- [docs/usage/environments.rst](docs/usage/environments.rst)
- [examples/PickAndPlace.ipynb](examples/PickAndPlace.ipynb)
- [panda_gym/__init__.py](panda_gym/__init__.py)
- [panda_gym/envs/panda_tasks.py](panda_gym/envs/panda_tasks.py)
- [test/envs_test.py](test/envs_test.py)
- [test/pybullet_test.py](test/pybullet_test.py)
- [test/save_and_restore_test.py](test/save_and_restore_test.py)

</details>



This page provides a comprehensive overview of the environment system in panda-gym. It covers the structure and organization of the 24 environment variants, the registration system, and how environments are composed from robots and tasks. For specific details about environment variants and their configurations, see [Environment Variants](#4.1). For information about the Panda robot implementation, see [Panda Robot](#4.2). For task-specific details, see [Tasks Reference](#4.3).

## Environment Structure

panda-gym provides 24 environment variants derived from a systematic combination of three configuration axes:

- **6 Tasks**: Reach, Push, Slide, PickAndPlace, Stack, Flip
- **2 Control Types**: End-effector (`ee`) or joint-level (`joints`) control
- **2 Reward Types**: Sparse or dense rewards

This matrix produces 24 unique environment IDs following the naming convention: `Panda{Task}{ControlSuffix}{RewardSuffix}-v3`

| Configuration | Suffix | Example |
|--------------|--------|---------|
| End-effector control (default) | _(none)_ | `PandaReach-v3` |
| Joint control | `Joints` | `PandaReachJoints-v3` |
| Dense reward | `Dense` | `PandaReachDense-v3` |
| Joint control + Dense reward | `JointsDense` | `PandaReachJointsDense-v3` |

All environments are registered with the gymnasium registry and follow the standard gymnasium API for creation and interaction.

**Sources:** [panda_gym/__init__.py:10-24](), [docs/usage/environments.rst:6-23](), [README.md:54-63]()

## Environment Registration System

The registration system automatically generates all 24 environment variants using a triple-nested loop. Each environment is registered with gymnasium using the same base environment class but different keyword arguments.

```mermaid
graph TB
    subgraph "Registration Loop"
        TASKS["Task Loop<br/>6 tasks:<br/>Reach, Slide, Push,<br/>PickAndPlace, Stack, Flip"]
        REWARD["Reward Type Loop<br/>2 types:<br/>sparse, dense"]
        CONTROL["Control Type Loop<br/>2 types:<br/>ee, joints"]
    end
    
    TASKS --> REWARD
    REWARD --> CONTROL
    
    CONTROL --> NAMING["Build Environment ID<br/>Format: Panda{Task}{ControlSuffix}{RewardSuffix}-v3"]
    
    NAMING --> REGISTER["gymnasium.register()<br/>entry_point: panda_gym.envs:Panda{Task}Env<br/>kwargs: reward_type, control_type<br/>max_episode_steps: 100 (Stack) or 50"]
    
    REGISTER --> ENV_IDS["ENV_IDS list<br/>24 environment identifiers"]
    
    ENV_IDS --> GYMREG["Gymnasium Registry"]
    
    GYMREG --> USER["User Code<br/>gym.make(env_id)"]
    
    style NAMING fill:#f9f9f9
    style REGISTER fill:#f9f9f9
```

**Environment Registration Process**

The registration loop in [panda_gym/__init__.py:10-24]() performs the following:

1. Iterates over all task names
2. For each task, iterates over reward types (`sparse`, `dense`)
3. For each reward type, iterates over control types (`ee`, `joints`)
4. Constructs the environment ID with appropriate suffixes
5. Registers with gymnasium, pointing to the corresponding `Panda{Task}Env` class
6. Sets `max_episode_steps` to 100 for Stack (the most complex task) and 50 for others
7. Stores the environment ID in the `ENV_IDS` list for testing and reference

**Sources:** [panda_gym/__init__.py:1-24](), [test/envs_test.py:21-25]()

## Environment Composition

Each environment is composed of three core components that work together through the `RobotTaskEnv` framework:

```mermaid
graph LR
    subgraph "Concrete Environment Classes"
        REACH["PandaReachEnv"]
        PUSH["PandaPushEnv"]
        SLIDE["PandaSlideEnv"]
        PAP["PandaPickAndPlaceEnv"]
        STACK["PandaStackEnv"]
        FLIP["PandaFlipEnv"]
    end
    
    subgraph "Composition Components"
        SIM["PyBullet<br/>Physics simulation wrapper"]
        ROBOT["Panda<br/>Robot implementation<br/>block_gripper: True/False<br/>control_type: ee/joints"]
        TASK["Task Implementation<br/>Reach, Push, Slide, etc.<br/>reward_type: sparse/dense"]
    end
    
    RTE["RobotTaskEnv<br/>Composition framework<br/>Implements gymnasium.Env"]
    
    REACH --> RTE
    PUSH --> RTE
    SLIDE --> RTE
    PAP --> RTE
    STACK --> RTE
    FLIP --> RTE
    
    RTE --> SIM
    RTE --> ROBOT
    RTE --> TASK
    
    ROBOT --> SIM
    TASK --> SIM
    
    style RTE fill:#f9f9f9
```

**Composition Pattern**

Each concrete environment class (e.g., `PandaReachEnv`) follows the same initialization pattern defined in [panda_gym/envs/panda_tasks.py]():

1. **Create PyBullet instance**: Initializes the physics simulation with specified render mode and renderer
2. **Instantiate Panda robot**: Configures the robot with:
   - `block_gripper`: Set to `True` for tasks that don't require grasping (Reach, Push, Slide)
   - `control_type`: Either `"ee"` (end-effector) or `"joints"` based on variant
   - `base_position`: Fixed at `[-0.6, 0.0, 0.0]`
3. **Instantiate Task**: Creates the task-specific implementation with specified `reward_type`
4. **Initialize RobotTaskEnv**: Composes robot and task with rendering parameters

The `RobotTaskEnv` base class handles the gymnasium API implementation, delegating robot control to the `Panda` instance and task logic to the task implementation. For details on the core abstractions, see [Core Abstractions](#3.1).

**Sources:** [panda_gym/envs/panda_tasks.py:16-314](), [README.md:34-50]()

## Available Environments

The six base tasks represent increasing levels of manipulation complexity:

| Task | Gripper | Objects | Episode Length | Difficulty | Environment Class |
|------|---------|---------|----------------|------------|-------------------|
| **Reach** | Blocked | 0 | 50 | ⭐ | `PandaReachEnv` |
| **Push** | Blocked | 1 (cube) | 50 | ⭐⭐ | `PandaPushEnv` |
| **Slide** | Blocked | 1 (puck) | 50 | ⭐⭐ | `PandaSlideEnv` |
| **PickAndPlace** | Free | 1 (cube) | 50 | ⭐⭐⭐ | `PandaPickAndPlaceEnv` |
| **Flip** | Free | 1 (cube) | 50 | ⭐⭐⭐ | `PandaFlipEnv` |
| **Stack** | Free | 2 (cubes) | 100 | ⭐⭐⭐⭐ | `PandaStackEnv` |

**Complete Environment List**

All 24 registered environment IDs organized by configuration:

**Sparse Reward + End-Effector Control** (default):
- `PandaReach-v3`, `PandaPush-v3`, `PandaSlide-v3`, `PandaPickAndPlace-v3`, `PandaStack-v3`, `PandaFlip-v3`

**Dense Reward + End-Effector Control**:
- `PandaReachDense-v3`, `PandaPushDense-v3`, `PandaSlideDense-v3`, `PandaPickAndPlaceDense-v3`, `PandaStackDense-v3`, `PandaFlipDense-v3`

**Sparse Reward + Joint Control**:
- `PandaReachJoints-v3`, `PandaPushJoints-v3`, `PandaSlideJoints-v3`, `PandaPickAndPlaceJoints-v3`, `PandaStackJoints-v3`, `PandaFlipJoints-v3`

**Dense Reward + Joint Control**:
- `PandaReachJointsDense-v3`, `PandaPushJointsDense-v3`, `PandaSlideJointsDense-v3`, `PandaPickAndPlaceJointsDense-v3`, `PandaStackJointsDense-v3`, `PandaFlipJointsDense-v3`

For detailed information about each task's goal, observation space, and success criteria, see the individual task pages under [Tasks Reference](#4.3).

**Sources:** [docs/usage/environments.rst:1-66](), [panda_gym/__init__.py:10-24](), [README.md:54-63]()

## Environment Instantiation

Environments are instantiated using the standard gymnasium API. The `gym.make()` function looks up the environment ID in the registry and creates an instance with the registered configuration:

```mermaid
graph TB
    USER["User Code<br/>gym.make('PandaReach-v3', render_mode='human')"]
    
    USER --> GYMREG["Gymnasium Registry<br/>Lookup environment ID"]
    
    GYMREG --> ENTRY["Entry Point:<br/>panda_gym.envs:PandaReachEnv"]
    
    ENTRY --> KWARGS["Apply Registered Kwargs:<br/>reward_type='sparse'<br/>control_type='ee'"]
    
    KWARGS --> USERKWARGS["Apply User Kwargs:<br/>render_mode='human'"]
    
    USERKWARGS --> INIT["PandaReachEnv.__init__()<br/>Creates PyBullet, Panda, Reach"]
    
    INIT --> SUPER["Calls RobotTaskEnv.__init__()<br/>Composes robot + task"]
    
    SUPER --> ENVOBJ["Environment Instance<br/>Ready for reset() and step()"]
    
    style INIT fill:#f9f9f9
    style SUPER fill:#f9f9f9
```

**Example Usage**

```python
import gymnasium as gym
import panda_gym

# Create environment with default settings (sparse reward, ee control)
env = gym.make('PandaReach-v3', render_mode="human")

# Create environment with custom configuration
env = gym.make(
    'PandaStackDense-v3',  # Dense reward variant of Stack task
    render_mode="rgb_array",
    renderer="OpenGL",
    render_width=720,
    render_height=480
)
```

The `reward_type` and `control_type` parameters are fixed by the environment ID and cannot be overridden at instantiation time. Rendering parameters can be customized as keyword arguments to `gym.make()`.

**Sources:** [README.md:34-50](), [examples/PickAndPlace.ipynb:48-64]()

## Observation and Action Spaces

All panda-gym environments use a goal-conditioned design with dictionary observation spaces compatible with Hindsight Experience Replay (HER):

**Observation Space Structure**:
- `"observation"`: Robot state (end-effector or joint positions/velocities) and object states
- `"achieved_goal"`: Current achieved goal (e.g., object position/orientation)
- `"desired_goal"`: Target goal to achieve

**Action Space**:
- **End-effector control** (`ee`): 4-dimensional continuous action space
  - 3D displacement of the end-effector
  - Gripper control (open/close)
- **Joint control** (`joints`): 8-dimensional continuous action space
  - 7 joint positions for the Panda arm
  - Gripper control (open/close)

The specific observation dimensions and goal representations vary by task. For detailed space specifications, see [Panda Robot](#4.2) for robot observations and the individual task pages under [Tasks Reference](#4.3) for task-specific goals.

**Sources:** [docs/usage/environments.rst:6-23](), [panda_gym/envs/panda_tasks.py:16-314]()

## Episode Configuration

Episodes have task-specific maximum lengths configured during registration:

| Task Type | Max Episode Steps | Rationale |
|-----------|------------------|-----------|
| Reach, Push, Slide, PickAndPlace, Flip | 50 | Standard manipulation tasks |
| Stack | 100 | More complex; requires picking and placing two objects sequentially |

These limits apply to all variants of each task regardless of control type or reward type. Episodes terminate early if the task is successfully completed (for sparse rewards) or can run to the full limit (typical for dense rewards during training).

**Sources:** [panda_gym/__init__.py:21]()

## Testing and Validation

All 24 environment variants are systematically tested using pytest parametrization:

```mermaid
graph LR
    ENV_IDS["ENV_IDS List<br/>24 environment IDs"]
    
    ENV_IDS --> TEST1["test_env()<br/>Run 1000 random steps<br/>Check reset/step/close"]
    
    ENV_IDS --> TEST2["test_check_env()<br/>gymnasium.utils.env_checker<br/>Validate API compliance"]
    
    TEST1 --> PYTEST["pytest<br/>48 test cases total<br/>2 tests × 24 environments"]
    TEST2 --> PYTEST
    
    PYTEST --> CI["CI/CD Pipeline<br/>4 OS × 4 Python versions"]
```

The test suite in [test/envs_test.py]() verifies:
1. **Functional testing**: Each environment can be created, reset, stepped through 1000 random actions, and closed without errors
2. **API compliance**: Each environment passes gymnasium's official environment checker

**Sources:** [test/envs_test.py:1-32]()

## Related Pages

- **[Environment Variants](#4.1)**: Detailed explanation of control types and reward types
- **[Panda Robot](#4.2)**: Robot implementation, observation space, and control modes
- **[Tasks Reference](#4.3)**: Overview of task implementations and their common patterns
  - [Reach Task](#4.3.1), [Push Task](#4.3.2), [Slide Task](#4.3.3)
  - [PickAndPlace Task](#4.3.4), [Stack Task](#4.3.5), [Flip Task](#4.3.6)
- **[Core Abstractions](#3.1)**: `RobotTaskEnv`, `PyBulletRobot`, and `Task` base classes
- **[Basic Interaction](#5.1)**: Using the gymnasium API with panda-gym environments
- **[Rendering Options](#5.2)**: Configuring rendering modes and viewpoints

---

