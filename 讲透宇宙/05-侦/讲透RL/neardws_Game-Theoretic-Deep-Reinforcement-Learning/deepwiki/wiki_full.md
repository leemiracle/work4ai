# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [Environment/environment.py](Environment/environment.py)
- [Experiment/experiment.py](Experiment/experiment.py)
- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



This document provides an introduction to the Game-Theoretic Deep Reinforcement Learning repository, which implements joint task offloading and resource optimization in NOMA-based vehicular edge computing networks. The system applies deep reinforcement learning techniques with game-theoretic principles to efficiently allocate computing resources and manage task offloading in vehicular networks.

## Purpose and Scope

The repository implements the code for the paper "Joint Task Offloading and Resource Optimization in NOMA-based Vehicular Edge Computing: A Game-Theoretic DRL Approach." It focuses on solving the complex problem of task offloading decisions and resource allocation in vehicular edge computing environments using various deep reinforcement learning approaches.

The system:
- Simulates a vehicular edge computing network with mobile vehicles, edge servers, and computational tasks
- Implements several reinforcement learning algorithms to optimize decision-making
- Provides a framework for comparing different optimization approaches
- Utilizes real-world vehicular trajectory data from the Didi GAIA Open Data Set

For detailed information about the environment implementation, see [Environment](#2). For information about the specific reinforcement learning algorithms, see [Reinforcement Learning Agents](#3).

Sources: [README.md:1-42]()

## System Architecture

The system is organized into four main layers that work together to simulate and optimize vehicular networks.

```mermaid
graph TD
    subgraph "Configuration Layer"
        config["vehicularNetworkEnvConfig"]
    end
    
    subgraph "Environment Layer"
        env["vehicularNetworkEnv"]
        dataStructs["Data Structures"]
        utilities["Utilities"]
    end
    
    subgraph "Agent Layer"
        ddpg["DDPG Agent"]
        d4pg["D4PG Agent"]
        maddpg["MADDPG Agent"]
        mad4pg["MAD4PG Agent"]
        optres["OptRes Agent"]
        ra["RA Agent"]
    end
    
    subgraph "Execution Layer"
        loop["EnvironmentLoop"]
        experiment["Experiment Orchestration"]
    end
    
    config --> env
    dataStructs --> env
    utilities --> env
    
    env --> loop
    mad4pg --> loop
    maddpg --> loop
    ddpg --> loop
    d4pg --> loop
    optres --> loop
    ra --> loop
    
    experiment --> loop
```

**System Architecture Diagram: Four-Layer Architecture**

The architecture consists of:

1. **Configuration Layer**: Defines all simulation parameters through the `vehicularNetworkEnvConfig` class
2. **Environment Layer**: Implements the vehicular network simulation with the core `vehicularNetworkEnv` class
3. **Agent Layer**: Contains various reinforcement learning agents that make decisions in the environment
4. **Execution Layer**: Orchestrates experiments and manages the interaction between agents and environment

Sources: [Environment/environment.py:15-112](), [Experiment/experiment.py:1-27]()

## Core Components

The system integrates several key components to create a comprehensive simulation and optimization framework.

```mermaid
graph LR
    subgraph "Core System Components"
        env["vehicularNetworkEnv"]
        config["vehicularNetworkEnvConfig"]
        expOrch["Experiment Orchestration"]
        envLoop["EnvironmentLoop"]
    end
    
    subgraph "Data Components"
        timeSlots["timeSlots"]
        taskList["taskList"]
        edgeList["edgeList"]
        vehicleList["vehicleList"]
    end
    
    subgraph "Algorithm Components"
        madrl["Multi-Agent DRL<br/>(MADDPG/MAD4PG)"]
        sadrl["Single-Agent DRL<br/>(DDPG/D4PG)"]
        baseline["Baseline Algorithms<br/>(OptRes/RA)"]
    end
    
    config --> env
    
    timeSlots --> env
    taskList --> env
    edgeList --> env
    vehicleList --> env
    
    env --> envLoop
    madrl --> envLoop
    sadrl --> envLoop
    baseline --> envLoop
    
    expOrch --> envLoop
```

**Core Components Diagram: Relationships between System Elements**

### Environment

The `vehicularNetworkEnv` class (defined in [Environment/environment.py:15-614]()) serves as the core of the simulation. Based on the `dm_env.Environment` interface, it simulates a vehicular network with:

- Time-slotted operation
- Vehicle mobility patterns based on real trajectories
- Task generation with varying computational requirements
- Edge servers with defined computational resources
- Wireless channel conditions and interference modeling

The environment handles state transitions, reward calculations, and provides observations to the agents.

Sources: [Environment/environment.py:15-614]()

### Reinforcement Learning Agents

The system implements several reinforcement learning agents:

| Agent Type | Algorithms | Description |
|------------|------------|-------------|
| Multi-Agent | MADDPG, MAD4PG | Agents that consider interactions between vehicles and edges |
| Single-Agent | DDPG, D4PG | Centralized approaches treating the system as a single agent |
| Baseline | OptRes, RA | Baseline algorithms for comparison |

Each agent interacts with the environment by:
1. Observing the current state (vehicle positions, task requirements, etc.)
2. Making decisions (task offloading, resource allocation)
3. Receiving rewards based on successful task completion

Sources: [Experiment/experiment.py:12-18]()

### Execution Framework

The execution framework orchestrates experiments using:

1. **Experiment Orchestration**: Scripts in the `Experiment` directory that configure and launch algorithm runs
2. **Environment Loop**: Manages the cyclical interaction between agents and environment

```mermaid
sequenceDiagram
    participant Experiment as "experiment.py"
    participant Algorithm as "run_algorithm.py"
    participant Environment as "vehicularNetworkEnv"
    participant Agent as "RL Agent"
    participant Loop as "EnvironmentLoop"
    
    Experiment->>Algorithm: Configure and initialize
    Algorithm->>Environment: Create environment
    Algorithm->>Agent: Initialize agent
    Algorithm->>Loop: Setup environment loop
    
    loop For specified episodes
        Loop->>Environment: reset()
        Environment-->>Loop: initial observation
        
        loop For each time step
            Loop->>Agent: select_action(observation)
            Agent-->>Loop: action
            Loop->>Environment: step(action)
            Environment-->>Loop: reward, next_observation
            Loop->>Agent: observe(action, next_observation, reward)
            Agent->>Agent: update policy (if appropriate)
        end
    end
    
    Loop-->>Algorithm: Return results
    Algorithm-->>Experiment: Complete execution
```

**Execution Flow Diagram: System Operation Sequence**

Sources: [Experiment/experiment.py:1-27]()

## Key Environment Components

The environment simulation is built from several components working together:

```mermaid
graph TD
    subgraph "vehicularNetworkEnv Core"
        reset["reset()"]
        step["step()"]
        reward["compute_reward_with_convex_optimization()"]
        observ["observation_spec()"]
        action["action_spec()"]
    end
    
    subgraph "Data Structures"
        time["timeSlots"]
        tasks["taskList"]
        edges["edgeList"]
        vehicles["vehicleList"]
    end
    
    subgraph "Channel Computation"
        channel["compute_channel_gain"]
        sinr["compute_SINR"]
        trate["compute_transmission_rate"]
    end
    
    step --> reward
    reset --> observ
    
    time --> reset
    tasks --> reward
    edges --> reward
    vehicles --> step
    
    channel --> reward
    sinr --> reward
    trate --> reward
```

**Environment Components Diagram: Environment Structure and Relationships**

### Environment State

The environment state includes:
- Vehicle locations and trajectories
- Edge server locations and capabilities
- Task characteristics (data size, computation requirements)
- Channel conditions between vehicles and edge servers

### Environment Dynamics

The primary dynamics are encapsulated in the `step()` method [Environment/environment.py:127-148](), which:
1. Processes agent actions (task offloading decisions)
2. Computes power allocation using convex optimization
3. Calculates rewards based on successful task completion
4. Advances the simulation time
5. Returns the new environment state

The reward calculation in `compute_reward_with_convex_optimization()` [Environment/environment.py:253-521]() is particularly important, as it evaluates:
- Transmission times
- Execution times
- Service completion within delay thresholds

Sources: [Environment/environment.py:113-622]()

## Reinforcement Learning Framework

The system implements a comprehensive framework for applying reinforcement learning to the vehicular network optimization problem.

```mermaid
graph TD
    subgraph "Agent Types"
        ma["Multi-Agent<br/>Approaches"]
        sa["Single-Agent<br/>Approaches"]
        baseline["Baseline<br/>Approaches"]
    end
    
    subgraph "Multi-Agent"
        maddpg["MADDPG"]
        mad4pg["MAD4PG"]
    end
    
    subgraph "Single-Agent"
        ddpg["DDPG"]
        d4pg["D4PG"]
    end
    
    subgraph "Baseline"
        optLocal["OptRes Local"]
        optEdge["OptRes Edge"]
        ra["RA"]
    end
    
    ma --> maddpg
    ma --> mad4pg
    
    sa --> ddpg
    sa --> d4pg
    
    baseline --> optLocal
    baseline --> optEdge
    baseline --> ra
```

**Reinforcement Learning Framework Diagram: Algorithm Hierarchy**

### Agent Decision-Making

Agents make two key decisions:
1. **Task Offloading**: Determining whether to process a task locally or at a specific edge server
2. **Resource Allocation**: Allocating computational resources and transmission power

These decisions are represented in the action space defined by `action_spec()` [Environment/environment.py:581-603]().

### Learning Process

The learning process follows the standard reinforcement learning pattern:
1. Observe the environment state
2. Select actions based on current policy
3. Observe rewards and next states
4. Update policy to maximize expected future rewards

Different algorithms approach this process with varying techniques:
- **MADDPG/MAD4PG**: Consider the actions of other agents
- **DDPG/D4PG**: Treat the problem as a single centralized decision
- **OptRes/RA**: Use optimization-based or rule-based approaches for comparison

Sources: [Experiment/experiment.py:12-18]()

## Experimental Framework

The experimental framework provides a structured approach to testing and comparing different algorithms.

```mermaid
graph LR
    subgraph "Experiment Components"
        main["experiment.py<br/>Main Entry Point"]
        runScripts["Algorithm Run Scripts"]
        envCreation["Environment Creation"]
        logging["Result Logging"]
    end
    
    subgraph "Algorithm Run Scripts"
        runMad4pg["run_mad4pg.py"]
        runMaddpg["run_maddpg.py"]
        runD4pg["run_d4pg.py"]
        runDdpg["run_ddpg.py"]
        runOptres["run_optres_*.py"]
        runRa["run_ra.py"]
    end
    
    main --> runScripts
    runScripts --> envCreation
    runScripts --> logging
```

**Experimental Framework Diagram: Experiment Organization**

Experiments are orchestrated through:
1. The main entry point in `experiment.py` [Experiment/experiment.py:1-27]()
2. Algorithm-specific run scripts (e.g., `run_maddpg.py`, `run_mad4pg.py`)
3. Environment creation with appropriate parameters
4. Execution and logging of results

This framework enables systematic comparison of different approaches to the task offloading and resource allocation problem.

Sources: [Experiment/experiment.py:1-27]()

## Summary

The Game-Theoretic Deep Reinforcement Learning repository provides a comprehensive framework for studying and optimizing task offloading and resource allocation in vehicular edge computing networks. Through its modular architecture and implementation of various reinforcement learning algorithms, it enables systematic exploration of optimal strategies for vehicular networks.

For detailed information about specific components:
- See [Environment](#2) for details on the vehicular network simulation
- See [Reinforcement Learning Agents](#3) for information about the implemented algorithms
- See [Experiment Framework](#4) for details on experiment execution

Sources: [README.md:1-42](), [Environment/environment.py:1-622](), [Experiment/experiment.py:1-27]()

---

# Page: Environment

# Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Environment/dataStruct.py](Environment/dataStruct.py)
- [Environment/environment.py](Environment/environment.py)
- [Environment/environmentConfig.py](Environment/environmentConfig.py)
- [Experiment/make_environment.py](Experiment/make_environment.py)

</details>



## Introduction

The Environment system in this codebase provides a simulation framework for vehicular edge computing networks where vehicles can offload computational tasks to edge nodes. This component serves as the foundation for evaluating various game-theoretic deep reinforcement learning algorithms for joint task offloading and resource allocation decisions in Non-Orthogonal Multiple Access (NOMA) based vehicular networks.

The environment simulates all essential elements of a vehicular edge computing system, including:
- Vehicle movement based on realistic trajectories
- Task generation with varying computational requirements
- Wireless transmission with channel fading and interference
- Resource allocation (transmission power, computation resources)
- Task execution and service completion time calculation

For details about specific reinforcement learning algorithms that interact with this environment, see [Reinforcement Learning Agents](#3).

Sources: [Environment/environment.py:15-17](), [Environment/environmentConfig.py:7-9]()

## Environment Architecture

The environment follows the DeepMind Environment (dm_env) interface, providing a standardized API for reinforcement learning agents to interact with the simulation. This architecture enables compatibility with various reinforcement learning frameworks.

```mermaid
classDiagram
    class dm_env.Environment {
        +reset()
        +step(action)
        +observation_spec()
        +action_spec()
        +reward_spec()
    }
    
    class vehicularNetworkEnv {
        -_config: vehicularNetworkEnvConfig
        -_time_slots: timeSlots
        -_task_list: taskList
        -_vehicle_list: vehicleList
        -_edge_list: edgeList
        -_distance_matrix: ndarray
        -_channel_condition_matrix: ndarray
        -_vehicle_index_within_edges: List
        -_vehicle_observed_index_within_edges: List
        -_reward: ndarray
        +reset()
        +step(action)
        +compute_reward_with_convex_optimization(action)
        +get_transmission_power_with_convex_optimization()
        +observation_spec()
        +action_spec()
        +edge_observation_spec()
        +edge_action_spec()
        +reward_spec()
        -_observation()
    }
    
    dm_env.Environment <|-- vehicularNetworkEnv
```

The `vehicularNetworkEnv` class is the core of the environment system, implementing the dm_env interface while adding specialized methods for vehicular network simulation. It maintains internal matrices for distances between vehicles and edge nodes, channel conditions, and vehicle-edge associations.

Sources: [Environment/environment.py:15-112]()

## Core Components

The environment consists of several interconnected components that work together to simulate the vehicular network:

```mermaid
graph TD
    subgraph "Environment Core"
        env["vehicularNetworkEnv"]
        config["vehicularNetworkEnvConfig"]
    end
    
    subgraph "Data Structures"
        time["timeSlots"]
        tasks["taskList"]
        edges["edgeList"]
        vehicles["vehicleList"]
        loc["location"]
        traj["trajectory"]
    end
    
    subgraph "Simulation"
        distance["distance_matrix"]
        channel["channel_condition_matrix"]
        vehiclesInEdge["vehicle_index_within_edges"]
    end
    
    subgraph "Environment Interface"
        reset["reset()"]
        step["step(action)"]
        obs["observation_spec()"]
        act["action_spec()"]
        rew["reward_spec()"]
    end
    
    config --> env
    time --> env
    tasks --> env
    edges --> env
    vehicles --> env
    
    loc --> traj
    traj --> vehicles
    
    env --> distance
    env --> channel
    env --> vehiclesInEdge
    
    env --> reset
    env --> step
    env --> obs
    env --> act
    env --> rew
    
    step --> compute["compute_reward_with_convex_optimization()"]
    compute --> transmission["get_transmission_power_with_convex_optimization()"]
```

### Key Component Responsibilities:

1. **vehicularNetworkEnv**: The main environment class that orchestrates the simulation and implements the dm_env interface.

2. **vehicularNetworkEnvConfig**: Contains all configuration parameters for the environment, such as time slots, edge node specifications, and vehicle parameters.

3. **Data Structures**: Represent the entities in the simulation (vehicles, edge nodes, tasks) and their properties.

4. **Simulation Matrices**: Track spatial relationships, channel conditions, and vehicle-edge associations.

5. **Environment Interface**: Methods for agents to interact with the environment (reset, step, get specifications).

Sources: [Environment/environment.py:15-112](), [Environment/environmentConfig.py:7-57](), [Environment/dataStruct.py:9-314]()

## Data Structures

The environment uses several specialized data structures to represent entities in the simulation:

| Data Structure | Purpose | Key Properties |
|----------------|---------|---------------|
| `timeSlots` | Manages discrete time slots | Start time, end time, slot length, current time |
| `task` | Represents a computational task | Data size, computation cycles, delay threshold |
| `taskList` | Maintains a collection of tasks | Random task generation, task lookup |
| `location` | Represents 2D coordinates | x, y coordinates, distance calculation |
| `trajectory` | Series of locations over time | Locations indexed by time slot |
| `edge` | Edge computing node | Power, bandwidth, computing speed, location |
| `edgeList` | Collection of edge nodes | Edge lookup, random resource allocation |
| `vehicle` | Vehicle with computation needs | Trajectory, task requests, location at time |
| `vehicleList` | Collection of vehicles | Vehicle lookup, trajectory processing |

The relationships between these data structures are illustrated below:

```mermaid
classDiagram
    class timeSlots {
        -_start: int
        -_end: int
        -_slot_length: int
        -_now: int
        +add_time()
        +is_end(): bool
        +now(): int
        +reset()
    }
    
    class task {
        -_task_index: int
        -_data_size: float
        -_computation_cycles: float
        -_delay_threshold: float
        +get_data_size(): float
        +get_computation_cycles(): float
        +get_delay_threshold(): float
    }
    
    class taskList {
        -_tasks_number: int
        -_task_list: List[task]
        +get_task_by_index(index): task
    }
    
    class location {
        -_x: float
        -_y: float
        +get_distance(location): float
    }
    
    class trajectory {
        -_locations: List[location]
        +get_location(nowTimeSlot): location
    }
    
    class edge {
        -_edge_index: int
        -_power: float
        -_bandwidth: float
        -_computing_speed: float
        -_communication_range: float
        -_edge_location: location
        +get_edge_location(): location
        +get_computing_speed(): float
        +get_power(): float
    }
    
    class edgeList {
        -_edge_number: int
        -_edge_list: List[edge]
        +get_edge_by_index(index): edge
    }
    
    class vehicle {
        -_vehicle_index: int
        -_vehicle_trajectory: trajectory
        -_requested_tasks: List[int]
        +get_vehicle_location(nowTimeSlot): location
        +get_requested_task_by_slot_index(index): int
        +get_distance_between_edge(nowTimeSlot, edge_location): float
    }
    
    class vehicleList {
        -_vehicle_number: int
        -_vehicle_list: List[vehicle]
        +get_vehicle_by_index(index): vehicle
    }
    
    taskList o-- "many" task
    edgeList o-- "many" edge
    vehicleList o-- "many" vehicle
    vehicle o-- trajectory
    edge o-- location
    trajectory o-- "many" location
```

These data structures form the foundation of the simulation, representing real-world entities and their interactions. They enable the environment to model complex scenarios with many vehicles, edge nodes, and tasks.

Sources: [Environment/dataStruct.py:9-56](), [Environment/dataStruct.py:58-72](), [Environment/dataStruct.py:73-104](), [Environment/dataStruct.py:106-134](), [Environment/dataStruct.py:135-182](), [Environment/dataStruct.py:185-216](), [Environment/dataStruct.py:219-264](), [Environment/dataStruct.py:266-314](), [Environment/dataStruct.py:316-409]()

## Environment Configuration

The environment is highly configurable through the `vehicularNetworkEnvConfig` class, which allows customization of various simulation parameters:

```mermaid
graph TD
    subgraph "vehicularNetworkEnvConfig"
        time["Time Parameters"]
        task["Task Parameters"]
        edge["Edge Parameters"]
        vehicle["Vehicle Parameters"]
        transmission["Transmission Parameters"]
        action["Action Space Parameters"]
    end
    
    time --> start["time_slot_start: 0"]
    time --> end["time_slot_end: 299"]
    time --> number["time_slot_number: 300"]
    time --> length["time_slot_length: 1"]
    
    task --> taskNum["task_number: 100"]
    task --> dataMin["task_minimum_data_size: 0.01*1024*1024*8"]
    task --> dataMax["task_maximum_data_size: 5*1024*1024*8"]
    task --> cyclesMin["task_minimum_computation_cycles: 500"]
    task --> cyclesMax["task_maximum_computation_cycles: 500"]
    task --> delayMin["task_minimum_delay_thresholds: 5"]
    task --> delayMax["task_maximum_delay_thresholds: 10"]
    
    edge --> edgeNum["edge_number: 9"]
    edge --> power["edge_power: 1000.0 mW"]
    edge --> bandwidth["edge_bandwidth: 20.0 MHz"]
    edge --> compMin["edge_minimum_computing_cycles: 3.0*10^9"]
    edge --> compMax["edge_maximum_computing_cycles: 10.0*10^9"]
    edge --> range["communication_range: 500.0 meters"]
    
    vehicle --> vehicleNum["vehicle_number: 27"]
    vehicle --> trajectoryFile["trajectories_file_name: trajectories_20161116_1300_1305"]
    vehicle --> requestRate["task_request_rate: 1"]
    
    transmission --> noise["white_gaussian_noise: -90 dBm"]
    transmission --> pathLoss["path_loss_exponent: 3"]
    transmission --> wiredRate["wired_transmission_rate: 50.0*1024*1024"]
```

These configuration parameters define the simulation environment's characteristics, including:

1. **Time Configuration**: Defines the temporal scope of the simulation, with start and end times and the number of discrete time slots.

2. **Task Configuration**: Specifies the properties of computational tasks, including data sizes, computational requirements, and delay thresholds.

3. **Edge Node Configuration**: Defines the capabilities of edge nodes, including transmission power, bandwidth, computing resources, and communication range.

4. **Vehicle Configuration**: Specifies the number of vehicles, their trajectory data source, and task request rates.

5. **Transmission Configuration**: Sets parameters for wireless communication modeling, including noise levels, path loss exponent, and wired transmission rates.

6. **Action Space Configuration**: Derived parameters that define the dimensionality of the observation and action spaces for reinforcement learning agents.

The configuration system provides flexibility to experiment with different network settings and evaluate algorithm performance under various conditions.

Sources: [Environment/environmentConfig.py:7-57]()

## Environment Dynamics

The environment simulates a vehicular edge computing system with multiple interacting processes:

### Vehicle Movement and Task Generation

Vehicles move through the environment following pre-defined trajectories loaded from trajectory files. At each time step, vehicles may generate computational tasks according to the configured task request rate. Each task has specific data size, computational requirements, and delay constraints.

### Resource Allocation and Task Offloading

The environment's primary purpose is to facilitate resource allocation and task offloading decisions. These decisions include:

1. **Task Assignment**: Determining which edge node (or local processing) should execute each vehicle's task
2. **Power Allocation**: Allocating transmission power to vehicles for uplink communication
3. **Computation Resource Allocation**: Distributing computing resources among tasks at each edge node

### Wireless Transmission Simulation

The environment models wireless transmission between vehicles and edge nodes, considering:

- Channel conditions based on distance and fading
- Interference from other transmitting vehicles
- Signal-to-Interference-plus-Noise Ratio (SINR) calculation
- Transmission rate determination based on SINR and bandwidth

```mermaid
sequenceDiagram
    participant Vehicle
    participant Environment
    participant EdgeNode
    
    Vehicle->>Environment: Generate task
    Environment->>Environment: Compute channel conditions
    Environment->>EdgeNode: Receive task offloading decisions
    EdgeNode->>Environment: Allocate resources
    Environment->>Environment: Compute transmission power
    Environment->>Environment: Calculate SINR
    Environment->>Environment: Compute transmission time
    Environment->>Environment: Compute execution time
    Environment->>Environment: Determine service completion time
    Environment->>Environment: Calculate reward
    Environment->>Vehicle: Provide next observation
```

### Reward Calculation

The environment calculates rewards based on successful task completion within delay constraints. The reward function in `compute_reward_with_convex_optimization()` considers:

1. Transmission time (based on data size and transmission rate)
2. Execution time (based on computational requirements and allocated resources)
3. Wired transmission time (if a task is offloaded to a remote edge node)
4. Total service time compared to task delay thresholds

The reward is structured to incentivize agents to maximize the number of successfully completed tasks while minimizing resource usage and delays.

Sources: [Environment/environment.py:253-521](), [Environment/environment.py:150-250]()

## Agent-Environment Interface

The environment implements the dm_env interface to provide a standardized way for reinforcement learning agents to interact with the simulation:

### Observation Space

The observation space provides agents with the current state of the environment, including:

- Vehicle locations and distances to edge nodes
- Task properties (data size, computation cycles, delay thresholds)
- Edge node capabilities (computing resources)
- Resource utilization status

```python
def observation_spec(self) -> specs.BoundedArray:
    """Define the observation space dimensions and boundaries"""
```

### Action Space

The action space defines the decisions agents can make, primarily focusing on task assignment:

```python
def action_spec(self) -> specs.BoundedArray:
    """Define the action space dimensions and boundaries"""
```

For multi-agent scenarios, the environment also provides edge-specific observation and action spaces:

```python
def edge_observation_spec(self) -> specs.BoundedArray:
    """Define the observation space for individual edge agents"""

def edge_action_spec(self) -> specs.BoundedArray:
    """Define the action space for individual edge agents"""
```

### Environment Loop

The interaction between agents and the environment follows the standard reinforcement learning loop:

```mermaid
graph TD
    reset["env.reset()"] --> obs["Initial Observation"]
    obs --> action["agent.select_action(observation)"]
    action --> step["env.step(action)"]
    step --> reward["Reward"]
    step --> nextObs["Next Observation"]
    step --> terminal{{"Terminal?"}}
    terminal -->|"Yes"| done["Episode Complete"]
    terminal -->|"No"| action
```

1. The environment is reset to its initial state with `reset()`
2. The agent receives an observation and selects an action
3. The action is applied to the environment with `step(action)`
4. The environment returns a reward, next observation, and whether the episode is complete
5. The process repeats until the episode ends (time slots are exhausted)

This interface allows various reinforcement learning algorithms to interact with the environment in a consistent manner, enabling fair comparison and evaluation.

Sources: [Environment/environment.py:537-559](), [Environment/environment.py:580-592](), [Environment/environment.py:561-578](), [Environment/environment.py:594-603](), [Environment/environment.py:113-125](), [Environment/environment.py:127-148]()

## Environment Creation

The environment can be created and configured using the utility functions in `make_environment.py`:

```mermaid
flowchart TD
    config["Create vehicularNetworkEnvConfig"]
    timeSlots["Initialize timeSlots"]
    taskList["Initialize taskList"]
    vehicleList["Initialize vehicleList"]
    edgeList["Initialize edgeList"]
    matrices["Calculate distance and channel matrices"]
    sizes["Define action and observation sizes"]
    env["Create vehicularNetworkEnv instance"]
    
    config --> timeSlots
    config --> taskList
    config --> vehicleList
    config --> edgeList
    timeSlots --> vehicleList
    vehicleList --> matrices
    edgeList --> matrices
    config --> sizes
    timeSlots --> env
    taskList --> env
    vehicleList --> env
    edgeList --> env
    matrices --> env
    sizes --> env
    config --> env
```

Different environment variants are available for specific algorithms or baseline comparisons:

1. **ConvexResourceAllocationEnv**: Standard environment with convex optimization for resource allocation
2. **RandomResourceAllocationEnv**: Environment with random resource allocation (baseline)
3. **LocalOffloadingEnv**: Environment where tasks are processed locally (baseline)
4. **EdgeOffloadEnv**: Environment where tasks are offloaded to edge nodes (baseline)
5. **GlobalActionEnv**: Environment with global action space for centralized algorithms

Sources: [Experiment/make_environment.py:17-178]()

## Summary

The Environment system provides a comprehensive simulation framework for vehicular edge computing networks. It models vehicle movement, task generation, wireless transmission, resource allocation, and task execution. The environment follows the dm_env interface, making it compatible with various reinforcement learning algorithms.

Key features include:
- Realistic vehicle trajectories based on real-world data
- Detailed wireless channel modeling with interference and SINR calculation
- Flexible resource allocation for transmission power and computation
- Reward calculation based on successful task completion within delay constraints
- Support for both single-agent and multi-agent reinforcement learning approaches

This environment serves as the foundation for evaluating game-theoretic deep reinforcement learning algorithms for joint task offloading and resource allocation in vehicular edge computing networks.

---

# Page: vehicularNetworkEnv

# vehicularNetworkEnv

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Environment/__init__.py](Environment/__init__.py)
- [Environment/environment.py](Environment/environment.py)
- [Environment/environment_test.py](Environment/environment_test.py)

</details>



## Purpose and Scope

The `vehicularNetworkEnv` class serves as the core environment simulation for the Game-Theoretic Deep Reinforcement Learning system. Built on the `dm_env` framework, it implements a realistic vehicular network environment with edge computing capabilities, simulating vehicle movements, wireless communications, task generation, and resource allocation. This environment enables the training and evaluation of reinforcement learning agents for optimizing task offloading and resource allocation in NOMA-based vehicular edge computing networks.

This document describes the architecture, interfaces, and internal workings of the environment. For detailed information about the data structures used within the environment, see [Data Structures](#2.2). For information about environment configuration parameters, see [Environment Configuration](#2.3).

Sources: [Environment/environment.py:15-16](), [Environment/environment.py:2]()

## Architecture Overview

The `vehicularNetworkEnv` class is implemented as a subclass of `dm_env.Environment`, providing a standard interface for reinforcement learning agents to interact with the simulated vehicular network environment.

```mermaid
classDiagram
    dm_env.Environment <|-- vehicularNetworkEnv
    vehicularNetworkEnv --> timeSlots
    vehicularNetworkEnv --> taskList
    vehicularNetworkEnv --> vehicleList
    vehicularNetworkEnv --> edgeList
    vehicularNetworkEnv --> vehicularNetworkEnvConfig

    class vehicularNetworkEnv {
        -_config: vehicularNetworkEnvConfig
        -_time_slots: timeSlots
        -_task_list: taskList
        -_vehicle_list: vehicleList
        -_edge_list: edgeList
        -_distance_matrix: np.ndarray
        -_channel_condition_matrix: np.ndarray
        -_vehicle_index_within_edges: List[List[List[int]]]
        -_occupied_power: np.ndarray
        -_occupied_computing_resources: np.ndarray
        +reset(): dm_env.TimeStep
        +step(action): dm_env.transition
        +compute_reward_with_convex_optimization(action)
        +get_transmission_power_with_convex_optimization()
        +observation_spec()
        +action_spec()
        +reward_spec()
    }
```

Sources: [Environment/environment.py:15-17](), [Environment/environment.py:18-111]()

## Key Components

The environment manages several key components that together simulate a vehicular network:

1. **Time Slots** - Represents discrete time steps of the simulation
2. **Vehicles** - Mobile entities that generate tasks and move along trajectories 
3. **Edge Servers** - Stationary computing nodes that process offloaded tasks
4. **Tasks** - Computational workloads with specific requirements
5. **Wireless Channel** - Models signal transmission, interference, and channel conditions

```mermaid
graph TD
    subgraph "vehicularNetworkEnv"
        timeMgmt["Time Management<br>(_time_slots)"]
        vehicleMgmt["Vehicle Management<br>(_vehicle_list)"]
        edgeMgmt["Edge Server Management<br>(_edge_list)"]
        taskMgmt["Task Management<br>(_task_list)"]
        wirelessMgmt["Wireless Channel Management<br>(_channel_condition_matrix)"]
        resourceMgmt["Resource Management<br>(_occupied_power, _occupied_computing_resources)"]
    end
    
    timeMgmt --> step["step()"]
    vehicleMgmt --> step
    edgeMgmt --> step
    taskMgmt --> step
    wirelessMgmt --> step
    resourceMgmt --> step
    
    step --> reward["compute_reward_with_convex_optimization()"]
    step --> observation["_observation()"]
    
    reward --> powerAlloc["get_transmission_power_with_convex_optimization()"]
    reward --> taskAlloc["Task Assignment<br>(Action Processing)"]
    reward --> compAlloc["Computing Resource Allocation"]
```

Sources: [Environment/environment.py:56-101](), [Environment/environment.py:127-148]()

## Initialization

The environment is initialized with a configuration object and optionally with pre-initialized data structures. This allows for flexible setup and testing scenarios.

```mermaid
sequenceDiagram
    participant Client
    participant vehicularNetworkEnv
    participant vehicularNetworkEnvConfig
    participant DataStructures
    
    Client->>vehicularNetworkEnv: __init__(envConfig, time_slots, task_list, vehicle_list, edge_list, ...)
    
    alt No envConfig provided
        vehicularNetworkEnv->>vehicularNetworkEnvConfig: Create default config
        vehicularNetworkEnvConfig-->>vehicularNetworkEnv: Default config
        vehicularNetworkEnv->>vehicularNetworkEnv: define_size_of_spaces()
    else
        Note over vehicularNetworkEnv: Use provided config
    end
    
    alt No data structures provided
        vehicularNetworkEnv->>DataStructures: Create timeSlots
        vehicularNetworkEnv->>DataStructures: Create taskList
        vehicularNetworkEnv->>DataStructures: Create vehicleList
        vehicularNetworkEnv->>DataStructures: Create edgeList
        vehicularNetworkEnv->>vehicularNetworkEnv: init_distance_matrix_and_radio_coverage_matrix()
    else
        Note over vehicularNetworkEnv: Use provided data structures
    end
    
    vehicularNetworkEnv-->>Client: Initialized environment
```

Sources: [Environment/environment.py:18-111]()

## Interaction Loop

The environment follows the standard reinforcement learning interaction loop, with agents providing actions and the environment returning observations and rewards.

```mermaid
sequenceDiagram
    participant Agent
    participant Environment as vehicularNetworkEnv
    
    Agent->>Environment: reset()
    Environment-->>Agent: initial_observation
    
    loop Until episode ends
        Agent->>Environment: step(action)
        Environment->>Environment: compute_reward_with_convex_optimization(action)
        Environment->>Environment: _observation()
        alt time_slots.is_end()
            Environment-->>Agent: termination(observation, reward)
        else
            Environment->>Environment: _time_slots.add_time()
            Environment-->>Agent: transition(observation, reward)
        end
    end
```

Sources: [Environment/environment.py:113-148]()

## Core Methods

### reset()

The `reset()` method resets the environment to its initial state, typically called at the beginning of an episode.

```python
def reset(self) -> dm_env.TimeStep:
    # Reset time slots
    # Reset occupied resources
    # Set reset_next_step flag to False
    # Return initial observation
```

Sources: [Environment/environment.py:113-125]()

### step(action)

The `step()` method advances the environment by one time step based on the provided action:

```python
def step(self, action: np.ndarray):
    # Check if reset is needed
    # Compute reward and other metrics
    # Get observation
    # Check for termination
    # Advance time if not terminated
    # Return transition with observation and reward
```

Sources: [Environment/environment.py:127-148]()

## Reward Computation

The environment uses convex optimization to compute rewards based on the actions taken by agents. The reward calculation is one of the most complex parts of the environment, involving power allocation, task assignment, and resource allocation.

```mermaid
graph TD
    action["Agent Action<br>(Task Assignment)"] --> computeReward["compute_reward_with_convex_optimization()"]
    
    computeReward --> powerAlloc["get_transmission_power_with_convex_optimization()"]
    computeReward --> taskAssignment["Process Task Assignments"]
    
    powerAlloc --> channelCalc["Compute Channel Conditions"]
    powerAlloc --> sinrCalc["Calculate SINR"]
    
    taskAssignment --> resourceAlloc["Allocate Computing Resources"]
    resourceAlloc --> execTimeCalc["Calculate Execution Time"]
    
    channelCalc --> interference["Calculate Interference"]
    interference --> sinrCalc
    sinrCalc --> transRateCalc["Calculate Transmission Rate"]
    transRateCalc --> transTimeCalc["Calculate Transmission Time"]
    
    transTimeCalc --> serviceTimeCalc["Calculate Service Time"]
    execTimeCalc --> serviceTimeCalc
    
    serviceTimeCalc --> successCalc["Determine Successful Services"]
    successCalc --> rewardCalc["Calculate Final Rewards"]
    
    rewardCalc --> Return["Return Rewards and Metrics"]
```

Sources: [Environment/environment.py:253-521](), [Environment/environment.py:150-250]()

## Observation and Action Spaces

The environment defines structured observation and action spaces that agents use to interact with the environment.

### Observation Space

The observation includes information about:
- Vehicle locations and distances to edge servers
- Task characteristics (data size, computation cycles, delay thresholds)
- Edge server computing capabilities
- Resource occupation states (if enabled)
- Time and spatial information (for certain configurations)

```python
def observation_spec(self) -> specs.BoundedArray:
    # Define observation shape based on configuration
    # Return bounded array specification
```

Sources: [Environment/environment.py:537-578](), [Environment/environment.py:614-716]()

### Action Space

The action space represents task assignment decisions that determine which edge server will process each vehicle's task:

```python
def action_spec(self) -> specs.BoundedArray:
    # Define action shape based on configuration
    # Return bounded array specification
```

Sources: [Environment/environment.py:580-603]()

## Resource Allocation and Power Optimization

The environment implements sophisticated algorithms for resource allocation and power control:

1. **Transmission Power Allocation** - Uses water-filling based approach to optimize power allocation among vehicles
2. **Computing Resource Allocation** - Distributes computing resources proportionally to task demands
3. **Task Offloading** - Processes agent decisions about where tasks should be executed

This optimization is critical for achieving good network performance and is the main objective for the reinforcement learning agents to learn.

```mermaid
graph TD
    subgraph "Transmission Power Optimization"
        initPower["Initialize Power Allocation"]
        calcSINR["Calculate Initial SINR"]
        updatePower["Update Power Based on SINR"]
    end
    
    subgraph "Computing Resource Allocation"
        taskAssign["Process Task Assignments"]
        compAlloc["Allocate Computing Resources"]
        calcExec["Calculate Execution Times"]
    end
    
    subgraph "Performance Evaluation"
        calcTrans["Calculate Transmission Times"]
        calcService["Calculate Service Times"]
        evalSuccess["Evaluate Successful Services"]
    end
    
    initPower --> calcSINR
    calcSINR --> updatePower
    
    taskAssign --> compAlloc
    compAlloc --> calcExec
    
    updatePower --> calcTrans
    calcExec --> calcService
    calcTrans --> calcService
    calcService --> evalSuccess
```

Sources: [Environment/environment.py:150-250](), [Environment/environment.py:310-347](), [Environment/environment.py:367-456]()

## Interface with RL Agents

The environment provides a standardized interface for reinforcement learning agents through specialized methods:

| Method | Purpose |
|--------|---------|
| `observation_spec()` | Defines the structure of observations |
| `edge_observation_spec()` | Defines observations for individual edge agents |
| `action_spec()` | Defines the global action space |
| `edge_action_spec()` | Defines actions for individual edge agents |
| `reward_spec()` | Defines the reward structure |
| `make_environment_spec()` | Creates a complete specification for agents |

These methods enable different agent architectures (single-agent, multi-agent) to interact with the environment consistently.

Sources: [Environment/environment.py:524-612](), [Environment/environment.py:724-744]()

## Utility Functions

The environment also includes several utility functions that support its operation:

1. **define_size_of_spaces** - Calculates dimensions for action, observation, and reward spaces
2. **init_distance_matrix_and_radio_coverage_matrix** - Initializes matrices for vehicle-edge distances and channel conditions
3. **make_environment_spec** - Creates a complete environment specification for agents

Sources: [Environment/environment.py:747-800]()

## Summary

The `vehicularNetworkEnv` class serves as the central simulation environment for vehicular edge computing networks, providing:

1. A realistic simulation of vehicles, edge servers, tasks, and wireless communications
2. A standard interface for reinforcement learning agents to interact with the environment
3. Sophisticated algorithms for resource allocation and power optimization
4. Flexible configuration options to adjust simulation parameters
5. Comprehensive observation and action spaces for different agent architectures

This environment enables research and development of reinforcement learning techniques for optimizing task offloading and resource allocation in vehicular edge computing networks.

---

# Page: Data Structures

# Data Structures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Environment/dataStruct.py](Environment/dataStruct.py)
- [Experiment/make_environment.py](Experiment/make_environment.py)

</details>



## Purpose and Scope

This document describes the core data structures used to represent entities within the vehicular network simulation environment. These structures model the physical components (vehicles, edge servers), computational elements (tasks), spatial aspects (locations, trajectories), and temporal aspects (time slots) of the system. Together, they provide the foundation for the vehicular network environment described in [vehicularNetworkEnv](#2.1).

## Overview of Data Structures

The environment relies on several interconnected data structures to represent the vehicular network system. These structures are organized in a hierarchical relationship, where higher-level entities (like vehicles and edge servers) contain or reference lower-level entities (like trajectories and locations).

```mermaid
classDiagram
    class timeSlots {
        -_start: int
        -_end: int
        -_slot_length: int
        -_number: int
        -_now: int
        +add_time()
        +is_end(): bool
        +get_slot_length(): int
        +reset()
    }
    
    class location {
        -_x: float
        -_y: float
        +get_x(): float
        +get_y(): float
        +get_distance(location): float
    }
    
    class trajectory {
        -_locations: List[location]
        +get_location(nowTimeSlot): location
        +get_locations(): List[location]
    }
    
    class task {
        -_task_index: int
        -_data_size: float
        -_computation_cycles: float
        -_delay_threshold: float
        +get_task_index(): int
        +get_data_size(): float
        +get_computation_cycles(): float
        +get_delay_threshold(): float
    }
    
    class taskList {
        -_tasks_number: int
        -_data_sizes: ndarray
        -_computation_cycles: ndarray
        -_delay_thresholds: ndarray
        -_task_list: List[task]
        +get_task_list(): List[task]
        +get_task_by_index(task_index): task
    }
    
    class edge {
        -_edge_index: int
        -_power: float
        -_bandwidth: float
        -_computing_speed: float
        -_communication_range: float
        -_edge_location: location
        +get_edge_index(): int
        +get_power(): float
        +get_bandwidth(): float
        +get_computing_speed(): float
        +get_communication_range(): float
        +get_edge_location(): location
    }
    
    class edgeList {
        -_edge_number: int
        -_power: float
        -_bandwidth: float
        -_computing_speeds: List[float]
        -_edge_list: List[edge]
        +get_edge_list(): List[edge]
        +get_edge_by_index(edge_index): edge
    }
    
    class vehicle {
        -_vehicle_index: int
        -_vehicle_trajectory: trajectory
        -_slot_number: int
        -_task_number: int
        -_task_request_rate: float
        -_requested_tasks: List[int]
        +get_vehicle_index(): int
        +get_requested_tasks(): List[int]
        +get_vehicle_location(nowTimeSlot): location
        +get_distance_between_edge(nowTimeSlot, edge_location): float
        +get_vehicle_trajectory(): trajectory
    }
    
    class vehicleList {
        -_vehicle_number: int
        -_vehicle_trajectories: List[trajectory]
        -_vehicle_list: List[vehicle]
        +get_vehicle_number(): int
        +get_vehicle_list(): List[vehicle]
        +get_vehicle_by_index(vehicle_index): vehicle
        +read_vehicle_trajectories(): List[trajectory]
    }
    
    vehicle *-- trajectory
    trajectory *-- location
    vehicleList *-- vehicle
    edge *-- location
    edgeList *-- edge
    taskList *-- task
```

Sources: [Environment/dataStruct.py:9-408]()

## Time Management

### timeSlots

The `timeSlots` class represents the temporal aspect of the simulation. It manages discrete time intervals and tracks the current simulation time.

```mermaid
flowchart LR
    subgraph "timeSlots"
        ts_init["Initialize
        start, end, slot_length"]
        ts_now["Current time: _now"]
        ts_reset["Reset to start"]
        ts_add["Advance time by
        adding one unit"]
        ts_check["Check if end reached"]
    end
    
    ts_init --> ts_now
    ts_now --> ts_add
    ts_add --> ts_check
    ts_check --> ts_now
    ts_check --"is_end() == True"--> ts_reset
    ts_reset --> ts_now
```

Key properties:
- `_start`: The starting time index
- `_end`: The ending time index
- `_slot_length`: The duration of each time slot
- `_number`: The total number of time slots
- `_now`: The current time slot index

Key methods:
- `add_time()`: Advances the current time by one unit
- `is_end()`: Checks if the simulation has reached the end time
- `reset()`: Resets the current time to the start time
- Various getters for accessing properties

Sources: [Environment/dataStruct.py:9-56]()

## Spatial Representation

### location

The `location` class represents a point in 2D space with x and y coordinates. It provides methods for calculating distances between locations.

Key properties:
- `_x`: X-coordinate
- `_y`: Y-coordinate

Key methods:
- `get_distance(location)`: Calculates Euclidean distance to another location

Sources: [Environment/dataStruct.py:106-133]()

### trajectory

The `trajectory` class represents the movement path of an entity (typically a vehicle) as a sequence of locations over time.

Key properties:
- `_locations`: A list of location objects

Key methods:
- `get_location(nowTimeSlot)`: Returns the location at a specific time slot
- `get_locations()`: Returns all locations in the trajectory

Sources: [Environment/dataStruct.py:135-182]()

## Entity Representation

### task and taskList

The `task` class represents a computational task with properties defining its resource requirements.

Key properties of `task`:
- `_task_index`: Unique identifier for the task
- `_data_size`: Size of data in bytes
- `_computation_cycles`: Required CPU cycles to process the task
- `_delay_threshold`: Maximum acceptable delay for task completion

The `taskList` class manages a collection of tasks and provides methods for generating tasks with random parameters.

Key properties of `taskList`:
- `_tasks_number`: Number of tasks
- `_task_list`: List of task objects
- Various parameters for task generation (min/max data size, computation cycles, delay thresholds)

Key methods:
- `get_task_list()`: Returns all tasks
- `get_task_by_index(task_index)`: Returns a specific task by index

Sources: [Environment/dataStruct.py:58-104]()

### edge and edgeList

The `edge` class represents an edge computing server with properties defining its capabilities.

Key properties of `edge`:
- `_edge_index`: Unique identifier for the edge server
- `_power`: Transmission power
- `_bandwidth`: Available bandwidth
- `_computing_speed`: Computational capability (in cycles per second)
- `_communication_range`: Range within which the edge server can communicate
- `_edge_location`: Location of the edge server

The `edgeList` class manages a collection of edge servers and provides methods for accessing them.

Key properties of `edgeList`:
- `_edge_number`: Number of edge servers
- `_edge_list`: List of edge objects
- Various parameters for edge server generation

Key methods:
- `get_edge_list()`: Returns all edge servers
- `get_edge_by_index(edge_index)`: Returns a specific edge server by index

Sources: [Environment/dataStruct.py:185-263]()

### vehicle and vehicleList

The `vehicle` class represents a vehicle with a trajectory and task requests.

Key properties of `vehicle`:
- `_vehicle_index`: Unique identifier for the vehicle
- `_vehicle_trajectory`: Trajectory of the vehicle
- `_requested_tasks`: List of task indices that the vehicle requests at each time slot

Key methods:
- `get_vehicle_location(nowTimeSlot)`: Returns the location of the vehicle at a specific time slot
- `get_distance_between_edge(nowTimeSlot, edge_location)`: Calculates distance to an edge server
- `tasks_requested()`: Generates task requests based on the task request rate

The `vehicleList` class manages a collection of vehicles and provides methods for accessing them.

Key properties of `vehicleList`:
- `_vehicle_number`: Number of vehicles
- `_vehicle_list`: List of vehicle objects
- `_vehicle_trajectories`: List of vehicle trajectories

Key methods:
- `get_vehicle_list()`: Returns all vehicles
- `get_vehicle_by_index(vehicle_index)`: Returns a specific vehicle by index
- `read_vehicle_trajectories(timeSlots)`: Reads vehicle trajectories from CSV files

Sources: [Environment/dataStruct.py:266-408]()

## Relationships and Usage

The data structures form a hierarchical relationship that models the vehicular network system:

```mermaid
flowchart TD
    subgraph "Environment Initialization"
        envConfig["vehicularNetworkEnvConfig"]
        ts["timeSlots"]
        tl["taskList"]
        vl["vehicleList"]
        el["edgeList"]
        env["vehicularNetworkEnv"]
    end
    
    subgraph "Vehicle Components"
        v["vehicle"]
        tr["trajectory"]
        loc["location"]
        t["task"]
    end
    
    subgraph "Edge Components"
        e["edge"]
        eloc["location"]
    end
    
    envConfig --> ts
    envConfig --> tl
    envConfig --> vl
    envConfig --> el
    
    ts --> vl
    
    vl --> v
    v --> tr
    tr --> loc
    
    el --> e
    e --> eloc
    
    tl --> t
    
    ts --> env
    tl --> env
    vl --> env
    el --> env
```

These data structures are used in the environment creation process, as shown in the `make_environment.py` file:

1. Initialize `timeSlots` with configuration parameters
2. Create `taskList` with task generation parameters
3. Initialize `vehicleList` with vehicle parameters and trajectory files
4. Create `edgeList` with edge server parameters
5. Use these structures to initialize the environment

Sources: [Experiment/make_environment.py:17-171]()

## Data Generation and Initialization

### Task Generation

Tasks are generated with random parameters within specified ranges:

```python
# Data size generation
self._data_sizes = np.random.uniform(self._minimum_data_size, self._maximum_data_size, self._tasks_number)

# Computation cycles generation
self._computation_cycles = np.random.uniform(self._minimum_computation_cycles, self._maximum_computation_cycles, self._tasks_number)

# Delay thresholds generation
self._delay_thresholds = np.random.uniform(self._minimum_delay_thresholds, self._maximum_delay_thresholds, self._tasks_number)
```

Sources: [Environment/dataStruct.py:92-98]()

### Edge Server Initialization

Edge servers are positioned at specific locations and assigned computing capabilities:

```python
# Edge server locations
edge_xs = [500, 1500, 2500, 500, 1500, 2500, 500, 1500, 2500]
edge_ys = [2500, 2500, 2500, 1500, 1500, 1500, 500, 500, 500]

# Edge server computing speeds (heterogeneous capabilities)
self._computing_speeds = [3.0 * 1e9, 10.0 * 1e9, 3.0 * 1e9, 10.0 * 1e9, 6.0 * 1e9, 10.0 * 1e9, 3.0 * 1e9, 10.0 * 1e9, 3.0 * 1e9]
```

Sources: [Environment/dataStruct.py:245-252](), [Experiment/make_environment.py:67-68]()

### Vehicle Trajectory Processing

Vehicle trajectories are read from CSV files and processed to create `trajectory` objects:

1. Read trajectory files for each edge server area
2. Select vehicles that stay within communication range
3. Extract location data and create `location` objects
4. Create `trajectory` objects from location sequences

Sources: [Environment/dataStruct.py:365-407]()

### Task Request Generation

Task requests by vehicles are generated based on the task request rate:

1. Determine the number of time slots in which tasks are requested
2. Randomly select time slots for task requests
3. Randomly select tasks to request at each selected time slot

Sources: [Environment/dataStruct.py:299-313]()

## Usage in the Environment

These data structures provide the foundation for the vehicular network environment simulation:

| Data Structure | Role in Environment |
|----------------|---------------------|
| `timeSlots`    | Manages simulation time progression and temporal aspects |
| `task`         | Defines computational tasks that vehicles need to process |
| `taskList`     | Provides a collection of tasks with various requirements |
| `location`     | Represents spatial positions of vehicles and edge servers |
| `trajectory`   | Models movement patterns of vehicles over time |
| `edge`         | Represents edge computing servers with processing capabilities |
| `edgeList`     | Provides a collection of edge servers distributed in the environment |
| `vehicle`      | Represents vehicles with trajectories and task requests |
| `vehicleList`  | Manages all vehicles in the simulation |

The environment uses these structures to:
1. Track vehicle positions at each time step
2. Determine which edge servers are within range of vehicles
3. Process task requests from vehicles
4. Allocate resources for task processing
5. Calculate rewards based on task completion times and resource usage

Sources: [Environment/dataStruct.py:9-408](), [Experiment/make_environment.py:17-171]()

---

# Page: Environment Configuration

# Environment Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Environment/environmentConfig.py](Environment/environmentConfig.py)

</details>



## Purpose and Scope

This document describes the environment configuration parameters that define and control the behavior of the vehicular network simulation environment. The environment configuration is managed through the `vehicularNetworkEnvConfig` class, which provides a comprehensive set of parameters to customize the simulation characteristics. For information about the core environment implementation, see [vehicularNetworkEnv](#2.1), and for the data structures used in the environment, see [Data Structures](#2.2).

## Overview

The environment configuration is a crucial component that determines how the vehicular network environment operates. It defines parameters related to time slots, tasks, edge computing nodes, vehicles, transmission characteristics, and action/observation spaces.

```mermaid
graph TD
    subgraph "vehicularNetworkEnvConfig Components"
        timeConfig["Time Slot Parameters"]
        taskConfig["Task Parameters"]
        edgeConfig["Edge Parameters"]
        vehicleConfig["Vehicle Parameters"]
        transConfig["Transmission Parameters"]
        actionConfig["Action Parameters"]
    end
    
    config["vehicularNetworkEnvConfig"]
    env["vehicularNetworkEnv"]
    agents["RL Agents"]
    
    timeConfig --> config
    taskConfig --> config
    edgeConfig --> config
    vehicleConfig --> config
    transConfig --> config
    actionConfig --> config
    
    config --> env
    env --> agents
```

*Diagram: Components of vehicularNetworkEnvConfig and their relationship to the environment*

Sources: [Environment/environmentConfig.py:6-58]()

## Configuration Parameters

The `vehicularNetworkEnvConfig` class is a dataclass that organizes parameters into logical groups. Below are the details of each parameter group:

### Time Slot Parameters

These parameters define the time-related aspects of the simulation:

| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| `time_slot_start` | 0 | Starting time slot index |
| `time_slot_end` | 299 | Ending time slot index |
| `time_slot_number` | 300 | Total number of time slots |
| `time_slot_length` | 1 | Length of each time slot (in seconds) |

Sources: [Environment/environmentConfig.py:10-14]()

### Task Parameters

These parameters define the characteristics of computation tasks in the system:

| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| `task_number` | 100 | Number of tasks in the simulation |
| `task_minimum_data_size` | 0.01 * 1024 * 1024 * 8 (83,886 bits) | Minimum data size of a task |
| `task_maximum_data_size` | 5 * 1024 * 1024 * 8 (41,943,040 bits) | Maximum data size of a task |
| `task_minimum_computation_cycles` | 500 | Minimum CPU cycles required to process 1-bit of data |
| `task_maximum_computation_cycles` | 500 | Maximum CPU cycles required to process 1-bit of data |
| `task_minimum_delay_thresholds` | 5 | Minimum acceptable delay (seconds) |
| `task_maximum_delay_thresholds` | 10 | Maximum acceptable delay (seconds) |
| `task_seed` | 0 | Random seed for task generation |

Sources: [Environment/environmentConfig.py:16-24]()

### Edge Parameters

These parameters define the properties of edge computing nodes:

| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| `edge_number` | 9 | Number of edge computing nodes |
| `edge_power` | 1000.0 | Transmission power of edge nodes (mW) |
| `edge_bandwidth` | 20.0 | Bandwidth available at edge nodes (MHz) |
| `edge_minimum_computing_cycles` | 3.0 * 1e9 | Minimum computing capacity (3 GHz) |
| `edge_maximum_computing_cycles` | 10.0 * 1e9 | Maximum computing capacity (10 GHz) |
| `communication_range` | 500.0 | Maximum communication range (meters) |
| `map_length` | 3000.0 | Length of the simulation area (meters) |
| `map_width` | 3000.0 | Width of the simulation area (meters) |
| `edge_seed` | 0 | Random seed for edge node generation |

Sources: [Environment/environmentConfig.py:26-35]()

### Vehicle Parameters

These parameters define the mobile vehicles in the network:

| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| `vehicle_number` | 27 | Number of vehicles in the simulation |
| `trajectories_file_name` | 'CSV/trajectories_20161116_1300_1305' | File containing vehicle trajectory data |
| `task_request_rate` | 1 | Rate at which vehicles generate task requests |
| `vehicle_seeds` | [] | Random seeds for vehicle-related randomness |

Sources: [Environment/environmentConfig.py:37-41]()

### V2I Transmission Parameters

These parameters define the characteristics of Vehicle-to-Infrastructure communication:

| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| `white_gaussian_noise` | -90 | Noise power (dBm) |
| `mean_channel_fading_gain` | 2.0 | Mean of the channel fading gain |
| `second_moment_channel_fading_gain` | 0.4 | Second moment of the channel fading gain |
| `path_loss_exponent` | 3 | Exponent for path loss calculation |
| `wired_transmission_rate` | 50.0 * 1024 * 1024 | Wired transmission rate (50 Mbps) |
| `wired_transmission_discount` | 0.0006667 | Discount factor for wired transmission |

Sources: [Environment/environmentConfig.py:43-49]()

### Action Related Parameters

These parameters define aspects related to the reinforcement learning actions and observations:

| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| `vehicle_number_within_edges` | None | Number of vehicles within communication range of edges |
| `task_assigned_number` | 2 | Number of tasks assigned per action |
| `action_size` | None | Size of the action space (computed dynamically) |
| `observation_size` | None | Size of the observation space (computed dynamically) |
| `reward_size` | None | Dimensionality of the reward signal |
| `critic_network_action_size` | None | Size of action input to critic networks |

Sources: [Environment/environmentConfig.py:51-58]()

## Parameter Relationships and Impact

The configuration parameters are interconnected and together define the simulation environment's behavior. Here's how different parameter groups relate to each other:

```mermaid
graph TD
    subgraph "Environment Simulation"
        timeSlots["Time Slots"]
        tasks["Tasks"]
        edges["Edge Nodes"]
        vehicles["Vehicles"]
        communications["Communications"]
        learningFramework["Learning Framework"]
    end
    
    subgraph "vehicularNetworkEnvConfig"
        timeConfig["Time Slot Parameters"]
        taskConfig["Task Parameters"]
        edgeConfig["Edge Parameters"]
        vehicleConfig["Vehicle Parameters"]
        transConfig["Transmission Parameters"]
        actionConfig["Action Parameters"]
    end
    
    timeConfig --> timeSlots
    taskConfig --> tasks
    edgeConfig --> edges
    vehicleConfig --> vehicles
    transConfig --> communications
    actionConfig --> learningFramework
    
    tasks --> vehicles
    vehicles --> communications
    communications --> edges
    timeSlots --> learningFramework
```

*Diagram: How configuration parameters influence different aspects of the simulation*

Sources: [Environment/environmentConfig.py:6-58]()

## Usage in the System

The `vehicularNetworkEnvConfig` class is instantiated and passed to the `vehicularNetworkEnv` constructor to initialize the environment with the specified configuration. All parameters that are initially set to `None` are calculated during environment initialization based on other configuration values.

The configuration parameters affect several key aspects of the environment:

1. **Simulation Scale**: Parameters like `vehicle_number`, `edge_number`, and `task_number` determine the scale of the simulation.

2. **Task Difficulty**: Parameters such as `task_maximum_data_size` and `task_maximum_computation_cycles` influence how demanding tasks are.

3. **Network Conditions**: Parameters like `white_gaussian_noise` and `path_loss_exponent` affect the quality of wireless communications.

4. **Spatial Distribution**: Parameters including `map_length`, `map_width`, and `communication_range` define the spatial characteristics of the simulation.

5. **Temporal Aspects**: Parameters such as `time_slot_number` and `time_slot_length` define the temporal dimension of the simulation.

## Parameter Interdependencies

Some parameters in the configuration are interdependent or are derived during environment initialization:

```mermaid
flowchart TD
    subgraph "Primary Parameters"
        vehicle_number["vehicle_number"]
        edge_number["edge_number"]
        task_number["task_number"]
        task_assigned_number["task_assigned_number"]
    end
    
    subgraph "Derived Parameters"
        vehicle_number_within_edges["vehicle_number_within_edges"]
        action_size["action_size"]
        observation_size["observation_size"]
        reward_size["reward_size"]
        critic_network_action_size["critic_network_action_size"]
    end
    
    vehicle_number --> vehicle_number_within_edges
    edge_number --> vehicle_number_within_edges
    
    vehicle_number_within_edges --> action_size
    task_assigned_number --> action_size
    
    vehicle_number_within_edges --> observation_size
    edge_number --> observation_size
    
    vehicle_number --> reward_size
    
    vehicle_number --> critic_network_action_size
    action_size --> critic_network_action_size
```

*Diagram: Interdependencies between configuration parameters*

Sources: [Environment/environmentConfig.py:51-58]()

## Extending the Configuration

When extending the environment functionality, you may need to add new parameters to the configuration class. This can be done by adding new fields to the `vehicularNetworkEnvConfig` dataclass, following the existing pattern of grouping related parameters together.

## Configuration Summary

The environment configuration defines all the parameters needed to create a realistic vehicular network simulation for reinforcement learning experiments. By adjusting these parameters, researchers can study different network conditions, task characteristics, and agent behaviors.

The configuration serves as the bridge between the conceptual model of the vehicular edge computing network and its concrete implementation in the simulation environment.

Sources: [Environment/environmentConfig.py:6-58]()

---

# Page: Utilities

# Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Environment/utilities.py](Environment/utilities.py)

</details>



The Utilities module provides essential support functions and classes for the Game-Theoretic Deep Reinforcement Learning system, particularly within the Environment layer. This page documents the utility components used for wireless communication calculations, vehicle trajectory processing, and unit conversions that are critical for the vehicular network simulation environment.

## Overview

```mermaid
graph TD
    subgraph "Environment/utilities.py"
        vtProcessor["vehicleTrajectoriesProcessor"]
        wirelessUtils["Wireless Communication Utilities"]
        conversionUtils["Unit Conversion Utilities"]
        randomGenUtils["Random Distribution Generators"]
    end
    
    subgraph "Used By"
        environment["vehicularNetworkEnv"]
        reward["reward calculation"]
        sinr["SINR computation"]
        dataStructs["Data Structures"]
    end
    
    vtProcessor -->|"Processes GPS data"| dataStructs
    wirelessUtils -->|"Supports"| sinr
    wirelessUtils -->|"Enables"| reward
    conversionUtils -->|"Used by"| wirelessUtils
    randomGenUtils -->|"Generates wireless channel parameters"| wirelessUtils
    
    wirelessUtils -->|"Used by"| environment
    vtProcessor -->|"Used by"| environment
```

Sources: [Environment/utilities.py:5-428]()

## Vehicle Trajectory Processing

The `vehicleTrajectoriesProcessor` class processes raw GPS trajectory data, converting it into a format suitable for the vehicular network simulation. It transforms geographic coordinates, handles time sequences, and maps vehicle positions to a predefined area grid.

### Key Features

- Conversion between coordinate systems (GCJ02 to WGS84)
- Distance calculation between geographic points
- Processing of trajectory data within specific time windows
- Mapping of geographic coordinates to Cartesian coordinates
- Division of geographic areas into communication cells

```mermaid
flowchart TD
    subgraph "vehicleTrajectoriesProcessor Workflow"
        A["Initialize with parameters"]
        B["Read GPS data from CSV"]
        C["Filter by location and time"]
        D["Convert coordinates"]
        E["Compute distances"]
        F["Process trajectory data"]
        G["Interpolate missing time points"]
        H["Output processed trajectory data"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
```

Sources: [Environment/utilities.py:5-279]()

### Implementation Details

The class handles multiple important transformations:

1. **Coordinate System Conversion**: Converts from GCJ02 (Chinese mapping standard) to WGS84 (GPS standard)
   ```python
   def gcj02_to_wgs84(self, lng: float, lat: float):
       # Converts coordinates from GCJ02 to WGS84
   ```

2. **Distance Calculation**: Computes the distance between two geographic points in meters
   ```python
   def get_distance(self, lng1: float, lat1: float, lng2: float, lat2: float) -> float:
       # Returns the distance between two points in meters
   ```

3. **Trajectory Processing**: Processes raw trajectory data, including interpolating missing time points
   ```python
   def process(self, communication_range, longitude_min, latitude_min, out_file) -> None:
       # Processes trajectory data with filtering and transformation
   ```

Sources: [Environment/utilities.py:5-279]()

## Wireless Communication Utilities

The wireless communication utilities provide functions for calculating channel conditions, signal strength, and transmission rates in the vehicular network environment.

```mermaid
graph TD
    subgraph "Wireless Communication Flow"
        A["generate_complex_normal_distribution()"]
        B["compute_channel_gain()"]
        C["compute_channel_condition()"]
        D["compute_SINR()"]
        E["compute_SNR()"]
        F["compute_transmission_rate()"]
    end
    
    A -->|"Small-scale fading"| B
    B -->|"Channel gain"| C
    C -->|"Channel condition"| D
    C -->|"Channel condition"| E
    D -->|"SINR"| F
    E -->|"SNR"| F
```

Sources: [Environment/utilities.py:281-346]()

### Channel Calculation Functions

| Function | Purpose | Parameters |
|----------|---------|------------|
| `compute_channel_gain` | Calculates channel gain based on fading and distance | `rayleigh_distributed_small_scale_fading`, `distance`, `path_loss_exponent` |
| `compute_channel_condition` | Computes channel condition based on fading gain and distance | `channel_fading_gain`, `distance`, `path_loss_exponent` |
| `generate_channel_fading_gain` | Generates random channel fading gain values | `mean_channel_fading_gain`, `second_moment_channel_fading_gain`, `size` |
| `generate_complex_normal_distribution` | Generates complex normal distribution for channel modeling | `size` |

Sources: [Environment/utilities.py:281-298](), [Environment/utilities.py:347-349](), [Environment/utilities.py:379-383]()

### Signal Calculation Functions

| Function | Purpose | Parameters |
|----------|---------|------------|
| `compute_SINR` | Calculates Signal-to-Interference-plus-Noise Ratio | `white_gaussian_noise`, `channel_condition`, `transmission_power`, `intra_edge_interference`, `inter_edge_interference` |
| `compute_SNR` | Calculates Signal-to-Noise Ratio | `white_gaussian_noise`, `channel_condition`, `transmission_power`, `intra_edge_interference` |
| `compute_transmission_rate` | Computes transmission rate based on SINR and bandwidth | `SINR`, `bandwidth` |
| `compute_edge_reward_with_SNR` | Calculates edge reward based on SNR | `SNR`, `bandwidth`, `data_size` |

Sources: [Environment/utilities.py:299-346]()

## Unit Conversion Utilities

The module provides a comprehensive set of unit conversion functions for wireless communication calculations:

```mermaid
graph LR
    subgraph "Unit Conversion Utilities"
        A["cover_bps_to_Mbps()"]
        B["cover_Mbps_to_bps()"]
        C["cover_MHz_to_Hz()"]
        D["cover_ratio_to_dB()"]
        E["cover_dB_to_ratio()"]
        F["cover_dBm_to_W()"]
        G["cover_W_to_dBm()"]
        H["cover_W_to_mW()"]
        I["cover_mW_to_W()"]
    end
```

Sources: [Environment/utilities.py:351-376]()

### Conversion Functions

| Function | Purpose | Conversion |
|----------|---------|------------|
| `cover_bps_to_Mbps` | Converts bits per second to megabits per second | `bps / 1000000` |
| `cover_Mbps_to_bps` | Converts megabits per second to bits per second | `Mbps * 1000000` |
| `cover_MHz_to_Hz` | Converts megahertz to hertz | `MHz * 1000000` |
| `cover_ratio_to_dB` | Converts linear ratio to decibels | `10 * log10(ratio)` |
| `cover_dB_to_ratio` | Converts decibels to linear ratio | `10^(dB/10)` |
| `cover_dBm_to_W` | Converts dBm (power level) to watts | `10^(dBm/10) / 1000` |
| `cover_W_to_dBm` | Converts watts to dBm | `10 * log10(W * 1000)` |
| `cover_W_to_mW` | Converts watts to milliwatts | `W * 1000` |
| `cover_mW_to_W` | Converts milliwatts to watts | `mW / 1000` |

Sources: [Environment/utilities.py:351-376]()

## Integration with Environment

The utilities component supports the vehicular network environment by providing essential calculations for:

1. **Signal Quality Determination**: Through SINR and SNR calculation functions
2. **Data Rate Calculations**: Via transmission rate computations
3. **Vehicle Movement Simulation**: Through trajectory processing
4. **Realistic Wireless Conditions**: By generating appropriate channel conditions

```mermaid
graph TD
    subgraph "Environment Integration"
        A["vehicularNetworkEnv"]
        B["compute_reward_with_convex_optimization"]
        C["get_transmission_power_with_convex_optimization"]
    end
    
    subgraph "Utilities"
        D["compute_channel_condition()"]
        E["compute_SINR()"]
        F["compute_transmission_rate()"]
        G["vehicleTrajectoriesProcessor"]
    end
    
    G -->|"Provides vehicle positions"| A
    D -->|"Supplies channel models"| B
    E -->|"Calculates signal quality"| B
    F -->|"Determines data rates"| B
    D -->|"Supplies channel models"| C
    E -->|"Helps optimize"| C
```

Sources: [Environment/utilities.py:5-428]()

## Usage Examples

The wireless communication utility functions are typically used in sequence to calculate transmission performance:

1. Generate channel fading gain with `generate_complex_normal_distribution`
2. Calculate channel gain with `compute_channel_gain`
3. Compute channel condition with `compute_channel_condition`
4. Calculate SINR with `compute_SINR`
5. Determine transmission rate with `compute_transmission_rate`

These calculations form the foundation of the reward functions and transmission power optimization in the environment.

Sources: [Environment/utilities.py:385-428]()

---

# Page: Reinforcement Learning Agents

# Reinforcement Learning Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Agents/DDPG/agent.py](Agents/DDPG/agent.py)
- [Agents/MAD4PG/agent.py](Agents/MAD4PG/agent.py)
- [Experiment/run_ddpg.py](Experiment/run_ddpg.py)
- [Experiment/run_mad4pg.py](Experiment/run_mad4pg.py)
- [Experiment/run_mpo.py](Experiment/run_mpo.py)
- [Experiment/run_ra.py](Experiment/run_ra.py)

</details>



This page provides an overview of the reinforcement learning agents implemented in the Game-Theoretic Deep Reinforcement Learning repository. These agents are designed to solve joint task offloading and resource optimization problems in NOMA-based vehicular edge computing networks.

For details about the environment these agents interact with, see [Environment](#2). For information about how experiments are orchestrated, see [Experiment Framework](#4).

## Overview

The agents in this system implement various reinforcement learning algorithms to learn optimal policies for task offloading decisions and resource allocation. The system includes both single-agent and multi-agent approaches, as well as baseline comparison algorithms.

```mermaid
graph TD
    subgraph "Agent Categories"
        singleAgent["Single-Agent Algorithms"]
        multiAgent["Multi-Agent Algorithms"]
        baseline["Baseline Algorithms"]
    end
    
    subgraph "Multi-Agent Implementations"
        mad4pg["MAD4PG - Multi-Agent D4PG"]
        maddpg["MADDPG - Multi-Agent DDPG"]
    end
    
    subgraph "Single-Agent Implementations"
        d4pg["D4PG - Distributed DDPG"]
        ddpg["DDPG - Deep Deterministic Policy Gradient"]
        mpo["MPO - Maximum a Posteriori Policy Optimisation"]
    end
    
    subgraph "Baseline Implementations"
        optres["OptRes - Optimal Resource Allocation"]
        ra["RA - Reinforcement Aggregation"]
        random["Random Actor"]
    end
    
    multiAgent --> mad4pg
    multiAgent --> maddpg
    
    singleAgent --> d4pg
    singleAgent --> ddpg
    singleAgent --> mpo
    
    baseline --> optres
    baseline --> ra
    baseline --> random
    
    class multiAgent,mad4pg,maddpg,singleAgent,d4pg,ddpg,mpo,baseline,optres,ra,random note;
```

**Diagram: Reinforcement Learning Agent Hierarchy**

Sources: [Agents/MAD4PG/agent.py:15-419](), [Agents/DDPG/agent.py:15-207](), [Experiment/run_mad4pg.py:73-96](), [Experiment/run_ddpg.py:52-60](), [Experiment/run_mpo.py:44-48](), [Experiment/run_ra.py:42-47]()

## Agent Architecture

Reinforcement learning agents in this system follow a common architectural pattern, though with variations based on the specific algorithm. Each agent typically consists of the following components:

```mermaid
graph TD
    subgraph "Agent Core Components"
        actor["Actor"]
        critic["Critic"]
        learner["Learner"]
        replayBuffer["Replay Buffer"]
    end
    
    subgraph "Network Components"
        policyNetwork["Policy Network"]
        criticNetwork["Critic Network"]
        observationNetwork["Observation Network"]
        targetNetworks["Target Networks"]
    end
    
    subgraph "Environment Interaction"
        envLoop["Environment Loop"]
        observations["Observations"]
        actions["Actions"]
        rewards["Rewards"]
    end
    
    actor --> policyNetwork
    critic --> criticNetwork
    learner --> policyNetwork
    learner --> criticNetwork
    learner --> targetNetworks
    
    replayBuffer --> learner
    actor --> replayBuffer
    
    observations --> actor
    actor --> actions
    actions --> envLoop
    envLoop --> observations
    envLoop --> rewards
    rewards --> replayBuffer
    
    class actor,critic,learner,replayBuffer,policyNetwork,criticNetwork,observationNetwork,targetNetworks,envLoop,observations,actions,rewards note;
```

**Diagram: Reinforcement Learning Agent Architecture**

Sources: [Agents/MAD4PG/agent.py:65-122](), [Agents/MAD4PG/agent.py:222-259](), [Agents/DDPG/agent.py:37-175]()

The key components include:

| Component | Description |
|-----------|-------------|
| **Actor** | Implements the policy for selecting actions based on observations from the environment |
| **Critic** | Evaluates the quality of state-action pairs, providing feedback to improve the policy |
| **Learner** | Updates the policy and critic networks based on experience stored in the replay buffer |
| **Replay Buffer** | Stores transitions (observation, action, reward, next observation) for learning |
| **Environment Loop** | Manages the interaction between the agent and environment |

Sources: [Agents/MAD4PG/agent.py:190-221](), [Agents/DDPG/agent.py:145-168]()

## Agent Types

### Multi-Agent Algorithms

Multi-agent algorithms are designed to handle environments with multiple agents, where each agent needs to learn its own policy while considering the actions of other agents in the system.

#### MAD4PG (Multi-Agent Distributed D4PG)

MAD4PG extends D4PG to the multi-agent setting. It implements a distributed architecture with multiple actors collecting experience in parallel.

```mermaid
graph TD
    subgraph "MAD4PG Components"
        mad4pgAgent["DistributedD4PG"]
        actors["Multiple Actors"]
        learner["D4PGLearner"]
        replayBuffer["Reverb Replay Buffer"]
    end
    
    subgraph "Configuration"
        config["D4PGConfig"]
        networks["D4PGNetworks"]
    end
    
    subgraph "Environment"
        env["vehicularNetworkEnv"]
        spec["EnvironmentSpec"]
    end
    
    mad4pgAgent --> actors
    mad4pgAgent --> learner
    mad4pgAgent --> replayBuffer
    
    config --> mad4pgAgent
    networks --> mad4pgAgent
    
    env --> spec
    spec --> mad4pgAgent
    
    actors --> env
    env --> actors
    
    class mad4pgAgent,actors,learner,replayBuffer,config,networks,env,spec note;
```

**Diagram: MAD4PG Agent Structure**

Key features:
- Each agent has policy and critic networks
- Agents act independently but learn from a centralized critic
- Distributed architecture with multiple actors
- Uses Reverb for experience replay
- Supports both Gaussian noise and parameter noise for exploration

Sources: [Agents/MAD4PG/agent.py:262-419](), [Experiment/run_mad4pg.py:73-96]()

#### MADDPG (Multi-Agent DDPG)

MADDPG is a multi-agent extension of DDPG, where each agent has its own policy but critics have access to all agents' actions and observations.

### Single-Agent Algorithms

Single-agent algorithms treat the environment as having a single decision-maker, even if there are multiple entities being controlled.

#### D4PG (Distributed DDPG)

D4PG is a distributed version of DDPG that uses a distributional critic to estimate the distribution of Q-values rather than just the mean.

Key features:
- Distributional critic (estimates value distribution)
- N-step returns for more efficient learning
- Prioritized experience replay
- Multiple distributed actors
- Target networks for stability

Sources: [Agents/MAD4PG/agent.py:15-262]()

#### DDPG (Deep Deterministic Policy Gradient)

DDPG is an off-policy algorithm that combines ideas from DQN and policy gradients. It's designed for continuous action spaces.

```mermaid
graph TD
    subgraph "DDPG Components"
        ddpgAgent["DDPG Agent"]
        actor["FeedForwardActor"]
        learner["DDPGLearner"]
        replayBuffer["Reverb Table"]
    end
    
    subgraph "Networks"
        policyNetwork["Policy Network"]
        criticNetwork["Critic Network"]
        observationNetwork["Observation Network"]
        targetNetworks["Target Networks"]
    end
    
    subgraph "Environment Interaction"
        envLoop["EnvironmentLoop"]
        environment["vehicularNetworkEnv"]
    end
    
    ddpgAgent --> actor
    ddpgAgent --> learner
    ddpgAgent --> replayBuffer
    
    actor --> policyNetwork
    learner --> policyNetwork
    learner --> criticNetwork
    learner --> targetNetworks
    
    envLoop --> ddpgAgent
    envLoop --> environment
    
    class ddpgAgent,actor,learner,replayBuffer,policyNetwork,criticNetwork,observationNetwork,targetNetworks,envLoop,environment note;
```

**Diagram: DDPG Agent Structure**

Key features:
- Deterministic policy (outputs action directly)
- Actor-critic architecture
- Replay buffer for off-policy learning
- Target networks updated slowly for stability
- Exploration using noise added to actions

Sources: [Agents/DDPG/agent.py:37-175](), [Experiment/run_ddpg.py:52-60]()

#### MPO (Maximum a Posteriori Policy Optimisation)

MPO is an algorithm that uses expectation-maximization to optimize a stochastic policy.

Key features:
- Separation of policy improvement and policy evaluation
- E-step: estimate state-action values
- M-step: update policy to maximize expected value
- KL-constrained policy updates for stability
- Works with continuous action spaces

Sources: [Experiment/run_mpo.py:44-48]()

### Baseline Algorithms

These algorithms serve as comparison points for evaluating the performance of the more sophisticated RL approaches.

#### OptRes (Optimal Resource Allocation)

Provides optimal resource allocation using convex optimization methods. Has two variants:
- **Local**: Optimizes resources locally at each node
- **Edge**: Optimizes resources at the edge server level

#### RA (Reinforcement Aggregation)

A simplified reinforcement learning approach that uses aggregated state information.

```mermaid
graph TD
    subgraph "RA Implementation"
        raActor["FeedForwardActor"]
    end
    
    subgraph "Environment Interaction"
        envLoop["EnvironmentLoop"]
        environment["vehicularNetworkEnv"]
    end
    
    envLoop --> raActor
    envLoop --> environment
    raActor --> environment
    environment --> raActor
    
    class raActor,envLoop,environment note;
```

**Diagram: RA Agent Structure**

Sources: [Experiment/run_ra.py:42-47]()

#### Random Actor

A baseline that selects random actions from the action space.

## Agent-Environment Interaction

All agents interact with the `vehicularNetworkEnv` environment through a standard reinforcement learning loop:

```mermaid
sequenceDiagram
    participant Agent
    participant EnvironmentLoop
    participant Environment
    
    EnvironmentLoop->>Environment: reset()
    Environment-->>EnvironmentLoop: initial_observation
    EnvironmentLoop->>Agent: observe(initial_observation)
    
    loop For each timestep
        EnvironmentLoop->>Agent: select_action(observation)
        Agent-->>EnvironmentLoop: action
        EnvironmentLoop->>Environment: step(action)
        Environment-->>EnvironmentLoop: observation, reward, done
        EnvironmentLoop->>Agent: observe(observation, action, reward)
        
        opt Learning Update
            Agent->>Agent: update()
        end
    end
```

**Diagram: Agent-Environment Interaction Sequence**

Sources: [Agents/MAD4PG/agent.py:190-221](), [Agents/DDPG/agent.py:145-168]()

## Agent Configuration

Agents are configured through a set of hyperparameters that control various aspects of their behavior. The following table shows key parameters used across different agent types:

| Parameter | Description | Typical Values |
|-----------|-------------|----------------|
| `discount` | Discount factor for future rewards | 0.99, 0.996 |
| `batch_size` | Number of samples in each training batch | 256 |
| `target_update_period` | Steps between target network updates | 100 |
| `n_step` | Number of steps for n-step returns | 1, 5 |
| `sigma` | Standard deviation of exploration noise | 0.3 |
| `min_replay_size` | Minimum size of replay buffer before learning | 1000 |
| `max_replay_size` | Maximum size of replay buffer | 1000000 |
| `samples_per_insert` | Samples per insertion for replay ratio | 8.0, 32.0 |

Sources: [Agents/MAD4PG/agent.py:43-62](), [Agents/DDPG/agent.py:45-64](), [Experiment/run_mad4pg.py:80-89](), [Experiment/run_ddpg.py:52-57]()

## Neural Network Architecture

The agents use various neural network architectures for their policy and critic functions:

```mermaid
graph TD
    subgraph "Policy Network"
        policyInput["Observation Input"]
        policyHidden["Hidden Layers (MLP)"]
        policyOutput["Action Output"]
        
        policyInput --> policyHidden
        policyHidden --> policyOutput
    end
    
    subgraph "Critic Network"
        criticObsInput["Observation Input"]
        criticActInput["Action Input"]
        criticConcat["Concatenation"]
        criticHidden["Hidden Layers (MLP)"]
        criticOutput["Q-Value Output"]
        
        criticObsInput --> criticConcat
        criticActInput --> criticConcat
        criticConcat --> criticHidden
        criticHidden --> criticOutput
    end
    
    class policyInput,policyHidden,policyOutput,criticObsInput,criticActInput,criticConcat,criticHidden,criticOutput note;
```

**Diagram: Neural Network Architecture**

The specific network architectures vary by agent type, but generally include:

- **Policy Networks**: Multi-layer perceptrons with tanh or softmax outputs
- **Critic Networks**: Multi-layer perceptrons with observation and action inputs
- **Observation Networks**: Optional preprocessing for observations

Sources: [Agents/MAD4PG/agent.py:95-122](), [Agents/DDPG/agent.py:178-207](), [Experiment/run_mpo.py:13-33]()

## Summary

The reinforcement learning agents in this system provide a range of approaches for solving the vehicular edge computing task offloading and resource allocation problem. From simple baseline methods to sophisticated multi-agent reinforcement learning algorithms, each agent type offers different trade-offs in terms of complexity, performance, and learning efficiency.

For detailed information about specific agent implementations, see:
- [Multi-Agent Algorithms](#3.1)
- [Single-Agent Algorithms](#3.2)
- [Baseline Algorithms](#3.3)

Sources: [Agents/MAD4PG/agent.py:15-419](), [Agents/DDPG/agent.py:15-207](), [Experiment/run_mad4pg.py:73-96](), [Experiment/run_ddpg.py:52-60](), [Experiment/run_mpo.py:44-48](), [Experiment/run_ra.py:42-47]()

---

# Page: Multi-Agent Algorithms

# Multi-Agent Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Agents/MAD4PG/agent.py](Agents/MAD4PG/agent.py)
- [Agents/MAD5PG/__init__.py](Agents/MAD5PG/__init__.py)
- [Agents/MAD5PG/actors.py](Agents/MAD5PG/actors.py)
- [Agents/MAD5PG/gradient.py](Agents/MAD5PG/gradient.py)
- [Agents/MADRL/__init__.py](Agents/MADRL/__init__.py)
- [Agents/MADRL/actors.py](Agents/MADRL/actors.py)
- [Experiment/run_mad4pg.py](Experiment/run_mad4pg.py)

</details>



This page details the multi-agent reinforcement learning algorithms implemented in the Game-Theoretic Deep Reinforcement Learning system. These algorithms enable coordinated decision-making across multiple edge computing nodes in vehicular networks. For single-agent algorithms, see [Single-Agent Algorithms](#3.2).

## Overview

Multi-agent reinforcement learning (MARL) approaches are essential for the vehicular edge computing environment because resource allocation and task offloading decisions must be coordinated across multiple edge servers. Unlike single-agent approaches where a centralized controller makes all decisions, multi-agent algorithms distribute the decision-making process while still allowing coordination between agents.

The system implements two primary multi-agent algorithms:

1. **MAD4PG (Multi-Agent Distributed Deep Deterministic Policy Gradient)** - A distributed multi-agent extension of D4PG
2. **MADDPG (Multi-Agent Deep Deterministic Policy Gradient)** - A multi-agent extension of DDPG

Both algorithms use actor-critic architectures and are designed to handle continuous action spaces, making them suitable for the resource allocation decisions required in NOMA-based vehicular edge computing networks.

Sources: [Agents/MAD4PG/agent.py:15-19](), [Experiment/run_mad4pg.py:73-92]()

## Multi-Agent Architecture

The multi-agent approaches in this system follow a decentralized execution with centralized training paradigm. Each agent has its own actor for selecting actions, but the critics have access to global information during training to facilitate coordination.

```mermaid
flowchart TB
    subgraph "Multi-Agent System"
        subgraph "Agent 1"
            a1["Actor_1"]
            c1["Critic_1"]
        end
        
        subgraph "Agent 2"
            a2["Actor_2"]
            c2["Critic_2"]
        end
        
        subgraph "Agent N"
            aN["Actor_N"]
            cN["Critic_N"]
        end
        
        env["Environment"]
        rb["Shared Replay Buffer"]
        
        env --> a1
        env --> a2
        env --> aN
        
        a1 --> env
        a2 --> env
        aN --> env
        
        env --> rb
        rb --> c1
        rb --> c2
        rb --> cN
        
        c1 --> a1
        c2 --> a2
        cN --> aN
    end
```

### Key Components

1. **Actors**: Each agent has an actor network that maps observations to actions
2. **Critics**: Each agent has a critic network that evaluates the actions
3. **Shared Replay Buffer**: Stores experiences from all agents for training
4. **Environment**: The vehicular network environment that all agents interact with

The key distinction of multi-agent algorithms is how they handle the relationships between multiple actors and critics, as well as how they coordinate learning across agents.

Sources: [Agents/MAD4PG/agent.py:190-221](), [Agents/MADRL/actors.py:18-98]()

## MAD4PG Algorithm

MAD4PG (Multi-Agent Distributed Deep Deterministic Policy Gradient) is an extension of the D4PG algorithm for multi-agent settings. It combines distributional critics with multi-agent coordination capabilities.

```mermaid
flowchart TD
    subgraph "Environment"
        env["vehicularNetworkEnv"]
    end
    
    subgraph "MAD4PG System"
        subgraph "Agent Components"
            actor1["Actor Network 1"]
            actor2["Actor Network 2"]
            actorN["Actor Network N"]
            
            critic1["Critic Network 1"]
            critic2["Critic Network 2"]
            criticN["Critic Network N"]
            
            obsvNet1["Observation Network 1"]
            obsvNet2["Observation Network 2"]
            obsvNetN["Observation Network N"]
            
            learner["D4PGLearner"]
        end
        
        rb["Replay Buffer"]
        
        env -- "Observations" --> obsvNet1
        env -- "Observations" --> obsvNet2
        env -- "Observations" --> obsvNetN
        
        obsvNet1 --> actor1
        obsvNet2 --> actor2
        obsvNetN --> actorN
        
        actor1 -- "Actions" --> env
        actor2 -- "Actions" --> env
        actorN -- "Actions" --> env
        
        env -- "State, Actions, Rewards" --> rb
        
        rb --> learner
        
        learner --> critic1
        learner --> critic2
        learner --> criticN
        
        learner --> actor1
        learner --> actor2
        learner --> actorN
    end
```

### Implementation Details

The MAD4PG implementation consists of:

1. **D4PGConfig**: Configuration class that defines hyperparameters like discount factor, batch size, etc.
2. **D4PGNetworks**: Structure containing the policy network, critic network, and observation network for each agent
3. **D4PGBuilder**: Builder class that constructs individual components (replay buffer, adder, actor, learner)
4. **D4PG**: The main agent class that integrates all components

In the multi-agent setting, each agent has its own policy network, but they share information during training to enable coordination. 

#### Key Methods

- **make_actor**: Creates an actor instance for each agent
- **make_learner**: Creates a learner that updates the policy networks based on experiences
- **select_action**: Called by actors to choose actions based on observations

Sources: [Agents/MAD4PG/agent.py:125-261](), [Agents/MAD4PG/agent.py:262-420]()

## Distributed Implementation

MAD4PG supports distributed training through the `DistributedD4PG` class, which distributes actors across multiple workers for more efficient experience collection and parallel training.

```mermaid
flowchart TB
    subgraph "Distributed MAD4PG"
        subgraph "Actors"
            a1["Actor 1"]
            a2["Actor 2"]
            a10["Actor 10"]
        end
        
        subgraph "Learner"
            l["D4PGLearner"]
        end
        
        subgraph "ReverbServer"
            rb["Replay Buffer"]
        end
        
        a1 -- "Experiences" --> rb
        a2 -- "Experiences" --> rb
        a10 -- "Experiences" --> rb
        
        rb -- "Batches" --> l
        
        l -- "Policy Updates" --> a1
        l -- "Policy Updates" --> a2
        l -- "Policy Updates" --> a10
    end
```

In the distributed setup, the system uses:

- Multiple actors collecting experiences in parallel
- A centralized replay buffer storing experiences from all actors
- A learner that samples from the replay buffer and updates all policies

This architecture significantly speeds up training by parallelizing the experience collection process.

Sources: [Experiment/run_mad4pg.py:73-92]()

## MAD4PG Configuration

Configuration of the MAD4PG algorithm is done through the `D4PGConfig` dataclass, which includes:

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| discount | Discount factor for future rewards | 0.99 |
| batch_size | Size of training batches | 256 |
| target_update_period | Steps between target network updates | 100 |
| variable_update_period | Steps between variable syncs | 1000 |
| n_step | Number of steps for n-step returns | 5 |
| sigma | Standard deviation for exploration noise | 0.3 |
| min_replay_size | Minimum replay buffer size before learning | 1000 |
| max_replay_size | Maximum replay buffer size | 1000000 |

An example of configuring MAD4PG from the experiment files:

```python
agent = DistributedD4PG(
    agent_number=9,
    agent_action_size=27,
    environment_file=environment_file_name,
    networks=networks,
    num_actors=10,
    environment_spec=spec,
    batch_size=256,
    prefetch_size=4,
    min_replay_size=1000,
    max_replay_size=1000000,
    samples_per_insert=8.0,
    n_step=1,
    sigma=0.3,
    discount=0.996,
    target_update_period=100,
    variable_update_period=1000,
    max_actor_steps=300*25000,
    log_every=5.0,
)
```

Sources: [Agents/MAD4PG/agent.py:43-62](), [Experiment/run_mad4pg.py:73-92]()

## MADDPG Algorithm

MADDPG (Multi-Agent Deep Deterministic Policy Gradient) is another multi-agent algorithm implemented in the system. It differs from MAD4PG in that it doesn't use distributional critics, but follows a similar centralized training with decentralized execution paradigm.

```mermaid
flowchart TD
    subgraph "MADDPG System"
        subgraph "Agents"
            a1["Actor 1"] --> c1["Critic 1"]
            a2["Actor 2"] --> c2["Critic 2"]
            aN["Actor N"] --> cN["Critic N"]
        end
        
        env["Environment"]
        rb["Replay Buffer"]
        
        a1 -- "Actions 1" --> env
        a2 -- "Actions 2" --> env
        aN -- "Actions N" --> env
        
        env -- "Observations 1" --> a1
        env -- "Observations 2" --> a2
        env -- "Observations N" --> aN
        
        env -- "States, Actions, Rewards" --> rb
        
        rb -- "Experiences" --> c1
        rb -- "Experiences" --> c2
        rb -- "Experiences" --> cN
        
        subgraph "Global Information Flow"
            c1 -- "Gradients" --> a1
            c2 -- "Gradients" --> a2
            cN -- "Gradients" --> aN
            
            c1 <--> c2
            c2 <--> cN
            c1 <--> cN
        end
    end
```

The key features of MADDPG include:

1. **Centralized Critics**: Each agent's critic has access to all agents' observations and actions
2. **Decentralized Actors**: Each agent's actor only uses its own observations
3. **Parameter Sharing**: Agents can optionally share parameters to improve learning efficiency

MADDPG is particularly good at learning in environments with complex interactions between agents.

Sources: [Agents/MADRL/actors.py:18-98]()

## Multi-Agent Actor Implementation

The `FeedForwardActor` class implements the actor component for multi-agent algorithms:

```mermaid
sequenceDiagram
    participant EnvironmentLoop
    participant Actor as FeedForwardActor
    participant PolicyNetworks
    participant VariableClient
    participant Adder
    
    EnvironmentLoop->>Actor: select_action(observations)
    Actor->>Actor: _policy(observations)
    loop For each agent i
        Actor->>PolicyNetworks: policy_networks[i](observation[i])
        PolicyNetworks-->>Actor: action[i]
    end
    Actor-->>EnvironmentLoop: actions
    
    EnvironmentLoop->>Actor: observe(actions, next_timestep)
    Actor->>Adder: add(actions, next_timestep)
    
    EnvironmentLoop->>Actor: update()
    Actor->>VariableClient: update()
```

The actor:

1. Takes observations for each agent
2. Processes each observation with the corresponding policy network
3. Collects the actions from all policy networks
4. Returns the combined actions
5. Observes the results of taking these actions
6. Updates its policy networks via the variable client

This decentralized action selection with centralized training is the key feature of multi-agent algorithms in the system.

Sources: [Agents/MADRL/actors.py:18-98](), [Agents/MAD5PG/actors.py:18-98]()

## Multi-Agent Training Loop

The training process for multi-agent algorithms follows this general flow:

```mermaid
graph TD
    subgraph "Training Loop"
        init["Initialize Agent Networks"]
        collect["Collect Experiences"]
        learn["Update Networks"]
        sync["Sync Target Networks"]
        loop["Repeat until convergence"]
    end
    
    init --> collect
    collect --> learn
    learn --> sync
    sync --> loop
    loop --> collect
    
    subgraph "Experience Collection"
        reset["Reset Environment"]
        select["Agents Select Actions"]
        step["Environment Steps"]
        store["Store Experience"]
        episodes["Complete Episodes"]
    end
    
    collect --> reset
    reset --> select
    select --> step
    step --> store
    store --> episodes
    episodes --> select
    
    subgraph "Network Updates"
        sample["Sample Replay Buffer"]
        critic["Update Critics"]
        actor["Update Actors"]
    end
    
    learn --> sample
    sample --> critic
    critic --> actor
```

In each training iteration:

1. Multiple agents interact with the environment concurrently
2. Experiences are stored in a shared replay buffer
3. The learner samples batches from the replay buffer
4. Critic networks are updated to reduce TD error
5. Actor networks are updated to maximize expected return
6. Target networks are periodically updated

This coordinated learning process allows agents to develop policies that work well together in the multi-agent setting.

Sources: [Experiment/run_mad4pg.py:73-96]()

## Relationship to Environment

The multi-agent algorithms interact with the vehicular network environment through the environment loop. Each agent controls one edge server and makes decisions about task offloading and resource allocation.

```mermaid
graph TD
    subgraph "Multi-Agent System"
        a1["Edge Agent 1"]
        a2["Edge Agent 2"]
        aN["Edge Agent N"]
    end
    
    subgraph "Environment"
        vehicleList["vehicleList"]
        edgeList["edgeList"]
        taskList["taskList"]
        timeSlots["timeSlots"]
    end
    
    a1 -- "Offloading Decisions" --> edgeList
    a2 -- "Offloading Decisions" --> edgeList
    aN -- "Offloading Decisions" --> edgeList
    
    vehicleList -- "Tasks" --> taskList
    taskList -- "Observations" --> a1
    taskList -- "Observations" --> a2
    taskList -- "Observations" --> aN
    
    edgeList -- "Resource Allocation" --> taskList
    taskList -- "Rewards" --> a1
    taskList -- "Rewards" --> a2
    taskList -- "Rewards" --> aN
    
    timeSlots -- "Progress Simulation" --> vehicleList
    timeSlots -- "Progress Simulation" --> taskList
```

Each agent receives observations about:
- Local task queue information
- Channel conditions
- Vehicle locations
- Available resources

And makes decisions about:
- Which tasks to accept
- How to allocate computational resources
- How to allocate transmit power

The multi-agent algorithms enable coordination between edge servers to optimize the overall system performance.

Sources: [Experiment/run_mad4pg.py:66-73]()

## Summary

Multi-agent algorithms in this system enable coordinated decision-making across multiple edge servers in vehicular networks. MAD4PG and MADDPG implement different approaches to this coordination, with MAD4PG adding distributional critics for improved performance.

These algorithms use a centralized training with decentralized execution paradigm:
- Each agent has its own actor for selecting actions independently
- Critics have access to global information during training
- Experiences are shared in a common replay buffer

This approach allows for efficient learning and execution in the complex, dynamic environment of vehicular edge computing networks.

For detailed implementations of specific multi-agent algorithms, see [MAD4PG](#3.1.1) and [MADDPG](#3.1.2).

Sources: [Agents/MAD4PG/agent.py:15-19](), [Experiment/run_mad4pg.py:73-92]()

---

# Page: MAD4PG

# MAD4PG

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Agents/MAD4PG/__init__.py](Agents/MAD4PG/__init__.py)
- [Agents/MAD4PG/actors.py](Agents/MAD4PG/actors.py)
- [Agents/MAD4PG/actors_test.py](Agents/MAD4PG/actors_test.py)
- [Agents/MAD4PG/agent.py](Agents/MAD4PG/agent.py)
- [Agents/MAD4PG/learning.py](Agents/MAD4PG/learning.py)
- [Agents/MAD4PG/networks.py](Agents/MAD4PG/networks.py)
- [Experiment/process_trajectories.py](Experiment/process_trajectories.py)

</details>



## Purpose and Overview

This document details the Multi-Agent Distributed Deep Deterministic Policy Gradient (MAD4PG) algorithm implementation used in the vehicular edge computing simulation environment. MAD4PG extends the D4PG algorithm to the multi-agent setting, enabling multiple edge servers to learn cooperative offloading and resource allocation policies. For information about single-agent algorithms, see [D4PG](#3.2.1) and [DDPG](#3.2.2).

Sources: [Agents/MAD4PG/agent.py:15-16](), [Agents/MAD4PG/learning.py:15-16]()

## Architecture Overview

MAD4PG adopts an actor-critic reinforcement learning architecture where each agent (edge server) maintains its own actor and critic networks. The algorithm enhances the traditional DDPG approach with distributional value functions and multi-agent coordination mechanisms.

```mermaid
flowchart TD
    subgraph "MAD4PG Architecture"
        env["vehicularNetworkEnv"]
        
        subgraph "Agent 1"
            actor1["policy_network[0]"]
            critic1["critic_network[0]"]
            obs1["observation_network[0]"]
        end
        
        subgraph "Agent 2"
            actor2["policy_network[1]"]
            critic2["critic_network[1]"]
            obs2["observation_network[1]"]
        end
        
        subgraph "Agent n"
            actorN["policy_network[n-1]"]
            criticN["critic_network[n-1]"]
            obsN["observation_network[n-1]"]
        end
        
        replay["Replay Buffer"]
    end
    
    env -->|"observations"| obs1
    env -->|"observations"| obs2
    env -->|"observations"| obsN
    
    obs1 --> actor1
    obs2 --> actor2
    obsN --> actorN
    
    actor1 -->|"actions"| env
    actor2 -->|"actions"| env
    actorN -->|"actions"| env
    
    env -->|"transitions"| replay
    
    replay -->|"samples"| critic1
    replay -->|"samples"| critic2
    replay -->|"samples"| criticN
    
    critic1 -->|"gradients"| actor1
    critic2 -->|"gradients"| actor2
    criticN -->|"gradients"| actorN
```

Sources: [Agents/MAD4PG/agent.py:262-325](), [Agents/MAD4PG/learning.py:37-62]()

## Key Components

### D4PGNetworks

The `D4PGNetworks` dataclass encapsulates the three main network components for each agent:

1. **Policy Network**: Maps observations to actions
2. **Critic Network**: Estimates action-values using categorical distributions
3. **Observation Network**: Preprocesses observations before they are fed to the policy and critic

```mermaid
classDiagram
    class D4PGNetworks {
        policy_network: snt.Module
        critic_network: snt.Module
        observation_network: snt.Module
        init(environment_spec)
        make_policy(environment_spec, sigma)
    }
    
    class PolicyNetwork {
        <<LayerNormMLP>>
        - activation layers
        - TanhToSpec
    }
    
    class CriticNetwork {
        <<Sequential>>
        - CriticMultiplexer
        - LayerNormMLP
        - DiscreteValuedHead
    }
    
    class ObservationNetwork {
        <<batch_concat>>
    }
    
    D4PGNetworks --> PolicyNetwork
    D4PGNetworks --> CriticNetwork
    D4PGNetworks --> ObservationNetwork
```

Sources: [Agents/MAD4PG/agent.py:64-122](), [Agents/MAD4PG/networks.py:28-70]()

### FeedForwardActor

The `FeedForwardActor` implements the action selection logic for MAD4PG. It:

1. Handles non-batched observations and outputs non-batched actions
2. Coordinates multiple policy networks (one per agent)
3. Adds experiences to the replay buffer via an adder
4. Updates policy networks using variables from the learner

Sources: [Agents/MAD4PG/actors.py:35-106]()

### D4PGLearner

The `D4PGLearner` class is responsible for updating the networks using sampled transitions from the replay buffer. Key functions include:

1. Processing batch transitions for critic and policy updates
2. Computing actions for next states using target policy networks
3. Calculating distributional value targets for critic learning
4. Computing policy gradients based on critic evaluations
5. Periodically updating target networks

The learner handles training for all agents simultaneously in a coordinated manner.

Sources: [Agents/MAD4PG/learning.py:37-361]()

## Implementation Details

### Network Initialization

MAD4PG initializes separate networks for each agent, with both online and target versions:

```mermaid
sequenceDiagram
    participant Agent as D4PG
    participant Builder as D4PGBuilder
    participant Networks as D4PGNetworks
    
    Agent->>Networks: Create online_networks[0..n-1]
    Agent->>Networks: Create target_networks[0..n-1] (deep copy)
    Agent->>Networks: Initialize with environment_spec
    Agent->>Builder: make_replay_tables()
    Agent->>Builder: make_actor(policy_networks)
    Agent->>Builder: make_dataset_iterator()
    Agent->>Builder: make_learner(online_networks, target_networks)
```

The default network architecture includes:
- Policy networks: 3 layers of 256 units with layer normalization
- Critic networks: 2 layers of 512 units and 1 layer of 256 units with a categorical value head
- Observation networks: Simple batch concatenation

Sources: [Agents/MAD4PG/agent.py:272-373](), [Agents/MAD4PG/networks.py:29-69]()

### Learning Process

The MAD4PG learning process follows these steps for each batch of transitions:

1. For each agent:
   - Process observations through the observation network
   - Compute next state actions using target policy networks
   - Calculate distributional value targets using target critic networks
   - Compute critic loss based on current and target value distributions
   - Compute policy loss based on critic evaluation of policy actions
   - Update critic and policy networks using their respective optimizers

2. Periodically update target networks by copying parameters from online networks

```mermaid
flowchart TD
    subgraph "MAD4PG Learning Process"
        sample["Sample Batch from Replay Buffer"]
        
        subgraph "For Each Agent i"
            process_obs["Process observations with observation_network[i]"]
            compute_target["Compute target Q-values using target_networks[i]"]
            compute_current["Compute current Q-values using online_networks[i]"]
            
            critic_loss["Compute distributional critic loss"]
            policy_loss["Compute policy loss"]
            
            update_critic["Update critic network"]
            update_policy["Update policy network"]
        end
        
        update_targets["Periodically update target networks"]
    end
    
    sample --> process_obs
    process_obs --> compute_target
    process_obs --> compute_current
    compute_target --> critic_loss
    compute_current --> critic_loss
    critic_loss --> update_critic
    
    process_obs --> policy_loss
    policy_loss --> update_policy
    
    update_critic --> update_targets
    update_policy --> update_targets
```

Sources: [Agents/MAD4PG/learning.py:179-318]()

### Action Selection

When selecting actions, the `FeedForwardActor` processes observations through each agent's policy network and combines the outputs into a joint action:

```
1. For each agent i:
   - Extract agent's observation
   - Add batch dimension
   - Pass through policy_network[i]
   - Sample action if stochastic policy
   
2. Reshape and combine all agent actions
```

Sources: [Agents/MAD4PG/actors.py:71-93]()

## Configuration Options

MAD4PG can be configured with various hyperparameters through the `D4PGConfig` dataclass:

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| accelerator | Hardware accelerator type (TPU/GPU/CPU) | Automatically selected |
| discount | Reward discount factor | 0.99 |
| batch_size | Batch size for updates | 256 |
| target_update_period | Steps before target network update | 100 |
| policy_optimizer | Optimizer for policy networks | Adam(1e-4) |
| critic_optimizer | Optimizer for critic networks | Adam(1e-4) |
| min_replay_size | Minimum replay buffer size before learning | 1000 |
| max_replay_size | Maximum replay buffer size | 1000000 |
| n_step | N-step returns for learning | 5 |
| sigma | Exploration noise standard deviation | 0.3 |
| clipping | Whether to clip gradients | True |

Sources: [Agents/MAD4PG/agent.py:43-62](), [Agents/MAD4PG/agent.py:333-354]()

## Integration with Environment

The MAD4PG agent interacts with the [vehicularNetworkEnv](#2.1) through the [EnvironmentLoop](#4.2), observing the environment state, selecting actions, and receiving rewards.

```mermaid
sequenceDiagram
    participant Environment as vehicularNetworkEnv
    participant Actor as FeedForwardActor
    participant Adder as NStepTransitionAdder
    participant ReplayBuffer as ReverbReplayBuffer
    participant Learner as D4PGLearner
    
    Environment->>Actor: timestep (observations)
    Actor->>Actor: select_action(observations)
    Actor->>Environment: actions
    Environment->>Actor: next_timestep (reward, observations)
    Actor->>Adder: observe(actions, next_timestep)
    Adder->>ReplayBuffer: add(transition)
    
    loop Learning
        ReplayBuffer->>Learner: sample batch
        Learner->>Learner: update networks
        Learner->>Actor: update policy variables
    end
```

Sources: [Agents/MAD4PG/agent.py:411-415](), [Agents/MAD4PG/actors.py:88-105]()

## Key Advantages

1. **Multi-Agent Coordination**: Enables multiple agents (edge servers) to collaborate for task offloading and resource allocation.

2. **Distributional Critics**: Uses categorical value distributions instead of point estimates, capturing uncertainty and improving stability.

3. **Scalable Architecture**: Network design scales to arbitrary numbers of agents.

4. **Target Networks**: Employs separate target networks for stable Q-learning.

5. **N-step Returns**: Uses multi-step returns for faster value propagation.

Sources: [Agents/MAD4PG/learning.py:232-237](), [Agents/MAD4PG/agent.py:184-188]()

---

# Page: MADDPG

# MADDPG

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Agents/MAD5PG/__init__.py](Agents/MAD5PG/__init__.py)
- [Agents/MAD5PG/actors.py](Agents/MAD5PG/actors.py)
- [Agents/MAD5PG/gradient.py](Agents/MAD5PG/gradient.py)
- [Agents/MADRL/__init__.py](Agents/MADRL/__init__.py)
- [Agents/MADRL/actors.py](Agents/MADRL/actors.py)
- [Experiment/experiment.py](Experiment/experiment.py)

</details>



Multi-Agent Deep Deterministic Policy Gradient (MADDPG) is a multi-agent reinforcement learning algorithm implemented in this repository for joint task offloading and resource optimization in NOMA-based vehicular edge computing networks. MADDPG extends the single-agent DDPG algorithm (for information about DDPG, see [DDPG](#3.2.2)) to multi-agent settings through a centralized training with decentralized execution paradigm.

## Overview

MADDPG is specifically designed to handle the coordination challenges in environments with multiple agents. In the context of vehicular networks, each edge server acts as an independent agent making decisions about task scheduling and resource allocation, while considering the actions of other edge servers.

The key benefits of MADDPG in vehicular edge computing networks include:

- Ability to learn cooperative behavior among edge servers
- Handling continuous action spaces for precise resource allocation
- Maintaining decentralized execution during deployment
- Managing partial observability in dynamic vehicular networks

## Architecture

MADDPG employs a specialized architecture to handle multi-agent learning challenges:

```mermaid
graph TD
    subgraph "MADDPG System"
        subgraph "Agent Components"
            PNs["Policy Networks (Actors)"]
            QNs["Q-Networks (Critics)"]
            TPNs["Target Policy Networks"]
            TQNs["Target Q-Networks"]
        end
        
        subgraph "Training Infrastructure"
            RB["Replay Buffer"]
            L["Learner"]
        end
        
        subgraph "Execution"
            A["FeedForwardActor"]
        end
    end
    
    PNs -->|"Provides policies for"| A
    QNs -->|"Updates"| PNs
    RB -->|"Provides experiences to"| L
    L -->|"Updates"| QNs
    L -->|"Updates"| PNs
    QNs -->|"Soft updates"| TQNs
    PNs -->|"Soft updates"| TPNs
```

Sources: [Agents/MADRL/actors.py](), [Experiment/experiment.py]()

### Key Components

1. **Policy Networks (Actors)**: Each edge server has its own policy network that maps observations to actions.
2. **Q-Networks (Critics)**: Each agent has a critic network that evaluates the quality of actions taken by all agents.
3. **Target Networks**: Separate networks used for stability during training.
4. **Replay Buffer**: Stores experiences for batch training.
5. **FeedForwardActor**: Implements the execution logic for the policy networks.

## Implementation Details

The MADDPG implementation in this codebase centers around several key files:

### Actor Implementation

The core of the execution logic is the `FeedForwardActor` class in the MADRL module:

```mermaid
classDiagram
    class FeedForwardActor {
        +__init__(policy_networks, edge_number, edge_action_size, adder, variable_client)
        +_policy(observations) : types.NestedTensor
        +select_action(observation) : types.NestedArray
        +observe_first(timestep)
        +observe(action, next_timestep)
        +update(wait)
    }
```

The actor processes observations from each edge server and selects actions based on the policy networks. Each edge server has its own policy network, allowing for decentralized execution.

Sources: [Agents/MADRL/actors.py:18-98]()

### Execution Flow

The execution flow during training follows this pattern:

```mermaid
sequenceDiagram
    participant Experiment as experiment.py
    participant MADDPGRunner as run_maddpg.py
    participant Environment as vehicularNetworkEnv
    participant Actor as FeedForwardActor
    participant Learner as MADDPGLearner
    
    Experiment->>MADDPGRunner: Call main()
    MADDPGRunner->>Environment: Create environment
    MADDPGRunner->>Actor: Initialize actors with policy networks
    MADDPGRunner->>Learner: Initialize learner
    
    loop For each episode
        Environment->>Actor: Provide observations
        Actor->>Actor: Process observations for each edge
        Actor->>Environment: Return actions
        Environment->>Environment: Compute rewards & next states
        Environment->>Actor: Provide rewards & next observations
        Actor->>Learner: Store experiences in replay buffer
        
        loop Update step
            Learner->>Learner: Sample batch from replay buffer
            Learner->>Learner: Update critics using TD learning
            Learner->>Learner: Update actors using policy gradient
            Learner->>Learner: Update target networks
        end
    end
```

Sources: [Experiment/experiment.py:20-27]()

## Technical Implementation

### Actor's Policy Execution

The `_policy` method in `FeedForwardActor` handles the conversion of observations to actions:

1. Processes each edge server's observation independently
2. Adds batch dimension to each observation
3. Passes the observation through the appropriate policy network
4. Samples actions from the policy (or takes deterministic output if not a distribution)
5. Reshapes and returns the combined actions

Sources: [Agents/MADRL/actors.py:55-79]()

### Multi-Agent Coordination

MADDPG achieves coordination between agents through:

1. **Centralized Training**: During training, critics have access to observations and actions of all agents
2. **Decentralized Execution**: During execution, actors only use their own observations
3. **Shared Experience**: Experiences from all agents are stored in a shared replay buffer

## Usage

To use MADDPG in this codebase:

1. Uncomment line 23 in `Experiment/experiment.py` to select MADDPG as the algorithm
2. Run the experiment script which will call the MADDPG implementation
3. The algorithm will train edge servers to optimize task offloading and resource allocation

```python
# From experiment.py
# app.run(run_ddpg.main)
# app.run(run_d4pg.main)
app.run(run_maddpg.main)  # This line should be uncommented to use MADDPG
# app.run(run_mad4pg.main)
# app.run(run_optres_local.main)
# app.run(run_optres_edge.main)
# app.run(run_ra.main)
```

Sources: [Experiment/experiment.py:20-27]()

## Comparison with Other Algorithms

| Algorithm | Type | Key Characteristics | Best Use Case |
|-----------|------|---------------------|--------------|
| MADDPG | Multi-Agent | Centralized training with decentralized execution | Cooperative multi-agent settings with continuous actions |
| MAD4PG | Multi-Agent | Distributional critics for better uncertainty modeling | Complex environments with high variance in rewards |
| DDPG | Single-Agent | Original deterministic policy gradient algorithm | Single controller scenarios |
| D4PG | Single-Agent | Distributional critic with n-step returns | Improved single-agent performance |
| OptRes | Baseline | Optimization-based resource allocation | Benchmark comparison |
| RA | Baseline | Reinforcement aggregation | Simple coordination scenarios |

## Integration with Environment

The MADDPG algorithm integrates with the vehicular network environment as follows:

```mermaid
graph TD
    subgraph "MADDPG Components"
        actors["Edge Server Actors"]
        critics["Edge Server Critics"]
    end
    
    subgraph "Environment"
        env["vehicularNetworkEnv"]
        vehicles["Vehicle List"]
        tasks["Task List"]
        edges["Edge List"]
    end
    
    subgraph "Loop"
        eLoop["EnvironmentLoop"]
    end
    
    env -->|"Edge & Vehicle States"| actors
    actors -->|"Task Offloading & Resource Allocation"| env
    env -->|"Returns Rewards"| critics
    critics -->|"Update Policy"| actors
    
    vehicles -->|"Provide Mobility Data"| env
    tasks -->|"Provide Computation Requirements"| env
    edges -->|"Provide Resource Constraints"| env
    
    eLoop -->|"Orchestrates"| env
    eLoop -->|"Controls"| actors
```

Sources: [Experiment/experiment.py](), [Agents/MADRL/actors.py]()

## Technical Considerations

When using MADDPG in this vehicular network environment, consider the following:

1. **Observation Space**: Each edge server observes local information about nearby vehicles and tasks
2. **Action Space**: Actions include task offloading decisions and resource allocation
3. **Reward Function**: The reward is calculated based on task completion time, energy consumption, and resource utilization
4. **Scalability**: Performance may degrade with a large number of edge servers due to the complexity of the joint action space

MADDPG provides a balanced approach for multi-agent coordination in vehicular edge computing networks, offering advantages over both centralized and fully decentralized algorithms.

---

# Page: Single-Agent Algorithms

# Single-Agent Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Agents/DDPG/agent.py](Agents/DDPG/agent.py)
- [Experiment/run_d4pg.py](Experiment/run_d4pg.py)
- [Experiment/run_ddpg.py](Experiment/run_ddpg.py)
- [Experiment/run_mpo.py](Experiment/run_mpo.py)

</details>



## Overview

This document provides a detailed description of the single-agent reinforcement learning algorithms implemented in the Game-Theoretic Deep Reinforcement Learning framework. These algorithms are designed to optimize task offloading and resource allocation decisions in vehicular edge computing networks.

For multi-agent reinforcement learning approaches, see [Multi-Agent Algorithms](#3.1).

The single-agent algorithms covered in this document include:
- Deep Deterministic Policy Gradient (DDPG)
- Distributed Distributional Deep Deterministic Policy Gradient (D4PG)
- Maximum a Posteriori Policy Optimization (MPO)

Sources: [Experiment/run_ddpg.py](), [Experiment/run_d4pg.py](), [Experiment/run_mpo.py]()

## Common Architecture

The single-agent algorithms in this codebase share a common architectural pattern despite their algorithmic differences. Each algorithm follows an actor-critic approach with components designed for continuous action spaces.

### Architecture Diagram

```mermaid
graph TD
    subgraph "Single-Agent Architecture"
        observation["Observation"]
        action["Action"]
        
        subgraph "Agent Components"
            actor["Actor Network"]
            critic["Critic Network"]
            target_actor["Target Actor Network"]
            target_critic["Target Critic Network"]
            replay["Replay Buffer"]
            learner["Learner"]
        end
        
        observation --> actor
        actor --> action
        observation --> critic
        action --> critic
        
        replay --> learner
        learner --> actor
        learner --> critic
        learner -.-> target_actor
        learner -.-> target_critic
    end
    
    subgraph "Environment"
        env["vehicularNetworkEnv"]
    end
    
    subgraph "Execution"
        loop["EnvironmentLoop"]
    end
    
    env --> observation
    action --> env
    env --> loop
    actor --> loop
```

Sources: [Agents/DDPG/agent.py:37-174](), [Experiment/run_ddpg.py:52-59]()

### Common Components

All single-agent implementations have the following fundamental components:

| Component | Purpose |
|-----------|---------|
| Actor Network | Policy network that selects actions based on observations |
| Critic Network | Value network that evaluates state-action pairs |
| Target Networks | Slowly updated copies of actor and critic for training stability |
| Replay Buffer | Storage of experience transitions for off-policy learning |
| Learner | Component that updates networks based on sampled experience |

Sources: [Agents/DDPG/agent.py:38-44]()

## Deep Deterministic Policy Gradient (DDPG)

DDPG is an actor-critic algorithm designed for continuous action spaces. It combines ideas from DQN (experience replay, target networks) with deterministic policy gradients.

### Implementation Overview

```mermaid
classDiagram
    class DDPG {
        +__init__(environment_spec, policy_network, critic_network, observation_network, ...)
        +server
        +actor
        +learner
    }
    
    class DDPGLearner {
        +update()
        +policy_network
        +critic_network
        +target_policy_network
        +target_critic_network
    }
    
    class FeedForwardActor {
        +select_action(observation)
        +observe(action, next_observation)
    }
    
    DDPG --> DDPGLearner: creates
    DDPG --> FeedForwardActor: creates
    DDPGLearner --> "policy_network": updates
    DDPGLearner --> "critic_network": updates
    FeedForwardActor --> "behavior_network": uses
```

Sources: [Agents/DDPG/agent.py:37-174](), [Agents/DDPG/agent.py:152-168]()

### Key Components

1. **Policy Network**: Deterministic policy that maps observations to actions
2. **Critic Network**: Evaluates Q-values for state-action pairs
3. **Observation Network**: Pre-processes observations before feeding into policy/critic
4. **Exploration Noise**: Adds Gaussian noise to actions for exploration
5. **Replay Buffer**: Stores transitions for off-policy learning
6. **Target Networks**: Slowly-updated copies of the policy and critic networks

Sources: [Agents/DDPG/agent.py:45-89]()

### Network Architecture

DDPG uses the following network architecture by default:

```mermaid
graph TD
    subgraph "Policy Network"
        obs_p["Observation"] --> layer_norm_mlp_p["LayerNormMLP\n(256, 256, 256)"]
        layer_norm_mlp_p --> near_zero_init["NearZeroInitializedLinear"]
        near_zero_init --> tanh_to_spec["TanhToSpec"]
        tanh_to_spec --> action["Action"]
    end
    
    subgraph "Critic Network"
        obs_c["Observation"] --> critic_multiplexer["CriticMultiplexer"]
        act_c["Action"] --> critic_multiplexer
        critic_multiplexer --> layer_norm_mlp_c["LayerNormMLP\n(512, 512, 256)"]
        layer_norm_mlp_c --> discrete_valued_head["DiscreteValuedHead"]
        discrete_valued_head --> q_value["Q-Value"]
    end
```

Sources: [Agents/DDPG/agent.py:178-207]()

### Usage Example

To create and run a DDPG agent:

```python
# Create networks
observation_network, policy_network, critic_network = make_default_networks(spec.actions)

# Initialize agent
agent = DDPG(
    environment_spec=spec,
    policy_network=policy_network,
    critic_network=critic_network,
    observation_network=observation_network,
)

# Run training loop
loop = EnvironmentLoop(environment, agent)
loop.run(5000)  # Number of episodes
```

Sources: [Experiment/run_ddpg.py:50-60]()

## Distributed Distributional Deep Deterministic Policy Gradient (D4PG)

D4PG extends DDPG with distributional value functions, which model the full distribution of Q-values rather than just the mean.

### Key Differences from DDPG

1. **Distributional Critic**: Models the distribution of returns, not just the expected value
2. **N-step Returns**: Uses multi-step returns for more efficient learning
3. **Prioritized Experience Replay**: Samples important transitions more frequently
4. **Multiple Distributed Actors**: Can use multiple actors to gather experience in parallel

Sources: [Experiment/run_d4pg.py:49-62]()

### Implementation Overview

D4PG follows the same general architecture as DDPG but with the following additional parameters:

```mermaid
graph TD
    subgraph "D4PG-Specific Components"
        distributional_critic["Distributional Critic"]
        n_step["N-step Returns"]
        prefetch["Prefetch Buffer"]
    end
    
    subgraph "Configuration Parameters"
        batch_size["batch_size: 256"]
        prefetch_size["prefetch_size: 4"]
        min_replay["min_replay_size: 1000"]
        max_replay["max_replay_size: 1000000"]
        samples_per_insert["samples_per_insert: 8.0"]
        n_step_value["n_step: 1"]
        sigma["sigma: 0.3"]
        discount["discount: 0.996"]
        target_update["target_update_period: 100"]
    end
    
    distributional_critic --> batch_size
    n_step --> n_step_value
    prefetch --> prefetch_size
```

Sources: [Experiment/run_d4pg.py:49-62]()

### Usage Example

To create and run a D4PG agent:

```python
# Create networks
networks = make_default_networks(spec.actions)

# Initialize agent
agent = D4PG(
    environment_file=environment_file_name,
    environment_spec=spec,
    networks=networks,
    batch_size=256,
    prefetch_size=4,
    min_replay_size=1000,
    max_replay_size=1000000,
    samples_per_insert=8.0,
    n_step=1,
    sigma=0.3,
    discount=0.996,
    target_update_period=100,
)

# Run training loop
loop = EnvironmentLoop(environment, agent)
loop.run(4100)  # Number of episodes
```

Sources: [Experiment/run_d4pg.py:47-65]()

## Maximum a Posteriori Policy Optimization (MPO)

MPO is a policy optimization algorithm that combines the sample efficiency of off-policy learning with the stability of trust-region methods, achieving state-of-the-art performance on continuous control tasks.

### Network Architecture

MPO uses a different network architecture than DDPG/D4PG:

```mermaid
graph TD
    subgraph "Policy Network"
        obs_p["Observation"] --> layer_norm_mlp_p["LayerNormMLP\n(128, 128)"]
        layer_norm_mlp_p --> mvn_diag_head["MultivariateNormalDiagHead"]
        mvn_diag_head --> action_dist["Action Distribution"]
    end
    
    subgraph "Critic Network"
        obs_c["Observation"] --> critic_multiplexer["CriticMultiplexer"]
        act_c["Action"] --> critic_multiplexer
        critic_multiplexer --> layer_norm_mlp_c["LayerNormMLP\n(256, 256, 1)"]
        layer_norm_mlp_c --> q_value["Q-Value"]
    end
```

Sources: [Experiment/run_mpo.py:13-29]()

### Key Differences

Unlike DDPG and D4PG which use deterministic policies, MPO:

1. **Uses Stochastic Policy**: Outputs a probability distribution over actions (multivariate normal)
2. **Employs Trust Region Updates**: Constrains policy updates to stay within a trust region
3. **Two-Step Optimization**: First fits a non-parametric policy, then projects it onto the parametric policy

Sources: [Experiment/run_mpo.py:23-28]()

### Usage Example

To create and run an MPO agent:

```python
# Create networks
agent_networks = make_networks(env_spec.actions)

# Initialize agent
agent = MPO(
    environment_spec=env_spec,
    policy_network=agent_networks['policy'],
    critic_network=agent_networks['critic'],
)

# Run training loop
train_loop = EnvironmentLoop(environment, agent, label='train_loop')
train_loop.run(num_episodes=5000)
```

Sources: [Experiment/run_mpo.py:42-53]()

## Integration with Environment Loop

All single-agent algorithms interact with the environment through the `EnvironmentLoop` class, which handles the agent-environment interaction cycle.

```mermaid
sequenceDiagram
    participant E as Environment
    participant A as Agent
    participant L as EnvironmentLoop
    
    L->>E: reset()
    E-->>L: initial_observation
    
    loop For each step in episode
        L->>A: select_action(observation)
        A-->>L: action
        L->>E: step(action)
        E-->>L: next_observation, reward, done
        L->>A: observe(action, next_observation, reward)
        
        alt should_update
            A->>A: update()
        end
        
        alt done
            L->>E: reset()
            E-->>L: initial_observation
        end
    end
```

Sources: [Experiment/run_ddpg.py:59-60](), [Experiment/run_d4pg.py:64-65](), [Experiment/run_mpo.py:52-53]()

## Summary

The single-agent algorithms in this codebase provide a foundation for reinforcement learning in the vehicular edge computing domain. Each algorithm has its specific strengths:

- **DDPG**: Simple, stable algorithm for continuous control tasks
- **D4PG**: Enhanced performance through distributional learning and n-step returns
- **MPO**: Improved sample efficiency and stability through trust region optimization

These algorithms can be used as alternatives to the multi-agent approaches described in [Multi-Agent Algorithms](#3.1), particularly for simpler problem formulations or as baselines for comparison.

Sources: [Agents/DDPG/agent.py](), [Experiment/run_d4pg.py](), [Experiment/run_mpo.py]()

---

# Page: D4PG

# D4PG

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Agents/MAD4PG/agent.py](Agents/MAD4PG/agent.py)
- [Experiment/run_d4pg.py](Experiment/run_d4pg.py)

</details>



## Introduction

The Distributed Distributional Deep Deterministic Policy Gradient (D4PG) algorithm is a single-agent reinforcement learning algorithm implemented in this repository for task offloading and resource allocation optimization in NOMA-based vehicular edge computing networks. D4PG extends the DDPG algorithm with distributional value functions and other enhancements to improve learning efficiency and stability. For information about multi-agent variants, see [MAD4PG](#3.1.1).

## Algorithm Overview

D4PG is an actor-critic algorithm that extends DDPG with several key improvements:

1. **Distributional Critics**: Instead of estimating a single Q-value, it models a distribution over Q-values
2. **N-step Returns**: Uses multi-step returns for improved credit assignment
3. **Multiple Distributed Parallel Actors**: Employs parallel data collection for improved sample efficiency
4. **Prioritized Experience Replay**: Prioritizes important transitions for more efficient learning

```mermaid
flowchart TD
    subgraph "D4PG Architecture"
        actor["Actor Network"]
        critic["Critic Network (Distributional)"]
        observation["Observation Network"]
        target_actor["Target Actor Network"]
        target_critic["Target Critic Network"]
        replay["Replay Buffer"]
        env["Environment"]
    end

    env -->|"observations"| observation
    observation -->|"processed observations"| actor
    actor -->|"actions"| env
    env -->|"rewards, next observations"| replay
    replay -->|"batches"| critic
    replay -->|"batches"| target_critic
    actor --> critic
    target_actor --> target_critic

    subgraph "Periodic Updates"
        critic -->|"soft update"| target_critic
        actor -->|"soft update"| target_actor
    end
```

Sources: [Agents/MAD4PG/agent.py:15-262]()

## Implementation Components

The D4PG implementation consists of several key components:

### D4PGConfig

Configuration dataclass that specifies hyperparameters for the D4PG agent:

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `discount` | Discount factor for future rewards | 0.99 |
| `batch_size` | Number of samples per training batch | 256 |
| `target_update_period` | Steps between target network updates | 100 |
| `n_step` | Number of steps for n-step returns | 5 |
| `sigma` | Standard deviation for exploration noise | 0.3 |
| `min_replay_size` | Minimum transitions before learning starts | 1000 |
| `max_replay_size` | Maximum replay buffer capacity | 1000000 |

Sources: [Agents/MAD4PG/agent.py:43-62]()

### D4PGNetworks

Structure containing the three key neural networks used by D4PG:

```mermaid
classDiagram
    class D4PGNetworks {
        policy_network: snt.Module
        critic_network: snt.Module
        observation_network: snt.Module
        init(environment_spec)
        make_policy(environment_spec, sigma)
    }

    class policy_network {
        "Maps observations to actions"
    }

    class critic_network {
        "Evaluates (observation, action) pairs"
    }

    class observation_network {
        "Processes raw observations"
    }

    D4PGNetworks *-- policy_network
    D4PGNetworks *-- critic_network
    D4PGNetworks *-- observation_network
```

Sources: [Agents/MAD4PG/agent.py:64-122]()

### D4PGBuilder

Component factory that creates and connects the individual parts of the D4PG agent:
- Creates replay tables for storing transitions
- Creates dataset iterators for sampling training data
- Builds actors for interacting with the environment
- Builds learners for updating network parameters

Sources: [Agents/MAD4PG/agent.py:125-259]()

### D4PG Agent

The main agent class that orchestrates all components:

```mermaid
flowchart TD
    subgraph "D4PG Agent"
        builder["D4PGBuilder"]
        agent["D4PG Agent"]
        replay["Replay Server/Client"]
        actor["Actor"]
        learner["Learner"]
        networks["D4PGNetworks"]
    end

    agent -->|"initializes"| builder
    builder -->|"creates"| replay
    builder -->|"creates"| actor
    builder -->|"creates"| learner
    
    networks -->|"used by"| actor
    networks -->|"used by"| learner
    
    replay -->|"provides data to"| learner
    actor -->|"adds data to"| replay
```

Sources: [Agents/MAD4PG/agent.py:262-419]()

## Usage Example

The D4PG agent is instantiated and run as follows:

```python
# Create environment specification
spec = make_environment_spec(environment)

# Create actor and critic networks
networks = make_default_networks(spec.actions)

# Create D4PG agent
agent = D4PG(
    environment_spec=spec,
    networks=networks,
    batch_size=256,
    prefetch_size=4,
    min_replay_size=1000,
    max_replay_size=1000000,
    samples_per_insert=8.0,
    n_step=1,
    sigma=0.3,
    discount=0.996,
    target_update_period=100,
)

# Run training loop
loop = EnvironmentLoop(environment, agent)
loop.run(4100)
```

Sources: [Experiment/run_d4pg.py:45-65]()

## Detailed Learning Process

The D4PG learning process follows these steps:

1. The actor collects experience from environment interactions
2. Transitions are stored in a replay buffer
3. The learner samples batches from the replay buffer
4. The critic is updated to minimize distributional value prediction error
5. The actor is updated to maximize the critic's estimated Q-values
6. Target networks are periodically updated to stabilize learning

```mermaid
sequenceDiagram
    participant Environment
    participant Actor
    participant ReplayBuffer
    participant Learner
    participant Networks
    participant TargetNetworks

    loop Training Loop
        Actor->>Environment: Take action
        Environment->>Actor: Receive observation, reward
        Actor->>ReplayBuffer: Add transition
        
        alt Update Condition Met
            ReplayBuffer->>Learner: Sample batch
            Learner->>Networks: Update critic (minimize TD error)
            Learner->>Networks: Update actor (maximize Q-value)
            
            alt Target Update Period
                Networks->>TargetNetworks: Soft update target networks
            end
        end
    end
```

Sources: [Agents/MAD4PG/agent.py:262-419]()

## Agent Initialization Process

When creating a D4PG agent, the following initialization steps occur:

1. Create online networks (policy, critic, observation)
2. Create target networks as copies of online networks
3. Initialize networks with environment specifications
4. Create replay tables and server for storing transitions
5. Create actor for collecting experience
6. Create dataset iterator for sampling from replay buffer
7. Create learner for updating networks
8. Initialize agent with actor, learner, and replay components

Sources: [Agents/MAD4PG/agent.py:271-419]()

## Relationship to Other Algorithms

D4PG serves as the foundation for the multi-agent variant MAD4PG and builds upon the DDPG algorithm. The key differences from DDPG include:

| Feature | DDPG | D4PG |
|---------|------|------|
| Value Function | Scalar Q-value | Distribution over Q-values |
| Returns | Single-step | N-step returns |
| Experience Collection | Single actor | Multiple distributed actors |
| Replay Mechanism | Uniform sampling | Can use prioritized replay |

Sources: [Agents/MAD4PG/agent.py:262-269]()

---

# Page: DDPG

# DDPG

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Agents/DDPG/agent.py](Agents/DDPG/agent.py)
- [Experiment/run_ddpg.py](Experiment/run_ddpg.py)
- [Experiment/run_mpo.py](Experiment/run_mpo.py)

</details>



## Purpose and Scope

This document describes the Deep Deterministic Policy Gradient (DDPG) implementation in the Game-Theoretic Deep Reinforcement Learning repository. It focuses on how DDPG is implemented as a single-agent deep reinforcement learning algorithm for optimizing task offloading and resource allocation decisions in vehicular edge computing networks. For information about multi-agent variants, see [MADDPG](#3.1.2) or [MAD4PG](#3.1.1). For the distributed version with distributional critics, see [D4PG](#3.2.1).

## Overview

DDPG is an off-policy actor-critic algorithm that combines deterministic policy gradients with deep neural networks. It's designed to handle continuous action spaces, making it suitable for the continuous resource allocation decisions in vehicular networking environments.

```mermaid
graph TD
    subgraph "DDPG Architecture"
        agent["DDPG Agent"]
        actor["Actor Network"]
        critic["Critic Network"]
        obs["Observation Network"]
        replay["Replay Buffer"]
        target_actor["Target Actor Network"]
        target_critic["Target Critic Network"]
        target_obs["Target Observation Network"]
    end

    agent -->|"contains"| actor
    agent -->|"contains"| critic
    agent -->|"contains"| obs
    agent -->|"contains"| replay
    agent -->|"contains"| target_actor
    agent -->|"contains"| target_critic
    agent -->|"contains"| target_obs

    actor -->|"produces"| action["Action"]
    action -->|"affects"| environment["vehicularNetworkEnv"]
    environment -->|"produces"| state["State/Observation"]
    state -->|"input to"| obs
    replay -->|"sampled by"| learner["DDPGLearner"]
    learner -->|"updates"| actor
    learner -->|"updates"| critic
    learner -->|"periodically updates"| target_actor
    learner -->|"periodically updates"| target_critic
    learner -->|"periodically updates"| target_obs
```

Sources: [Agents/DDPG/agent.py:37-174]()

## Key Components

### DDPG Agent Class

The `DDPG` class serves as the primary implementation, integrating several components:

```mermaid
classDiagram
    class DDPG {
        +__init__(environment_spec, policy_network, critic_network, observation_network, etc.)
        -_server: reverb.Server
    }
    class Agent {
        +actor
        +learner
        +min_observations
        +observations_per_step
    }
    class DDPGLearner {
        +policy_network
        +critic_network
        +observation_network
        +target_networks
        +optimizers
        +step()
    }
    class FeedForwardActor {
        +behavior_network
        +adder
        +select_action()
    }
    
    DDPG --|> Agent: Inherits from
    DDPG --* FeedForwardActor: Creates and contains
    DDPG --* DDPGLearner: Creates and contains
    DDPG --o "ReverbServer": Contains replay buffer
```

Sources: [Agents/DDPG/agent.py:37-174]()

### Initialization Parameters

The DDPG agent accepts numerous parameters to configure its behavior:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `environment_spec` | Description of actions, observations from environment | Required |
| `policy_network` | Online (optimized) policy network | Required |
| `critic_network` | Online critic network | Required |
| `observation_network` | Network to transform observations | `tf.identity` |
| `discount` | Discount factor for TD updates | 0.99 |
| `batch_size` | Batch size for updates | 256 |
| `prefetch_size` | Size to prefetch from replay | 4 |
| `target_update_period` | Steps before updating target networks | 100 |
| `min_replay_size` | Minimum replay size before learning | 1000 |
| `max_replay_size` | Maximum replay size | 1000000 |
| `samples_per_insert` | Samples from replay per insert | 1.0 |
| `n_step` | Steps to squash into a single transition | 1 |
| `sigma` | Standard deviation of exploration noise | 0.3 |
| `clipping` | Whether to clip gradients by global norm | True |

Sources: [Agents/DDPG/agent.py:45-88]()

## Neural Network Architecture

DDPG uses separate networks for the actor (policy) and critic:

```mermaid
graph TD
    subgraph "Default Network Creation"
        input_obs["Observation Input"]
        obs_network["Observation Network (batch_concat)"]
        
        subgraph "Policy Network"
            policy_mlp["LayerNormMLP\n(256, 256, 256)"]
            near_zero["NearZeroInitializedLinear"]
            tanh["TanhToSpec"]
        end
        
        subgraph "Critic Network"
            critic_multiplex["CriticMultiplexer"]
            critic_mlp["LayerNormMLP\n(512, 512, 256)"]
            value_head["DiscreteValuedHead"]
        end
    end
    
    input_obs --> obs_network
    obs_network --> policy_mlp
    policy_mlp --> near_zero
    near_zero --> tanh
    tanh --> action["Action Output"]
    
    obs_network --> critic_multiplex
    action --> critic_multiplex
    critic_multiplex --> critic_mlp
    critic_mlp --> value_head
    value_head --> qvalues["Q-Value Distribution"]
```

Sources: [Agents/DDPG/agent.py:178-207]()

### Network Functions

The `make_default_networks` function creates three networks:

1. **Observation Network**: A simple batch concatenation operation
2. **Policy Network**: A multi-layer perceptron (MLP) with layer normalization that outputs actions
3. **Critic Network**: A network that takes state-action pairs and outputs a distributional value estimate

The policy network uses a tanh activation to bound the outputs to the action specification range, while the critic uses a discrete-valued head to represent a distribution over Q-values.

Sources: [Agents/DDPG/agent.py:178-207]()

## Internal Workflow

### Initialization Sequence

When a DDPG agent is created, the following setup occurs:

1. Create a replay buffer using Reverb
2. Set up an N-step transition adder to insert experiences
3. Create a dataset interface to sample from replay
4. Create target networks (copies of policy, critic, and observation networks)
5. Create a behavior policy by sequentially applying:
   - Observation network
   - Policy network
   - Gaussian noise exploration
   - Action clipping
6. Initialize all network variables
7. Create actor and learner components
8. Initialize the base Agent class

Sources: [Agents/DDPG/agent.py:90-174]()

### Learning Process

The learning process in DDPG follows these steps:

```mermaid
sequenceDiagram
    participant Env as vehicularNetworkEnv
    participant Actor as FeedForwardActor
    participant Buffer as ReverbReplayBuffer
    participant Learner as DDPGLearner
    
    Note over Env,Learner: Initialization Phase
    Learner->>Learner: Initialize networks and optimizers
    
    Note over Env,Learner: Training Loop
    loop For each environment step
        Env->>Actor: Provide observation
        Actor->>Actor: Apply observation network
        Actor->>Actor: Generate action using policy network
        Actor->>Actor: Add Gaussian noise for exploration
        Actor->>Actor: Clip action to valid range
        Actor->>Env: Take action
        Env->>Actor: Return reward and next observation
        Actor->>Buffer: Add transition (state, action, reward, next_state)
        
        opt When buffer has enough samples
            Buffer->>Learner: Sample batch of transitions
            Learner->>Learner: Compute target Q-values using target networks
            Learner->>Learner: Update critic by minimizing TD error
            Learner->>Learner: Update actor by maximizing Q-value
            
            opt Every target_update_period steps
                Learner->>Learner: Update target networks with soft updates
            end
        end
    end
```

Sources: [Agents/DDPG/agent.py:151-168]()

## Usage in the System

The DDPG agent is used in the system through the `run_ddpg.py` script:

```mermaid
graph TD
    subgraph "DDPG Experiment Flow"
        load["Load Environment"]
        spec["Create Environment Spec"]
        networks["Create Networks"]
        agent["Initialize DDPG Agent"]
        loop["Create EnvironmentLoop"]
        run["Run Loop for N Episodes"]
    end
    
    load --> spec
    spec --> networks
    networks --> agent
    agent --> loop
    loop --> run
```

Sources: [Experiment/run_ddpg.py:10-61]()

The script:
1. Loads a serialized environment or creates a new one
2. Gets the environment specification
3. Creates the default networks using the action specification
4. Initializes the DDPG agent with the environment spec and networks
5. Creates an environment loop that manages the agent-environment interaction
6. Runs the loop for a specified number of episodes (typically 5000)

Sources: [Experiment/run_ddpg.py:42-60]()

## Integration with the Overall System

DDPG is one of several reinforcement learning algorithms implemented in the repository for vehicular edge computing optimization:

```mermaid
graph TD
    subgraph "Agent Layer"
        ddpg["DDPG (Single-Agent)"]
        d4pg["D4PG (Single-Agent)"]
        maddpg["MADDPG (Multi-Agent)"]
        mad4pg["MAD4PG (Multi-Agent)"]
        mpo["MPO (Single-Agent)"]
        baselines["Baseline Algorithms"]
    end
    
    subgraph "Environment Layer"
        env["vehicularNetworkEnv"]
    end
    
    subgraph "Execution Layer"
        loop["EnvironmentLoop"]
    end
    
    ddpg -->|"interacts with"| env
    d4pg -->|"interacts with"| env
    maddpg -->|"interacts with"| env
    mad4pg -->|"interacts with"| env
    mpo -->|"interacts with"| env
    baselines -->|"interact with"| env
    
    ddpg -->|"runs in"| loop
    d4pg -->|"runs in"| loop
    maddpg -->|"runs in"| loop
    mad4pg -->|"runs in"| loop
    mpo -->|"runs in"| loop
    baselines -->|"run in"| loop
```

Sources: [Experiment/run_ddpg.py:10-61](), [Experiment/run_mpo.py:34-54]()

## Advantages and Use Cases

DDPG is particularly suitable for:

1. **Continuous Action Spaces**: The vehicular network environment involves continuous resource allocation decisions.
2. **Off-Policy Learning**: Can learn from stored experiences, improving sample efficiency.
3. **Deterministic Policies**: Produces deterministic actions with exploration noise added during training.

Within the system, DDPG serves as a single-agent baseline for comparison with more complex multi-agent approaches like MADDPG and MAD4PG.

Sources: [Agents/DDPG/agent.py:37-44]()

## Summary

DDPG is implemented as a single-agent reinforcement learning algorithm in the repository, providing a solution for continuous control tasks in vehicular networking. It combines deep neural networks with deterministic policy gradients and uses techniques like experience replay and target networks to stabilize training. The implementation follows a modular design with separate components for acting and learning, integrated through an environment loop for training.

---

# Page: MPO

# MPO

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Agents/DDPG/agent.py](Agents/DDPG/agent.py)
- [Agents/DDPG/learning.py](Agents/DDPG/learning.py)
- [Agents/MPO/agent.py](Agents/MPO/agent.py)
- [Agents/MPO/learning.py](Agents/MPO/learning.py)
- [Experiment/run_ddpg.py](Experiment/run_ddpg.py)
- [Experiment/run_mpo.py](Experiment/run_mpo.py)

</details>



## Purpose and Scope

This document details the Maximum a Posteriori Policy Optimisation (MPO) agent implementation in the Game-Theoretic Deep Reinforcement Learning framework. MPO is a single-agent reinforcement learning algorithm that learns a stochastic policy for task offloading and resource allocation in vehicular edge computing networks. For multi-agent algorithms, see [Multi-Agent Algorithms](#3.1).

## Overview

MPO is an actor-critic algorithm that distinguishes itself from DDPG ([DDPG](#3.2.2)) by learning a stochastic policy rather than a deterministic one. The algorithm optimizes a policy in a two-step process: first by evaluating state-action values, then by updating the policy to match high-value actions while constraining policy changes.

```mermaid
graph TD
    subgraph "MPO Agent Architecture"
        mpoAgent["MPO Agent"]
        reverb["Reverb Server"]
        actor["FeedForwardActor"]
        learner["MPOLearner"]

        mpoAgent -->|"Creates"| reverb
        mpoAgent -->|"Creates"| actor
        mpoAgent -->|"Creates"| learner
        
        reverb -->|"Stores transitions"| replayBuffer["Replay Buffer"]
        actor -->|"Adds experiences"| replayBuffer
        replayBuffer -->|"Provides batches"| learner
    end
    
    subgraph "Networks"
        policyNet["Policy Network"]
        criticNet["Critic Network"]
        obsNet["Observation Network"]
        targetPolicyNet["Target Policy Network"]
        targetCriticNet["Target Critic Network"]
        targetObsNet["Target Observation Network"]
        
        policyNet -->|"Periodically copied to"| targetPolicyNet
        criticNet -->|"Periodically copied to"| targetCriticNet
        obsNet -->|"Periodically copied to"| targetObsNet
    end
    
    actor -->|"Uses"| policyNet
    actor -->|"Uses"| obsNet
    
    learner -->|"Updates"| policyNet
    learner -->|"Updates"| criticNet
    learner -->|"Updates"| obsNet
    learner -->|"Uses"| targetPolicyNet
    learner -->|"Uses"| targetCriticNet
    learner -->|"Uses"| targetObsNet
```

Sources: [Agents/MPO/agent.py:36-191](), [Agents/MPO/learning.py:33-145]()

## Key Components

### MPO Agent

The MPO agent consists of several key components working together:

1. **Policy Network**: Produces action distributions for a given state
2. **Critic Network**: Estimates expected returns (Q-values) for state-action pairs
3. **Observation Network**: Optional transformation of observations before feeding into networks
4. **Target Networks**: Stable copies of the above networks used for learning updates
5. **Replay Buffer**: Stores transitions for experience replay
6. **MPO Learner**: Updates networks based on sampled experiences

```mermaid
classDiagram
    class MPO {
        +__init__(environment_spec, policy_network, critic_network, ...)
        -_server: Reverb Server
        -_iterator: Dataset Iterator
    }
    
    class MPOLearner {
        +__init__(policy_network, critic_network, target_networks, ...)
        +step(): Update networks
        +_step(): TF function for learning
        +get_variables(names): Get network variables
    }
    
    class FeedForwardActor {
        +select_action(observation): Action
        +observe(timestep): Add to buffer
    }
    
    MPO --> FeedForwardActor: creates
    MPO --> MPOLearner: creates
    MPO --> "ReverbServer": creates
```

Sources: [Agents/MPO/agent.py:36-191](), [Agents/MPO/learning.py:33-145]()

### MPO Agent Initialization

The MPO agent is initialized with numerous parameters that control its behavior:

| Parameter | Type | Description |
|-----------|------|-------------|
| `environment_spec` | `specs.EnvironmentSpec` | Specification of actions, observations, etc. |
| `policy_network` | `snt.Module` | The online policy network |
| `critic_network` | `snt.Module` | The online critic network |
| `observation_network` | `types.TensorTransformation` | Optional network to transform observations |
| `discount` | `float` | Discount factor for TD updates (default: 0.99) |
| `batch_size` | `int` | Batch size for updates (default: 256) |
| `target_policy_update_period` | `int` | Steps before updating target policy network (default: 100) |
| `target_critic_update_period` | `int` | Steps before updating target critic network (default: 100) |
| `min_replay_size` | `int` | Minimum replay size before updating (default: 1000) |
| `max_replay_size` | `int` | Maximum replay size (default: 1000000) |
| `num_samples` | `int` | Number of actions to sample for Monte Carlo integration (default: 20) |

Sources: [Agents/MPO/agent.py:46-105]()

## Learning Process

The MPO learning algorithm is implemented in the `MPOLearner` class, which handles the policy and critic updates.

```mermaid
flowchart TD
    subgraph "MPOLearner Step"
        start["Start step()"]
        getData["Get batch from replay buffer"]
        processObs["Process observations through networks"]
        sampleActions["Sample actions from target policy"]
        computeQValues["Compute Q-values with target critic"]
        computeTDTarget["Compute TD target"]
        updateCritic["Update critic with TD learning"]
        computePolicyLoss["Compute policy loss with MPO objective"]
        updatePolicy["Update policy and dual variables"]
        end["End step()"]
        
        start --> getData
        getData --> processObs
        processObs --> sampleActions
        sampleActions --> computeQValues
        computeQValues --> computeTDTarget
        computeTDTarget --> updateCritic
        updateCritic --> computePolicyLoss
        computePolicyLoss --> updatePolicy
        updatePolicy --> end
    end
```

Sources: [Agents/MPO/learning.py:146-264]()

### Learning Update Details

The learning process involves several key steps:

1. **Target Network Updates**: Periodically copy online networks to target networks
2. **TD Learning**: Update critic to minimize TD error between current Q-values and bootstrapped targets
3. **Policy Optimization**: Update policy to maximize Q-values while constraining policy changes
4. **Dual Variable Updates**: Update dual variables for the KL constraints in the MPO algorithm

The core of the learning algorithm is the `_step()` method in MPOLearner, which:

1. Samples a batch of transitions from the replay buffer
2. Processes observations through observation networks
3. Computes critic loss using TD learning
4. Computes policy loss using the MPO objective
5. Updates critic, policy, and dual variables using their respective optimizers

Sources: [Agents/MPO/learning.py:146-264]()

## Integration with Environment

The MPO agent is integrated with the vehicular network environment through the EnvironmentLoop:

```mermaid
sequenceDiagram
    participant Experiment as run_mpo.py
    participant Environment as vehicularNetworkEnv
    participant Agent as MPO
    participant Loop as EnvironmentLoop
    
    Experiment->>Environment: get_default_environment()
    Experiment->>Agent: Initialize with environment_spec, networks
    Experiment->>Loop: Create EnvironmentLoop(environment, agent)
    Loop->>Environment: reset()
    
    loop For specified number of episodes
        Loop->>Agent: select_action(observation)
        Agent-->>Loop: action
        Loop->>Environment: step(action)
        Environment-->>Loop: reward, next_observation
        Loop->>Agent: observe(action, next_observation)
        opt should_update
            Agent->>Agent: update()
        end
    end
```

Sources: [Experiment/run_mpo.py:1-54]()

## Usage Example

To use the MPO agent in an experiment, you need to:

1. Create an environment
2. Build the policy and critic networks
3. Initialize the MPO agent with these components
4. Create an environment loop and run it

Below is how the MPO agent is configured and used in experiments:

```python
# Create environment and get its specification
environment = get_default_environment(flatten_space=True)
env_spec = make_environment_spec(environment)

# Create networks for the agent
agent_networks = make_networks(env_spec.actions)

# Initialize the MPO agent
agent = MPO(
    environment_spec=env_spec,
    policy_network=agent_networks['policy'],
    critic_network=agent_networks['critic'],
)

# Create and run the environment loop
train_loop = EnvironmentLoop(environment, agent, label='train_loop')
train_loop.run(num_episodes=5000)
```

Sources: [Experiment/run_mpo.py:35-54]()

## MPO in System Context

The MPO agent is one of several single-agent reinforcement learning algorithms in the system. It fits into the agent layer of the overall system architecture:

```mermaid
graph TD
    subgraph "Single-Agent Algorithms"
        ddpg["DDPG"]
        d4pg["D4PG"]
        mpo["MPO"]
    end
    
    subgraph "MPO Components"
        policyNet["Policy Network\n(stochastic policy)"]
        criticNet["Critic Network\n(Q-function)"]
        mpoLearner["MPOLearner"]
        replayBuffer["Replay Buffer"]
    end
    
    subgraph "Environment Integration"
        envLoop["EnvironmentLoop"]
        vehicularNetworkEnv["vehicularNetworkEnv"]
    end
    
    mpo --> policyNet
    mpo --> criticNet
    mpo --> mpoLearner
    mpo --> replayBuffer
    
    mpo --> envLoop
    vehicularNetworkEnv --> envLoop
    
    classDef current fill:#f9f,stroke:#333,stroke-width:1px;
    class mpo current;
```

Sources: [Agents/MPO/agent.py:36-191](), [Experiment/run_mpo.py:1-54]()

## Implementation Differences from Other Agents

The MPO agent differs from other single-agent implementations like DDPG in several key ways:

| Feature | MPO | DDPG |
|---------|-----|------|
| Policy type | Stochastic | Deterministic |
| Action selection | Samples from distribution | Deterministic with noise |
| Policy update | Two-step E-M-like process | Deterministic Policy Gradient |
| Target networks | Separate update periods for policy and critic | Single update period for both |
| Policy constraint | KL divergence constraints | None |
| Behavior policy | Direct sampling from policy | Policy with added Gaussian noise |

Sources: [Agents/MPO/agent.py:36-47](), [Agents/DDPG/agent.py:37-44]()

## Internal Implementation

### Networks and Sampling

The MPO agent uses three main networks:

1. **Policy Network**: Outputs a multivariate normal distribution
2. **Critic Network**: Estimates Q-values for state-action pairs
3. **Observation Network**: Processes raw observations

For action selection, the agent creates a behavior network that:
1. Processes observations through the observation network
2. Passes the result to the policy network to get a distribution
3. Samples from this distribution via the `StochasticSamplingHead`

```python
behavior_network = snt.Sequential([
    observation_network,
    policy_network,
    networks.StochasticSamplingHead(),
])
```

Sources: [Agents/MPO/agent.py:144-148]()

### Learning Algorithm

The MPO learning algorithm uses a policy loss module that implements the MPO objective, with parameters like:
- `epsilon`: Controls the KL constraint for the E-step
- `epsilon_mean` and `epsilon_stddev`: Control the KL constraints for the mean and standard deviation in the M-step
- `init_log_temperature`, `init_log_alpha_mean`, `init_log_alpha_stddev`: Initial values for dual variables

The learning algorithm uses three optimizers:
1. **Policy Optimizer**: Updates the policy network
2. **Critic Optimizer**: Updates the critic network
3. **Dual Optimizer**: Updates the Lagrangian multipliers for the constraints

Sources: [Agents/MPO/learning.py:86-98]()

## Conclusion

The MPO agent provides a stochastic policy learning algorithm that is well-suited for environments with continuous action spaces, such as vehicular networks. By using KL divergence constraints during learning, it achieves stable policy updates while maximizing expected returns.

---

# Page: Baseline Algorithms

# Baseline Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Agents/RANDOM/actors.py](Agents/RANDOM/actors.py)
- [Experiment/experiment.py](Experiment/experiment.py)
- [Experiment/run_ra.py](Experiment/run_ra.py)

</details>



## Purpose and Scope

This page documents the baseline algorithms implemented in the Game-Theoretic Deep Reinforcement Learning repository. Baseline algorithms provide reference performance benchmarks against which the more sophisticated reinforcement learning approaches can be evaluated. This document covers three types of baseline algorithms: Optimal Resource Allocation (OptRes), Reinforcement Aggregation (RA), and Random Actor. For information about the advanced reinforcement learning algorithms, see [Multi-Agent Algorithms](#3.1) and [Single-Agent Algorithms](#3.2).

## Baseline Algorithms Overview

Baseline algorithms serve as comparative benchmarks to validate the performance improvements of more complex learning-based approaches. They typically implement simpler, more straightforward policies that still achieve reasonable performance in the vehicular network environment.

```mermaid
graph TD
    subgraph "Baseline Algorithms"
        optres["OptRes"]
        ra["RA (Reinforcement Aggregation)"]
        random["Random Actor"]
        
        subgraph "OptRes Variants"
            optresLocal["OptRes Local"]
            optresEdge["OptRes Edge"]
        end
        
        optres --> optresLocal
        optres --> optresEdge
    end
    
    subgraph "Implementation"
        actor["FeedForwardActor"]
        run_ra["run_ra.py"]
        run_optres_local["run_optres_local.py"]
        run_optres_edge["run_optres_edge.py"]
        randomActor["RandomActor class"]
    end
    
    ra --> actor
    ra --> run_ra
    optresLocal --> run_optres_local
    optresEdge --> run_optres_edge
    random --> randomActor
    
    subgraph "System Integration"
        environment["vehicularNetworkEnv"]
        loop["EnvironmentLoop"]
        experiment["experiment.py"]
    end
    
    run_ra --> loop
    run_optres_local --> loop
    run_optres_edge --> loop
    randomActor --> loop
    
    loop --> environment
    experiment --> run_ra
    experiment --> run_optres_local
    experiment --> run_optres_edge
```

Sources: [Experiment/experiment.py:14-16](), [Experiment/run_ra.py:4](), [Agents/RANDOM/actors.py:9-35]()

## Optimal Resource Allocation (OptRes)

OptRes algorithms implement optimization-based approaches to resource allocation in vehicular edge computing environments. They use convex optimization techniques to determine near-optimal resource allocation without requiring the training time of reinforcement learning approaches.

### OptRes Variants

The system implements two variants of the OptRes algorithm:

1. **OptRes Local**: Focuses on optimizing resource allocation from a local vehicle's perspective
2. **OptRes Edge**: Optimizes resource allocation from the edge server's perspective

These variants provide different optimization perspectives and serve as important baselines for evaluating multi-agent reinforcement learning approaches.

```mermaid
graph TD
    subgraph "OptRes Algorithm Flow"
        init["Initialize Environment"]
        optimize["Perform Convex Optimization"]
        allocate["Allocate Resources"]
        loop["Loop through Episodes"]
    end
    
    subgraph "Integration"
        experiment["experiment.py"]
        run_optres["run_optres_local.py/run_optres_edge.py"]
        env_loop["EnvironmentLoop"]
    end
    
    experiment --> run_optres
    run_optres --> init
    init --> loop
    loop --> optimize
    optimize --> allocate
    allocate --> loop
    run_optres --> env_loop
```

Sources: [Experiment/experiment.py:14-15]()

## Reinforcement Aggregation (RA)

The Reinforcement Aggregation (RA) algorithm implements a simplified reinforcement learning approach that serves as a middle ground between the optimization-based baselines and full deep RL methods. It uses a feed-forward actor to select actions without the complex training mechanisms of DDPG or D4PG.

### Implementation Details

The RA implementation is centered around the `FeedForwardActor` class that handles action selection. This actor is configured with the number of agents and the action space size.

```mermaid
sequenceDiagram
    participant Experiment as experiment.py
    participant RunRA as run_ra.py
    participant Actor as FeedForwardActor
    participant EnvLoop as EnvironmentLoop
    participant Env as vehicularNetworkEnv
    
    Experiment->>RunRA: Call main()
    RunRA->>RunRA: Load environment
    RunRA->>Actor: Create with agent_number=9, agent_action_size=27
    RunRA->>EnvLoop: Create with environment and actor
    EnvLoop->>EnvLoop: Run 100 episodes
    loop 100 Episodes
        EnvLoop->>Env: Reset environment
        EnvLoop->>Actor: Select action
        Actor-->>EnvLoop: Return action
        EnvLoop->>Env: Step(action)
        Env-->>EnvLoop: Return observation, reward
        EnvLoop->>Actor: Observe(action, next_timestep)
    end
```

From the implementation in `run_ra.py`, we can see the RA algorithm uses a feed-forward actor with 9 agents, each with an action space of size 27:

```
actor = FeedForwardActor(
    agent_number=9,
    agent_action_size=27,
)
```

The actor is then used in an environment loop that runs for 100 episodes:

```
loop = EnvironmentLoop(environment, actor)
loop.run(100)
```

Sources: [Experiment/run_ra.py:42-48](), [Experiment/experiment.py:16]()

## Random Actor

The Random Actor provides the simplest baseline possible: completely random actions. This baseline is crucial for validating that learned policies perform better than random chance.

### Implementation

The Random Actor is implemented in the `RandomActor` class, which inherits from `core.Actor` and generates random actions according to the environment's action specification.

| Method | Purpose |
|--------|---------|
| `select_action` | Generates random actions from the action spec |
| `observe_first` | Validates the initial observation against the spec |
| `observe` | Validates action, reward, discount, and next observation |
| `update` | Increments update counter (but doesn't actually update policy) |

The `RandomActor` class includes validation helpers:
- `_validate_spec`: Ensures values conform to their specifications
- `_generate_from_spec`: Creates random values that meet the specification requirements

```mermaid
classDiagram
    class Actor {
        <<interface>>
        +select_action(observation)
        +observe_first(timestep)
        +observe(action, next_timestep)
        +update(wait)
    }
    
    class RandomActor {
        -_spec: EnvironmentSpec
        -num_updates: int
        +select_action(observation)
        +observe_first(timestep)
        +observe(action, next_timestep)
        +update(wait)
    }
    
    Actor <|-- RandomActor
    
    RandomActor ..> "_validate_spec()"
    RandomActor ..> "_generate_from_spec()"
```

The random action generation is implemented via the `_generate_from_spec` helper function that creates random values matching the provided specification structure:

```python
def _generate_from_spec(spec: types.NestedSpec) -> types.NestedArray:
    """Generate a value from a potentially nested spec."""
    return tree.map_structure(lambda s: np.random.random(size=s.shape), spec)
```

Sources: [Agents/RANDOM/actors.py:9-43]()

## Comparison and Usage

Baseline algorithms are used in the experiment framework to establish performance benchmarks. The main experiment script (`experiment.py`) imports runners for each baseline algorithm and can execute them by uncommenting the corresponding lines.

| Algorithm | Runner Module | Purpose |
|-----------|---------------|---------|
| OptRes Local | `run_optres_local` | Local optimization baseline |
| OptRes Edge | `run_optres_edge` | Edge-focused optimization baseline |
| RA | `run_ra` | Reinforcement aggregation baseline |
| Random | (Imported as needed) | Random action baseline |

To run a specific baseline algorithm, the corresponding line in `experiment.py` needs to be uncommented:

```python
# app.run(run_optres_local.main)
# app.run(run_optres_edge.main)
# app.run(run_ra.main)
```

This modular structure allows researchers to easily compare different algorithms on the same environment and configuration.

Sources: [Experiment/experiment.py:14-27]()

---

# Page: OptRes

# OptRes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Experiment/experiment.py](Experiment/experiment.py)

</details>



## Purpose and Scope

The OptRes (Optimal Resource allocation) system provides baseline algorithms for comparison with reinforcement learning approaches in the vehicular network environment. This document covers the local and edge versions of OptRes, which serve as optimization-based benchmarks for task offloading and resource allocation problems in NOMA-based vehicular edge computing networks. For information about other baseline algorithms, see [RA](#3.3.2) and [Random Actor](#3.3.3).

## Overview

OptRes algorithms use convex optimization techniques to solve the resource allocation problem directly, rather than learning policies through interaction with the environment. These algorithms provide upper-bound performance metrics for comparison against learning-based approaches like [MAD4PG](#3.1.1) and [DDPG](#3.2.2).

```mermaid
graph TD
    subgraph "OptRes System"
        optres["OptRes"]
        local["OptRes Local"]
        edge["OptRes Edge"]
    end
    
    subgraph "Optimization Methods"
        convex["Convex Optimization"]
        transmission["Transmission Power Optimization"]
        computation["Computation Resource Allocation"]
    end
    
    optres --> local
    optres --> edge
    
    local --> convex
    edge --> convex
    
    convex --> transmission
    convex --> computation
```

Sources: [Experiment/experiment.py:14-15](), [Experiment/experiment.py:25-26]()

## OptRes Variants

OptRes comes in two variants, each offering a different optimization approach:

### OptRes Local

The Local variant optimizes resource allocation with emphasis on local computation at vehicles. It prioritizes decision-making based on individual vehicle capabilities and constraints.

### OptRes Edge

The Edge variant focuses on optimizing resource allocation with priority on edge server computation resources. It considers the collective resource pool available at edge servers when making allocation decisions.

```mermaid
graph LR
    subgraph "OptRes Local"
        localAgent["OptResLocalAgent"]
        localDecision["Local Decision Process"]
        localOpt["VehicleCentricOptimization"]
    end
    
    subgraph "OptRes Edge"
        edgeAgent["OptResEdgeAgent"]
        edgeDecision["Edge Decision Process"]
        edgeOpt["EdgeCentricOptimization"]
    end
    
    subgraph "Environment Integration"
        env["vehicularNetworkEnv"]
        reward["compute_reward_with_convex_optimization"]
        trans["get_transmission_power_with_convex_optimization"]
    end
    
    localAgent --> localDecision
    localDecision --> localOpt
    
    edgeAgent --> edgeDecision
    edgeDecision --> edgeOpt
    
    localAgent --> env
    edgeAgent --> env
    
    env --> reward
    env --> trans
```

Sources: [Experiment/experiment.py:14-15]()

## Implementation Architecture

OptRes agents interact with the vehicular network environment by providing optimized resource allocation solutions at each decision step. Unlike learning-based agents, OptRes directly solves the optimization problem at each time step without maintaining a policy.

```mermaid
sequenceDiagram
    participant Experiment as run_optres_local/edge.py
    participant OptResAgent as OptResAgent
    participant Environment as vehicularNetworkEnv
    participant Loop as EnvironmentLoop
    
    Experiment->>Environment: Load environment
    Experiment->>OptResAgent: Initialize agent
    Experiment->>Loop: Create environment loop
    Loop->>Environment: reset()
    
    loop For each episode/time step
        Loop->>OptResAgent: select_action(observation)
        OptResAgent->>OptResAgent: Solve optimization problem
        OptResAgent-->>Loop: optimal action
        Loop->>Environment: step(action)
        Environment->>Environment: Compute state transition
        Environment->>Environment: Compute rewards
        Environment-->>Loop: reward, next_observation
        Loop->>OptResAgent: observe(action, next_observation)
    end
    
    Loop-->>Experiment: Return results
```

Sources: [Experiment/experiment.py:14-15](), [Experiment/experiment.py:25-26]()

## Key Components

### Resource Allocation Optimization

OptRes leverages convex optimization methods to determine the optimal allocation of:

1. **Transmission power** for communication between vehicles and edge servers
2. **Computation resources** at both vehicles (local) and edge servers (edge)
3. **Task offloading decisions** determining where each task should be processed

The optimization problem considers constraints such as:
- Power limitations
- Computational capacity
- Latency requirements
- Channel conditions
- NOMA interference patterns

```mermaid
graph TD
    subgraph "Optimization Process"
        input["Environment State Input"]
        problem["Formulate Optimization Problem"]
        solve["Solve Using Convex Solver"]
        output["Optimal Resource Allocation"]
    end
    
    subgraph "Constraints"
        power["Transmission Power Constraints"]
        comp["Computational Resource Constraints"]
        latency["Latency Requirements"]
        sinr["SINR Requirements"]
    end
    
    input --> problem
    problem --> solve
    solve --> output
    
    power --> problem
    comp --> problem
    latency --> problem
    sinr --> problem
```

Sources: [Experiment/experiment.py:14-15]()

### System Integration

OptRes integrates with the [Environment Loop](#4.2) similarly to other agents, but with key differences in action selection:

| Component | RL Agents (e.g., MAD4PG) | OptRes |
|-----------|--------------------------|--------|
| Policy    | Learned neural network   | Convex optimization solver |
| Training  | Required                 | Not required |
| Action selection | Policy lookup     | Solve optimization problem at each step |
| Adaptation | Through policy updates  | Immediate adaptation to current state |

## Decision Variables

The OptRes algorithms optimize the following decision variables:

1. **Binary offloading decision variables**: Determining whether a task should be processed locally or offloaded to an edge server
2. **Continuous resource allocation variables**:
   - Transmission power allocation
   - Computational resource allocation
   - Time slot allocation

```mermaid
graph LR
    subgraph "OptRes Decision Variables"
        subgraph "Binary Variables"
            offload["Task Offloading Decision"]
        end
        
        subgraph "Continuous Variables"
            power["Transmission Power"]
            computation["Computational Resources"]
            timeSlot["Time Slot Allocation"]
        end
    end
    
    subgraph "Optimization Objective"
        objective["Minimize Latency and Energy"]
    end
    
    offload --> objective
    power --> objective
    computation --> objective
    timeSlot --> objective
```

Sources: [Experiment/experiment.py:14-15]()

## Using OptRes in Experiments

To run experiments with OptRes, the system provides dedicated execution modules:

```
run_optres_local.main  # For the local variant
run_optres_edge.main   # For the edge variant
```

These can be executed through the experiment framework as shown in the experiment.py file.

### Sample Usage

To run an experiment with OptRes Local:

```python
# Uncomment the following line in experiment.py
app.run(run_optres_local.main)
```

To run an experiment with OptRes Edge:

```python
# Uncomment the following line in experiment.py
app.run(run_optres_edge.main)
```

Sources: [Experiment/experiment.py:25-26]()

## Comparison with RL Approaches

OptRes serves as a critical baseline for evaluating reinforcement learning algorithms in the system. The key differences include:

| Aspect | OptRes | RL Approaches (MAD4PG, DDPG, etc.) |
|--------|--------|-----------------------------------|
| Knowledge | Complete knowledge of system model | Learns system dynamics through experience |
| Computation | Solves optimization at each step | Policy lookup after training |
| Optimality | Provides optimal solution if problem is convex | Approximates optimal policy |
| Adaptability | Limited to modeled dynamics | Can adapt to unmodeled dynamics |
| Scalability | Limited by optimization complexity | Can scale to complex environments |

## Summary

OptRes provides baseline algorithms that implement optimal resource allocation strategies using convex optimization techniques. With both local and edge variants, it offers reference performance metrics against which learning-based approaches can be compared. Unlike reinforcement learning algorithms, OptRes directly solves the resource allocation problem at each time step rather than learning a policy over time.

Sources: [Experiment/experiment.py:14-15](), [Experiment/experiment.py:25-26]()

---

# Page: RA

# RA

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Experiment/run_ra.py](Experiment/run_ra.py)

</details>



## Purpose and Scope

This document describes the Reinforcement Aggregation (RA) baseline algorithm implemented in the Game-Theoretic Deep Reinforcement Learning repository. RA serves as a simpler baseline for comparison against more sophisticated reinforcement learning algorithms in the context of vehicular edge computing task offloading and resource allocation. For information about other baseline approaches, see [OptRes](#3.3.1) and [Random Actor](#3.3.3).

## Overview

Reinforcement Aggregation is a simplified reinforcement learning approach that uses a basic feedforward neural network to make decisions without the complex actor-critic architecture found in more advanced algorithms like [MAD4PG](#3.1.1) or [DDPG](#3.2.2). It provides a useful performance baseline while requiring less computational overhead.

```mermaid
graph TD
    subgraph "RA Agent Architecture"
        FFA["FeedForwardActor"]
        FNN["Feedforward Neural Network"]
        AS["Action Selection"]
    end
    
    subgraph "Environment Interaction"
        EL["EnvironmentLoop"]
        ENV["vehicularNetworkEnv"]
        OBS["Observations"]
        ACT["Actions"]
        REW["Rewards"]
    end
    
    FFA --> FNN
    FNN --> AS
    
    ENV --> OBS
    OBS --> FFA
    AS --> ACT
    ACT --> ENV
    ENV --> REW
    
    EL --> ENV
    EL --> FFA
```

Sources: [Experiment/run_ra.py:1-49]()

## Implementation

The RA algorithm is implemented using a simple FeedForwardActor class that maps observations to actions without the complexity of maintaining separate actor and critic networks or replay buffers.

### Core Components

```mermaid
classDiagram
    class FeedForwardActor {
        +agent_number: int
        +agent_action_size: int
        +__call__(observations): actions
        +observe(action, next_time_step): void
        +update(): void
    }
    
    class EnvironmentLoop {
        +run(num_episodes): void
        +run_episode(): void
    }
    
    FeedForwardActor --> EnvironmentLoop: interacts with
```

Sources: [Experiment/run_ra.py:42-48]()

### Key Parameters

The RA implementation uses the following key parameters:

| Parameter | Value | Description |
|-----------|-------|-------------|
| agent_number | 9 | Number of agents in the system |
| agent_action_size | 27 | Size of the action space for each agent |
| num_episodes | 100 | Number of episodes to run in experiments |

Sources: [Experiment/run_ra.py:42-48]()

## System Integration

The RA algorithm integrates with the broader system through the EnvironmentLoop, which manages the interaction between the agent and the vehicular network environment.

```mermaid
flowchart TD
    subgraph "Setup"
        EL["Load Environment"]
        IA["Initialize Actor"]
        CL["Create Loop"]
    end
    
    subgraph "Execution Loop"
        OB["Observe State"]
        SA["Select Action"]
        TE["Take Environment Step"]
        RE["Receive Reward"]
    end
    
    EL --> IA
    IA --> CL
    CL --> OB
    OB --> SA
    SA --> TE
    TE --> RE
    RE --> OB
```

Sources: [Experiment/run_ra.py:40-48]()

## Usage in Experiments

The RA algorithm is primarily used in comparison experiments across different scenarios and system configurations. The run_ra.py script can be configured to evaluate the algorithm under various conditions:

1. Different scenarios (scenario 1-4)
2. Different computation resources (1-5 GHz CPU)
3. Different task densities (0.3-0.7)

This allows researchers to benchmark the performance of more sophisticated algorithms against the RA baseline under a range of operating conditions.

```mermaid
graph LR
    subgraph "Configuration Options"
        SC["Scenarios (1-4)"]
        CR["Computation Resources (1-5 GHz)"]
        TN["Task Number (0.3-0.7)"]
    end
    
    subgraph "Experiment Execution"
        LE["Load Environment"]
        IA["Initialize Agent"]
        RE["Run Episodes"]
    end
    
    SC --> LE
    CR --> LE
    TN --> LE
    LE --> IA
    IA --> RE
```

Sources: [Experiment/run_ra.py:9-38]()

## Comparison with Other Approaches

As a baseline algorithm, RA offers a simpler approach compared to the more sophisticated reinforcement learning algorithms in the system:

| Feature | RA | DDPG | MAD4PG |
|---------|----|----|------|
| Network Architecture | Simple feedforward | Actor-critic | Multi-agent distributed actor-critic |
| Experience Replay | No | Yes | Yes |
| Distributional Learning | No | No | Yes |
| Multi-Agent Capabilities | Limited | No | Yes |
| Computational Complexity | Low | Medium | High |

Sources: [Experiment/run_ra.py:1-49]()

## Running RA Experiments

To run an experiment with the RA algorithm, the system loads a pre-configured environment, initializes the FeedForwardActor with the appropriate parameters, creates an EnvironmentLoop, and executes it for the specified number of episodes.

The typical execution flow is:

1. Load a pre-configured environment from a pickle file
2. Initialize the FeedForwardActor with agent_number and agent_action_size
3. Create an EnvironmentLoop with the environment and actor
4. Run the loop for the specified number of episodes (100 by default)

Sources: [Experiment/run_ra.py:40-48]()

## Limitations

The RA algorithm has several limitations compared to more advanced approaches:

1. No separate critic network for value estimation
2. No experience replay for efficient learning from past interactions
3. Limited capability to handle complex state-action mappings
4. Simplistic neural network architecture

These limitations make it suitable as a baseline for comparison but less effective for solving complex vehicular edge computing optimization problems compared to more sophisticated algorithms like MAD4PG.

Sources: [Experiment/run_ra.py:1-49]()

---

# Page: Random Actor

# Random Actor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Agents/RANDOM/actors.py](Agents/RANDOM/actors.py)

</details>



## Purpose and Scope

The Random Actor serves as a baseline agent implementation that generates purely random actions within the vehicular network environment. Its primary purpose is to provide a performance floor against which other, more sophisticated algorithms can be compared. Unlike optimization-based approaches ([OptRes](#3.3.1)) or learning-based methods ([DDPG](#3.2.2), [MAD4PG](#3.1.1)), the Random Actor makes no effort to learn or improve its policy.

This document details the implementation of the Random Actor, its architecture, and how it integrates into the experiment framework of the system.

## Architecture

The Random Actor follows a simple design pattern that conforms to the agent interface used throughout the codebase, allowing it to be seamlessly substituted for other agent types in experiments.

```mermaid
classDiagram
    class "core.Actor" {
        <<interface>>
        +select_action(observation)
        +observe_first(timestep)
        +observe(action, next_timestep)
        +update(wait)
    }
    
    class "RandomActor" {
        -_spec: specs.EnvironmentSpec
        -num_updates: int
        +__init__(spec)
        +select_action(observation)
        +observe_first(timestep)
        +observe(action, next_timestep)
        +update(wait)
    }
    
    "core.Actor" <|-- "RandomActor"
```

Sources: [Agents/RANDOM/actors.py:9-34]()

The Random Actor implements the core Actor interface which requires four primary methods:
- `select_action`: Generates a random action based on the environment's action specification
- `observe_first`: Validates the first observation received from the environment
- `observe`: Validates actions, rewards, discounts, and observations
- `update`: In this implementation, simply increments a counter

## Operational Flow

The following sequence diagram illustrates how the Random Actor interacts with the environment during execution:

```mermaid
sequenceDiagram
    participant EnvironmentLoop
    participant RandomActor
    participant Environment
    
    EnvironmentLoop->>RandomActor: Initialize with environment spec
    EnvironmentLoop->>Environment: reset()
    Environment-->>EnvironmentLoop: initial_timestep
    EnvironmentLoop->>RandomActor: observe_first(initial_timestep)
    
    loop For each step in episode
        EnvironmentLoop->>RandomActor: select_action(observation)
        RandomActor-->>RandomActor: Validate observation against spec
        RandomActor-->>RandomActor: Generate random action
        RandomActor-->>EnvironmentLoop: random_action
        EnvironmentLoop->>Environment: step(random_action)
        Environment-->>EnvironmentLoop: next_timestep
        EnvironmentLoop->>RandomActor: observe(random_action, next_timestep)
        RandomActor-->>RandomActor: Validate action, reward, discount, observation
    end
    
    EnvironmentLoop->>RandomActor: update()
    RandomActor-->>RandomActor: Increment num_updates
```

Sources: [Agents/RANDOM/actors.py:16-34]()

## Implementation Details

### Class Definition and Initialization

The `RandomActor` class is defined in `actors.py` within the RANDOM agent module. It inherits from `core.Actor` and is initialized with an environment specification that defines the shape and structure of observations, actions, rewards, and discounts.

```python
def __init__(self, spec: specs.EnvironmentSpec):
    self._spec = spec
    self.num_updates = 0
```

Sources: [Agents/RANDOM/actors.py:12-14]()

### Action Selection

The `select_action` method is responsible for generating random actions. It first validates that the observation conforms to the expected specification, then generates a random action within the constraints of the action specification:

```python
def select_action(self, observation: types.NestedArray) -> types.NestedArray:
    _validate_spec(self._spec.observations, observation)
    return _generate_from_spec(self._spec.actions)
```

Sources: [Agents/RANDOM/actors.py:16-18]()

### Observation and Validation

The `observe_first` and `observe` methods validate that inputs match their expected specifications:

```python
def observe_first(self, timestep: dm_env.TimeStep):
    _validate_spec(self._spec.observations, timestep.observation)

def observe(
    self,
    action: types.NestedArray,
    next_timestep: dm_env.TimeStep,
):
    _validate_spec(self._spec.actions, action)
    _validate_spec(self._spec.rewards, next_timestep.reward)
    _validate_spec(self._spec.discounts, next_timestep.discount)
    _validate_spec(self._spec.observations, next_timestep.observation)
```

Sources: [Agents/RANDOM/actors.py:20-31]()

### Update Method

Since the Random Actor does not learn or adapt, its `update` method is minimal:

```python
def update(self, wait: bool = False):
    self.num_updates += 1
```

Sources: [Agents/RANDOM/actors.py:33-34]()

### Utility Functions

The Random Actor implementation uses two key utility functions:

1. `_validate_spec`: Ensures that a value conforms to its specification, including handling nested structures.
2. `_generate_from_spec`: Creates random values based on a specification's shape.

```python
def _validate_spec(spec: types.NestedSpec, value: types.NestedArray):
    """Validate a value from a potentially nested spec."""
    tree.assert_same_structure(value, spec)
    tree.map_structure(lambda s, v: s.validate(v), spec, value)

def _generate_from_spec(spec: types.NestedSpec) -> types.NestedArray:
    """Generate a value from a potentially nested spec."""
    return tree.map_structure(lambda s: np.random.random(size=s.shape), spec)
```

Sources: [Agents/RANDOM/actors.py:36-44]()

## Integration with the Experiment Framework

The RandomActor integrates into the experiment framework as follows:

```mermaid
graph TD
    subgraph "Experiment System"
        exp["Experiment Orchestration"]
        loop["EnvironmentLoop"]
    end
    
    subgraph "Agent Component"
        ra["RandomActor"]
        spec["EnvironmentSpec"]
    end
    
    subgraph "Environment"
        env["vehicularNetworkEnv"]
        obs["Observations"]
        action["Actions"]
        reward["Rewards"]
    end
    
    exp -->|"Creates"| loop
    exp -->|"Configures"| env
    env -->|"Provides"| spec
    spec -->|"Initializes"| ra
    
    loop -->|"Runs episodes with"| ra
    loop -->|"Steps"| env
    
    ra -->|"select_action"| action
    obs -->|"Input to"| ra
    env -->|"Generates"| obs
    env -->|"Processes"| action
    env -->|"Returns"| reward
```

Sources: [Agents/RANDOM/actors.py:9-34]()

## Comparison with Other Agents

The following table highlights the key differences between the RandomActor and other agent types in the system:

| Feature | RandomActor | DDPG/D4PG | MADDPG/MAD4PG | OptRes |
|---------|------------|-----------|---------------|--------|
| Action Selection | Purely random | Neural network policy | Multi-agent neural network policies | Optimization-based |
| Learning | None | Policy gradient | Multi-agent policy gradient | None |
| State Tracking | None | Critic estimates value function | Critics estimate value functions | None |
| Purpose | Baseline comparison | Single-agent learning | Multi-agent learning | Optimization baseline |
| Parameter Updates | Counts updates but does nothing | Updates network weights | Updates multiple agents' network weights | No updates |

Sources: [Agents/RANDOM/actors.py:9-34]()

## Usage Example

To use the RandomActor in experiments, it must be instantiated with the environment specification and then passed to an EnvironmentLoop:

```python
# Create environment
environment = vehicularNetworkEnv(config)

# Create environment specification
environment_spec = specs.make_environment_spec(environment)

# Create RandomActor with the environment specification
random_actor = RandomActor(environment_spec)

# Create and run EnvironmentLoop
loop = EnvironmentLoop(environment, random_actor)
loop.run(num_episodes=100)
```

The RandomActor will select completely random actions for each observation it receives, providing a baseline performance level for task offloading and resource allocation in the vehicular network environment.

Sources: [Agents/RANDOM/actors.py:9-34]()

---

# Page: Experiment Framework

# Experiment Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Experiment/experiment.py](Experiment/experiment.py)
- [environment_loop.py](environment_loop.py)

</details>



The Experiment Framework provides the orchestration and execution infrastructure for running reinforcement learning experiments in the vehicular network environment. This framework manages the interaction between agents and the environment, provides tools for running experiments with different algorithms, and collects performance metrics throughout the process.

For information about the environment itself, see [Environment](#2), and for details about specific reinforcement learning agents, see [Reinforcement Learning Agents](#3).

## Framework Architecture

The Experiment Framework consists of three main components:

1. **Experiment Orchestration**: Selects algorithms and configures experiments
2. **Environment Loop**: Manages the core interaction between agents and environment
3. **Environment Creation**: Initializes and configures the environment for experiments

```mermaid
graph TB
    subgraph "Experiment Framework"
        experiment["Experiment Orchestration<br>(experiment.py)"]
        algoRuns["Algorithm Runners<br>(run_mad4pg.py, run_maddpg.py, etc.)"]
        envLoop["Environment Loop<br>(environment_loop.py)"]
    end
    
    subgraph "Dependencies"
        env["vehicularNetworkEnv"]
        agents["Reinforcement Learning Agents<br>(MAD4PG, MADDPG, DDPG, etc.)"]
        logger["Logging System"]
    end
    
    experiment -->|"Selects algorithm"| algoRuns
    algoRuns -->|"Creates and configures"| env
    algoRuns -->|"Initializes"| agents
    algoRuns -->|"Creates"| envLoop
    
    env -->|"Provides state & rewards"| envLoop
    agents -->|"Provides actions"| envLoop
    envLoop -->|"Logs results"| logger
    
    classDef framework stroke-width:2px;
    class experiment,algoRuns,envLoop framework;
```

Sources: [Experiment/experiment.py:1-28](), [environment_loop.py:1-282]()

## Experiment Orchestration

The experiment orchestration layer serves as the entry point for running experiments with different algorithms. It allows selecting which reinforcement learning algorithm to use for solving the vehicular network optimization problem.

### Algorithm Selection

The main experiment script imports multiple algorithm runners and selects which one to execute:

```mermaid
graph LR
    experiment["experiment.py"]
    maddpg["run_maddpg.py"]
    mad4pg["run_mad4pg.py"]
    ddpg["run_ddpg.py"]
    d4pg["run_d4pg.py"]
    optresLocal["run_optres_local.py"]
    optresEdge["run_optres_edge.py"]
    ra["run_ra.py"]
    
    experiment -->|"imports and selects"| maddpg
    experiment -->|"imports and selects"| mad4pg
    experiment -->|"imports and selects"| ddpg
    experiment -->|"imports and selects"| d4pg
    experiment -->|"imports and selects"| optresLocal
    experiment -->|"imports and selects"| optresEdge
    experiment -->|"imports and selects"| ra
```

Sources: [Experiment/experiment.py:12-19](), [Experiment/experiment.py:21-27]()

The experiment script imports algorithm runners and uses the `app.run()` method to execute the selected one. Only one algorithm is run at a time, with the others commented out in the code.

## Environment Loop

The Environment Loop is the core component that manages interaction between agents and the environment during training or evaluation. It implements the standard reinforcement learning loop where the agent observes the environment, selects actions, and updates its policy based on rewards.

### Loop Structure

```mermaid
sequenceDiagram
    participant Loop as "EnvironmentLoop"
    participant Env as "Environment"
    participant Agent as "Agent"
    participant Logger as "Logger"
    
    Note over Loop: Initialize episode
    Loop->>Env: reset()
    Env-->>Loop: initial_timestep
    Loop->>Agent: observe_first(initial_timestep)
    
    loop For each step in episode
        Loop->>Agent: select_action(observation)
        Agent-->>Loop: action
        Loop->>Env: step(action)
        Env-->>Loop: timestep, metrics
        Loop->>Agent: observe(action, timestep)
        
        opt should_update is True
            Loop->>Agent: update()
        end
        
        Note over Loop: Track metrics
    end
    
    Loop->>Logger: write(result)
```

Sources: [environment_loop.py:77-236](), [environment_loop.py:238-274]()

### Key Components of EnvironmentLoop

The `EnvironmentLoop` class takes several key components:

1. **Environment**: The vehicular network environment that implements the `dm_env.Environment` interface
2. **Actor**: A reinforcement learning agent that implements the `core.Actor` interface
3. **Counter**: Tracks metrics across episodes (optional)
4. **Logger**: Records experiment results (optional)
5. **Observers**: Additional components for collecting metrics (optional)

### Running Experiments

The `EnvironmentLoop` provides two main methods for running experiments:

1. **`run_episode()`**: Runs a single episode and returns metrics
2. **`run()`**: Runs multiple episodes, either for a fixed number of episodes or steps

The `run` method coordinates the overall experiment execution, continuing until a termination condition is met (either number of episodes or steps), and logging results after each episode.

Sources: [environment_loop.py:77-236](), [environment_loop.py:238-274]()

## Metrics Collection

The Environment Loop collects comprehensive metrics during experiment execution, providing insights into both the learning process and the domain-specific performance of the vehicular network. 

### Standard Reinforcement Learning Metrics

- **Episode Length**: Number of steps in each episode
- **Episode Return**: Total reward accumulated during the episode
- **Steps per Second**: Execution speed of the environment

### Domain-Specific Metrics

The loop tracks various metrics specific to the vehicular networking domain:

| Metric Category | Specific Metrics |
|-----------------|------------------|
| Signal Quality | Average vehicle SINRs, Intra/Inter interference |
| Timing Performance | Transmission times, Wired transmission times, Execution times, Service times |
| Success Rates | Service rate, Offload rate, Local processing rate |

Sources: [environment_loop.py:216-232]()

## Experiment Execution Flow

The overall execution flow of an experiment in this framework follows this pattern:

```mermaid
flowchart TD
    A["experiment.py"]
    B["Algorithm Runner<br>(run_maddpg.py, etc.)"]
    C["Create Environment"]
    D["Initialize Agent"]
    E["Create EnvironmentLoop"]
    F["Loop.run()"]
    G["Run Episode"]
    H["Reset Environment"]
    I["Agent-Environment<br>Interaction Loop"]
    J["Log Results"]
    
    A -->|"Select algorithm"| B
    B --> C
    B --> D
    B --> E
    E --> F
    F --> G
    G --> H
    H --> I
    I -->|"Episode complete"| J
    J -->|"More episodes?"| G
```

Sources: [Experiment/experiment.py:20-27](), [environment_loop.py:238-274]()

## Integration with Reinforcement Learning Agents

The Experiment Framework interacts with various reinforcement learning agents through a standardized interface. This allows the framework to work with different algorithms without modification.

### Agent Interface Requirements

Any agent used with the Environment Loop must implement the `core.Actor` interface, which includes:

- **`observe_first(timestep)`**: Process the first observation in an episode
- **`observe(action, next_timestep)`**: Observe the results of taking an action
- **`select_action(observation)`**: Choose an action based on the current observation
- **`update()`**: Update the agent's policy (if supported)

This standardized interface allows the framework to work with different reinforcement learning algorithms, from single-agent approaches like DDPG and D4PG to multi-agent methods like MADDPG and MAD4PG, as well as baseline algorithms.

Sources: [environment_loop.py:59-76](), [environment_loop.py:159-165]()

## Conclusion

The Experiment Framework provides a flexible and reusable infrastructure for running reinforcement learning experiments in the vehicular network environment. It manages the interaction between agents and environment, collects performance metrics, and supports various reinforcement learning algorithms through a standardized interface.

The framework follows a modular design where:
1. Experiment orchestration selects which algorithm to run
2. Environment Loop manages the core agent-environment interaction
3. Metrics collection tracks both learning progress and domain-specific performance

This design allows researchers to easily compare different reinforcement learning approaches on the vehicular network task, evaluate their performance across various metrics, and extend the framework with new algorithms and environments.

---

# Page: Experiment Orchestration

# Experiment Orchestration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Experiment/experiment.py](Experiment/experiment.py)
- [Experiment/run_d4pg.py](Experiment/run_d4pg.py)
- [Experiment/run_mac.py](Experiment/run_mac.py)
- [Experiment/run_mad4pg.py](Experiment/run_mad4pg.py)
- [Experiment/run_ra.py](Experiment/run_ra.py)

</details>



## Purpose and Scope

This document details the experiment orchestration system within the Game-Theoretic Deep Reinforcement Learning framework. The experiment orchestration layer is responsible for configuring and executing experiments across multiple reinforcement learning algorithms, managing the selection of specific experiment scenarios, and coordinating the interactions between agents and the vehicular network environment. For information about the environment loop that manages the agent-environment interaction during actual training, see [Environment Loop](#4.2).

## System Overview

The experiment orchestration system serves as the entry point for running reinforcement learning algorithms on the vehicular network environment. It provides a structured approach to configuring experiments with different parameters and algorithm choices.

```mermaid
flowchart TD
    subgraph "Experiment Orchestration"
        experiment["experiment.py"]
    end
    
    subgraph "Algorithm Implementations"
        maddpg["run_maddpg.py"]
        mad4pg["run_mad4pg.py"]
        ddpg["run_ddpg.py"]
        d4pg["run_d4pg.py"]
        optres_local["run_optres_local.py"]
        optres_edge["run_optres_edge.py"]
        ra["run_ra.py"]
    end
    
    subgraph "Environment Setup"
        env_load["load_obj()"]
        env_spec["make_environment_spec()"]
    end
    
    subgraph "Agent Configuration"
        networks["make_default_networks()"]
        agent["Agent Initialization"]
    end
    
    subgraph "Execution"
        env_loop["EnvironmentLoop"]
        run["loop.run()"]
    end
    
    experiment --> maddpg
    experiment --> mad4pg
    experiment --> ddpg
    experiment --> d4pg
    experiment --> optres_local
    experiment --> optres_edge
    experiment --> ra
    
    maddpg & mad4pg & ddpg & d4pg & optres_local & optres_edge & ra --> env_load
    env_load --> env_spec
    
    maddpg & mad4pg & ddpg & d4pg --> networks
    networks --> agent
    
    env_spec --> agent
    agent --> env_loop
    env_loop --> run
```

**Diagram: Experiment Orchestration System Architecture**

Sources: [Experiment/experiment.py:1-28](), [Experiment/run_mad4pg.py:1-96](), [Experiment/run_ra.py:1-49](), [Experiment/run_d4pg.py:1-66]()

## Main Components

### Central Orchestrator

The central entry point for the experiment orchestration is `experiment.py`, which imports all available algorithm implementations and selects which one to run. This file serves as the controller that determines which reinforcement learning approach will be used for a particular experiment.

```mermaid
sequenceDiagram
    participant Main as "main()"
    participant Experiment as "experiment.py"
    participant Algorithm as "run_X.py"
    participant Environment as "vehicularNetworkEnv"
    participant Agent as "RL Agent"
    participant Loop as "EnvironmentLoop"
    
    Main->>Experiment: Execute
    Experiment->>Algorithm: Select algorithm
    Algorithm->>Environment: Load environment file
    Algorithm->>Environment: Create environment spec
    Algorithm->>Agent: Create networks
    Algorithm->>Agent: Initialize agent
    Algorithm->>Loop: Create environment loop
    Algorithm->>Loop: Run training for N episodes
    Loop-->>Algorithm: Return results
    Algorithm-->>Experiment: Complete execution
```

**Diagram: Experiment Execution Flow**

Sources: [Experiment/experiment.py:20-27](), [Experiment/run_mad4pg.py:8-96](), [Experiment/run_d4pg.py:10-65]()

### Algorithm Implementation Files

The system includes several implementation files, each dedicated to a specific reinforcement learning algorithm:

| File | Algorithm | Type | Description |
|------|-----------|------|-------------|
| `run_maddpg.py` | MADDPG | Multi-Agent | Multi-Agent Deep Deterministic Policy Gradient |
| `run_mad4pg.py` | MAD4PG | Multi-Agent | Multi-Agent Distributed Deep Deterministic Policy Gradient |
| `run_ddpg.py` | DDPG | Single-Agent | Deep Deterministic Policy Gradient |
| `run_d4pg.py` | D4PG | Single-Agent | Distributed Distributional Deep Deterministic Policy Gradient |
| `run_optres_local.py` | OptRes Local | Baseline | Optimal Resource Allocation (Local) |
| `run_optres_edge.py` | OptRes Edge | Baseline | Optimal Resource Allocation (Edge) |
| `run_ra.py` | RA | Baseline | Reinforcement Aggregation |

Each implementation file follows a similar structure:

1. Load an environment from a specified file path
2. Create an environment specification
3. Initialize networks for the agent
4. Configure and create the agent
5. Set up the environment loop
6. Run the training loop for a specified number of episodes

Sources: [Experiment/experiment.py:12-18]()

## Environment Configuration

A key aspect of experiment orchestration is the configuration of different experimental scenarios. The implementation files contain commented-out file paths for various experimental settings that can be selected to test the algorithm under different conditions.

### Scenario Categories

The system supports experiments across several parameter categories:

1. **Different Scenarios** - Various vehicular network scenarios (1-4)
2. **Different Bandwidths** - Testing with different bandwidth settings (10-30 MHz)
3. **Different Power Levels** - Testing with different transmission power settings (100-1900 mW)
4. **Different Computation Resources** - Testing with different CPU configurations (1-5 GHz)
5. **Different Task Numbers** - Testing with different task densities (0.1-0.9)

```mermaid
graph TD
    subgraph "Experiment Scenarios"
        dir1["scenarios/"]
        dir2["bandwidth/"]
        dir3["power/"]
        dir4["computation/"]
        dir5["task_number/"]
    end
    
    subgraph "Scenario Selection"
        env_file["environment_file_name"]
    end
    
    subgraph "Environment Loading"
        load["load_obj()"]
    end
    
    dir1 -->|"scenario_N/"| env_file
    dir2 -->|"bandwidthN/"| env_file
    dir3 -->|"NmW/"| env_file
    dir4 -->|"NGHz/"| env_file
    dir5 -->|"0_N/"| env_file
    
    env_file --> load
    load --> environment["Environment Object"]
```

**Diagram: Environment Configuration Selection**

Sources: [Experiment/run_mad4pg.py:10-62](), [Experiment/run_ra.py:9-38](), [Experiment/run_d4pg.py:12-41]()

## Algorithm Configuration and Execution

Once an environment is loaded, the experiment orchestration system configures the selected algorithm with appropriate hyperparameters and network architectures.

### Example: MAD4PG Configuration

For the MAD4PG algorithm, the configuration includes:

```python
agent = DistributedD4PG(
    agent_number=9,
    agent_action_size=27,
    environment_file=environment_file_name,
    networks=networks,
    num_actors=10,
    environment_spec=spec,
    batch_size=256,
    prefetch_size=4,
    min_replay_size=1000,
    max_replay_size=1000000,
    samples_per_insert=8.0,
    n_step=1,
    sigma=0.3,
    discount=0.996,
    target_update_period=100,
    variable_update_period=1000,
    max_actor_steps=300*25000,
    log_every=5.0,
)
```

The configuration parameters control various aspects of the algorithm's behavior, such as:
- Number of agents and action dimensions
- Replay buffer settings
- Exploration noise
- Learning rate and discount factor
- Update frequencies
- Maximum training steps

Sources: [Experiment/run_mad4pg.py:73-92]()

### Network Configuration

Each algorithm requires specific neural network architectures for its actor and critic components. The experiment orchestration system creates these networks using factory functions that are tailored to each algorithm's requirements.

```python
networks = make_default_networks(
    agent_number=9,
    action_spec=spec.edge_actions,
)
```

Sources: [Experiment/run_mad4pg.py:67-71](), [Experiment/run_d4pg.py:47]()

## Execution Mechanisms

The experiment orchestration system employs different execution mechanisms depending on the algorithm:

1. **Standard Sequential Execution** - For algorithms like DDPG, D4PG, and the baseline algorithms, the system creates an `EnvironmentLoop` and runs it for a specified number of episodes.

   ```python
   loop = EnvironmentLoop(environment, agent)
   loop.run(4100)
   ```

   Sources: [Experiment/run_d4pg.py:64-65](), [Experiment/run_ra.py:47-48]()

2. **Distributed Execution** - For more complex algorithms like MAD4PG, the system uses Launchpad to create a distributed program that manages multiple actors and learners.

   ```python
   program = agent.build()
   lp.launch(program, launch_type="local_mt", serialize_py_nodes=False)
   ```

   Sources: [Experiment/run_mad4pg.py:94-96]()

## Hardware Resource Management

The experiment orchestration system includes configuration for GPU resource allocation, which is essential for efficient training of deep reinforcement learning algorithms. This is handled in the central `experiment.py` file:

```python
gpus = tf.config.experimental.list_physical_devices('GPU')
memory_limit=4 * 1024
tf.config.experimental.set_virtual_device_configuration(gpus[0], 
    [tf.config.experimental.VirtualDeviceConfiguration(memory_limit=memory_limit)])
tf.config.experimental.set_virtual_device_configuration(gpus[1], 
    [tf.config.experimental.VirtualDeviceConfiguration(memory_limit=memory_limit)])
```

This configuration allocates 4GB of memory to each of the first two GPUs, which helps prevent out-of-memory errors during training.

Sources: [Experiment/experiment.py:4-10]()

## Integration with Other Components

The experiment orchestration system integrates with several other components of the Game-Theoretic Deep Reinforcement Learning framework:

```mermaid
graph TD
    subgraph "Experiment Orchestration"
        experiment["experiment.py"]
    end
    
    subgraph "Environment Components"
        env["vehicularNetworkEnv"]
        env_spec["Environment Specification"]
        file_op["FileOperator"]
    end
    
    subgraph "Agent Components"
        networks["Neural Networks"]
        agents["RL Agents"]
    end
    
    subgraph "Execution Components"
        env_loop["EnvironmentLoop"]
        launchpad["Launchpad"]
    end
    
    experiment -->|"Selects"| agents
    experiment -->|"Configures"| env
    
    file_op -->|"load_obj()"| env
    env -->|"make_environment_spec()"| env_spec
    
    env_spec --> agents
    agents -->|"Interacts with"| env_loop
    env -->|"Provides state"| env_loop
    
    agents -->|"For distributed agents"| launchpad
```

**Diagram: Component Integration**

Sources: [Experiment/experiment.py:1-28](), [Experiment/run_mad4pg.py:1-96](), [Experiment/run_d4pg.py:1-66]()

## Summary

The Experiment Orchestration system serves as the central control mechanism for running experiments with different reinforcement learning algorithms on various vehicular network scenarios. It provides a flexible framework for:

1. Selecting the algorithm to use
2. Configuring the environment and scenario parameters
3. Setting up the agent with appropriate networks and hyperparameters
4. Executing the training process through an environment loop or distributed program
5. Managing hardware resources for efficient training

This modular design allows researchers to easily test different algorithms, scenarios, and configurations to evaluate their performance in vehicular edge computing networks.

---

# Page: Environment Loop

# Environment Loop

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [environment_loop.py](environment_loop.py)

</details>



The Environment Loop is a core component of the execution layer that manages the interaction between reinforcement learning agents and the vehicular network environment. It coordinates the agent-environment communication flow during both training and evaluation phases of experiments.

For information about how experiments are configured and orchestrated, see [Experiment Orchestration](#4.1).

## Purpose and Role

The Environment Loop serves as the execution engine that implements the reinforcement learning paradigm by:

1. Facilitating the agent-environment interaction cycle
2. Collecting and processing performance metrics
3. Managing episode execution and termination conditions
4. Coordinating timing and profiling of different execution phases
5. Aggregating domain-specific metrics for vehicular networking

```mermaid
flowchart TD
    subgraph "Environment Loop in System Context"
        envLoop["EnvironmentLoop"]
    end
    
    subgraph "Environment Layer"
        env["vehicularNetworkEnv"]
    end
    
    subgraph "Agent Layer"
        agent["RL Agent (DDPG/D4PG/MADDPG/MAD4PG)"]
    end
    
    subgraph "Execution Support"
        counter["Counter"]
        logger["Logger"]
        observers["Observers"]
    end
    
    envLoop -->|"reset(), step()"| env
    env -->|"observation, reward"| envLoop
    envLoop -->|"select_action(), observe(), update()"| agent
    agent -->|"action"| envLoop
    envLoop -->|"increment()"| counter
    envLoop -->|"write(results)"| logger
    observers -->|"metrics"| envLoop
```

Sources: [environment_loop.py:34-76](). 

## EnvironmentLoop Class Structure

The `EnvironmentLoop` class implements the Acme `core.Worker` interface and encapsulates the logic needed to run reinforcement learning episodes.

```mermaid
classDiagram
    class EnvironmentLoop {
        -_environment: dm_env.Environment
        -_actor: core.Actor
        -_counter: counting.Counter
        -_logger: loggers.Logger
        -_should_update: bool
        -_observers: Sequence[EnvLoopObserver]
        +run_episode() LoggingData
        +run(num_episodes, num_steps) void
    }
    
    class Environment {
        +reset() TimeStep
        +step(action) TimeStep
        +observation_spec() specs.Array
        +action_spec() specs.Array
        +reward_spec() specs.Array
    }
    
    class Actor {
        +observe_first(timestep)
        +observe(action, next_timestep)
        +select_action(observation) action
        +update()
    }
    
    Environment <--o EnvironmentLoop: uses
    Actor <--o EnvironmentLoop: coordinates
```

Sources: [environment_loop.py:35-76]().

### Constructor Parameters

The `EnvironmentLoop` is initialized with the following parameters:

| Parameter | Type | Description |
|---|---|---|
| `environment` | `dm_env.Environment` | The vehicular network environment instance |
| `actor` | `core.Actor` | The RL agent implementing action selection and policy updates |
| `counter` | `counting.Counter` | (Optional) Tracks episode and step counts |
| `logger` | `loggers.Logger` | (Optional) Records and outputs results |
| `should_update` | `bool` | Whether to update the agent during execution (default: True) |
| `label` | `str` | Label for the default logger if none provided |
| `observers` | `Sequence[observers_lib.EnvLoopObserver]` | (Optional) Additional observers to collect metrics |

Sources: [environment_loop.py:59-76]().

## Execution Flow

The Environment Loop executes the reinforcement learning interaction cycle in a systematic way. Each episode follows a standard pattern of agent-environment interaction.

```mermaid
sequenceDiagram
    participant Loop as "EnvironmentLoop"
    participant Env as "vehicularNetworkEnv"
    participant Agent as "Actor (RL Agent)"
    
    Loop->>Env: reset()
    Env-->>Loop: initial_timestep
    Loop->>Agent: observe_first(initial_timestep)
    
    loop Until timestep.last()
        Loop->>Agent: select_action(timestep.observation)
        Agent-->>Loop: action
        Loop->>Env: step(action)
        Env-->>Loop: timestep, metrics
        Loop->>Agent: observe(action, timestep)
        
        alt should_update is True
            Loop->>Agent: update()
        end
    end
    
    Loop->>Loop: Compute episode statistics
```

Sources: [environment_loop.py:77-237]().

### Running an Episode

The `run_episode()` method performs one complete episode of agent-environment interaction and returns comprehensive results. It:

1. Resets the environment and initializes counters
2. Times the different phases of execution (action selection, environment stepping, agent updating)
3. Executes the agent-environment interaction loop until the episode terminates
4. Collects and processes domain-specific metrics
5. Returns consolidated results as `LoggingData`

A key aspect of the implementation is performance profiling, which measures:
- Time spent on action selection
- Time spent on environment stepping
- Time spent on observation and agent updates

Sources: [environment_loop.py:77-236]().

### Running Multiple Episodes

The `run(num_episodes, num_steps)` method executes multiple episodes based on specified criteria:

- If `num_episodes` is provided, runs exactly that many episodes
- If `num_steps` is provided, runs episodes until at least that many steps are completed
- Results from each episode are logged through the logger instance

The method includes a termination check that respects both episode count and step count criteria.

Sources: [environment_loop.py:238-274]().

## Performance Metrics

The Environment Loop collects and processes domain-specific metrics relevant to vehicular networking:

| Metric | Description |
|---|---|
| `episode_length` | Number of steps in the episode |
| `episode_return` | Total reward accumulated |
| `steps_per_second` | Execution speed |
| `cumulative_reward` | Sum of all rewards |
| `average_vehicle_SINRs` | Average Signal-to-Interference-plus-Noise Ratio |
| `average_vehicle_intar_interference` | Average intra-interference |
| `average_vehicle_inter_interference` | Average inter-interference |
| `average_vehicle_interferences` | Average total interference |
| `average_transmision_times` | Average transmission time |
| `average_wired_transmission_times` | Average wired transmission time |
| `average_execution_times` | Average execution time |
| `average_service_times` | Average service time |
| `service_rate` | Ratio of successfully serviced tasks |
| `offload_rate` | Ratio of tasks offloaded |
| `local_rate` | Ratio of tasks processed locally |

These metrics provide insight into both the algorithm performance (through rewards) and system performance (through networking and computational metrics).

Sources: [environment_loop.py:198-232]().

## Integration with Experiments

The Environment Loop is the central execution component used by different experiment scripts. It provides a standardized interface for agent-environment interaction regardless of the specific reinforcement learning algorithm being used.

```mermaid
sequenceDiagram
    participant Experiment as "experiment.py"
    participant Algorithm as "run_mad4pg.py/run_ddpg.py/etc."
    participant Loop as "EnvironmentLoop"
    participant Env as "vehicularNetworkEnv"
    participant Agent as "RL Agent"
    
    Experiment->>Algorithm: Execute algorithm
    Algorithm->>Env: Create environment
    Algorithm->>Agent: Initialize agent
    Algorithm->>Loop: Create EnvironmentLoop(env, agent)
    Loop->>Loop: run(num_episodes or num_steps)
    
    loop For each episode
        Loop->>Loop: run_episode()
        Loop->>Agent: Get metrics
        Loop->>Logger: write(results)
    end
    
    Loop-->>Algorithm: Return results
    Algorithm-->>Experiment: Complete execution
```

Sources: [environment_loop.py:238-274]().

## Technical Implementation Details

### Time Tracking

The Environment Loop includes detailed time tracking to measure:
- Total episode time
- Time spent on action selection
- Time spent on environment stepping
- Time spent on agent observation and updates

This profiling helps identify bottlenecks in the training process.

Sources: [environment_loop.py:104-107, 128-178]().

### Metric Processing

Raw metrics from the environment are processed to derive meaningful statistics:
- Averages are calculated by dividing by the number of required tasks
- Service rates are calculated as ratios between successful, offloaded, and total tasks
- Episode returns and other counters are properly accumulated

Sources: [environment_loop.py:198-232]().

### Signal Handling

The Environment Loop uses `signals.runtime_terminator()` to gracefully handle termination signals, ensuring that episodes can be properly completed before the program exits.

Sources: [environment_loop.py:268-274]().

## Conclusion

The Environment Loop serves as the core execution engine for the reinforcement learning process in the vehicular network system. It ensures consistent interaction between agents and the environment while collecting comprehensive metrics to evaluate performance across various dimensions relevant to vehicular edge computing tasks.

---

# Page: Environment Creation

# Environment Creation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Environment/dataStruct.py](Environment/dataStruct.py)
- [Environment/environment.py](Environment/environment.py)
- [Experiment/make_environment.py](Experiment/make_environment.py)

</details>



## Purpose and Scope

This document details the process of creating and configuring vehicular network environments for experiments in the Game-Theoretic Deep Reinforcement Learning framework. Environment creation is a critical step that establishes the simulation space where vehicles, edge nodes, and tasks interact, enabling the training and evaluation of reinforcement learning agents.

This page focuses specifically on how environments are instantiated, configured, and made available to the experiment framework. For details on the environment implementation itself, see [vehicularNetworkEnv](#2.1). For information about environment loops and execution, see [Environment Loop](#4.2).

## Environment Creation Process

The system provides a standardized method for creating environments with consistent parameters, allowing for fair comparison between different algorithms.

```mermaid
flowchart TD
    subgraph "Environment Creation Process"
        config["Create Environment Config"]
        datastruct["Initialize Data Structures"]
        matrices["Generate Matrices"]
        spaces["Define Action/Observation Spaces"]
        env["Instantiate Environment"]
        save["Save Environment"]
    end
    
    config --> datastruct
    datastruct --> matrices
    matrices --> spaces
    spaces --> env
    env --> save
    
    classDef process fill:#f5f5f5,stroke:#333,stroke-width:1px;
    class config,datastruct,matrices,spaces,env,save process;
```

Sources: [Experiment/make_environment.py:17-182]()

## Environment Configuration

The initial step in environment creation is configuring the environment parameters through the `vehicularNetworkEnvConfig` class. This configuration defines critical aspects of the simulation including:

- Number of vehicles and edge nodes
- Communication parameters (range, bandwidth)
- Time slot parameters
- Task generation parameters
- Random seeds for reproducibility

```mermaid
classDiagram
    class "vehicularNetworkEnvConfig" {
        +int vehicle_number
        +int edge_number
        +float communication_range
        +float edge_power
        +float edge_bandwidth
        +List~int~ vehicle_seeds
        +int time_slot_start
        +int time_slot_end
        +int time_slot_length
        +int time_slot_number
        +float task_request_rate
        +float task_minimum_data_size
        +float task_maximum_data_size
        +... other parameters
    }
```

Sources: [Experiment/make_environment.py:23-26](), [Environment/environmentConfig.py]()

## Data Structure Initialization

After configuration, the next step is to initialize the core data structures that represent entities in the simulation:

1. **timeSlots**: Manages discrete time slots for the simulation
2. **taskList**: Defines computational tasks with attributes like data size and computation cycles
3. **vehicleList**: Represents vehicles with trajectories and task requests
4. **edgeList**: Represents edge computing nodes with computing resources

```mermaid
flowchart TD
    subgraph "Data Structure Initialization"
        config["vehicularNetworkEnvConfig"]
        time["timeSlots"]
        tasks["taskList"]
        vehicles["vehicleList"]
        edges["edgeList"]
    end
    
    config -->|"time parameters"| time
    config -->|"task parameters"| tasks
    config -->|"vehicle parameters"| vehicles
    config -->|"edge parameters"| edges
    time -->|"provides time context"| vehicles
    
    classDef entity fill:#f5f5f5,stroke:#333,stroke-width:1px;
    class config,time,tasks,vehicles,edges entity;
```

Sources: [Experiment/make_environment.py:28-70](), [Environment/dataStruct.py:9-408]()

## Matrix Generation

The environment creation process then generates matrices that capture the spatial relationships between vehicles and edge nodes:

1. **Distance Matrix**: Stores distances between each vehicle and each edge node at each time slot
2. **Channel Condition Matrix**: Computes wireless channel conditions between vehicles and edge nodes
3. **Vehicle Index Matrix**: Tracks which vehicles are within range of which edge nodes

```python
distance_matrix, channel_condition_matrix, vehicle_index_within_edges, vehicle_observed_index_within_edges = init_distance_matrix_and_radio_coverage_matrix(env_config=environment_config, vehicle_list=vehicle_list, edge_list=edge_list)
```

Sources: [Experiment/make_environment.py:72](), [Environment/environment.py:773-800]()

## Action and Observation Space Definition

Based on the environment configuration and matrices, the system then defines the action and observation spaces:

```mermaid
flowchart TD
    subgraph "Space Definition"
        action["Define Action Space\n(Task assignment decisions)"]
        observation["Define Observation Space\n(Vehicle/Edge state information)"]
        reward["Define Reward Space\n(Task completion metrics)"]
    end
    
    config["vehicularNetworkEnvConfig"] --> action
    config --> observation
    config --> reward
    
    classDef space fill:#f5f5f5,stroke:#333,stroke-width:1px;
    class action,observation,reward,config space;
```

The spaces are defined by the `define_size_of_spaces` function, which calculates:

- **Action Size**: Dimensions for decisions about task offloading and resource allocation
- **Observation Size**: Dimensions for state information about vehicles, tasks, and edge nodes
- **Reward Size**: Structure of the reward signal for reinforcement learning

Sources: [Experiment/make_environment.py:74-81](), [Environment/environment.py:747-769]()

## Environment Types

The system supports multiple environment types for different experiment scenarios:

| Environment Type | Class | Purpose |
|------------------|-------|---------|
| Convex Resource Allocation | `ConvexResourceAllocationEnv` | Optimizes resource allocation using convex optimization |
| Random Resource Allocation | `RandomResourceAllocationEnv` | Baseline that uses random allocation decisions |
| Local Offloading | `LocalOffloadingEnv` | Tasks are processed locally at the vehicle |
| Edge Offload | `EdgeOffloadEnv` | Tasks are offloaded to edge nodes |
| Global Action | `GlobalActionEnv` | Environment that supports global action space for multi-agent algorithms |

Each environment type is initialized with the same configuration and data structures but implements different action selection and reward computation mechanisms.

Sources: [Experiment/make_environment.py:83-171]()

## Environment Instantiation

The final step is instantiating the chosen environment type with all the prepared components:

```mermaid
classDiagram
    class "vehicularNetworkEnv" {
        -vehicularNetworkEnvConfig _config
        -timeSlots _time_slots
        -taskList _task_list
        -vehicleList _vehicle_list
        -edgeList _edge_list
        -np.ndarray _distance_matrix
        -np.ndarray _channel_condition_matrix
        -List~List~List~int~~~ _vehicle_index_within_edges
        +reset() dm_env.TimeStep
        +step(action) dm_env.TimeStep
        +observation_spec() specs.BoundedArray
        +action_spec() specs.BoundedArray
        +reward_spec() specs.Array
    }
    
    vehicularNetworkEnv --> "vehicularNetworkEnvConfig"
    vehicularNetworkEnv --> "timeSlots"
    vehicularNetworkEnv --> "taskList"
    vehicularNetworkEnv --> "vehicleList"
    vehicularNetworkEnv --> "edgeList"
```

The environment is instantiated with parameters including:
- Environment configuration
- Initialized data structures (time slots, task list, vehicle list, edge list)
- Generated matrices (distance matrix, channel condition matrix)
- Vehicle indices
- Additional flags for space flattening and other behavior options

Sources: [Environment/environment.py:15-112](), [Experiment/make_environment.py:158-171]()

## Environment Persistence

Created environments are serialized and saved to disk for later use in experiments:

```python
file_name = init_file_name()
save_obj(globalActionEnv, file_name["global_environment_name"])
```

This allows experiments to load pre-configured environments consistently.

Sources: [Experiment/make_environment.py:173-179]()

## Complete Environment Creation Flow

The following diagram illustrates the complete flow of environment creation, from configuration to instantiation:

```mermaid
flowchart TD
    subgraph "Environment Creation"
        config[1. "Create vehicularNetworkEnvConfig"]
        timeSlots[2. "Initialize timeSlots"]
        taskList[3. "Create taskList"]
        vehicleList[4. "Initialize vehicleList"]
        edgeList[5. "Create edgeList"]
        matrices[6. "Generate matrices"]
        spaces[7. "Define spaces"]
        env[8. "Instantiate environment"]
        save[9. "Save environment"]
    end
    
    config --> timeSlots
    config --> taskList
    timeSlots --> vehicleList
    config --> vehicleList
    config --> edgeList
    
    vehicleList --> matrices
    edgeList --> matrices
    config --> matrices
    
    matrices --> spaces
    config --> spaces
    
    timeSlots --> env
    taskList --> env
    vehicleList --> env
    edgeList --> env
    matrices --> env
    spaces --> env
    config --> env
    
    env --> save
    
    classDef step fill:#f5f5f5,stroke:#333,stroke-width:1px;
    class config,timeSlots,taskList,vehicleList,edgeList,matrices,spaces,env,save step;
```

Sources: [Experiment/make_environment.py:17-184]()

## Usage in Experiments

Once created, environments are used in the experiment framework with various reinforcement learning algorithms. The standardized environment creation process ensures that all algorithms can be evaluated under the same conditions.

For example, a flattened space environment suitable for D4PG can be created with:

```python
get_default_environment(flatten_space=True)
```

While an environment configured for MAD4PG would use:

```python
get_default_environment(for_mad5pg=True)
```

Sources: [Experiment/make_environment.py:182-185]()

## Environment Creation Parameters

Key parameters that can be customized during environment creation include:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `flatten_space` | Whether to flatten observation and action spaces | `False` |
| `occuiped` | Whether resources can be occupied across time slots | `False` |
| `for_mad5pg` | Configure for multi-agent algorithms | `True` |

These parameters allow environment customization for different algorithm requirements.

Sources: [Experiment/make_environment.py:17-21](), [Environment/environment.py:29-31]()

## Integration with Environment Loop

Once created, the environment integrates with the Environment Loop, which manages the interaction between agents and environment during training and evaluation. For details on this interaction, see [Environment Loop](#4.2).

---

# Page: Supporting Systems

# Supporting Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Agents/MAD4PG/agent_test.py](Agents/MAD4PG/agent_test.py)
- [Agents/MAD4PG/gradient.py](Agents/MAD4PG/gradient.py)
- [Environment/utilities.py](Environment/utilities.py)
- [Log/logger.py](Log/logger.py)
- [Test/tempCodeRunnerFile.py](Test/tempCodeRunnerFile.py)

</details>



This document covers the auxiliary systems that support the main functionality of the Game-Theoretic Deep Reinforcement Learning repository. These supporting systems include logging mechanisms, gradient computation utilities, and testing frameworks that enable the proper functioning of the core environment and agent components.

For information about the main environment, see [Environment](#2). For details about reinforcement learning agents, see [Reinforcement Learning Agents](#3).

## Logging System

The repository implements a configurable logging system to track execution progress, debug information, and experiment results. The logging system creates time-based rotated log files to prevent individual log files from growing too large.

### Configuration

The logging system:
- Creates log files in a dedicated `log-day` directory
- Rotates log files every minute, keeping up to 3 backup files
- Formats log entries with timestamp, name, level, and message information

```mermaid
flowchart TD
    subgraph "Logging System"
        init["Initialize Logger"]
        config["Configure TimedRotatingFileHandler"]
        format["Set Log Format"]
        handler["Add Handler to Logger"]
        usage["Application Log Usage"]
    end

    init --> config
    config --> format
    format --> handler
    handler --> usage

    subgraph "Log Storage"
        dir["log-day Directory"]
        current["Current Log File"]
        backup1["Backup Log File 1"]
        backup2["Backup Log File 2"]
        backup3["Backup Log File 3"]
    end

    handler --> dir
    dir --> current
    dir --> backup1
    dir --> backup2
    dir --> backup3

    class init,config,format,handler important
```

Sources: [Log/logger.py:1-34]()

### Log Format Structure

The logging system uses a specific formatter that structures log entries for easy parsing and reading:

```
%(asctime)s|%(name)-12s: %(levelname)-8s %(message)s
```

For example:
```
2023-09-10 15:30:45|myapp        : DEBUG    Training iteration 100 completed
```

This format includes:
- Timestamp (`asctime`)
- Logger name (`name`)
- Log level (`levelname`)
- Log message (`message`)

Sources: [Log/logger.py:31-33]()

## Gradient Computation

The repository provides utilities for gradient computation that are critical for training the deep reinforcement learning agents. These utilities are based on TensorFlow's automatic differentiation capabilities but are customized for the specific needs of the multi-agent reinforcement learning algorithms.

### Gradient Tape System

The gradient computation system primarily uses a gradient tape approach to record operations and compute gradients. This enables the calculation of gradients for various neural network architectures used in DDPG, D4PG, MADDPG, and MAD4PG implementations.

```mermaid
flowchart TD
    subgraph "Gradient Computation Flow"
        tape["GradientTape"]
        watch["Watch Variables/Tensors"]
        record["Record Operations"]
        compute["Compute Gradients"]
        apply["Apply Gradients"]
    end

    tape --> watch
    watch --> record
    record --> compute
    compute --> apply

    subgraph "Gradient Functions"
        vjp["Vector-Jacobian Products"]
        imp_grad["Implicit Gradients"]
        val_grad["Value and Gradient"]
        agg["Aggregate Gradients"]
    end

    compute --> vjp
    compute --> imp_grad
    compute --> val_grad
    vjp & imp_grad & val_grad --> agg

    subgraph "Application"
        actor["Actor Network Updates"]
        critic["Critic Network Updates"]
    end

    apply --> actor
    apply --> critic

    class tape,compute,apply important
```

Sources: [Agents/MAD4PG/gradient.py:737-812](), [Agents/MAD4PG/gradient.py:994-1096]()

### Key Gradient Components

The gradient computation system includes several key components:

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| GradientTape | Records operations for automatic differentiation | A context manager that traces operations |
| implicit_grad | Computes gradients with respect to variables automatically | Returns gradient of a function with respect to traced variables |
| val_and_grad_function | Computes both the value and gradient of a function | Returns a tuple of value and gradient |
| make_vjp | Computes vector-Jacobian products | Allows efficient gradient computation in certain scenarios |
| aggregate_grads | Aggregates gradients from multiple sources | Combines gradients from different computations |

Sources: [Agents/MAD4PG/gradient.py:266-312](), [Agents/MAD4PG/gradient.py:449-514](), [Agents/MAD4PG/gradient.py:517-590](), [Agents/MAD4PG/gradient.py:631-651]()

## Testing Framework

The repository includes a testing framework to verify the correctness of the implementation. Tests are particularly important for the reinforcement learning agents, which have complex behaviors and interactions with the environment.

### Agent Testing Architecture

```mermaid
sequenceDiagram
    participant Test as TestCase
    participant Environment as vehicularNetworkEnv
    participant Agent as MultiAgentDistributedDDPG
    participant Networks as MAD3PGNetworks
    participant Learner as Learner
    participant Program as LaunchpadProgram

    Test->>Environment: Create environment
    Test->>Networks: Create networks
    Test->>Agent: Initialize agent with networks and environment
    Agent->>Program: Build program
    Test->>Program: Launch program
    Test->>Learner: Get handle to learner
    loop For test iterations
        Test->>Learner: Step learner
    end
```

Sources: [Agents/MAD4PG/agent_test.py:1-66]()

### Test Components

The testing framework includes:

1. **Environment Setup** - Creates a mock or default environment for testing
2. **Agent Initialization** - Configures agents with specific parameters for testing
3. **Program Building** - Constructs a distributed program using Launchpad
4. **Step Execution** - Runs the agent's learning steps to verify proper operation

Example test configuration from the code:

```python
agent_config = MAD3PGConfig(
    batch_size=32, 
    min_replay_size=32, 
    max_replay_size=1000,
)
```

Sources: [Agents/MAD4PG/agent_test.py:30-34]()

## Utility Functions

The repository contains numerous utility functions that support the vehicular network environment and agent operations. These utilities handle calculations related to wireless communications, vehicle trajectories, and unit conversions.

### Vehicular Network Utilities

```mermaid
flowchart TD
    subgraph "Trajectory Processing"
        vtp["vehicleTrajectoriesProcessor"]
        process["process()"]
        coordinate["Coordinate Conversion"]
        distance["Distance Calculation"]
    end

    subgraph "Communication Utilities"
        channel["Channel Calculations"]
        sinr["SINR Computation"]
        snr["SNR Computation"]
        rate["Transmission Rate"]
    end

    subgraph "Conversion Utilities"
        bps_mbps["bps ↔ Mbps"]
        mhz_hz["MHz ↔ Hz"]
        dbm_w["dBm ↔ W"]
        mw_w["mW ↔ W"]
    end

    vtp --> process
    vtp --> coordinate
    vtp --> distance
    
    channel --> sinr
    channel --> snr
    sinr --> rate
    snr --> rate
    
    dbm_w --> sinr
    mhz_hz --> rate
    mw_w --> sinr
    bps_mbps --> rate

    class vtp,channel,sinr,rate important
```

Sources: [Environment/utilities.py:5-279](), [Environment/utilities.py:281-346]()

### Key Utility Categories

The utility functions can be grouped into several categories:

| Category | Functions | Purpose |
|----------|-----------|---------|
| Trajectory Processing | `vehicleTrajectoriesProcessor`, `get_distance` | Process vehicle location data and calculate distances |
| Channel Calculations | `compute_channel_gain`, `compute_channel_condition` | Calculate wireless channel characteristics |
| Signal Calculations | `compute_SINR`, `compute_SNR`, `compute_transmission_rate` | Calculate signal quality and data rates |
| Unit Conversions | `cover_bps_to_Mbps`, `cover_MHz_to_Hz`, `cover_dBm_to_W` | Convert between different units of measurement |
| Random Generation | `generate_channel_fading_gain`, `generate_complex_normal_distribution` | Generate random values for simulation |

Sources: [Environment/utilities.py:281-380](), [Environment/utilities.py:259-267]()

### Usage Flow of Utilities

The utilities work together to model vehicle communication in a network:

```mermaid
flowchart LR
    subgraph "Simulation Process"
        direction TB
        trajectory["Vehicle Trajectory"]
        distance["Distance Calculation"]
        channel["Channel Condition"]
        interference["Interference Calculation"]
        sinr["SINR Computation"]
        rate["Transmission Rate"]
        reward["Reward Calculation"]
    end

    trajectory --> distance
    distance --> channel
    channel --> sinr
    interference --> sinr
    sinr --> rate
    rate --> reward

    class distance,channel,sinr,rate important
```

Sources: [Environment/utilities.py:299-345]()

## Integration of Supporting Systems

The supporting systems work together to enable the functioning of the main components of the repository. Here's how they integrate:

```mermaid
flowchart TD
    subgraph "Main Components"
        env["vehicularNetworkEnv"]
        agents["RL Agents"]
    end

    subgraph "Supporting Systems"
        logging["Logging System"]
        gradient["Gradient Computation"]
        testing["Testing Framework"]
        utilities["Utility Functions"]
    end

    env --> utilities
    agents --> gradient
    env & agents --> logging
    testing --> env
    testing --> agents
    testing --> gradient

    class env,agents,logging,gradient,utilities,testing important
```

Sources: [Log/logger.py:1-34](), [Agents/MAD4PG/gradient.py:1-1097](), [Environment/utilities.py:1-429](), [Agents/MAD4PG/agent_test.py:1-66]()

This diagram shows how the supporting systems enable and interact with the main components of the repository.

---

# Page: Logging

# Logging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Log/logger.py](Log/logger.py)

</details>



This page documents the logging system used in the Game-Theoretic Deep Reinforcement Learning repository. The logging system provides a structured way to record experiment results, debug information, and application events during the execution of reinforcement learning algorithms in the vehicular network environment.

## Overview

The logging system is implemented using Python's built-in `logging` module, with a focus on rotating log files to manage disk space while preserving historical data. The system creates daily log files that contain timestamped entries with severity levels, enabling comprehensive tracking of experiment execution.

```mermaid
graph TD
    subgraph "Application Components"
        rl["RL Agents<br>(MADDPG, MAD4PG, etc.)"]
        env["vehicularNetworkEnv"]
        loop["EnvironmentLoop"]
        exp["Experiment Orchestration"]
    end
    
    subgraph "Logging System"
        logger["myapp Logger"]
        formatter["Log Formatter"]
        handler["TimedRotatingFileHandler"]
        logfiles["Log Files<br>(Rotated Daily)"]
    end
    
    rl -->|"log events"| logger
    env -->|"log events"| logger
    loop -->|"log events"| logger
    exp -->|"log events"| logger
    
    logger --> formatter
    formatter --> handler
    handler --> logfiles
```

Sources: [Log/logger.py:1-34]()

## Logging Configuration

The logging system is configured in `logger.py` and provides a centralized logger named `'myapp'` that can be accessed throughout the application. The configuration sets up time-based log rotation to manage log file size and organization.

### Logger Setup

The main application logger is initialized with the name `'myapp'` and configured at the `DEBUG` level, which allows for capturing detailed information during execution.

```mermaid
graph TD
    subgraph "Logger Configuration"
        init["Initialize logging.basicConfig()"]
        create["Create 'myapp' logger"]
        level["Set DEBUG level"]
        handler["Create TimedRotatingFileHandler"]
        format["Configure log formatter"]
        attach["Attach handler to logger"]
    end
    
    init --> create
    create --> level
    level --> handler
    handler --> format
    format --> attach
```

Sources: [Log/logger.py:11-16](), [Log/logger.py:31-33]()

### Log Rotation and Retention

The logging system uses a `TimedRotatingFileHandler` to manage log files:

- Log files rotate every minute (configured with `when='M', interval=1`)
- The system retains up to 3 previous log files (`backupCount=3`)
- Log files are named with a timestamp suffix in the format `YYYY-MM-DD_HH-MM-SS.log`

This rotation scheme ensures that log files don't grow indefinitely while preserving recent historical data for analysis.

Sources: [Log/logger.py:18-29]()

### Log Format

Each log entry follows a standardized format:

```
timestamp | logger_name: log_level message
```

For example:
```
2023-07-15 14:30:45,123 | myapp       : INFO     Agent initialized with parameters X, Y, Z
```

This format provides context for each log entry, making it easier to filter and analyze logs during and after experiments.

Sources: [Log/logger.py:31-32]()

### Log Directory Structure

Logs are stored in a dedicated directory named `"log-day"` in the application's current working directory. The system automatically creates this directory if it doesn't exist.

```
root/
└── log-day/
    ├── sec.log                       # Current log file
    ├── sec.log.2023-07-15_14-30-00.log  # Rotated log file 1
    ├── sec.log.2023-07-15_14-29-00.log  # Rotated log file 2
    └── sec.log.2023-07-15_14-28-00.log  # Rotated log file 3
```

Sources: [Log/logger.py:5-9](), [Log/logger.py:21-22]()

## Using the Logger

The application logger can be accessed from any part of the codebase by importing and referencing the `myapp` logger instance. The logger supports multiple logging levels, allowing for granular control over log verbosity.

### Accessing the Logger

To use the logger in application code:

```python
from Log.logger import myapp as logger

# Then use the logger
logger.debug("Detailed information for debugging")
logger.info("Confirmation that things are working as expected")
logger.warning("An indication that something unexpected happened")
logger.error("A more serious problem that prevented the program from executing some function")
logger.critical("A very serious error that might prevent the program from continuing")
```

### Logging Levels

The logger supports the standard Python logging levels, in increasing order of severity:

| Level | Numeric Value | Purpose |
|-------|---------------|---------|
| DEBUG | 10 | Detailed information for diagnosing problems |
| INFO | 20 | Confirmation that things are working as expected |
| WARNING | 30 | Indication that something unexpected happened |
| ERROR | 40 | Serious problem that prevented some function from working |
| CRITICAL | 50 | Very serious error that might prevent program continuation |

The current configuration sets the minimum logging level to `DEBUG`, so all log messages will be recorded.

Sources: [Log/logger.py:16]()

## Integration with System Components

The logging system integrates with various components of the Game-Theoretic Deep Reinforcement Learning system to record experiment progress, agent performance, and environment state changes.

```mermaid
sequenceDiagram
    participant Experiment as "Experiment Orchestration"
    participant Agent as "RL Agent"
    participant Environment as "vehicularNetworkEnv"
    participant Logger as "myapp Logger"
    participant Files as "Log Files"
    
    Experiment->>Logger: Log experiment start
    Logger->>Files: Write to current log file
    
    loop For each episode
        Experiment->>Agent: Initialize
        Agent->>Logger: Log initialization parameters
        Logger->>Files: Write to current log file
        
        loop For each step
            Agent->>Environment: Take action
            Environment->>Logger: Log state transition
            Logger->>Files: Write to current log file
            Environment->>Agent: Return observation/reward
            Agent->>Logger: Log learning updates
            Logger->>Files: Write to current log file
        end
        
        Experiment->>Logger: Log episode results
        Logger->>Files: Write to current log file
        
        Note over Logger,Files: Log rotation may occur based on time
    end
    
    Experiment->>Logger: Log experiment completion
    Logger->>Files: Write to current log file
```

Sources: [Log/logger.py:1-34]()

## Relationship to Other System Components

The logging system is part of the supporting infrastructure for the Game-Theoretic Deep Reinforcement Learning framework and directly interacts with all major system components.

```mermaid
graph TD
    subgraph "Core Components"
        env["vehicularNetworkEnv"]
        agents["RL Agents"]
        loop["EnvironmentLoop"]
        experiment["Experiment Orchestration"]
    end
    
    subgraph "Supporting Systems"
        logging["Logging System"]
        gradient["Gradient Computation"]
        testing["Testing Framework"]
    end
    
    env -->|"logs state transitions"| logging
    agents -->|"logs learning progress"| logging
    loop -->|"logs episode information"| logging
    experiment -->|"logs experiment results"| logging
    
    env --- gradient
    agents --- gradient
    gradient --- logging
    
    env --- testing
    agents --- testing
    testing -->|"logs test results"| logging
```

Sources: [Log/logger.py:1-34]()

## Best Practices

When using the logging system in the repository, consider the following best practices:

1. Use appropriate log levels based on the importance of the information
2. Include relevant context in log messages (e.g., agent ID, episode number, time step)
3. Log important metrics and state transitions to enable post-experiment analysis
4. For extensive debugging, use the DEBUG level; for production runs, consider setting a higher minimum level

For information about testing and how it relates to logging, see [Testing](#5.3).

---

# Page: Gradient Computation

# Gradient Computation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Agents/MAD4PG/agent_test.py](Agents/MAD4PG/agent_test.py)
- [Agents/MAD4PG/gradient.py](Agents/MAD4PG/gradient.py)
- [Test/tempCodeRunnerFile.py](Test/tempCodeRunnerFile.py)

</details>



## Purpose and Scope

This document details the gradient computation utilities used within the Game-Theoretic Deep Reinforcement Learning system. These utilities form a critical component of the learning process for the reinforcement learning agents, particularly for the Multi-Agent Distributed Deep Deterministic Policy Gradient (MAD4PG) implementation. Gradient computation enables the optimization of neural network parameters by calculating how the network's loss changes with respect to its weights.

The gradient computation system described here is based on TensorFlow's automatic differentiation capabilities, with customizations for the specific needs of multi-agent reinforcement learning in vehicular edge computing environments.

For information about how these gradient calculations are used in specific learning algorithms, see [Reinforcement Learning Agents](#3).

Sources: [Agents/MAD4PG/gradient.py:15-53]()

## Gradient Computation in the Learning System

Gradient computation sits at the core of how the reinforcement learning agents learn and improve. It provides the mathematical foundation for updating neural network parameters based on experience.

```mermaid
flowchart TD
    subgraph "Learning Process"
        experience["Experience Collection"] --> replayBuffer["Replay Buffer"]
        replayBuffer --> sampling["Batch Sampling"]
        sampling --> loss["Loss Computation"]
        loss --> gradientCalc["Gradient Computation"]
        gradientCalc --> paramUpdate["Parameter Updates"]
        paramUpdate --> neuralNetwork["Updated Neural Networks"]
    end
    
    subgraph "Gradient Computation Components"
        tape["GradientTape"] --> record["Record Operations"]
        record --> compute["Compute Gradients"]
        compute --> optimize["Optimization Step"]
    end
    
    loss --> tape
    optimize --> paramUpdate
```

Sources: [Agents/MAD4PG/gradient.py:730-738](), [Agents/MAD4PG/gradient.py:829-832]()

## Key Components

### GradientTape

The `GradientTape` class is the central component of the gradient computation system. It records operations for automatic differentiation and can compute gradients of recorded operations with respect to trainable variables or specified inputs.

```mermaid
classDiagram
    class GradientTape {
        -_tape: Tape
        -_persistent: bool
        -_watch_accessed_variables: bool
        -_watched_variables: tuple
        -_recording: bool
        +__init__(persistent, watch_accessed_variables)
        +__enter__()
        +__exit__(typ, value, traceback)
        +_push_tape()
        +_pop_tape()
        +watch(tensor)
        +stop_recording()
        +reset()
        +watched_variables()
        +gradient(target, sources, output_gradients, unconnected_gradients)
        +jacobian(target, sources, unconnected_gradients, parallel_iterations, experimental_use_pfor)
        +batch_jacobian(target, source, unconnected_gradients, parallel_iterations, experimental_use_pfor)
    }
```

The `GradientTape` provides several key functionalities:

1. **Operation Recording**: Records operations performed inside its context for later differentiation
2. **Variable Watching**: Automatically tracks trainable variables or manually watched tensors
3. **Gradient Computation**: Calculates gradients of target expressions with respect to source variables
4. **Jacobian Computation**: Calculates Jacobian matrices for more complex function differentiation
5. **Persistence Control**: Can be configured as persistent to allow multiple gradient computations

Usage example:
```python
with tf.GradientTape() as tape:
    tape.watch(input_tensor)
    output = neural_network(input_tensor)
    loss = loss_function(output, target)
gradients = tape.gradient(loss, neural_network.trainable_variables)
```

Sources: [Agents/MAD4PG/gradient.py:737-812](), [Agents/MAD4PG/gradient.py:834-852]()

### Gradient Functions

The gradient module includes several utility functions for gradient computation:

```mermaid
flowchart LR
    subgraph "Gradient Utility Functions"
        gradFunc["gradients_function()"] -->|"Computes gradients"| valGrad["val_and_grad_function()"]
        valGrad -->|"Returns value and gradient"| makeVjp["make_vjp()"]
        makeVjp -->|"Vector-Jacobian product"| implicitGrad["implicit_grad()"]
        implicitGrad -->|"Auto-differentiation"| implicitValGrad["implicit_val_and_grad()"]
    end
    
    subgraph "Support Functions"
        aggregate["_aggregate_grads()"] -->|"Combines gradients"| recordGrad["record_gradient()"]
        tape["Tape Management"] -->|"Controls recording"| mustRecord["_must_record_gradient()"]
        flatten["flatten_nested_indexed_slices()"] -->|"Handles sparse gradients"| aggregateSlices["aggregate_indexed_slices_gradients()"]
    end
    
    gradFunc --- aggregate
    makeVjp --- tape
```

These utility functions provide different ways to compute gradients:

1. `gradients_function`: Returns a function that differentiates a given function with respect to specified parameters
2. `val_and_grad_function`: Returns both the function value and its gradient
3. `make_vjp`: Creates a function that computes both the result and a vector-Jacobian product function
4. `implicit_grad` and `implicit_val_and_grad`: Differentiate functions with respect to variables accessed during execution

Sources: [Agents/MAD4PG/gradient.py:344-414](), [Agents/MAD4PG/gradient.py:449-513](), [Agents/MAD4PG/gradient.py:517-590]()

## Gradient Types and Handling

The gradient computation system handles different types of gradients, including dense tensors and sparse indexed slices:

```mermaid
flowchart TB
    subgraph "Gradient Types"
        dense["Dense Gradients (Tensors)"]
        sparse["Sparse Gradients (IndexedSlices)"]
    end
    
    subgraph "Gradient Operations"
        aggregate["Aggregation"]
        compute["Computation"]
        convert["Type Conversion"]
    end
    
    dense --> compute
    sparse --> flatten["flatten_nested_indexed_slices()"]
    flatten --> aggregateSlices["aggregate_indexed_slices_gradients()"]
    aggregateSlices --> aggregate
    dense --> aggregate
    
    compute --> result["Final Gradients"]
    aggregate --> result
```

The system includes specialized functions for handling sparse gradients, which are common when working with embeddings or variable-sized inputs:

1. `flatten_nested_indexed_slices`: Flattens nested `IndexedSlices` structures
2. `aggregate_indexed_slices_gradients`: Combines multiple sparse gradient contributions
3. `_aggregate_grads`: Combines gradients from multiple sources (both dense and sparse)

Sources: [Agents/MAD4PG/gradient.py:593-651]()

## Integration with MAD4PG Agent

The gradient computation functionality is integrated into the MAD4PG agent's learning process. The agent uses the gradient tools to optimize both actor and critic networks during training.

```mermaid
flowchart TD
    subgraph "MAD4PG Learning Process"
        experience["Experience Collection"] --> buffer["Replay Buffer"]
        buffer --> sample["Sample Batch"]
        sample --> target["Compute Target Values"]
        target --> lossCalc["Calculate Critic Loss"]
        lossCalc --> criticGrad["Compute Critic Gradients"]
        criticGrad --> updateCritic["Update Critic Network"]
        updateCritic --> actorLoss["Calculate Actor Loss"]
        actorLoss --> actorGrad["Compute Actor Gradients"]
        actorGrad --> updateActor["Update Actor Network"]
    end
    
    subgraph "Gradient Computation"
        criticTape["GradientTape for Critic"]
        actorTape["GradientTape for Actor"]
        criticGrad --- criticTape
        actorGrad --- actorTape
    end
```

During the learning process:

1. Actor and critic networks are updated using gradient-based optimization
2. `GradientTape` instances record operations for the actor and critic networks separately
3. Gradients are computed with respect to the network parameters
4. Optimizers apply the gradients to update the networks

Sources: [Agents/MAD4PG/agent_test.py:36-53]()

## Advanced Gradient Computation

### Jacobian and Batch Jacobian

For more complex gradient computations, the system provides Jacobian calculation capabilities:

```mermaid
flowchart LR
    subgraph "Jacobian Computation"
        jacobian["jacobian()"] -->|"Computes full Jacobian"| target["Target Tensor"]
        jacobian --> sources["Source Tensors"]
        
        batchJacobian["batch_jacobian()"] -->|"Computes per-example Jacobians"| bTarget["Batched Target"]
        batchJacobian --> bSource["Batched Source"]
    end
    
    subgraph "Implementation Strategies"
        pfor["Parallel For Loop"] -->|"Vectorized computation"| jacobian
        whileLoop["Sequential While Loop"] -->|"Fallback implementation"| jacobian
    end
```

The Jacobian functions compute matrices of all first-order partial derivatives:

1. `jacobian`: Computes the Jacobian matrix of a target tensor with respect to source tensors
2. `batch_jacobian`: Computes and stacks per-example Jacobians, useful for batched inputs

The system uses parallel for loop (pfor) by default to vectorize Jacobian computations, with a sequential while loop as a fallback option.

Sources: [Agents/MAD4PG/gradient.py:1098-1212](), [Agents/MAD4PG/gradient.py:1214-1364]()

## Implementation Details

### Tape Management

The gradient computation system carefully manages the tape to ensure proper operation recording and gradient computation:

```mermaid
flowchart TD
    subgraph "Tape Lifecycle"
        create["Create GradientTape"] --> enter["Enter Context (__enter__)"]
        enter --> push["Push Tape (_push_tape)"]
        push --> record["Record Operations"]
        record --> pop["Pop Tape (_pop_tape)"]
        pop --> exit["Exit Context (__exit__)"]
    end
    
    subgraph "Special Operations"
        persistent["Persistent Tape"] -->|"Allows multiple gradient calls"| reuse["Reuse Tape"]
        watch["Watch Tensors"] -->|"Track specific tensors"| record
        stopRec["stop_recording()"] -->|"Temporarily pause"| resume["Resume Recording"]
        reset["reset()"] -->|"Clear tape"| newTape["New Tape"]
    end
```

The tape system includes mechanisms for:

1. Pushing and popping tapes to manage the recording context
2. Watching variables and tensors to track their operations
3. Controlling recording status (start/stop/reset)
4. Managing tape persistence for multiple gradient computations

Sources: [Agents/MAD4PG/gradient.py:854-893](), [Agents/MAD4PG/gradient.py:920-986]()

### Vector Space Operations

The gradient system defines a vector space with operations for handling different types of tensors and gradient structures:

```mermaid
flowchart LR
    subgraph "Vector Space"
        numElements["_num_elements()"] -->|"Count tensor elements"| vspace["_default_vspace"]
        aggregate["_aggregate_grads()"] -->|"Combine gradients"| vspace
        zeros["_zeros()"] -->|"Create zeros tensor"| vspace
        ones["_ones()"] -->|"Create ones tensor"| vspace
    end
    
    vspace -->|"Registered with"| tfEngine["TensorFlow Engine"]
```

The vector space implementation includes:

1. Element counting for tensors and indexed slices
2. Gradient aggregation for combining multiple gradient sources
3. Efficient zeros and ones tensor creation
4. Registration with the TensorFlow engine for optimization

Sources: [Agents/MAD4PG/gradient.py:654-727]()

## Summary

The gradient computation system provides essential functionality for the learning algorithms in the Game-Theoretic Deep Reinforcement Learning framework. It enables automatic differentiation for optimizing neural networks, handles different gradient types, and supports advanced operations like Jacobian computation.

This system is particularly important for the MAD4PG agent, where gradient-based optimization is used to improve both actor and critic networks based on experience in the vehicular network environment.

Sources: [Agents/MAD4PG/gradient.py:737-812](), [Agents/MAD4PG/agent_test.py:36-53]()

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Agents/MAD5PG/actors_test.py](Agents/MAD5PG/actors_test.py)
- [Environment/environment_test.py](Environment/environment_test.py)
- [Test/softmax.py](Test/softmax.py)

</details>



This page provides an overview of the testing framework and approaches used in the Game-Theoretic Deep Reinforcement Learning project. It covers how different components are tested, the testing methodologies employed, and specific examples from the codebase. For information about logging systems used during testing, see [Logging](#5.1).

## Testing Overview

The project implements various testing approaches to validate the functionality of different components:

1. **Environment testing** - Validating the vehicular network environment simulation
2. **Agent component testing** - Testing individual components of reinforcement learning agents
3. **Simple functional tests** - Validating mathematical operations and utilities

```mermaid
graph TD
    subgraph "Testing Framework"
        unitTests["Unit Tests"]
        componentTests["Component Tests"]
        integrationTests["Integration Tests"]
    end
    
    subgraph "Tested Components"
        env["Environment Components"]
        agents["Agent Components"]
        utilities["Utility Functions"]
    end
    
    unitTests -->|"Tests"| utilities
    componentTests -->|"Tests"| env
    componentTests -->|"Tests"| agents
    integrationTests -->|"Tests agent-environment interaction"| env
    integrationTests -->|"Tests agent-environment interaction"| agents
```
*Figure 1: Testing Framework Overview*

Sources: [Environment/environment_test.py](), [Agents/MAD5PG/actors_test.py](), [Test/softmax.py]()

## Test Implementation

The project uses Python's testing frameworks, including `absltest` from Google's Abseil library for structured testing, as well as standalone test scripts for simpler validations.

### Environment Testing

Environment testing focuses on validating the vehicular network environment by creating test instances, generating random actions, and verifying reward computation.

```mermaid
sequenceDiagram
    participant Test as "environment_test.py"
    participant MakeEnv as "get_default_environment()"
    participant Env as "vehicularNetworkEnv"
    participant EnvSpec as "make_environment_spec()"
    participant ActionGen as "generate_random_action()"
    
    Test->>MakeEnv: Call
    MakeEnv-->>Test: Return environment instance
    Test->>EnvSpec: Create environment spec
    EnvSpec-->>Test: Return action/observation specs
    Test->>ActionGen: Generate random action
    ActionGen-->>Test: Return random action
    Test->>Env: compute_reward(action)
    Env-->>Test: Set internal reward
    Test->>Env: Access _reward
    Env-->>Test: Return reward value
```
*Figure 2: Environment Testing Sequence*

Sources: [Environment/environment_test.py:14-23]()

The environment test script demonstrates:
1. Creating a default environment instance
2. Generating an environment specification
3. Creating random actions based on the action space
4. Computing rewards for these random actions
5. Verifying the reward value

### Agent Component Testing

Agent component tests validate the functionality of reinforcement learning agents and their components, such as the actor classes for decision-making.

```mermaid
classDiagram
    class ActorTest {
        +test_feedforward()
    }
    
    class FeedForwardActor {
        -policy_networks
        -edge_number
        -edge_action_size
    }
    
    class EnvironmentLoop {
        -environment
        -actor
        +run(num_episodes)
    }
    
    ActorTest --> FeedForwardActor: tests
    ActorTest --> EnvironmentLoop: creates
    EnvironmentLoop --> FeedForwardActor: uses
```
*Figure 3: Agent Testing Class Relationship*

Sources: [Agents/MAD5PG/actors_test.py:11-36]()

The actor test (`Agents/MAD5PG/actors_test.py`) demonstrates:
1. Loading a pre-saved environment from a pickle file
2. Creating policy networks for the actors
3. Instantiating a `FeedForwardActor` with the policy networks
4. Creating an `EnvironmentLoop` that connects the actor and environment
5. Running the loop for a specified number of episodes
6. Using the `absltest` framework to structure the test

### Utility Function Testing

Simple test scripts are used to validate mathematical operations and utility functions used throughout the codebase.

```mermaid
graph TD
    subgraph "Utility Test Example"
        input["Input Array: [1, 2, 3]"] 
        softmax["Apply Softmax: np.exp(a) / np.sum(np.exp(a))"]
        output["Output: Probability Distribution"]
        verification["Verify Sum = 1"]
    end
    
    input --> softmax
    softmax --> output
    output --> verification
```
*Figure 4: Softmax Function Test Flow*

Sources: [Test/softmax.py:1-8]()

The softmax test (`Test/softmax.py`) demonstrates:
1. Creating a test array `[1, 2, 3]`
2. Applying the softmax function to convert values to a probability distribution
3. Verifying that the resulting distribution sums to 1

## Test Execution Model

The test execution process follows different patterns depending on the test type.

```mermaid
graph TD
    subgraph "Test Execution Paths"
        abslTest["absltest-based Test"] 
        standaloneTest["Standalone Test Script"]
    end
    
    subgraph "Execution"
        pythonCmd["python script.py"]
        abslMain["absltest.main()"]
        directExecution["Direct Script Execution"]
    end
    
    subgraph "Results"
        structuredOutput["Structured Test Results"]
        printOutput["Print Statement Output"]
    end
    
    abslTest --> abslMain
    abslMain --> structuredOutput
    standaloneTest --> directExecution
    directExecution --> printOutput
    pythonCmd --> abslTest
    pythonCmd --> standaloneTest
```
*Figure 5: Test Execution Model*

Sources: [Agents/MAD5PG/actors_test.py:35-36](), [Environment/environment_test.py:14-23](), [Test/softmax.py:1-8]()

## Component Test Relationships

The testing framework validates different components of the system with dedicated test files.

| Component Type | Test File | Testing Framework | Components Tested |
|----------------|-----------|-------------------|-------------------|
| Environment | environment_test.py | Standalone script | vehicularNetworkEnv, environment spec generation, reward computation |
| Agent | actors_test.py | absltest | FeedForwardActor, policy networks, EnvironmentLoop |
| Utility | softmax.py | Standalone script | Softmax function implementation |

Sources: [Environment/environment_test.py](), [Agents/MAD5PG/actors_test.py](), [Test/softmax.py]()

## System Testing Relationships

The following diagram illustrates how testing components relate to the main system architecture:

```mermaid
graph TD
    subgraph "Test Components"
        envTest["environment_test.py"]
        actorTest["actors_test.py"]
        utilTest["softmax.py"]
    end
    
    subgraph "System Components"
        env["vehicularNetworkEnv"]
        actor["FeedForwardActor"]
        loop["EnvironmentLoop"]
        config["vehicularNetworkEnvConfig"]
        util["Utilities"]
    end
    
    envTest -->|"Tests"| env
    envTest -->|"Indirectly tests"| config
    actorTest -->|"Tests"| actor
    actorTest -->|"Tests"| loop
    actorTest -->|"Indirectly tests"| env
    utilTest -->|"Tests"| util
    
    loop -->|"Connects"| env
    loop -->|"Connects"| actor
    config -->|"Configures"| env
    util -->|"Supports"| env
    util -->|"Supports"| actor
```
*Figure 6: Test to System Component Relationships*

Sources: [Environment/environment_test.py](), [Agents/MAD5PG/actors_test.py](), [Test/softmax.py]()

## Running Tests

To run tests in this project:

1. **For absltest-based tests**:
   ```bash
   python Agents/MAD5PG/actors_test.py
   ```

2. **For standalone test scripts**:
   ```bash
   python Environment/environment_test.py
   python Test/softmax.py
   ```

Note that some tests may require specific system paths to be set correctly, as seen in the import statements at the beginning of test files.

Sources: [Environment/environment_test.py:1-4](), [Agents/MAD5PG/actors_test.py:1-2]()

## Current Test Coverage

The current test coverage focuses on:

1. **Environment simulation** - Testing the creation, specification, and reward computation of the vehicular network environment
2. **Agent components** - Testing the actor component of the MAD5PG agent
3. **Utility functions** - Testing mathematical operations like softmax

While these tests provide validation for key components, the test coverage could be expanded to include more comprehensive testing of other agents (DDPG, D4PG, MADDPG, OptRes, RA) and environment components.

Sources: [Environment/environment_test.py](), [Agents/MAD5PG/actors_test.py](), [Test/softmax.py]()