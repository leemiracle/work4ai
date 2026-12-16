<!-- source: DeepWiki mcp.deepwiki.com · repo neardws/Game-Theoretic-Deep-Reinforcement-Learning · page 2 Environment · fetched 2026-12-07 -->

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

