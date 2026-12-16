<!-- source: DeepWiki mcp.deepwiki.com · repo opendilab/DI-smartcross · extra page CityflowEnv Implementation · fetched 2026-12-07 -->

# CityflowEnv Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [smartcross/envs/cityflow_env.py](smartcross/envs/cityflow_env.py)
- [smartcross/envs/tests/test_cityflow_env.py](smartcross/envs/tests/test_cityflow_env.py)
- [smartcross/policy/tests/test_policy.py](smartcross/policy/tests/test_policy.py)

</details>



This document provides a detailed technical explanation of the `CityflowEnv` class, which wraps the CityFlow traffic simulator to provide a standard reinforcement learning environment interface compatible with DI-engine. This implementation handles configuration parsing, traffic signal phase management, observation collection, reward calculation, and action execution for CityFlow-based traffic control scenarios.

For information about the SUMO-based environment implementation, see [SumoEnv Implementation](#2.1.1). For the specific Grid 2x3 environment configuration, see [Grid Environment](#2.2.2). For general environment concepts, see [Environments](#2).

**Sources:** [smartcross/envs/cityflow_env.py:1-255]()

## Class Overview

The `CityflowEnv` class is registered with DI-engine's `ENV_REGISTRY` as `'cityflow_env'` and implements the `BaseEnv` interface. It manages the complete lifecycle of a CityFlow-based traffic simulation for reinforcement learning, including configuration parsing, state observation, action execution, and reward calculation.

**Class Diagram: CityflowEnv Structure**

```mermaid
classDiagram
    class BaseEnv {
        <<interface>>
        +reset() Any
        +step(action) BaseEnvTimestep
        +close() None
        +seed(seed) None
    }
    
    class CityflowEnv {
        -_cfg: Dict
        -_config_path: str
        -_obs_type: List
        -_eng: cityflow.Engine
        -_crossings: List
        -_crossing_in_roads: Dict
        -_crossing_out_roads: Dict
        -_crossing_phases: Dict
        -_current_phases: Dict
        -_road_lanes: Dict
        -_observation_space: gym.spaces.Box
        -_action_space: gym.spaces.MultiDiscrete
        -_reward_space: gym.spaces.Box
        +__init__(cfg)
        +reset() ndarray
        +step(action) BaseEnvTimestep
        +close() None
        +seed(seed) None
        -_parse_config_file() None
        -_init_info() None
        -_get_obs() Dict
        -_get_reward() Dict
        -_simulate(action) None
        +observation_space gym.spaces.Space
        +action_space gym.spaces.Space
        +reward_space gym.spaces.Space
    }
    
    class cityflow_Engine {
        +reset() None
        +next_step() None
        +set_tl_phase(id, phase) None
        +get_lane_vehicle_count() Dict
        +get_lane_waiting_vehicle_count() Dict
        +set_random_seed(seed) None
    }
    
    BaseEnv <|-- CityflowEnv
    CityflowEnv --> cityflow_Engine : uses
```

**Sources:** [smartcross/envs/cityflow_env.py:33-255]()

## Initialization and Configuration

The `CityflowEnv` constructor accepts a configuration dictionary containing essential parameters for the simulation environment. Key configuration parameters include:

| Parameter | Type | Purpose |
|-----------|------|---------|
| `config_path` | str | Path to CityFlow JSON configuration file |
| `obs_type` | List[str] | Observation components to include |
| `max_episode_duration` | int | Maximum simulation timesteps per episode |
| `green_duration` | int | Duration of green phase in simulation steps |
| `yellow_duration` | int | Duration of yellow transition phase |
| `red_duration` | int | Duration of red clearance phase |
| `from_discrete` | bool | Whether to convert discrete actions to multi-discrete |

During initialization, the environment performs two critical setup operations:

1. **Configuration File Parsing** via `_parse_config_file()`: Extracts network topology and traffic signal phase information
2. **Space Initialization** via `_init_info()`: Configures observation, action, and reward spaces based on the parsed configuration

**Sources:** [smartcross/envs/cityflow_env.py:36-48]()

## Configuration File Parsing

The `_parse_config_file()` method performs a two-level parsing operation to extract the complete traffic network structure:

**Configuration Parsing Flow**

```mermaid
graph TB
    ConfigPath["config_path<br/>(CityFlow config JSON)"]
    MainConfig["Main Config File<br/>file_config"]
    RoadnetFile["roadnetFile<br/>(network topology)"]
    RoadnetConfig["Roadnet Config<br/>roadnet_config"]
    
    InRoads["_crossing_in_roads<br/>(incoming roads per crossing)"]
    OutRoads["_crossing_out_roads<br/>(outgoing roads per crossing)"]
    Phases["_crossing_phases<br/>(G/Y/R phase mappings)"]
    RoadLanes["_road_lanes<br/>(lane IDs per road)"]
    Crossings["_crossings<br/>(list of crossing IDs)"]
    
    ConfigPath --> MainConfig
    MainConfig --> RoadnetFile
    RoadnetFile --> RoadnetConfig
    
    RoadnetConfig --> InRoads
    RoadnetConfig --> OutRoads
    RoadnetConfig --> Phases
    RoadnetConfig --> RoadLanes
    RoadnetConfig --> Crossings
    
    InRoads -.used by.-> GetObs["_get_obs()"]
    OutRoads -.used by.-> GetReward["_get_reward()"]
    Phases -.used by.-> Simulate["_simulate()"]
    RoadLanes -.used by.-> InitInfo["_init_info()"]
    Crossings -.used by.-> All["All methods"]
```

### Key Parsing Operations

1. **Main Configuration**: Reads the CityFlow config file to locate the roadnet file and determine if RL traffic light control is enabled via `rlTrafficLight` flag
2. **Roadnet Parsing**: Extracts intersection (crossing) definitions from the roadnet configuration
3. **Road Classification**: For each non-virtual crossing, classifies roads as incoming or outgoing based on ID numbering patterns
4. **Phase Extraction**: Categorizes traffic light phases into Green (G), Yellow (Y), and Red (R) based on the number of available road links:
   - Green phases: > 4 available road links
   - Yellow phases: exactly 4 available road links  
   - Red phases: 0 available road links
5. **Lane Mapping**: Constructs a mapping from road IDs to their constituent lane IDs

**Sources:** [smartcross/envs/cityflow_env.py:49-99]()

## Space Initialization

The `_init_info()` method constructs the observation, action, and reward spaces based on the parsed configuration and the specified observation types:

**Observation Space Construction**

The observation dimension is calculated by summing the contributions from each observation type:

| Observation Type | Dimension Contribution | Description |
|------------------|------------------------|-------------|
| `'phase'` | Sum of green phases per crossing | One-hot encoding of current phase |
| `'lane_vehicle_num'` | Total incoming lanes across all crossings | Vehicle count per lane |
| `'lane_waiting_vehicle_num'` | Total incoming lanes across all crossings | Waiting vehicle count per lane |

The resulting `_observation_space` is a `gym.spaces.Box` with shape `(obs_len,)` and dtype `float32`, bounded by `[0, 100]`.

**Action Space Construction**

The action space is defined as a `gym.spaces.MultiDiscrete` where each element corresponds to the number of green phases available at each crossing. This enables independent phase selection for each traffic signal.

**Reward Space Construction**

The reward space is a single-dimensional `gym.spaces.Box` bounded by `[-inf, 0]`, reflecting the negative reward formulation based on waiting vehicles.

**Sources:** [smartcross/envs/cityflow_env.py:100-119]()

## Episode Lifecycle

The environment implements the standard RL episode lifecycle through the `reset()` and `step()` methods, with proper initialization and termination handling.

**Episode Execution Sequence**

```mermaid
sequenceDiagram
    participant Agent as "RL Agent"
    participant Env as "CityflowEnv"
    participant Engine as "cityflow.Engine"
    participant Parse as "_parse_config_file()"
    participant Init as "_init_info()"
    
    Note over Agent,Init: Initialization Phase
    Agent->>Env: __init__(cfg)
    Env->>Engine: cityflow.Engine(config_path)
    Env->>Parse: _parse_config_file()
    Parse-->>Env: Network topology extracted
    Env->>Init: _init_info()
    Init-->>Env: Spaces configured
    
    Note over Agent,Engine: Episode Start
    Agent->>Env: reset()
    Env->>Engine: reset()
    Env->>Engine: set_tl_phase(cross, phase_0) for each crossing
    Env->>Env: _get_obs()
    Env-->>Agent: initial observation (ndarray)
    
    Note over Agent,Engine: Episode Execution Loop
    loop Until done
        Agent->>Env: step(action)
        Env->>Env: _simulate(action)
        Env->>Engine: set_tl_phase() + next_step() sequences
        Env->>Env: _get_obs()
        Env->>Env: _get_reward()
        Env-->>Agent: BaseEnvTimestep(obs, reward, done, info)
    end
    
    Note over Agent,Engine: Episode Termination
    Env->>Env: close()
```

### Reset Operation

The `reset()` method initializes a new episode by:

1. Calling `self._eng.reset()` to reset the CityFlow engine
2. Resetting internal counters: `_total_duration` and `_total_reward`
3. Initializing all traffic signals to their first green phase (index 0)
4. Collecting the initial observation via `_get_obs()`
5. Converting the observation to a numpy array via `squeeze_obs()` utility

**Sources:** [smartcross/envs/cityflow_env.py:203-214]()

### Step Operation

The `step()` method executes one RL timestep:

1. Converts discrete actions to multi-discrete if `from_discrete=True` using the `d2md()` helper function
2. Executes the simulation via `_simulate(action)`
3. Collects the new observation via `_get_obs()`
4. Calculates the reward via `_get_reward()`
5. Determines episode termination when `_total_duration > _max_episode_duration`
6. Returns a `BaseEnvTimestep` containing observation, reward, done flag, and info dictionary
7. If the episode is done, stores `final_eval_reward` in info and calls `close()`

**Sources:** [smartcross/envs/cityflow_env.py:216-231]()

## Observation Collection

The `_get_obs()` method constructs observation dictionaries for each crossing based on the configured observation types. The observation is structured as a dictionary with crossing IDs as keys and feature lists as values.

**Observation Collection Flow**

```mermaid
graph LR
    GetObs["_get_obs()"]
    
    subgraph "Observation Components"
        Phase["Phase Component<br/>if 'phase' in obs_type"]
        VehicleNum["Vehicle Count<br/>if 'lane_vehicle_num'"]
        WaitingNum["Waiting Vehicles<br/>if 'lane_waiting_vehicle_num'"]
    end
    
    subgraph "Data Sources"
        CurrentPhases["_current_phases<br/>(phase state)"]
        EngineVehicle["_eng.get_lane_vehicle_count()<br/>(CityFlow API)"]
        EngineWaiting["_eng.get_lane_waiting_vehicle_count()<br/>(CityFlow API)"]
    end
    
    subgraph "Network Structure"
        CrossingPhases["_crossing_phases<br/>(phase definitions)"]
        CrossingInRoads["_crossing_in_roads<br/>(incoming roads)"]
        RoadLanes["_road_lanes<br/>(lane mappings)"]
    end
    
    GetObs --> Phase
    GetObs --> VehicleNum
    GetObs --> WaitingNum
    
    Phase --> CurrentPhases
    Phase --> CrossingPhases
    
    VehicleNum --> EngineVehicle
    VehicleNum --> CrossingInRoads
    VehicleNum --> RoadLanes
    
    WaitingNum --> EngineWaiting
    WaitingNum --> CrossingInRoads
    WaitingNum --> RoadLanes
    
    GetObs -.returns.-> ObsDict["obs: Dict[crossing_id, List[float]]"]
```

### Observation Components

**Phase Component** (`'phase'` in `obs_type`):
- One-hot encoding of the current green phase for each crossing
- Dimension: Number of available green phases at the crossing
- Implementation: [smartcross/envs/cityflow_env.py:122-127]()

**Lane Vehicle Count** (`'lane_vehicle_num'` in `obs_type`):
- Total number of vehicles in each incoming lane
- Retrieved via `_eng.get_lane_vehicle_count()` API call
- Filtered to include only lanes belonging to incoming roads
- Implementation: [smartcross/envs/cityflow_env.py:128-135]()

**Lane Waiting Vehicle Count** (`'lane_waiting_vehicle_num'` in `obs_type`):
- Number of waiting (stopped) vehicles in each incoming lane
- Retrieved via `_eng.get_lane_waiting_vehicle_count()` API call
- Filtered to include only lanes belonging to incoming roads
- Implementation: [smartcross/envs/cityflow_env.py:136-143]()

**Sources:** [smartcross/envs/cityflow_env.py:120-144]()

## Reward Calculation

The `_get_reward()` method implements a pressure-based reward function that encourages balancing traffic flow through each crossing. The reward is calculated per crossing and based on waiting vehicle counts.

**Reward Calculation Logic**

```mermaid
graph TB
    GetReward["_get_reward()"]
    
    WaitingData["_eng.get_lane_waiting_vehicle_count()"]
    
    subgraph "Per Crossing Calculation"
        IncomingSum["Sum waiting vehicles<br/>in incoming roads<br/>(positive contribution)"]
        OutgoingSum["Sum waiting vehicles<br/>in outgoing roads<br/>(negative contribution)"]
        CrossReward["cross_reward = incoming - outgoing"]
    end
    
    FinalReward["reward[cross] = -cross_reward"]
    ReturnDict["Return: Dict[crossing_id, float]"]
    
    GetReward --> WaitingData
    WaitingData --> IncomingSum
    WaitingData --> OutgoingSum
    
    IncomingSum --> CrossReward
    OutgoingSum --> CrossReward
    CrossReward --> FinalReward
    FinalReward --> ReturnDict
```

### Reward Formulation

For each crossing, the reward is computed as:

```
cross_reward = Σ(waiting_vehicles in incoming_lanes) - Σ(waiting_vehicles in outgoing_lanes)
final_reward = -cross_reward
```

This formulation:
- **Penalizes** accumulation of waiting vehicles on incoming roads (congestion entering the crossing)
- **Rewards** accumulation of waiting vehicles on outgoing roads (vehicles successfully passed through)
- **Negates** the difference to produce negative rewards (standard RL convention where higher is better)

The method returns a dictionary mapping crossing IDs to their individual rewards. During the `step()` method, these individual rewards are summed to produce the total environment reward.

**Sources:** [smartcross/envs/cityflow_env.py:146-160]()

## Action Execution and Simulation

The `_simulate()` method is responsible for executing agent actions by managing traffic signal phase transitions and advancing the CityFlow simulation. It handles the complex logic of phase changes including yellow and red clearance periods.

**Action Execution State Machine**

```mermaid
stateDiagram-v2
    [*] --> CheckNoActions: _simulate(action)
    
    CheckNoActions --> NoActionsPath: _no_actions == True
    CheckNoActions --> ComparePhases: _no_actions == False
    
    NoActionsPath --> SimulateTotal: No control
    SimulateTotal --> [*]: R+Y+G duration
    
    ComparePhases --> SamePhase: action == current_phase
    ComparePhases --> ChangedPhase: action != current_phase
    
    SamePhase --> SetGreen: Set green phase
    SetGreen --> SimulateNormal: Simulate R+Y+G
    SimulateNormal --> UpdatePhase: Update _current_phases
    UpdatePhase --> [*]
    
    ChangedPhase --> SetRed: Set red phase (if duration > 0)
    SetRed --> SimulateRed: Simulate R steps
    SimulateRed --> SetYellow: Set yellow phase (if duration > 0)
    SetYellow --> SimulateYellow: Simulate Y steps
    SimulateYellow --> SetNewGreen: Set new green phase
    SetNewGreen --> SimulateGreen: Simulate G steps
    SimulateGreen --> UpdateChanged: Update _current_phases
    UpdateChanged --> [*]
```

### Simulation Phases

**No-Action Mode** (`_no_actions=True`):
- Simulation runs without RL control
- Executes for the full duration: `red_duration + yellow_duration + green_duration`
- Implementation: [smartcross/envs/cityflow_env.py:163-167]()

**Same Phase Continuation**:
- If the selected action matches the current phase, no transition is needed
- Directly sets the green phase and simulates for the full duration
- Implementation: [smartcross/envs/cityflow_env.py:171-176]()

**Phase Change Sequence**:
When changing phases, a safe transition sequence is executed:

1. **Red Clearance Phase** (optional, if `red_duration > 0`):
   - Sets all changing crossings to red phase
   - Simulates for `red_duration` steps
   - Clears intersection before phase change

2. **Yellow Transition Phase** (optional, if `yellow_duration > 0`):
   - Sets changing crossings to yellow phase corresponding to the current (outgoing) phase
   - Simulates for `yellow_duration` steps
   - Provides warning to drivers

3. **Green Execution Phase**:
   - Sets changing crossings to the new green phase
   - Simulates for `green_duration` steps
   - Updates `_current_phases` to reflect the new state

Throughout all phases, `_total_duration` is incremented to track episode progress.

**Sources:** [smartcross/envs/cityflow_env.py:162-202]()

### Engine Interaction

The simulation interacts with the CityFlow engine through two primary APIs:

- `self._eng.set_tl_phase(crossing_id, phase_id)`: Sets the traffic light phase for a specific crossing
- `self._eng.next_step()`: Advances the simulation by one timestep

The phase IDs are obtained from `_crossing_phases[crossing_id]['G'/'Y'/'R']` which map logical phase types to CityFlow phase indices.

## Action Space Conversion

The environment supports both multi-discrete and discrete action representations through helper functions `md2d()` and `d2md()` that convert between the two formats.

**Action Conversion Flow**

```mermaid
graph LR
    DiscreteAction["Discrete Action<br/>(single integer)"]
    MultiDiscreteAction["Multi-Discrete Action<br/>(array of integers)"]
    
    D2MD["d2md(d_action)<br/>Discrete to Multi-Discrete<br/>Base-4 decomposition"]
    MD2D["md2d(md_action)<br/>Multi-Discrete to Discrete<br/>Base-4 composition"]
    
    StepMethod["step(action)"]
    FromDiscreteFlag["from_discrete flag"]
    Simulate["_simulate(action)"]
    
    DiscreteAction --> D2MD
    D2MD --> MultiDiscreteAction
    
    MultiDiscreteAction --> MD2D
    MD2D --> DiscreteAction
    
    StepMethod --> FromDiscreteFlag
    FromDiscreteFlag -->|True| D2MD
    FromDiscreteFlag -->|False| MultiDiscreteAction
    MultiDiscreteAction --> Simulate
```

### Conversion Functions

**Multi-Discrete to Discrete (`md2d`):**
- Converts an array of integers (one per crossing) to a single discrete integer
- Uses base-4 encoding: treats each action as a digit in base-4 representation
- Formula: `result = md_action[0]*4³ + md_action[1]*4² + md_action[2]*4¹ + md_action[3]*4⁰`
- Implementation: [smartcross/envs/cityflow_env.py:15-20]()

**Discrete to Multi-Discrete (`d2md`):**
- Converts a single discrete integer back to an array of 4 integers
- Uses base-4 decomposition with modulo and integer division
- Returns array in proper order (reverses during construction)
- Implementation: [smartcross/envs/cityflow_env.py:23-30]()

These conversions enable compatibility with RL algorithms that require discrete action spaces (e.g., DQN) while maintaining the underlying multi-crossing structure. The conversion is controlled by the `from_discrete` configuration parameter.

**Sources:** [smartcross/envs/cityflow_env.py:15-30](), [smartcross/envs/cityflow_env.py:218-219]()

## Interface Properties

The `CityflowEnv` exposes standard gym environment properties that define the spaces for observations, actions, and rewards. These properties are computed during initialization and remain constant throughout the environment's lifetime.

| Property | Return Type | Description |
|----------|-------------|-------------|
| `observation_space` | `gym.spaces.Box` | Continuous space with shape `(obs_len,)`, bounded by `[0, 100]` |
| `action_space` | `gym.spaces.MultiDiscrete` | Multi-discrete space with one element per crossing, each bounded by the number of green phases |
| `reward_space` | `gym.spaces.Box` | Single-dimensional continuous space, bounded by `[-inf, 0]` |

**Additional Methods:**

- `seed(seed, dynamic_seed=True)`: Sets the random seed for the CityFlow engine via `_eng.set_random_seed(seed)`
- `close()`: Placeholder method for cleanup (currently empty)
- `__repr__()`: Returns the string `"CityFlowEnv"`

**Sources:** [smartcross/envs/cityflow_env.py:233-254]()

## Testing

The environment is tested through `test_cityflow_env.py` which validates basic functionality including initialization, observation collection, action execution, and episode completion.

The test creates a `CityflowEnv` instance with the Grid 2x3 configuration and executes 10 random actions, verifying that:
- Observations match the defined observation space shape
- Actions are sampled correctly from the action space
- The environment executes without errors
- Timesteps contain valid reward values

**Sources:** [smartcross/envs/tests/test_cityflow_env.py:1-44]()

---

