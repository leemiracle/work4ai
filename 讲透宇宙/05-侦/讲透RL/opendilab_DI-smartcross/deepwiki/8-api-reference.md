<!-- source: DeepWiki mcp.deepwiki.com · repo opendilab/DI-smartcross · page 8 API Reference · fetched 2026-12-07 -->

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [entry/cityflow_eval](entry/cityflow_eval)
- [entry/sumo_eval](entry/sumo_eval)
- [smartcross/envs/cityflow_env.py](smartcross/envs/cityflow_env.py)
- [smartcross/envs/crossing.py](smartcross/envs/crossing.py)
- [smartcross/envs/sumo_env.py](smartcross/envs/sumo_env.py)
- [smartcross/policy/default_policy.py](smartcross/policy/default_policy.py)

</details>



This page provides a consolidated reference for key classes, methods, and functions in the DI-smartcross codebase. It serves as a quick lookup guide for developers working with the platform's core APIs.

For detailed explanations of how these components work together, see [Architecture Overview](#1.3). For configuration details, see [Configuration](#5). For extending the system with custom components, see [Advanced Topics](#7).

## Core Environment APIs

The DI-smartcross platform provides two main environment implementations that wrap traffic simulators with standard RL interfaces.

### SumoEnv Class

The `SumoEnv` class wraps SUMO (Simulation of Urban MObility) with a gym-compatible interface.

**Class Definition:**

```python
@ENV_REGISTRY.register('sumo_env')
class SumoEnv(BaseEnv)
```

**Constructor:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `cfg` | `Dict` | Configuration dictionary containing environment settings |

**Key Configuration Fields:**

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `sumocfg_path` | `str` | Yes | Path to SUMO configuration file (relative to envs directory) |
| `tls` | `List[str]` | Yes | List of traffic light IDs to control |
| `max_episode_steps` | `int` | Yes | Maximum simulation steps per episode |
| `yellow_duration` | `int` | Yes | Duration of yellow phase transitions (in steps) |
| `green_duration` | `int` | Yes | Duration of green phases (in steps) |
| `gui` | `bool` | No | Whether to launch SUMO GUI (default: False) |
| `dynamic_flow` | `bool` | No | Whether to use dynamic traffic flows (default: False) |
| `flow_range` | `Tuple[int, int]` | Conditional | Range for dynamic flow selection (required if `dynamic_flow=True`) |
| `obs` | `Dict` | Yes | Observation system configuration |
| `action` | `Dict` | Yes | Action system configuration |
| `reward` | `Dict` | Yes | Reward system configuration |

**Primary Methods:**

```python
def reset(self) -> Any
```
Resets environment to initial state. Returns initial observation.
- Closes existing SUMO instance if running
- Optionally selects new traffic flow pattern if `dynamic_flow=True`
- Launches new SUMO simulation
- Creates `Crossing` objects for each traffic light
- Initializes observation, action, and reward runners
- Returns: Initial observation from `SumoObsRunner`

```python
def step(self, action: Any) -> BaseEnvTimestep
```
Executes one environment step with given action.
- Processes action through `SumoActionRunner`
- Simulates yellow phase transition (if needed) and green phase
- Updates all `Crossing` objects with current state
- Collects observation, reward, and done signal
- Returns: `BaseEnvTimestep(obs, reward, done, info)`

```python
def close(self) -> None
```
Closes SUMO connection and cleans up resources.

```python
def seed(self, seed: int, dynamic_seed: bool = True) -> None
```
Sets random seed for reproducibility.

**Properties:**

| Property | Type | Description |
|----------|------|-------------|
| `observation_space` | `gym.spaces.Space` | Observation space definition |
| `action_space` | `gym.spaces.Space` | Action space definition (MultiDiscrete) |
| `reward_space` | `gym.spaces.Space` | Reward space definition (Box) |
| `vehicle_info` | `Dict[str, Dict]` | Per-vehicle tracking information |
| `crosses` | `Dict[int, Crossing]` | Dictionary of `Crossing` objects by traffic light ID |
| `duration` | `Tuple[float]` | Returns `(green_duration, yellow_duration)` |

**Internal Methods:**

```python
def _launch_env(self, gui: bool = False) -> None
```
Launches SUMO simulation process via TraCI.

```python
def _simulate(self, action: Dict) -> None
```
Executes simulation steps for yellow and green phases.

```python
def _set_route_flow(self, route_flow: int) -> None
```
Changes traffic flow pattern for dynamic flow scenarios.

**Sources:** [smartcross/envs/sumo_env.py:22-191]()

---

### CityflowEnv Class

The `CityflowEnv` class wraps CityFlow traffic simulator with a gym-compatible interface.

**Class Definition:**

```python
@ENV_REGISTRY.register('cityflow_env')
class CityflowEnv(BaseEnv)
```

**Constructor:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `cfg` | `Dict` | Configuration dictionary containing environment settings |

**Key Configuration Fields:**

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `config_path` | `str` | Yes | Path to CityFlow JSON configuration file |
| `obs_type` | `List[str]` | Yes | Observation types: `['phase', 'lane_vehicle_num', 'lane_waiting_vehicle_num']` |
| `max_episode_duration` | `int` | Yes | Maximum episode duration in simulation seconds |
| `green_duration` | `int` | Yes | Duration of green phases |
| `yellow_duration` | `int` | Yes | Duration of yellow phase transitions |
| `red_duration` | `int` | Yes | Duration of red phases (all-red clearance) |
| `from_discrete` | `bool` | Yes | Whether to convert from discrete to multi-discrete actions |

**Primary Methods:**

```python
def reset(self) -> np.ndarray
```
Resets CityFlow engine to initial state.
- Calls `engine.reset()`
- Sets all traffic lights to initial phase (phase 0, green)
- Returns: Flattened initial observation array

```python
def step(self, action: Any) -> BaseEnvTimestep
```
Executes one environment step.
- Converts discrete action to multi-discrete if `from_discrete=True`
- Simulates phase transitions (red → yellow → green) for changed traffic lights
- Maintains green phase for unchanged traffic lights
- Collects observations and calculates rewards
- Returns: `BaseEnvTimestep(obs, reward, done, info)`

```python
def close(self) -> None
```
Placeholder close method (CityFlow handles cleanup internally).

```python
def seed(self, seed: int, dynamic_seed: bool = True) -> None
```
Sets CityFlow engine random seed.

**Properties:**

| Property | Type | Description |
|----------|------|-------------|
| `observation_space` | `gym.spaces.Box` | Observation space (flattened vector) |
| `action_space` | `gym.spaces.MultiDiscrete` | Action space with phase counts per crossing |
| `reward_space` | `gym.spaces.Box` | Reward space definition |

**Internal Methods:**

```python
def _parse_config_file(self) -> None
```
Parses CityFlow configuration to extract:
- Crossing in-roads and out-roads
- Phase definitions (Green, Yellow, Red)
- Lane configurations

```python
def _init_info(self) -> None
```
Initializes observation and action space dimensions based on configuration.

```python
def _get_obs(self) -> Dict
```
Collects current observations from CityFlow engine.
- Phase: One-hot encoded current phase
- Lane vehicle num: Vehicle count per lane
- Lane waiting vehicle num: Waiting vehicle count per lane

```python
def _get_reward(self) -> Dict
```
Calculates rewards based on waiting vehicles at intersections.
- Reward = -(incoming waiting vehicles - outgoing waiting vehicles)

```python
def _simulate(self, action) -> None
```
Executes simulation steps with phase transitions.

**Sources:** [smartcross/envs/cityflow_env.py:33-255]()

---

### Action Space Conversion Utilities

**Multi-Discrete to Discrete Conversion:**

```python
def md2d(md_action: List[int]) -> int
```
Converts multi-discrete action (list) to single discrete integer.
- Formula: Treats each dimension as base-4 digit
- Example: `[1, 2, 0, 3]` → `1*64 + 2*16 + 0*4 + 3 = 115`

```python
def d2md(d_action: int) -> List[int]
```
Converts discrete integer to multi-discrete action (list).
- Reverses `md2d` conversion
- Returns: List of 4 integers (one per crossing)

**Sources:** [smartcross/envs/cityflow_env.py:15-31]()

---

## Crossing Management API

The `Crossing` class manages individual traffic light state and provides methods for querying lane-level metrics.

### Crossing Class

**Class Definition:**

```python
class Crossing
```

**Constructor:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `tls_id` | `str` | Traffic light system ID |
| `env` | `BaseEnv` | Reference to parent environment |

**Initialization:**
- Queries SUMO via TraCI to get controlled lanes (incoming and outgoing)
- Extracts lane lengths for normalization
- Identifies green and yellow phase indices from signal definition
- Initializes vehicle tracking dictionaries

**State Update Methods:**

```python
def update_timestep(self) -> None
```
Updates crossing state for current simulation step.
- Copies previous vehicle dictionary
- Updates phase measurements from TraCI
- Updates lane vehicle information
- Called by environment after each simulation step

**Phase Control Methods:**

```python
def set_phase(self, phase_id: int, duration: float) -> None
```
Sets traffic light phase and duration via TraCI.

```python
def get_onehot_phase(self) -> List[int]
```
Returns one-hot encoded current phase.

```python
def get_green_phase_index(self, idx: int) -> int
```
Converts phase index to SUMO green phase ID.

```python
def get_yellow_phase_index(self, idx: int) -> int
```
Converts phase index to SUMO yellow phase ID.

**Observation Methods:**

The following methods return per-lane dictionaries for observations:

```python
def get_lane_vehicle_pos_vector(self, grid_num: int) -> Dict[str, List[int]]
```
Returns spatial vehicle positions binned into grid cells.
- Parameters: `grid_num` - number of grid cells along lane length
- Returns: Dict mapping lane ID to binary vector indicating occupied cells

```python
def get_lane_traffic_volumn(self) -> Dict[str, float]
```
Returns traffic volume (vehicles passing through per second).
- Counts vehicles that left the lane since last timestep
- Normalizes by phase duration

```python
def get_lane_occupancy(self) -> Dict[str, float]
```
Returns lane occupancy percentage from TraCI.

```python
def get_lane_queue_len(self, len_ratio: Optional[float] = None) -> Dict[str, float]
```
Returns number of halted vehicles per lane.
- Parameters: `len_ratio` - if provided, normalizes by lane length

**Reward Methods:**

```python
def get_lane_wait_time(self) -> Dict[str, float]
```
Returns accumulated waiting time for vehicles in each lane.
- Tracks per-vehicle waiting time in `env.vehicle_info`
- Returns delta since last measurement

```python
def get_lane_delay_time(self) -> Dict[str, float]
```
Returns delay time (difference between actual and ideal travel).
- Calculates: `(ideal_distance - actual_distance) / max_speed`
- Tracks per-vehicle position and time in `env.vehicle_info`

```python
def get_pressure(self) -> float
```
Returns traffic pressure: `abs(incoming_halted - outgoing_halted)`

**Properties:**

| Property | Type | Description |
|----------|------|-------------|
| `current_phase` | `Tuple[int, float]` | Returns `(phase_index, phase_duration)` |
| `phase_num` | `int` | Number of green phases |
| `lane_num` | `int` | Number of incoming lanes |

**Sources:** [smartcross/envs/crossing.py:8-159]()

---

## Observation, Action, and Reward Runner APIs

These runner classes manage the observation, action, and reward computation logic for SUMO environments. They follow a modular architecture where "Runner" classes handle lifecycle and state management, while "Core" classes implement the computation logic.

```mermaid
graph TB
    SumoEnv["SumoEnv"]
    ObsRunner["SumoObsRunner"]
    ActionRunner["SumoActionRunner"]
    RewardRunner["SumoRewardRunner"]
    
    ObsCore["SumoObs<br/>(computation logic)"]
    ActionCore["SumoAction<br/>(computation logic)"]
    RewardCore["SumoReward<br/>(computation logic)"]
    
    Crossing["Crossing objects"]
    
    SumoEnv -->|"creates & calls"| ObsRunner
    SumoEnv -->|"creates & calls"| ActionRunner
    SumoEnv -->|"creates & calls"| RewardRunner
    
    ObsRunner -->|"delegates to"| ObsCore
    ActionRunner -->|"delegates to"| ActionCore
    RewardRunner -->|"delegates to"| RewardCore
    
    ObsCore -->|"queries"| Crossing
    ActionCore -->|"queries"| Crossing
    RewardCore -->|"queries"| Crossing
```

**Sources:** [smartcross/envs/sumo_env.py:46-48]()

### SumoObsRunner

**Responsibilities:**
- Defines observation space based on configuration
- Manages observation lifecycle (reset, get)
- Delegates computation to `SumoObs` instance

**Configuration:**

The `obs` configuration dictionary supports:

| Field | Type | Description |
|-------|------|-------------|
| `type` | `str` | Observation type: `'lane_vehicle_num'`, `'lane_vehicle_pos'`, etc. |
| Additional fields depend on observation type (see [Observation System](#2.4))

**Methods:**

```python
def reset(self) -> None
```
Resets observation state (if stateful).

```python
def get(self) -> Any
```
Collects current observation from all crossings.
- Queries `SumoObs` instance
- Returns observation in format matching `observation_space`

**Property:**

```python
@property
def space(self) -> gym.spaces.Space
```
Returns the observation space definition.

**Sources:** Referenced in [smartcross/envs/sumo_env.py:46]()

---

### SumoActionRunner

**Responsibilities:**
- Defines action space (MultiDiscrete) based on traffic light configuration
- Processes actions to include yellow phase transitions
- Maintains last action state for phase change detection

**Methods:**

```python
def reset(self) -> None
```
Resets last action state.

```python
def get(self, action: Any) -> Dict[str, Dict[str, int]]
```
Processes action to produce yellow/green phase commands.
- Input: Multi-discrete action (one phase index per traffic light)
- Output: Dict mapping traffic light ID to `{'yellow': phase_id, 'green': phase_id}`
- Yellow phase is `None` if no phase change from last action

**Property:**

```python
@property
def space(self) -> gym.spaces.MultiDiscrete
```
Returns MultiDiscrete action space with phase counts per traffic light.

**Sources:** Referenced in [smartcross/envs/sumo_env.py:47]()

---

### SumoRewardRunner

**Responsibilities:**
- Calculates reward based on configured metric
- Aggregates rewards across all traffic lights

**Configuration:**

The `reward` configuration dictionary supports:

| Field | Type | Description |
|-------|------|-------------|
| `type` | `str` | Reward type: `'queue_len'`, `'wait_time'`, `'delay_time'`, `'pressure'` |
| Additional fields depend on reward type (see [Reward System](#2.6))

**Methods:**

```python
def reset(self) -> None
```
Resets reward computation state.

```python
def get(self) -> float
```
Calculates current reward.
- Queries reward metric from all crossings
- Aggregates (typically sum or average)
- Returns: Scalar reward value

**Property:**

```python
@property
def space(self) -> gym.spaces.Box
```
Returns Box reward space (typically `[-inf, 0]`).

**Sources:** Referenced in [smartcross/envs/sumo_env.py:48]()

---

## Policy APIs

DI-smartcross provides baseline policies for benchmarking and testing.

### RandomPolicy Class

Samples random actions from the action space.

**Class Definition:**

```python
@POLICY_REGISTRY.register('smartcross_random')
class RandomPolicy()
```

**Constructor:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `act_space` | `gym.spaces.Space` | Action space to sample from |

**Methods:**

```python
def reset(self, *args, **kwargs) -> None
```
No-op reset (stateless policy).

```python
def get_random_action(self) -> List[torch.LongTensor]
```
Samples random action from action space.
- Returns: List of tensors (one per action dimension)

```python
def forward(self, data: Dict[int, Any]) -> Dict[int, Dict]
```
Generates random actions for each environment.
- Input: Dict mapping environment ID to observation
- Output: Dict mapping environment ID to `{'action': action}`

**Sources:** [smartcross/policy/default_policy.py:10-39]()

---

### FixedPolicy Class

Cycles through all possible actions in a fixed sequence.

**Class Definition:**

```python
@POLICY_REGISTRY.register('smartcross_fix')
class FixedPolicy()
```

**Constructor:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `act_space` | `gym.spaces.MultiDiscrete` | Action space |

**Methods:**

```python
def reset(self, *args, **kwargs) -> None
```
Clears last action tracking.

```python
def get_next_action(self, i: int) -> List[torch.LongTensor]
```
Returns next action in cycle for environment `i`.
- Maintains per-environment action counter
- Increments each dimension, wrapping at max value
- Returns: List of tensors

```python
def forward(self, data: Dict[int, Any]) -> Dict[int, Dict]
```
Generates next fixed actions for each environment.
- Input: Dict mapping environment ID to observation
- Output: Dict mapping environment ID to `{'action': action}`

**Sources:** [smartcross/policy/default_policy.py:54-89]()

---

### get_random_sample_func

Utility function to create a random action sampler.

```python
def get_random_sample_func(act_space) -> Callable
```

Returns a function that samples random actions from the given action space.

**Parameters:**
- `act_space`: `gym.spaces.Space` - Action space to sample from

**Returns:**
- Callable function with signature: `(data: Dict[int, Any]) -> Dict[int, Any]`
- Output format: Dict mapping env ID to `{'action': sampled_action}`

**Sources:** [smartcross/policy/default_policy.py:41-51]()

---

## Entry Point APIs

Entry scripts provide command-line interfaces for training and evaluation.

### SUMO Evaluation Entry Point

**Script:** `entry/sumo_eval`

**Command-Line Arguments:**

| Argument | Short | Type | Required | Default | Description |
|----------|-------|------|----------|---------|-------------|
| `--ding-cfg` | `-d` | `str` | No | `None` | DI-engine configuration path |
| `--env-cfg` | `-e` | `str` | Yes | - | SUMO environment configuration path (YAML) |
| `--seed` | `-s` | `int` | No | `None` | Random seed |
| `--policy-type` | `-p` | `str` | No | `'dqn'` | Policy type: `'random'`, `'fix'`, `'dqn'`, `'rainbow'`, `'ppo'` |
| `--dynamic-flow` | - | flag | No | `False` | Enable dynamic traffic flows |
| `--env-num` | `-n` | `int` | No | `1` | Number of evaluation environments |
| `--gui` | - | flag | No | `False` | Launch SUMO GUI for visualization |
| `--ckpt-path` | `-c` | `str` | No | `None` | Model checkpoint path (for RL policies) |

**Function Signature:**

```python
def main(args, seed: Optional[int] = None) -> List[float]
```

**Returns:**
- List of evaluation rewards (one per episode)

**Usage Examples:**

```bash
# Evaluate random policy
./entry/sumo_eval -e smartcross/envs/sumo_wj3_default.yaml -p random -n 5

# Evaluate trained DQN policy
./entry/sumo_eval -e smartcross/envs/sumo_wj3_default.yaml -p dqn -c model.pth

# Evaluate with GUI visualization
./entry/sumo_eval -e smartcross/envs/sumo_wj3_default.yaml --gui -p fix
```

**Sources:** [entry/sumo_eval:1-78]()

---

### CityFlow Evaluation Entry Point

**Script:** `entry/cityflow_eval`

**Command-Line Arguments:**

| Argument | Short | Type | Required | Default | Description |
|----------|-------|------|----------|---------|-------------|
| `--ding-cfg` | `-d` | `str` | No | `None` | DI-engine configuration path |
| `--env-cfg` | `-e` | `str` | Yes | - | CityFlow configuration path (JSON) |
| `--seed` | `-s` | `int` | No | `None` | Random seed |
| `--policy-type` | `-p` | `str` | No | `'dqn'` | Policy type: `'fix'`, `'dqn'`, `'ppo'` |
| `--env-num` | `-n` | `int` | No | `1` | Number of evaluation environments |
| `--ckpt-path` | `-c` | `str` | No | `None` | Model checkpoint path |

**Function Signature:**

```python
def main(args, seed: Optional[int] = None) -> List[float]
```

**Returns:**
- List of evaluation rewards (one per episode)

**Usage Examples:**

```bash
# Evaluate fixed policy
./entry/cityflow_eval -e smartcross/envs/cityflow_2x3/config.json -p fix

# Evaluate trained PPO policy
./entry/cityflow_eval -e smartcross/envs/cityflow_2x3/config.json -p ppo -c model.pth -n 3
```

**Sources:** [entry/cityflow_eval:1-69]()

---

## Environment Registry

DI-smartcross uses DI-engine's registry system for environment registration.

### Registration

Environments are registered using the `@ENV_REGISTRY.register` decorator:

```python
from ding.utils import ENV_REGISTRY

@ENV_REGISTRY.register('sumo_env')
class SumoEnv(BaseEnv):
    ...

@ENV_REGISTRY.register('cityflow_env')
class CityflowEnv(BaseEnv):
    ...
```

### Creating Environments

Environments are created through DI-engine's factory functions:

```python
from ding.envs import get_vec_env_setting, create_env_manager

# Get environment factory function
env_fn, _, evaluator_env_cfg = get_vec_env_setting(cfg.env)

# Create environment manager with multiple environments
env_manager = create_env_manager(
    cfg.env.manager,
    [partial(env_fn, cfg=c) for c in evaluator_env_cfg]
)
```

**Sources:** [smartcross/envs/sumo_env.py:22](), [smartcross/envs/cityflow_env.py:33]()

---

## Common Interfaces and Types

### BaseEnvTimestep

Standard timestep format returned by environment `step()` methods.

```python
class BaseEnvTimestep:
    obs: Any              # Observation (np.ndarray or dict)
    reward: np.ndarray    # Reward (scalar in array)
    done: bool            # Episode termination flag
    info: Dict            # Additional information
```

**Info Dictionary Contents:**

When `done=True`, the `info` dict contains:
- `'final_eval_reward'`: Total accumulated reward for the episode

**Sources:** [smartcross/envs/sumo_env.py:140](), [smartcross/envs/cityflow_env.py:231]()

---

### Gym Spaces

DI-smartcross environments use standard gym spaces:

**Box Space:**
```python
gym.spaces.Box(low=0, high=100, shape=(obs_len,), dtype=np.float32)
```
Used for continuous observation vectors (CityFlow) and reward spaces.

**MultiDiscrete Space:**
```python
gym.spaces.MultiDiscrete([n_phases_1, n_phases_2, ..., n_phases_n])
```
Used for action spaces where each traffic light selects a phase independently.

**Sources:** [smartcross/envs/sumo_env.py:52](), [smartcross/envs/cityflow_env.py:116-118]()

---

## Configuration Utilities

### get_sumocfg_inputs

Parses SUMO configuration file to extract inputs.

```python
def get_sumocfg_inputs(sumocfg_path: str) -> Dict[str, str]
```

**Parameters:**
- `sumocfg_path`: Path to `.sumocfg` file

**Returns:**
- Dictionary of SUMO configuration parameters

**Sources:** [smartcross/envs/sumo_env.py:19]()

---

### Environment Utility Functions

Located in `smartcross/utils/env_utils.py`:

```python
def get_suffix_num(id_str: str) -> Tuple[int, ...]
```
Extracts numeric suffixes from ID strings (e.g., `"road_1_2"` → `(1, 2)`).

```python
def squeeze_obs(obs: Dict[str, List]) -> List
```
Flattens multi-crossing observation dict into single list.

```python
def get_onehot_obs(obs: Dict[str, List]) -> np.ndarray
```
Converts observation dict to one-hot encoded array.

**Sources:** [smartcross/envs/cityflow_env.py:12]()

---

## Class Hierarchy Diagram

```mermaid
graph TB
    BaseEnv["BaseEnv<br/>(DI-engine)"]
    
    SumoEnv["SumoEnv<br/>@ENV_REGISTRY.register('sumo_env')"]
    CityflowEnv["CityflowEnv<br/>@ENV_REGISTRY.register('cityflow_env')"]
    
    Crossing["Crossing<br/>(traffic light management)"]
    
    SumoObsRunner["SumoObsRunner<br/>(observation lifecycle)"]
    SumoActionRunner["SumoActionRunner<br/>(action processing)"]
    SumoRewardRunner["SumoRewardRunner<br/>(reward calculation)"]
    
    RandomPolicy["RandomPolicy<br/>@POLICY_REGISTRY.register('smartcross_random')"]
    FixedPolicy["FixedPolicy<br/>@POLICY_REGISTRY.register('smartcross_fix')"]
    
    BaseEnv -->|inherits| SumoEnv
    BaseEnv -->|inherits| CityflowEnv
    
    SumoEnv -->|"creates (one per TL)"| Crossing
    SumoEnv -->|"creates"| SumoObsRunner
    SumoEnv -->|"creates"| SumoActionRunner
    SumoEnv -->|"creates"| SumoRewardRunner
    
    SumoObsRunner -->|"queries"| Crossing
    SumoActionRunner -->|"queries"| Crossing
    SumoRewardRunner -->|"queries"| Crossing
```

**Sources:** [smartcross/envs/sumo_env.py:22-53](), [smartcross/envs/cityflow_env.py:33-46](), [smartcross/envs/crossing.py:8-16](), [smartcross/policy/default_policy.py:10-89]()

---

## Data Flow API Reference

This section documents the key data transformations and flow through the system.

### Environment Step Cycle

```mermaid
sequenceDiagram
    participant Agent
    participant Env as "SumoEnv<br/>/CityflowEnv"
    participant ActionR as "ActionRunner"
    participant Simulator as "SUMO/CityFlow"
    participant Crossing
    participant ObsR as "ObsRunner"
    participant RewardR as "RewardRunner"
    
    Agent->>Env: "step(action)"
    Env->>ActionR: "get(action)"
    ActionR-->>Env: "processed_action"
    Env->>Simulator: "set phases & simulate"
    Env->>Crossing: "update_timestep()"
    Crossing->>Simulator: "query vehicle data"
    Env->>ObsR: "get()"
    ObsR->>Crossing: "get_lane_metrics()"
    ObsR-->>Env: "observation"
    Env->>RewardR: "get()"
    RewardR->>Crossing: "get_reward_metrics()"
    RewardR-->>Env: "reward"
    Env-->>Agent: "BaseEnvTimestep(obs, reward, done, info)"
```

**Key Transformations:**

1. **Action Processing:** Multi-discrete action → Phase commands with yellow transitions
2. **Simulation:** Phase commands → Simulator state updates
3. **State Update:** Simulator state → Crossing internal state
4. **Observation Collection:** Crossing state → Formatted observation
5. **Reward Calculation:** Crossing metrics → Scalar reward

**Sources:** [smartcross/envs/sumo_env.py:126-140](), [smartcross/envs/cityflow_env.py:216-231]()

---

## Type Annotations Summary

Common type signatures used throughout the codebase:

| Type | Description | Example |
|------|-------------|---------|
| `Dict[str, Crossing]` | Traffic light ID to Crossing mapping | `{'tl_0': <Crossing>, 'tl_1': <Crossing>}` |
| `Dict[str, Dict[str, float]]` | Per-lane metrics by traffic light | `{'tl_0': {'lane_0': 3.5, 'lane_1': 2.1}}` |
| `List[torch.LongTensor]` | Multi-discrete action format | `[torch.LongTensor([2]), torch.LongTensor([1])]` |
| `Dict[int, Dict[str, Any]]` | Environment ID to data mapping | `{0: {'obs': [...], 'action': [...]}}` |
| `BaseEnvTimestep` | Standard RL timestep | `(obs, reward, done, info)` |

**Sources:** [smartcross/envs/sumo_env.py:6](), [smartcross/envs/cityflow_env.py:5](), [smartcross/policy/default_policy.py:1-2]()