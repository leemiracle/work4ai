<!-- source: DeepWiki mcp.deepwiki.com · repo facebookresearch/habitat-lab · page 4 Tasks · fetched 2026-11-13 -->

# Tasks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [habitat-baselines/habitat_baselines/rl/hrl/skills/nn_skill.py](habitat-baselines/habitat_baselines/rl/hrl/skills/nn_skill.py)
- [habitat-baselines/habitat_baselines/rl/hrl/skills/skill.py](habitat-baselines/habitat_baselines/rl/hrl/skills/skill.py)
- [habitat-lab/habitat/config/benchmark/rearrange/skills/pick_spot.yaml](habitat-lab/habitat/config/benchmark/rearrange/skills/pick_spot.yaml)
- [habitat-lab/habitat/core/embodied_task.py](habitat-lab/habitat/core/embodied_task.py)
- [habitat-lab/habitat/tasks/rearrange/actions/articulated_agent_action.py](habitat-lab/habitat/tasks/rearrange/actions/articulated_agent_action.py)
- [habitat-lab/habitat/tasks/rearrange/rearrange_sensors.py](habitat-lab/habitat/tasks/rearrange/rearrange_sensors.py)
- [habitat-lab/habitat/tasks/rearrange/rearrange_task.py](habitat-lab/habitat/tasks/rearrange/rearrange_task.py)
- [habitat-lab/habitat/tasks/rearrange/sub_tasks/nav_to_obj_task.py](habitat-lab/habitat/tasks/rearrange/sub_tasks/nav_to_obj_task.py)
- [habitat-lab/habitat/tasks/rearrange/sub_tasks/pick_sensors.py](habitat-lab/habitat/tasks/rearrange/sub_tasks/pick_sensors.py)
- [habitat-lab/habitat/tasks/rearrange/sub_tasks/pick_task.py](habitat-lab/habitat/tasks/rearrange/sub_tasks/pick_task.py)
- [habitat-lab/habitat/tasks/rearrange/utils.py](habitat-lab/habitat/tasks/rearrange/utils.py)

</details>



