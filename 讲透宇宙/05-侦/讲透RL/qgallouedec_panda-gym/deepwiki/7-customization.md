<!-- source: DeepWiki mcp.deepwiki.com · repo qgallouedec/panda-gym · page 7 Customization · fetched 2026-11-13 -->

# Customization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/custom/custom_env.rst](docs/custom/custom_env.rst)
- [docs/usage/manual_control.rst](docs/usage/manual_control.rst)
- [docs/usage/save_restore_state.rst](docs/usage/save_restore_state.rst)
- [panda_gym/envs/core.py](panda_gym/envs/core.py)

</details>



This page explains how to extend panda-gym by creating custom robots, tasks, and environments. The panda-gym framework is designed with extensibility as a core principle, allowing you to implement new manipulation tasks, integrate different robot models, or compose entirely new robotic environments while leveraging the existing PyBullet simulation infrastructure.

For detailed implementation guides, see:
- Creating custom tasks: [7.1](#7.1)
- Creating custom robots: [7.2](#7.2)  
- Creating custom environments: [7.3](#7.3)

For information about using existing environments, see [5](#5). For training RL agents, see [6](#6).

---

## Extensibility Architecture

The panda-gym codebase is built on three abstract base classes that define clear extension points:

```mermaid
graph TB
    subgraph "Abstract Interfaces (panda_gym/envs/core.py)"
        PyBulletRobot["PyBulletRobot<br/>(Abstract Base Class)<br/>Lines 12-157"]
        Task["Task<br/>(Abstract Base Class)<br/>Lines 159-195"]
        RobotTaskEnv["RobotTaskEnv<br/>(Concrete Composition)<br/>Lines 197-347"]
    end
    
    subgraph "User Implementations"
        CustomRobot["MyRobot<br/>extends PyBulletRobot"]
        CustomTask["MyTask<br/>extends Task"]
        CustomEnv["MyRobotTaskEnv<br/>extends RobotTaskEnv"]
    end
    
    subgraph "Shared Infrastructure"
        PyBullet["PyBullet<br/>Simulation Wrapper"]
    end
    
    CustomRobot -->|"implements abstract methods"| PyBulletRobot
    CustomTask -->|"implements abstract methods"| Task
    CustomEnv -->|"composes"| CustomRobot
    CustomEnv -->|"composes"| CustomTask
    CustomEnv -->|"inherits from"| RobotTaskEnv
    
    PyBulletRobot -.->|"uses"| PyBullet
    Task -.->|"uses"| PyBullet
    RobotTaskEnv -.->|"uses"| PyBullet
```

**Sources:** [panda_gym/envs/core.py:1-347](), [docs/custom/custom_env.rst:1-46]()

---

## Three Extension Points

The framework defines three types of customization, each targeting a specific aspect of the robotic environment:

| Component | Base Class | Primary Responsibility | Abstract Methods to Implement |
|-----------|------------|------------------------|-------------------------------|
| **Robot** | `PyBulletRobot` | Robot control, kinematics, joint management, observations from robot state | `set_action()`, `get_obs()`, `reset()` |
| **Task** | `Task` | Goal specification, scene objects, reward computation, success criteria | `reset()`, `get_obs()`, `get_achieved_goal()`, `is_success()`, `compute_reward()` |
| **Environment** | `RobotTaskEnv` | Composition of robot + task, gymnasium interface, rendering configuration | None (concrete class, override `__init__()` only) |

**Sources:** [panda_gym/envs/core.py:12-195]()

---

## Abstract Method Requirements

### PyBulletRobot Interface

The `PyBulletRobot` class requires implementation of three abstract methods:

```mermaid
classDiagram
    class PyBulletRobot {
        <<abstract>>
        +sim: PyBullet
        +body_name: str
        +action_space: spaces.Space
        +joint_indices: np.ndarray
        +joint_forces: np.ndarray
        +__init__(sim, body_name, file_name, base_position, action_space, joint_indices, joint_forces)
        +setup() void
        +set_action(action)* void
        +get_obs()* np.ndarray
        +reset()* void
        +get_link_position(link) np.ndarray
        +get_link_velocity(link) np.ndarray
        +get_joint_angle(joint) float
        +get_joint_velocity(joint) float
        +control_joints(target_angles) void
        +set_joint_angles(angles) void
        +inverse_kinematics(link, position, orientation) np.ndarray
    }
    
    class MyRobot {
        +set_action(action) void
        +get_obs() np.ndarray
        +reset() void
    }
    
    MyRobot --|> PyBulletRobot : extends
```

The base class provides utility methods for accessing simulation state ([panda_gym/envs/core.py:79-156]()), while concrete implementations must define:
- `set_action()`: Convert actions to robot commands ([panda_gym/envs/core.py:60-65]())
- `get_obs()`: Return robot state observations ([panda_gym/envs/core.py:68-73]())
- `reset()`: Initialize robot to starting configuration ([panda_gym/envs/core.py:76-77]())

**Sources:** [panda_gym/envs/core.py:12-157]()

### Task Interface

The `Task` class requires implementation of five abstract methods:

```mermaid
classDiagram
    class Task {
        <<abstract>>
        +sim: PyBullet
        +goal: np.ndarray
        +np_random: np.random.Generator
        +__init__(sim)
        +reset()* void
        +get_obs()* np.ndarray
        +get_achieved_goal()* np.ndarray
        +get_goal() np.ndarray
        +is_success(achieved_goal, desired_goal, info)* np.ndarray
        +compute_reward(achieved_goal, desired_goal, info)* np.ndarray
    }
    
    class MyTask {
        +reset() void
        +get_obs() np.ndarray
        +get_achieved_goal() np.ndarray
        +is_success(achieved_goal, desired_goal, info) np.ndarray
        +compute_reward(achieved_goal, desired_goal, info) np.ndarray
    }
    
    MyTask --|> Task : extends
```

These methods define the task's behavior:
- `reset()`: Sample new goal and reset scene objects ([panda_gym/envs/core.py:170-171]())
- `get_obs()`: Return task-specific observations (object positions, etc.) ([panda_gym/envs/core.py:174-175]())
- `get_achieved_goal()`: Extract current goal achievement state ([panda_gym/envs/core.py:178-179]())
- `is_success()`: Determine if goal is achieved ([panda_gym/envs/core.py:189-190]())
- `compute_reward()`: Calculate reward signal ([panda_gym/envs/core.py:193-194]())

**Sources:** [panda_gym/envs/core.py:159-195]()

---

## Composition Pattern

Custom environments are created by composing a robot implementation with a task implementation through the `RobotTaskEnv` class:

```mermaid
graph LR
    subgraph "Your Implementation"
        MyRobot["MyRobot(PyBulletRobot)"]
        MyTask["MyTask(Task)"]
        MyEnv["MyRobotTaskEnv(RobotTaskEnv)"]
    end
    
    subgraph "Initialization Flow"
        Init["__init__(render_mode)"]
        CreateSim["sim = PyBullet(render_mode)"]
        CreateRobot["robot = MyRobot(sim)"]
        CreateTask["task = MyTask(sim)"]
        SuperInit["super().__init__(robot, task)"]
    end
    
    Init --> CreateSim
    CreateSim --> CreateRobot
    CreateSim --> CreateTask
    CreateRobot --> SuperInit
    CreateTask --> SuperInit
    
    SuperInit -.->|"uses"| MyRobot
    SuperInit -.->|"uses"| MyTask
    
    MyRobot -.->|"instance of"| MyEnv
    MyTask -.->|"instance of"| MyEnv
```

The `RobotTaskEnv` base class handles:
- Gymnasium API compliance ([panda_gym/envs/core.py:276-326]())
- Observation space construction from robot and task ([panda_gym/envs/core.py:237-243]())
- Goal-conditioned observation dictionary ([panda_gym/envs/core.py:265-274]())
- Rendering configuration ([panda_gym/envs/core.py:248-263]())
- State save/restore functionality ([panda_gym/envs/core.py:288-314]())

**Sources:** [panda_gym/envs/core.py:197-347](), [docs/custom/custom_env.rst:9-26]()

---

## Minimal Implementation Example

Here is the minimal code structure for creating a custom environment:

```python
from panda_gym.envs.core import RobotTaskEnv
from panda_gym.pybullet import PyBullet


class MyRobotTaskEnv(RobotTaskEnv):
    """My custom robot-task environment."""

    def __init__(self, render_mode):
        sim = PyBullet(render_mode=render_mode)
        robot = MyRobot(sim)
        task = MyTask(sim)
        super().__init__(robot, task)
```

This pattern ([docs/custom/custom_env.rst:11-24]()):
1. Creates a `PyBullet` simulation instance with specified render mode
2. Instantiates the robot with the simulation
3. Instantiates the task with the same simulation
4. Delegates to `RobotTaskEnv.__init__()` for environment setup

The `RobotTaskEnv` superclass automatically:
- Validates that robot and task share the same simulation ([panda_gym/envs/core.py:227]())
- Constructs the observation space by probing robot and task ([panda_gym/envs/core.py:233-243]())
- Sets up the action space from the robot ([panda_gym/envs/core.py:244]())
- Configures rendering parameters ([panda_gym/envs/core.py:248-263]())

**Sources:** [docs/custom/custom_env.rst:11-26](), [panda_gym/envs/core.py:215-263]()

---

## Shared Simulation Instance

A critical requirement is that the robot and task must share the same `PyBullet` simulation instance:

```mermaid
graph TB
    Sim["PyBullet Simulation Instance<br/>sim = PyBullet(render_mode)"]
    
    Robot["MyRobot(sim)<br/>self.sim = sim"]
    Task["MyTask(sim)<br/>self.sim = sim"]
    
    Env["RobotTaskEnv.__init__(robot, task)<br/>assert robot.sim == task.sim"]
    
    Sim -->|"passed to"| Robot
    Sim -->|"passed to"| Task
    
    Robot -->|"composed into"| Env
    Task -->|"composed into"| Env
    
    Env -.->|"validates"| Assertion["Assertion Check<br/>Line 227"]
```

This ensures that:
- Robot and task interact with the same physics world
- Object loading and manipulation occur in a single simulation
- State management functions correctly

The validation occurs in [panda_gym/envs/core.py:227]() with: `assert robot.sim == task.sim`

**Sources:** [panda_gym/envs/core.py:227](), [docs/custom/custom_env.rst:21-23]()

---

## Customization Workflow Summary

The typical workflow for creating a custom environment:

| Step | Action | Details | See Page |
|------|--------|---------|----------|
| 1 | **Design Task** | Define goal structure, objects needed, success criteria, reward function | [7.1](#7.1) |
| 2 | **Implement Task** | Extend `Task` class, implement 5 abstract methods | [7.1](#7.1) |
| 3 | **Design Robot** (optional) | Define control mode, action space, joint configuration | [7.2](#7.2) |
| 4 | **Implement Robot** (optional) | Extend `PyBulletRobot` class, implement 3 abstract methods | [7.2](#7.2) |
| 5 | **Compose Environment** | Create `RobotTaskEnv` subclass that instantiates robot + task | [7.3](#7.3) |
| 6 | **Test** | Run environment with random actions, verify behavior | [7.3](#7.3) |
| 7 | **Register** (optional) | Register with gymnasium for `gym.make()` compatibility | [3.3](#3.3) |

**Sources:** [docs/custom/custom_env.rst:1-46]()

---

## Key Design Principles

The customization system follows these design principles:

**Separation of Concerns**: Robot handles control and kinematics; Task handles goals and rewards; Environment handles composition and API compliance. This allows independent development and testing of each component.

**Shared Simulation**: Both robot and task reference the same `PyBullet` instance, enabling them to modify the same physics world while maintaining separate responsibilities.

**Goal-Conditioned Design**: The Task interface enforces goal-conditioned structure (`achieved_goal`, `desired_goal`) compatible with Hindsight Experience Replay (HER) and other goal-conditioned RL algorithms.

**Minimal Interface**: Abstract methods are kept minimal - only what varies between implementations. Common functionality is provided by base classes through concrete helper methods.

**Composition over Inheritance**: Environments are created by composing robot and task instances rather than through deep inheritance hierarchies.

**Sources:** [panda_gym/envs/core.py:12-347]()

---

## Next Steps

For detailed implementation guides:
- **[Creating Custom Tasks](#7.1)**: Implement the `Task` interface to define new manipulation objectives
- **[Creating Custom Robots](#7.2)**: Implement the `PyBulletRobot` interface for new robot models
- **[Creating Custom Environments](#7.3)**: Complete examples of composing robots and tasks into working environments

For working with existing components, see:
- **[Panda Robot](#4.2)**: Reference implementation showing end-effector and joint control
- **[Tasks Reference](#4.3)**: Six example task implementations demonstrating different complexity levels
- **[PyBullet Wrapper](#3.2)**: Simulation API used by robot and task implementations

**Sources:** [docs/custom/custom_env.rst:1-46]()

---

