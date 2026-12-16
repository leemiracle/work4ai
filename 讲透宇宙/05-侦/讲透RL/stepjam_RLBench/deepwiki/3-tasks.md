<!-- source: DeepWiki mcp.deepwiki.com · repo stepjam/RLBench · page 3 Tasks · fetched 2026-11-13 -->

# Tasks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rlbench/backend/conditions.py](rlbench/backend/conditions.py)
- [rlbench/backend/task.py](rlbench/backend/task.py)
- [rlbench/task_ttms/open_washing_machine.ttm](rlbench/task_ttms/open_washing_machine.ttm)
- [rlbench/task_ttms/stack_chairs.ttm](rlbench/task_ttms/stack_chairs.ttm)
- [rlbench/tasks/__init__.py](rlbench/tasks/__init__.py)
- [rlbench/tasks/beat_the_buzz.py](rlbench/tasks/beat_the_buzz.py)
- [rlbench/tasks/open_washing_machine.py](rlbench/tasks/open_washing_machine.py)
- [rlbench/tasks/stack_chairs.py](rlbench/tasks/stack_chairs.py)

</details>



This page provides a comprehensive overview of the task system in RLBench. Tasks are the core building blocks that define robotic manipulation challenges within the simulation environment. Each task has specific success conditions, initialization procedures, and can be configured with multiple variations to support a wide range of research paradigms.

