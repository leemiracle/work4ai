<!-- source: DeepWiki mcp.deepwiki.com · repo prosysscience/RL-Job-Shop-Scheduling · page 3 Environment · fetched 2026-12-07 -->

# Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [JSS/__pycache__/CustomCallbacks.cpython-37.pyc](JSS/__pycache__/CustomCallbacks.cpython-37.pyc)
- [JSS/__pycache__/CustomCallbacks.cpython-38.pyc](JSS/__pycache__/CustomCallbacks.cpython-38.pyc)
- [JSS/__pycache__/PrioritizedReplayBuffer.cpython-37.pyc](JSS/__pycache__/PrioritizedReplayBuffer.cpython-37.pyc)
- [JSS/__pycache__/models.cpython-37.pyc](JSS/__pycache__/models.cpython-37.pyc)
- [JSS/env/__pycache__/JSS.cpython-38.pyc](JSS/env/__pycache__/JSS.cpython-38.pyc)
- [JSS/env/__pycache__/JSS_v2.cpython-37.pyc](JSS/env/__pycache__/JSS_v2.cpython-37.pyc)
- [requirements.txt](requirements.txt)

</details>



This page documents the custom Job Shop Scheduling (JSS) environment used in the RL-Job-Shop-Scheduling system. The environment serves as the simulation platform where the reinforcement learning agent learns to make effective scheduling decisions. The environment implements the OpenAI Gym interface, making it compatible with standard RL algorithms.

