<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/android_world · page 2 Core Architecture · fetched 2026-11-24 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [android_world/constants.py](android_world/constants.py)
- [android_world/suite_utils.py](android_world/suite_utils.py)
- [android_world/suite_utils_test.py](android_world/suite_utils_test.py)
- [android_world/task_evals/miniwob/miniwob_base.py](android_world/task_evals/miniwob/miniwob_base.py)
- [android_world/task_evals/single/browser.py](android_world/task_evals/single/browser.py)
- [android_world/task_evals/task_eval.py](android_world/task_evals/task_eval.py)

</details>



This document provides a detailed explanation of the core architecture of Android World, focusing on the foundational components that enable agent-based task automation and evaluation on Android devices. For specific details about task implementation, see [Suite and Task Evaluation Framework](#2.1), and for information about environment implementation, see [Environment and Controller](#2.2).

## System Overview

Android World is designed as a layered architecture that enables agents to interact with an Android environment through a series of abstractions. The system consists of the following key components:

```mermaid
graph TD
    subgraph "Task Management"
        Suite["Suite\n(suite_utils.py)"]
        TaskEval["TaskEval\n(task_eval.py)"]
    end
    
    subgraph "Agent Framework"
        Agent["EnvironmentInteractingAgent"]
    end
    
    subgraph "Environment Layer"
        AsyncEnv["AsyncEnv\n(interface.py)"]
        AndroidWorldController["AndroidWorldController"]
        State["State\n(interface.py)"]
    end
    
    subgraph "Device Interaction"
        Actuation["actuation.py"]
        JSONAction["JSONAction"]
        AdbUtils["adb_utils.py"]
    end

    Suite -->|"contains"| TaskEval
    Agent -->|"interacts with"| AsyncEnv
    AsyncEnv -->|"uses"| AndroidWorldController
    AsyncEnv -->|"returns"| State
    Agent -->|"creates"| JSONAction
    JSONAction -->|"executed by"| Actuation
    Actuation -->|"uses"| AdbUtils
    TaskEval -->|"validates using"| AsyncEnv
```

The architecture follows a clear separation of concerns:
- **Task Management**: Defines tasks and evaluation criteria
- **Agent Framework**: Implements autonomous agents that interact with the environment
- **Environment Layer**: Provides an abstraction over the Android device
- **Device Interaction**: Handles the low-level interaction with the Android device

Sources: [android_world/suite_utils.py:47-70](), [android_world/task_evals/task_eval.py:28-184](), [android_world/env/interface.py:73-197]()

## Task Evaluation System

The task evaluation system is built around two main components: the `Suite` class and the `TaskEval` class.

```mermaid
classDiagram
    class Suite {
        +dict[str, list[TaskEval]] tasks
        +str suite_family
        +create_suite()
        +run()
    }
    
    class TaskEval {
        <<abstract>>
        +str template
        +dict params
        +bool initialized
        +float complexity
        +tuple app_names
        +str goal
        +initialize_task(env)
        +is_successful(env): float
        +tear_down(env)
        +generate_random_params(): dict
    }
    
    Suite "1" --* "many" TaskEval : contains
```

### Suite

The `Suite` class (defined in [android_world/suite_utils.py:47-70]()) is a dictionary that maps task names to lists of `TaskEval` instances. Each key represents a task type, and the corresponding value is a list of task instances with different parameter initializations.

The main function for running a suite is `run` ([android_world/suite_utils.py:417-482]()), which:
1. Executes each task in the suite with the provided agent
2. Collects and processes the results
3. Supports checkpointing to resume interrupted runs

### TaskEval

The `TaskEval` class (defined in [android_world/task_evals/task_eval.py:28-184]()) is an abstract base class that defines the interface for tasks and their evaluation. Key components include:

- **Template and Parameters**: Each task has a template string and parameters that define the specific instance of the task
- **Goal**: The natural language description of the task goal, constructed from the template and parameters
- **Initialization and Teardown**: Methods to set up and clean up the task environment
- **Success Evaluation**: Logic to determine if the task has been successfully completed

Sources: [android_world/suite_utils.py:47-70](), [android_world/task_evals/task_eval.py:28-184]()

## Environment Interface

The environment interface provides an abstraction over the Android device, enabling agents to interact with it in a structured way.

```mermaid
classDiagram
    class AsyncEnv {
        <<abstract>>
        +controller: AndroidWorldController
        +interaction_cache: str
        +reset(go_home: bool): State
        +get_state(wait_to_stabilize: bool): State
        +execute_action(action: JSONAction)
        +foreground_activity_name: str
        +device_screen_size: tuple[int, int]
        +logical_screen_size: tuple[int, int]
        +close()
    }
    
    class AsyncAndroidEnv {
        +controller: AndroidWorldController
        +interaction_cache: str
        +reset(go_home: bool): State
        +get_state(wait_to_stabilize: bool): State
        +_get_stable_state(): State
        +execute_action(action: JSONAction)
        +display_message(message: str, header: str)
        +ask_question(question: str, timeout_seconds: float): str
    }
    
    class State {
        +pixels: np.ndarray
        +forest: Any
        +ui_elements: list[UIElement]
        +auxiliaries: dict[str, Any]
        +create_and_infer_elements(): State
    }
    
    AsyncEnv <|-- AsyncAndroidEnv : implements
    AsyncAndroidEnv --> State : returns
```

### AsyncEnv

The `AsyncEnv` interface (defined in [android_world/env/interface.py:73-197]()) is an abstract base class that defines the interface for interacting with a real-time Android device. Key methods include:

- **reset**: Resets the environment and optionally navigates to the home screen
- **get_state**: Gets the current state of the environment (screenshot, UI tree)
- **execute_action**: Executes an action on the environment

### State Representation

The `State` class (defined in [android_world/env/interface.py:42-70]()) represents the state of the Android environment, including:

- **pixels**: RGB array of the current screen
- **forest**: Raw UI forest from the accessibility tree
- **ui_elements**: Processed UI elements extracted from the forest
- **auxiliaries**: Additional information about the state

Sources: [android_world/env/interface.py:42-70](), [android_world/env/interface.py:73-197]()

## Task Execution Flow

The following diagram illustrates the task execution flow:

```mermaid
sequenceDiagram
    participant Runner as "run.py"
    participant Suite as "Suite"
    participant Agent as "Agent"
    participant TaskEval as "TaskEval"
    participant AsyncEnv as "AsyncEnv"
    participant Device as "Android Device"
    
    Runner->>Suite: run(suite, agent)
    activate Suite
    
    loop For each task in suite
        Suite->>TaskEval: initialize_task(env)
        activate TaskEval
        TaskEval->>AsyncEnv: Close Apps
        AsyncEnv->>Device: ADB Commands
        
        TaskEval-->>Suite: Task Initialized
        deactivate TaskEval
        
        Suite->>Agent: run_episode(task)
        activate Agent
        
        loop Until success or max steps
            Agent->>AsyncEnv: get_state()
            AsyncEnv->>Device: Screenshot & UI Tree
            AsyncEnv-->>Agent: State
            
            Agent->>Agent: Process State & Decide Action
            Agent->>AsyncEnv: execute_action(action)
            AsyncEnv->>Device: Execute ADB Command
        end
        
        Agent-->>Suite: Episode Result
        deactivate Agent
        
        Suite->>TaskEval: is_successful(env)
        activate TaskEval
        TaskEval->>AsyncEnv: Check Success Criteria
        AsyncEnv->>Device: Check State
        AsyncEnv-->>TaskEval: Current State
        TaskEval-->>Suite: Success Score (0.0-1.0)
        deactivate TaskEval
        
        Suite->>TaskEval: tear_down(env)
        activate TaskEval
        TaskEval->>AsyncEnv: Clean Up Environment
        AsyncEnv->>Device: Reset Apps
        TaskEval-->>Suite: Task Torn Down
        deactivate TaskEval
    end
    
    Suite-->>Runner: Task Results
    deactivate Suite
```

The key steps in the execution flow are:

1. **Task Initialization**: The task sets up the environment as needed
2. **Agent Execution**: The agent interacts with the environment to achieve the task goal
3. **Success Evaluation**: The task evaluates whether the goal has been achieved
4. **Teardown**: The task cleans up the environment for the next task

Sources: [android_world/suite_utils.py:417-482](), [android_world/suite_utils.py:217-284](), [android_world/task_evals/task_eval.py:136-184]()

## Action System

Actions in Android World are represented by the `JSONAction` class, which provides a high-level abstraction over the low-level ADB commands used to interact with the Android device.

```mermaid
graph TD
    subgraph "Agent Layer"
        Agent["Agent"]
    end
    
    subgraph "Action Layer"
        JSONAction["JSONAction"]
        subgraph "Action Types"
            ClickAction["CLICK"]
            TypeAction["TYPE"]
            SwipeAction["SWIPE"]
            ScrollAction["SCROLL"]
            LongPressAction["LONG_PRESS"]
            StatusAction["STATUS"]
            AnswerAction["ANSWER"]
        end
    end
    
    subgraph "Execution Layer"
        Actuation["execute_adb_action()"]
        AdbUtils["adb_utils.py"]
    end
    
    subgraph "Device Layer"
        Device["Android Device"]
    end
    
    Agent -->|"creates"| JSONAction
    JSONAction -->|"can be"| ClickAction
    JSONAction -->|"can be"| TypeAction
    JSONAction -->|"can be"| SwipeAction
    JSONAction -->|"can be"| ScrollAction
    JSONAction -->|"can be"| LongPressAction
    JSONAction -->|"can be"| StatusAction
    JSONAction -->|"can be"| AnswerAction
    
    JSONAction -->|"executed via"| Actuation
    Actuation -->|"uses"| AdbUtils
    AdbUtils -->|"commands"| Device
```

When an agent decides to perform an action, it creates a `JSONAction` object specifying the action type and parameters. The action is then executed by the environment, which translates it into ADB commands that interact with the Android device.

Sources: [android_world/env/interface.py:297-312]()

## Task Complexity and Step Budgeting

Android World dynamically allocates step budgets for tasks based on their complexity:

```mermaid
graph LR
    subgraph "Task Complexity"
        Complexity["TaskEval.complexity\nproperty"]
    end
    
    subgraph "Step Budget Allocation"
        AllocateStepBudget["_allocate_step_budget()"]
    end
    
    subgraph "Episode Running"
        RunEpisode["run_episode()"]
        MaxSteps["max_n_steps"]
    end
    
    Complexity -->|"used by"| AllocateStepBudget
    AllocateStepBudget -->|"determines"| MaxSteps
    MaxSteps -->|"constrains"| RunEpisode
```

The complexity property of a task determines how many steps an agent is allowed to use to complete the task. The step budget is calculated as `10 * complexity`.

Sources: [android_world/suite_utils.py:485-496](), [android_world/suite_utils.py:447-460]()

## MiniWoB: An Example Task Type

Android World supports various task types, with MiniWoB (Mini World of Bits) serving as a good example:

```mermaid
classDiagram
    class TaskEval {
        <<abstract>>
        +initialize_task(env)
        +is_successful(env): float
        +tear_down(env)
    }
    
    class MiniWoBTask {
        +app_names = ("com.google.androidenv.miniwob",)
        +complexity = 3
        +initialize_task(env)
        +is_successful(env): float
    }
    
    TaskEval <|-- MiniWoBTask : extends
```

MiniWoB tasks are web-based tasks running in an Android app. They showcase how Android World can be extended to support different types of tasks.

Sources: [android_world/task_evals/miniwob/miniwob_base.py:67-141]()

## Bringing It All Together

The Android World system enables autonomous agents to interact with Android devices to complete a wide variety of tasks. The architecture's layered design provides clean separation of concerns, making it extensible and maintainable.

Key benefits of this architecture include:
- **Standardized Evaluation**: A common framework for evaluating agent performance
- **Environment Abstraction**: A clean interface to the Android environment
- **Extensibility**: Easy addition of new task types and agent implementations
- **Robustness**: Checkpointing and error handling for long-running evaluations

Sources: [android_world/suite_utils.py:416-482](), [android_world/task_evals/task_eval.py:28-184](), [android_world/env/interface.py:73-197]()

---