This document provides an overview of the task system in Habitat-Lab, which defines the goals and evaluation metrics for embodied AI agents. Tasks establish what agents need to accomplish within simulated environments and how their performance is measured. For information about creating episodes for tasks, see [Simulation](#3). For information about implementing agents to solve tasks, see [Human-in-the-Loop (HITL) System](#6).

## Task Architecture

In Habitat-Lab, tasks define the goals, success criteria, measurements, and rewards for agent interactions within environments. The task system follows a hierarchical structure where specialized tasks inherit from base classes.

```mermaid
classDiagram
    class "Task" {
        +reset()
        +step()
        +get_observations()
        +get_metrics()
    }
    
    class "NavigationTask" {
        +measurements
        +sensors
        +reset()
        +step()
        +get_action()
    }
    
    class "RearrangeTask" {
        +desired_resting
        +is_gripper_closed
        +reset()
        +step()
        +_check_episode_is_active()
    }
    
    class "RearrangePickTaskV1" {
        +targ_idx
        +reset()
        +step()
    }
    
    class "DynNavRLEnv" {
        +nav_goal_pos
        +reset()
        +step()
    }
    
    Task <|-- NavigationTask
    NavigationTask <|-- RearrangeTask
    RearrangeTask <|-- RearrangePickTaskV1
    RearrangeTask <|-- DynNavRLEnv
```

The task architecture consists of the following primary components:

1.  **Base Task** - Defines the fundamental interface for all tasks, represented by `habitat.core.embodied_task.Task` [habitat-lab/habitat/core/embodied_task.py:210-212]().
2.  **NavigationTask** - Extends the base task with navigation-specific functionality, defined in `habitat.tasks.nav.nav.NavigationTask`.
3.  **RearrangeTask** - Builds on `NavigationTask` to add object manipulation capabilities, defined in `habitat.tasks.rearrange.rearrange_task.RearrangeTask` [habitat-lab/habitat/tasks/rearrange/rearrange_task.py:32-34]().
4.  **Specialized Tasks** - Task implementations for specific scenarios, such as `RearrangePickTaskV1` [habitat-lab/habitat/tasks/rearrange/sub_tasks/pick_task.py:21-22]() and `DynNavRLEnv` [habitat-lab/habitat/tasks/rearrange/sub_tasks/nav_to_obj_task.py:33-34]().

Sources:
- [habitat-lab/habitat/tasks/rearrange/rearrange_task.py:32-390]()
- [habitat-lab/habitat/core/embodied_task.py:210-212]()
- [habitat-lab/habitat/tasks/rearrange/sub_tasks/pick_task.py:21-22]()
- [habitat-lab/habitat/tasks/rearrange/sub_tasks/nav_to_obj_task.py:33-34]()

## Task Lifecycle

Tasks follow a specific lifecycle for initialization, execution, and completion:

```mermaid
flowchart TD
    A["Task Initialization"] --> B["Episode Selection"]
    B --> C["Environment Reset"]
    C --> D["Agent Placement"]
    D --> E["Task Reset (e.g., RearrangeTask.reset)"]
    E --> F["Step Loop"]
    F --> G{{"Is Episode\nActive?"}}
    G -- "Yes" --> H["Process Action (e.g., RearrangeTask.step)"]
    H --> I["Update Measurements"]
    I --> J["Return Observations"]
    J --> F
    G -- "No" --> K["Episode Complete"]
    K --> L{{"New Episode?"}}
    L -- "Yes" --> B
    L -- "No" --> M["Task Complete"]
```

When a task is executed:

1.  The task is initialized with its configuration.
2.  An episode is selected from the dataset.
3.  The environment is reset for the new episode.
4.  The agent is placed in its starting position. For `RearrangeTask`, this involves calling `_set_articulated_agent_start` [habitat-lab/habitat/tasks/rearrange/rearrange_task.py:182-183]().
5.  Task-specific reset operations are performed, such as `RearrangeTask.reset` [habitat-lab/habitat/tasks/rearrange/rearrange_task.py:234-294]().
6.  The agent performs steps until the episode is complete.
7.  Each step updates measurements and returns observations.
8.  When the episode completes, either a new episode begins or the task concludes.

Sources:
- [habitat-lab/habitat/tasks/rearrange/rearrange_task.py:234-294]()
- [habitat-lab/habitat/tasks/rearrange/rearrange_task.py:182-183]()

## Task Components

Tasks are composed of several key components that define their behavior and evaluation criteria:

```mermaid
graph TD
    subgraph "Task Framework"
        Task["Task (habitat.core.embodied_task.Task)"] --- Actions["Actions"]
        Task --- Sensors["Sensors"]
        Task --- Measurements["Measurements"]
        Task --- Episodes["Episodes"]
        
        Actions --> ActionSpace["ActionSpace (habitat.core.spaces.ActionSpace)"]
        Actions --> ArticulatedAgentAction["ArticulatedAgentAction (habitat.tasks.rearrange.actions.articulated_agent_action.ArticulatedAgentAction)"]
        
        Sensors --> SensorSuite["SensorSuite (habitat.core.simulator.SensorSuite)"]
        Sensors --> Observations["Observations (habitat.core.simulator.Observations)"]
        Sensors --> TargetCurrentSensor["TargetCurrentSensor (habitat.tasks.rearrange.rearrange_sensors.TargetCurrentSensor)"]
        
        Measurements --> Metrics["Metrics (habitat.core.embodied_task.Metrics)"]
        Measurements --> RearrangePickReward["RearrangePickReward (habitat.tasks.rearrange.sub_tasks.pick_sensors.RearrangePickReward)"]
        
        Episodes --> Dataset["Dataset (habitat.core.dataset.Dataset)"]
        Episodes --> RearrangeEpisode["RearrangeEpisode (habitat.datasets.rearrange.rearrange_dataset.RearrangeEpisode)"]
    end
```

### Actions

Actions define the operations an agent can perform in the environment. Different tasks support different action types. `ArticulatedAgentAction` [habitat-lab/habitat/tasks/rearrange/actions/articulated_agent_action.py:9-10]() is a base class for actions that apply to articulated agents, handling multi-agent scenarios.

| Task Type | Example Actions | Description |
|-----------|-----------------|-------------|
| Navigation | MoveForward, TurnLeft, TurnRight | Basic movement actions for navigating environments |
| Rearrangement | `ArmAction`, `BaseVelocityAction` | Actions for controlling articulated agents and their manipulators |
| Humanoid | `HumanoidJointAction`, `HumanoidPickAction` | Actions for controlling humanoid agents |

Sources:
- [habitat-lab/habitat/tasks/rearrange/actions/articulated_agent_action.py:9-10]()
- [habitat-lab/habitat/core/embodied_task.py:60-61]()

### Sensors

Sensors provide observations to agents, allowing them to perceive the environment. `TargetCurrentSensor` [habitat-lab/habitat/tasks/rearrange/rearrange_sensors.py:52-53]() is an example of a task-specific sensor for rearrangement tasks.

| Sensor Type | Examples | Description |
|-------------|----------|-------------|
| Visual | RGB, Depth, Semantic | Camera-based sensors providing visual observations |
| Position | GPS, Compass | Sensors providing positional information |
| Task-specific | `TargetCurrentSensor`, `JointSensor` | Sensors specific to certain tasks, like `TargetCurrentSensor` [habitat-lab/habitat/tasks/rearrange/rearrange_sensors.py:52-53]() which provides the ground truth object position relative to the robot end-effector. |

Sources:
- [habitat-lab/habitat/tasks/rearrange/rearrange_sensors.py:52-53]()
- [habitat-lab/habitat/tasks/rearrange/rearrange_sensors.py:206-207]()

### Measurements

Measurements evaluate agent performance during task execution. `RearrangePickReward` [habitat-lab/habitat/tasks/rearrange/sub_tasks/pick_sensors.py:49-50]() is a specific reward measure for the pick task.

| Measurement | Description |
|-------------|-------------|
| Success | Binary indicator of task completion |
| SPL | Success weighted by Path Length - efficiency metric |
| Distance to Goal | Distance between agent and goal position |
| Force/Collision | Metrics for physical interactions, e.g., `CollisionDetails` [habitat-lab/habitat/tasks/rearrange/utils.py:61-62]() |
| Task-Specific | Measurements designed for specific tasks, e.g., `RearrangePickReward` [habitat-lab/habitat/tasks/rearrange/sub_tasks/pick_sensors.py:49-50]() |

Sources:
- [habitat-lab/habitat/tasks/rearrange/sub_tasks/pick_sensors.py:49-50]()
- [habitat-lab/habitat/tasks/rearrange/utils.py:61-62]()
- [habitat-lab/habitat/core/embodied_task.py:99-100]()

## Task Types

Habitat-Lab includes several built-in task types for different embodied AI challenges:

### Navigation Tasks

Navigation tasks involve moving an agent to a specified goal location. For details, see [Navigation Tasks](#4.1).

```mermaid
graph TD
    subgraph "Navigation Tasks"
        PointNav["PointNav\nNavigate to coordinates"]
        ObjectNav["ObjectNav\nFind specific object category"]
        ImageNav["ImageNav\nNavigate to image goal"]
        VLN["Vision-Language Navigation\nFollow natural language instructions"]
    end
    
    subgraph "Task Evaluation"
        Success["Success\nReached goal?"]
        SPL["SPL\nPath efficiency"]
        SoftSPL["SoftSPL\nPartial credit for proximity"]
        Distance["Distance to Goal"]
    end
    
    PointNav --> Success
    PointNav --> SPL
    PointNav --> Distance
    
    ObjectNav --> Success
    ObjectNav --> SPL
    ObjectNav --> SoftSPL
```

Navigation tasks typically use:
-   **Actions**: MoveForward, TurnLeft, TurnRight, Stop
-   **Sensors**: RGB, Depth, GPS, Compass
-   **Measurements**: Success, SPL, Distance to Goal

A navigation task is considered successful when the agent calls the Stop action within a threshold distance of the goal.

Sources:
- [habitat-lab/habitat/tasks/rearrange/sub_tasks/nav_to_obj_task.py:33-34]()

### Rearrangement Tasks

Rearrangement tasks involve manipulating objects to achieve specific configurations. The `RearrangeTask` [habitat-lab/habitat/tasks/rearrange/rearrange_task.py:32-34]() class provides the base for these tasks, with specific implementations like `RearrangePickTaskV1` [habitat-lab/habitat/tasks/rearrange/sub_tasks/pick_task.py:21-22]() for picking objects. For details, see [Rearrangement Tasks](#4.2).

```mermaid
graph TD
    subgraph "Rearrangement Tasks"
        Pick["RearrangePickTaskV1\nGrasp specific object"]
        Place["Place\nPosition object at goal"]
        ArtObj["Articulated Object\nOpen/close containers"]
        NavPick["DynNavRLEnv+Pick\nNavigate to and pick object"]
        Composite["Composite\nCombination of subtasks"]
    end
    
    subgraph "Task Evaluation"
        DidPickObjectMeasure["DidPickObjectMeasure\nObject grasped correctly?"]
        PlaceSuccess["Place Success\nObject at goal position?"]
        EndEffectorToObjectDistance["EndEffectorToObjectDistance\nTo object/goal"]
        ArtObjSuccess["Articulated Object Success\nDesired state achieved?"]
    end
    
    Pick --> DidPickObjectMeasure
    Pick --> EndEffectorToObjectDistance
    
    Place --> PlaceSuccess
    Place --> EndEffectorToObjectDistance
    
    ArtObj --> ArtObjSuccess
    
    NavPick --> DidPickObjectMeasure
    NavPick --> EndEffectorToObjectDistance
```

Rearrangement tasks typically use:
-   **Actions**: `ArmAction`, `BaseVelocityAction`, `GripAction`
-   **Sensors**: RGB, Depth, `JointSensor` [habitat-lab/habitat/tasks/rearrange/rearrange_sensors.py:206-207](), `EEPositionSensor`
-   **Measurements**: Object to Goal Distance, `EndEffectorToObjectDistance` [habitat-lab/habitat/tasks/rearrange/sub_tasks/pick_sensors.py:15-16](), `DidPickObjectMeasure` [habitat-lab/habitat/tasks/rearrange/sub_tasks/pick_sensors.py:28-29]()

Sources:
- [habitat-lab/habitat/tasks/rearrange/rearrange_task.py:32-134]()
- [habitat-lab/habitat/tasks/rearrange/sub_tasks/pick_sensors.py:28-29]()
- [habitat-lab/habitat/tasks/rearrange/sub_tasks/pick_sensors.py:15-16]()
- [habitat-lab/habitat/tasks/rearrange/rearrange_sensors.py:206-207]()
- [habitat-lab/habitat/tasks/rearrange/sub_tasks/pick_task.py:21-22]()
- [habitat-lab/habitat/tasks/rearrange/sub_tasks/nav_to_obj_task.py:33-34]()

### PDDL Multi-Task System

The PDDL (Planning Domain Definition Language) multi-task system allows for defining complex, compositional rearrangement tasks. It uses PDDL domains, predicates, actions, and logical expressions to specify task goals and transitions between sub-tasks. This system is often used in conjunction with hierarchical reinforcement learning (HRL) policies, where high-level policies select PDDL actions and low-level skills execute them. For details, see [PDDL Multi-Task System](#4.3).

Sources:
- [habitat-baselines/habitat_baselines/rl/hrl/skills/skill.py:119-154]()

### Social Navigation and Multi-Agent Tasks

Habitat-Lab supports tasks involving multiple agents and social interactions, such as the social navigation task. This includes multi-agent sensors and benchmarks like Spot-Human configurations. For details, see [Social Navigation and Multi-Agent Tasks](#4.4).

Sources:
- [habitat-lab/habitat/tasks/rearrange/rearrange_task.py:130-133]()
- [habitat-lab/habitat/tasks/rearrange/actions/articulated_agent_action.py:19-33]()

### Custom Task Creation

Habitat-Lab is designed to be extensible, allowing users to define and register their own custom tasks, actions, sensors, and measures. This enables researchers to tailor tasks to specific research questions or create novel embodied AI challenges. For details, see [Custom Task Creation](#4.5).

Sources:
- [habitat-lab/habitat/core/registry.py:23-24]() (General registry mechanism)
- [habitat-lab/habitat/tasks/rearrange/rearrange_task.py:32-34]() (Example of task registration)
- [habitat-lab/habitat/tasks/rearrange/rearrange_sensors.py:52-53]() (Example of sensor registration)
- [habitat-lab/habitat/tasks/rearrange/sub_tasks/pick_sensors.py:28-29]() (Example of measure registration)

## Task Registration and Configuration

Tasks are registered using the registry pattern and configured through YAML files:

```mermaid
graph TD
    subgraph "Task Registration and Configuration"
        TaskYAML["YAML Configuration (e.g., pick_spot.yaml)"]
        TaskConfig["TaskConfig Object (OmegaConf)"]
        Registry["Task Registry (@registry.register_task)"]
        TaskClass["Task Class Implementation (e.g., RearrangeTask)"]
        
        TaskYAML --> TaskConfig
        TaskConfig --> Registry
        Registry --> TaskClass
    end
```

1.  **Task Registration**: Tasks are registered with the `@registry.register_task` decorator, as seen with `RearrangeTask` [habitat-lab/habitat/tasks/rearrange/rearrange_task.py:32-34]().
2.  **Configuration**: Tasks are configured through structured configs and YAML files, such as `pick_spot.yaml` [habitat-lab/habitat/config/benchmark/rearrange/skills/pick_spot.yaml:1-84](). The `OmegaConf` library is used for managing these configurations.
3.  **Instantiation**: Task instances are created through the registry using their config.

Example of a task registration:

```python
@registry.register_task(name="RearrangeEmptyTask-v0")
class RearrangeTask(NavigationTask):
    # Task implementation
```

Sources:
- [habitat-lab/habitat/tasks/rearrange/rearrange_task.py:32-34]()
- [habitat-lab/habitat/config/benchmark/rearrange/skills/pick_spot.yaml:1-84]()
- [habitat-lab/habitat/core/embodied_task.py:16-17]()

## Working with the Task System

### Task Execution Process

The task execution process involves:

1.  **Initialization**: Creating a task instance with configuration.
2.  **Episode Selection**: Choosing an episode from the dataset.
3.  **Reset**: Preparing the environment for the episode, calling `env.reset()` which in turn calls `task.reset()` [habitat-lab/habitat/tasks/rearrange/rearrange_task.py:107-108]().
4.  **Step Loop**: Processing agent actions and returning observations, via `env.step()` which calls `task.step()` [habitat-lab/habitat/tasks/rearrange/sub_tasks/pick_task.py:103-105]().
5.  **Evaluation**: Measuring agent performance on the task using `env.get_metrics()`.

Example task execution flow:

```python
# Initialize environment with task
env = habitat.Env(config=config)

# Reset for a new episode
observations = env.reset()

# Step loop
while not env.episode_over:
    action = agent.act(observations)
    observations = env.step(action)
    metrics = env.get_metrics()
```

Sources:
- [habitat-lab/habitat/tasks/rearrange/rearrange_task.py:107-108]()
- [habitat-lab/habitat/tasks/rearrange/sub_tasks/pick_task.py:103-105]()

### Creating Custom Tasks

To create a custom task:

1.  Define a new task class inheriting from an appropriate base task, such as `RearrangeTask` [habitat-lab/habitat/tasks/rearrange/rearrange_task.py:32-34]().
2.  Implement required methods (`reset`, `step`, etc.).
3.  Define task-specific measurements (e.g., `Measure` [habitat-lab/habitat/core/embodied_task.py:98-100]()) and sensors (e.g., `Sensor` [habitat-lab/habitat/core/simulator.py:100-102]()).
4.  Register the task with the registry using `@registry.register_task`.
5.  Create configuration files for the task.

Custom tasks should follow the existing patterns in the codebase to maintain consistency and compatibility with the broader Habitat ecosystem.

Sources:
- [habitat-lab/habitat/tasks/rearrange/rearrange_task.py:32-85]()
- [habitat-lab/habitat/core/embodied_task.py:98-100]()
- [habitat-lab/habitat/core/simulator.py:100-102]()

## Integration with Simulator

Tasks integrate closely with the simulator to create complete environments:

```mermaid
graph TD
    subgraph "Task-Simulator Integration"
        Task["Task (habitat.core.embodied_task.Task)"]
        Simulator["Simulator (habitat.core.simulator.Simulator)"]
        RearrangeSim["RearrangeSim (habitat.tasks.rearrange.rearrange_sim.RearrangeSim)"]
        
        Task --> Simulator
        RearrangeSim -.-> Simulator
        
        Task -- "1. Reset (task.reset)" --> Simulator
        Simulator -- "2. Initial Observations" --> Task
        Task -- "3. Process Action (task.step)" --> Simulator
        Simulator -- "4. Updated State" --> Task
        Task -- "5. Evaluate Metrics" --> Measurements
    end
```

The task system works with simulators by:
1.  Defining what should happen in the environment.
2.  Processing agent actions.
3.  Computing relevant metrics.
4.  Determining episode termination conditions.

The simulator handles:
1.  Physics simulation.
2.  Rendering observations.
3.  Applying actions to the simulated environment.

`RearrangeSim` [habitat-lab/habitat/tasks/rearrange/rearrange_sim.py:18-19]() is a specialized simulator for rearrangement tasks, providing additional functionalities like collision detection (`rearrange_collision` [habitat-lab/habitat/tasks/rearrange/utils.py:121-129]()).

Sources:
- [habitat-lab/habitat/tasks/rearrange/rearrange_sim.py:18-19]()
- [habitat-lab/habitat/tasks/rearrange/utils.py:121-129]()
- [habitat-lab/habitat/core/simulator.py:100-102]()

## Summary

Tasks are a central component in Habitat-Lab that define what agents need to accomplish and how their performance is measured. The task system provides a flexible framework for creating a wide range of embodied AI challenges, from simple navigation to complex object manipulation.

By understanding the task architecture, components, and lifecycle, researchers can effectively use existing tasks and create new ones to advance embodied AI research.

---