For information about environment wrappers that modify the behavior of this environment, see [Environment Wrappers](#3.2).

## Overview

The JSS environment simulates a job shop scheduling problem, where multiple jobs need to be processed on multiple machines. Each job consists of a sequence of operations that must be performed in a specific order, and each operation requires a specific machine for a specific duration. The goal is to find a schedule that minimizes the overall completion time (makespan).

```mermaid
flowchart TD
    subgraph "JSS Environment"
        JSS["JSSEnv class"] --> |"maintains"| Jobs["Jobs"]
        JSS --> |"maintains"| Machines["Machines"]
        JSS --> |"tracks"| TimeStep["Current Time Step"]
        JSS --> |"calculates"| LegalActions["Legal Actions"]
        JSS --> |"produces"| Rewards["Rewards"]
        JSS --> |"determines"| Done["Episode Termination"]
        
        Jobs --> |"has"| Operations["Operations"]
        Operations --> |"requires"| MachineRequirement["Machine Requirement"]
        Operations --> |"has"| ProcessingTime["Processing Time"]
        
        TimeStep --> |"affects"| JobStatus["Job Status"]
        TimeStep --> |"affects"| MachineStatus["Machine Availability"]
        
        JobStatus --> LegalActions
        MachineStatus --> LegalActions
    end
    
    Agent["RL Agent"] <--> |"interacts with"| JSS
    Agent --> |"selects"| Action["Action"]
    Action --> |"updates"| JSS
    JSS --> |"provides"| Observation["Observation"]
    Observation --> Agent
```

The environment is structured as a single-agent decision-making process, where:
- The agent selects jobs to allocate to machines at each time step
- The environment updates the state based on the agent's decision
- The agent receives an observation and reward to learn from

Sources: [JSS/env/__pycache__/JSS.cpython-38.pyc]()

## State Representation

The JSS environment maintains a comprehensive internal state that tracks the status of jobs, machines, and time progression.

### Internal State Components

```mermaid
classDiagram
    class "JSSEnv" {
        +jobs : int
        +machines : int
        +instance_matrix : array
        +current_time_step : float
        +next_time_step : list
        +time_until_available_machine[] : array
        +time_until_finish_current_op_jobs[] : array
        +needed_machine_jobs[] : array
        +legal_actions[] : array
        +state[] : array
    }
```

The internal state includes:
- Number of jobs and machines
- Current time step
- Next possible time steps
- Time until machines become available
- Time until current operations finish
- Required machine for each job's next operation
- Legal actions at the current time step

### Observation Space

The observation provided to the agent is structured as a dictionary containing:
1. `action_mask`: A binary array indicating which actions are legal (1) or illegal (0)
2. `real_obs`: The actual observation representing the current state of the environment

```mermaid
flowchart TD
    subgraph "Observation Space Structure"
        ObsSpace["Observation Space (Dict)"] --> ActionMask["action_mask: Binary Array"]
        ObsSpace --> RealObs["real_obs: State Representation"]
        
        ActionMask --> |"indicates"| LegalActions["Legal Actions"]
        RealObs --> |"contains"| JobInfo["Job Status Information"]
        RealObs --> |"contains"| MachineInfo["Machine Status Information"]
        RealObs --> |"contains"| TimeInfo["Time Information"]
    end
```

The agent uses both the `action_mask` to determine valid actions and the `real_obs` to make informed decisions about which valid action to take.

Sources: [JSS/env/__pycache__/JSS.cpython-38.pyc]()

## Action Space

The action space in the JSS environment consists of job allocation decisions plus a special "NOPE" action.

### Action Structure

```mermaid
flowchart TD
    subgraph "Action Space"
        ActionSpace["Action Space (Discrete)"] --> JobActions["Job Allocation Actions"]
        ActionSpace --> NopeAction["NOPE Action"]
        
        JobActions --> |"assigns"| Job["Job"] 
        JobActions --> |"to"| Machine["Machine"]
        
        NopeAction --> |"advances to"| NextTimeStep["Next Time Step"]
    end
```

- **Job Allocation Actions**: Each action corresponds to assigning a specific job to its required machine
- **NOPE Action**: A special action that indicates no job allocation at the current time step, causing the environment to advance to the next time step

### Action Masking

The environment implements action masking to ensure the agent only selects valid actions:

```mermaid
flowchart LR
    subgraph "Action Masking System"
        Environment["JSSEnv"] --> |"generates"| LegalActions["Legal Actions"]
        LegalActions --> |"creates"| ActionMask["Action Mask"]
        ActionMask --> |"used by"| Model["FCMaskedActionsModelTF"]
        Model --> |"ensures only"| ValidActions["Valid Actions Selected"]
    end
```

Action masking is critical because:
1. Only certain jobs can be scheduled at a given time (depending on precedence constraints)
2. A machine can only process one job at a time
3. A job can only be in one stage of processing at a time

The environment communicates these constraints to the agent through the action mask.

Sources: [JSS/env/__pycache__/JSS.cpython-38.pyc](), [JSS/__pycache__/models.cpython-37.pyc]()

## Environment Dynamics

The JSS environment implements complex dynamics to simulate the job shop scheduling process.

### Time Progression

```mermaid
flowchart TD
    subgraph "Time Progression"
        InitialState["Initial State"] --> |"Agent selects action"| ActionExecution["Action Execution"]
        ActionExecution --> |"job allocation"| JobAllocation["Job Allocation"]
        ActionExecution --> |"NOPE action"| TimeAdvance["Time Advancement"]
        
        JobAllocation --> |"updates"| JobStatus["Job Status"]
        JobAllocation --> |"updates"| MachineStatus["Machine Status"]
        JobAllocation --> |"schedules"| OperationEnd["Operation End Event"]
        
        TimeAdvance --> |"moves to"| NextTimeStep["Next Time Step"]
        
        OperationEnd --> NextTimeStep
        NextTimeStep --> |"updates"| NextState["Next State"]
    end
```

The environment maintains a list of future time steps when operations will complete. When an operation is scheduled, its completion time is added to this list. The environment can advance to the next time step either when a "NOPE" action is selected or when no legal actions are available.

### State Transitions

The `step()` method in the JSSEnv class handles state transitions:
1. When a job allocation action is selected:
   - Updates the job's status
   - Updates the machine's status
   - Calculates when the operation will complete
   - Adds the completion time to the list of future time steps
   - Updates the legal actions

2. When the "NOPE" action is selected:
   - Advances to the next time step
   - Updates all counters and statuses
   - Recalculates legal actions

### Reward Calculation

The environment uses a reward function based on the time difference between steps. The goal is to minimize the makespan (total completion time of all jobs), so rewards are generally negative to encourage faster completion.

The `_reward_scaler()` method scales the raw time difference to produce the reward signal.

Sources: [JSS/env/__pycache__/JSS.cpython-38.pyc]()

## Integration with Training System

The JSS environment integrates with the reinforcement learning training system through several key interfaces.

### Training Pipeline Integration

```mermaid
flowchart TD
    subgraph "Training System Integration"
        PPO["PPO Trainer"] <--> |"interacts with"| JSSEnv["JSSEnv Environment"]
        
        JSSEnv --> |"provides"| Observation["Observation + Action Mask"]
        PPO --> |"selects"| Action["Action"]
        Action --> |"updates"| JSSEnv
        JSSEnv --> |"provides"| Reward["Reward"]
        JSSEnv --> |"signals"| Done["Episode Completion"]
        
        JSSEnv <-- |"wraps"| Wrappers["Environment Wrappers"]
        
        JSSEnv --> |"exposes metrics to"| Callbacks["CustomCallbacks"]
        Callbacks --> |"calculates"| Makespan["Makespan Metric"]
        Makespan --> |"logged to"| Wandb["Weights & Biases"]
    end
```

### Metrics Collection

The environment exposes various metrics that are collected by the `CustomCallbacks` class:
- `make_span`: The total time required to complete all jobs (the primary optimization objective)

The `on_episode_end` method in `CustomCallbacks` extracts this information:

```python
def on_episode_end(self, worker, base_env, policies, episode, **kwargs):
    env = episode.get_unwrapped()["env"]
    if episode.last_time_step != float("inf"):
        episode.custom_metrics["make_span"] = episode.last_time_step
```

This shows how the training system collects performance metrics directly from the environment to evaluate the agent's learning progress.

Sources: [JSS/__pycache__/CustomCallbacks.cpython-37.pyc](), [JSS/__pycache__/CustomCallbacks.cpython-38.pyc]()

## Environment Initialization and Configuration

The JSS environment can be initialized with various configuration parameters to adapt it to different job shop scheduling problems.

### Configuration Parameters

The environment accepts an `env_config` dictionary that can specify:
- `instance_path`: Path to the JSS problem instance file

### Problem Instance Loading

During initialization, the environment loads a problem instance from a file:
1. Reads the number of jobs and machines
2. Reads the operation sequences for each job
3. Constructs the internal data structures to represent the problem

```mermaid
flowchart TD
    subgraph "Environment Initialization"
        Config["env_config"] --> |"provides"| InstancePath["Instance Path"]
        InstancePath --> |"used to load"| InstanceFile["JSS Instance File"]
        InstanceFile --> |"parsed into"| InternalState["Internal State Structures"]
        InternalState --> |"initializes"| JSS["JSSEnv"]
        JSS --> |"creates"| ObsSpace["Observation Space"]
        JSS --> |"creates"| ActionSpace["Action Space"]
    end
```

When the environment is reset, it initializes all the state variables and prepares for a new episode. The `reset()` method:
1. Sets the current time step to 0
2. Initializes job and machine statuses
3. Calculates the initial set of legal actions
4. Returns the initial observation

Sources: [JSS/env/__pycache__/JSS.cpython-38.pyc]()

## Visualization

The JSS environment includes rendering capabilities that allow visualization of the current schedule.

```mermaid
flowchart LR
    subgraph "Visualization System"
        JSSEnv["JSSEnv"] --> |"calls"| Render["render() method"]
        Render --> |"creates"| GanttData["Gantt Chart Data"]
        GanttData --> |"visualized with"| PlotlyFF["Plotly Figure Factory"]
        PlotlyFF --> |"produces"| GanttChart["Gantt Chart"]
    end
```

The `render()` method creates a Gantt chart visualization showing:
- Jobs as tasks
- Machines as resources
- Operation start and end times

This visualization helps with understanding and debugging the scheduling decisions made by the agent.

Sources: [JSS/env/__pycache__/JSS.cpython-38.pyc]()

## Performance Considerations

The JSS environment is designed to be efficient for reinforcement learning training, with several optimizations:

1. **Focused State Representation**: Only relevant information is included in the observation to reduce dimensionality
2. **Action Masking**: Prevents the agent from wasting time exploring invalid actions
3. **Time Skipping**: The environment can advance to the next relevant time step without simulating intermediate steps
4. **Prioritized Time Events**: Maintains a list of future events to efficiently update the state

These optimizations help reduce the computational load during training, allowing for faster learning and iteration.

Sources: [JSS/env/__pycache__/JSS.cpython-38.pyc]()

---