For information about how tasks are executed within the environment, see [Environment](#2.1) and [Scene and Task Environment](#2.2).

## Task System Overview

The RLBench task system is designed to be extensible and modular, allowing researchers to create custom robotic manipulation challenges or use the 100+ pre-implemented tasks. Each task is defined by:

1. A physical setup (using CoppeliaSim TTM files)
2. Success/failure conditions
3. Variations that modify the task parameters
4. Task descriptions for human/agent understanding

```mermaid
graph TD
    Task["Task Abstract Class"] --> |"extends"| CustomTask["Custom Tasks (100+)"]
    Task --> |"defines"| Methods["Core Methods:
    - init_task()
    - init_episode()
    - variation_count()"]
    Task --> |"uses"| TTMFile["TTM Scene File"]
    Task --> |"registers"| SuccessCond["Success Conditions"]
    Task --> |"registers"| FailCond["Failure Conditions"]
    Task --> |"registers"| Graspable["Graspable Objects"]
    
    SuccessCond --> Condition["Condition System"]
    FailCond --> Condition
    
    CustomTask --> |"organizes into"| TaskSets["Task Sets"]
    TaskSets --> FSsets["Few-Shot Sets:
    - FS10_V1
    - FS25_V1
    - FS50_V1
    - FS95_V1"]
    TaskSets --> MTsets["Multi-Task Sets:
    - MT15_V1
    - MT30_V1
    - MT55_V1
    - MT100_V1"]
```

Sources: [rlbench/backend/task.py](), [rlbench/tasks/__init__.py]()

## Task Base Class

All tasks in RLBench extend the abstract `Task` class, which defines the interface for task implementation. The lifecycle of a task involves loading its TTM file, initializing the task, and handling episode resets with variations.

### Key Methods

| Method | Purpose | Implementation Requirement |
|--------|---------|----------------------------|
| `init_task()` | Initialize the task once when loaded | Required |
| `init_episode(index)` | Initialize each episode with variation | Required |
| `variation_count()` | Return number of variations | Required |
| `get_low_dim_state()` | Return state of objects | Provided |
| `step()` | Called each simulation step | Optional override |
| `cleanup()` | Called at episode end | Optional override |
| `success()` | Check if task is successful | Provided |

Sources: [rlbench/backend/task.py:53-167]()

### Task Registration Methods

The base `Task` class provides several methods to register important components of a task:

```mermaid
graph TD
    Task["Task Class"] --> |"provides"| register["Registration Methods"]
    register --> success["register_success_conditions()"]
    register --> fail["register_fail_conditions()"]
    register --> grasp["register_graspable_objects()"]
    register --> waypoint1["register_waypoint_ability_start()"]
    register --> waypoint2["register_waypoint_ability_end()"]
    register --> waypoint3["register_waypoints_should_repeat()"]
    
    success --> |"takes"| Condition["Condition objects"]
    fail --> |"takes"| Condition
    grasp --> |"takes"| Objects["PyRep Objects"]
```

Sources: [rlbench/backend/task.py:180-259]()

## Condition System

Tasks define success and failure criteria using a system of `Condition` objects. These conditions are checked during task execution to determine if the task has been completed or failed.

### Base Condition Types

| Condition Type | Purpose | Example Use |
|----------------|---------|-------------|
| `DetectedCondition` | Checks if an object is detected by a sensor | Detecting an object has reached a target location |
| `JointCondition` | Checks if a joint has moved enough | Verifying a door or drawer has been opened |
| `NothingGrasped` | Checks if the gripper is empty | Ensuring the robot has released an object |
| `GraspedCondition` | Checks if a specific object is grasped | Verifying the robot is holding the correct object |
| `ConditionSet` | Combines multiple conditions (AND) | Creating complex success criteria |
| `OrConditions` | Combines conditions with OR logic | Providing alternative success paths |

Sources: [rlbench/backend/conditions.py:10-194]()

### Custom Conditions

Tasks can define custom conditions by extending the `Condition` class. For example, the `StackChairs` task defines a custom condition to check if chairs are properly oriented:

```mermaid
classDiagram
    class Condition {
        +condition_met() bool, bool
        +reset()
    }
    
    class CustomCondition {
        +condition_met() bool, bool
    }
    
    class ChairsOrientedCondition {
        -objs: List[Object]
        -error: float
        +condition_met() bool, bool
    }
    
    Condition <|-- CustomCondition
    Condition <|-- ChairsOrientedCondition
```

Sources: [rlbench/tasks/stack_chairs.py:15-25](), [rlbench/backend/conditions.py:10-16]()

## Task Implementations

RLBench includes over 100 pre-implemented tasks, ranging from simple tasks like reaching a target to complex multi-step tasks like preparing meals or organizing objects.

### Example: Simple Task Implementation

Here's how the `OpenWashingMachine` task is implemented:

```mermaid
graph TD
    initTask["init_task()"] --> |"gets"| joint["door_joint"]
    initTask --> |"registers"| success["JointCondition (door opened 40°)"]
    
    initEp["init_episode(index)"] --> |"returns"| descriptions["Task descriptions"]
    
    variation["variation_count()"] --> |"returns"| count["1 (single variation)"]
```

Sources: [rlbench/tasks/open_washing_machine.py:13-32]()

### Example: Complex Task with Custom Condition

The `StackChairs` task demonstrates a more complex implementation with custom success criteria:

```mermaid
graph TD
    initTask["init_task()"] --> |"gets"| chairs["chair1, chair2, chair3"]
    initTask --> |"gets"| cushions["cushions1, cushions2, cushions3"]
    initTask --> |"creates"| boundary["SpawnBoundary"]
    initTask --> |"gets"| detector["success ProximitySensor"]
    
    initTask --> |"registers"| conditions["Success Conditions:
    - chair1 detected
    - chair2 detected
    - Nothing grasped
    - Chairs properly oriented"]
    
    initEp["init_episode(index)"] --> |"sets"| colors["Random cushion colors"]
    initEp --> |"arranges"| positions["Random chair positions"]
    
    customCond["ChairsOrientedCondition"] --> conditions
```

Sources: [rlbench/tasks/stack_chairs.py:27-74]()

## Task Sets

RLBench organizes tasks into predefined sets to support different learning paradigms. Two main categories exist:

1. **Few-Shot Learning Sets (FS)**: Include both training and test tasks
2. **Multi-Task Learning Sets (MT)**: Include only training tasks

### Few-Shot Sets

| Set Name | Training Tasks | Test Tasks | Purpose |
|----------|----------------|------------|---------|
| FS10_V1 | 10 | 5 | Small few-shot learning set |
| FS25_V1 | 20 | 5 | Medium few-shot learning set |
| FS50_V1 | 45 | 5 | Large few-shot learning set |
| FS95_V1 | 95 | 5 | Comprehensive few-shot learning set |

### Multi-Task Sets

| Set Name | Training Tasks | Purpose |
|----------|----------------|---------|
| MT15_V1 | 15 | Small multi-task learning set |
| MT30_V1 | 30 | Medium multi-task learning set |
| MT55_V1 | 55 | Large multi-task learning set |
| MT100_V1 | 100 | Comprehensive multi-task learning set |

Sources: [rlbench/tasks/__init__.py:114-257]()

## Task Loading and Execution

Tasks are loaded from TTM files (CoppeliaSim model files) that define the physical setup. The task file itself defines the logic, success conditions, and variations.

```mermaid
sequenceDiagram
    participant User
    participant Env as Environment
    participant TE as TaskEnvironment
    participant Task
    participant TTM as "TTM File"
    participant SIM as "CoppeliaSim"
    
    User->>Env: get_task(task_class)
    Env->>Task: instantiate
    Task->>TTM: load()
    TTM->>SIM: import_model()
    Task->>Task: init_task()
    Env->>TE: create
    User->>TE: reset()
    TE->>Task: init_episode(variation_index)
    Task-->>TE: task descriptions
    User->>TE: step(action)
    TE->>Task: success()
    Task-->>TE: success status
```

Sources: [rlbench/backend/task.py:302-312](), [rlbench/backend/task.py:287-300]()

## Creating Custom Tasks

To create a custom task, you must extend the `Task` class and implement at least the three required methods. Here's a summary of the steps:

1. Create a class extending `Task`
2. Implement `init_task()`, `init_episode(index)`, and `variation_count()`
3. Create a TTM file defining the physical setup
4. Register success conditions, graspable objects, etc.

### Required Implementation Pattern

```mermaid
classDiagram
    class Task {
        +init_task()*
        +init_episode(index)*
        +variation_count()*
        +get_low_dim_state()
        +step()
        +cleanup()
        +success()
    }
    
    class CustomTask {
        +init_task()
        +init_episode(index)
        +variation_count()
    }
    
    Task <|-- CustomTask
```

Sources: [rlbench/backend/task.py:25-168]()

### Best Practices for Task Creation

1. Register all objects you want to be graspable with `register_graspable_objects([objects])`
2. Define clear success conditions using `register_success_conditions([conditions])`
3. If needed, define failure conditions using `register_fail_conditions([conditions])`
4. Provide clear task descriptions in `init_episode` that explain the task in natural language
5. Structure your TTM file with properly named objects for easy reference

## Conclusion

The RLBench task system provides a flexible and extensible framework for defining robotic manipulation challenges. With over 100 pre-implemented tasks and the ability to create custom tasks, it supports a wide range of research paradigms from few-shot learning to multi-task learning.

For more information on task success conditions, see [Success Conditions](#3.3). To understand how to use tasks with the environment system, see [Environment](#2.1).

---

