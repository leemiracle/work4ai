<!-- source: DeepWiki mcp.deepwiki.com · repo AVSLab/bsk_rl · page 2 Gymnasium Environments · fetched 2026-12-07 -->

# Gymnasium Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/release_notes.rst](docs/source/release_notes.rst)
- [src/bsk_rl/__init__.py](src/bsk_rl/__init__.py)
- [src/bsk_rl/gym.py](src/bsk_rl/gym.py)
- [tests/unittest/test_gym_env.py](tests/unittest/test_gym_env.py)

</details>



This page documents the three main environment classes that provide the Gymnasium and PettingZoo API interfaces for bsk_rl. These classes orchestrate the interaction between RL agents and the Basilisk simulation backend, managing the lifecycle of episodes, action execution, observation generation, and reward calculation. For information about the underlying satellite agents, see [Satellite Agents](#3). For details on the simulation backend, see [Simulation Backend](#7). For reward and data tracking, see [Reward and Data System](#6).

---

## Environment Class Hierarchy

The bsk_rl package provides three environment classes that expose different APIs for single-agent and multi-agent RL scenarios:

```mermaid
graph TB
    subgraph "Standard APIs"
        GYM["gymnasium.Env"]
        PETTING["pettingzoo.ParallelEnv"]
    end
    
    subgraph "BSK-RL Environment Classes"
        GENERAL["GeneralSatelliteTasking<br/>[gym.py:53-548]"]
        SINGLE["SatelliteTasking<br/>[gym.py:550-598]"]
        MULTI["ConstellationTasking<br/>[gym.py:600-965]"]
    end
    
    subgraph "Simulation Components"
        SATS["satellites: list[Satellite]"]
        SIM["Simulator"]
        SCENARIO["Scenario"]
        REWARDER["GlobalReward"]
        COMM["CommunicationMethod"]
    end
    
    GYM --> GENERAL
    GYM --> SINGLE
    PETTING --> MULTI
    
    GENERAL --> SINGLE
    GENERAL --> MULTI
    
    GENERAL --> SATS
    GENERAL --> SIM
    GENERAL --> SCENARIO
    GENERAL --> REWARDER
    GENERAL --> COMM
    
    SINGLE -.exposes single satellite.-> SATS
    MULTI -.manages agent lifecycle.-> SATS
```

**Environment Class Summary**

| Class | API | Use Case | Action/Obs Format |
|-------|-----|----------|-------------------|
| `GeneralSatelliteTasking` | Gymnasium | Multi-satellite coordination | `tuple[SatAct, ...]` / `tuple[SatObs, ...]` |
| `SatelliteTasking` | Gymnasium | Single satellite | `SatAct` / `SatObs` |
| `ConstellationTasking` | PettingZoo Parallel | Multi-agent RL | `dict[AgentID, SatAct]` / `dict[AgentID, SatObs]` |

All three classes are registered with Gymnasium and can be instantiated via `gym.make()` with IDs `"GeneralSatelliteTasking-v1"`, `"SatelliteTasking-v1"`, and `"ConstellationTasking-v1"` respectively.

**Sources:** [src/bsk_rl/gym.py:1-968](), [src/bsk_rl/__init__.py:1-31]()

---

## GeneralSatelliteTasking

`GeneralSatelliteTasking` is the base environment class that manages one or more satellites in a coordinated scenario. It implements the standard Gymnasium `Env` interface with tuple-based action and observation spaces.

### Class Structure

```mermaid
graph LR
    subgraph "GeneralSatelliteTasking"
        INIT["__init__()<br/>[gym.py:54-212]"]
        RESET["reset()<br/>[gym.py:291-380]"]
        STEP["step()<br/>[gym.py:510-538]"]
        INTERNAL_STEP["_step()<br/>[gym.py:476-509]"]
    end
    
    subgraph "Properties"
        ACT_SPACE["action_space<br/>[gym.py:449-456]"]
        OBS_SPACE["observation_space<br/>[gym.py:458-474]"]
    end
    
    subgraph "Internal Methods"
        GET_OBS["_get_obs()<br/>[gym.py:394-410]"]
        GET_REWARD["_get_reward()<br/>[gym.py:425-431]"]
        GET_TERM["_get_terminated()<br/>[gym.py:433-441]"]
        GET_TRUNC["_get_truncated()<br/>[gym.py:443-447]"]
        GET_INFO["_get_info()<br/>[gym.py:412-423]"]
    end
    
    STEP --> INTERNAL_STEP
    STEP --> GET_OBS
    STEP --> GET_REWARD
    STEP --> GET_TERM
    STEP --> GET_TRUNC
    STEP --> GET_INFO
```

### Initialization Parameters

The `__init__` method accepts the following parameters:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `satellites` | `Satellite \| list[Satellite]` | required | Satellite agent(s) to simulate |
| `scenario` | `Scenario \| None` | `None` | Scenario defining targets and mission context |
| `rewarder` | `GlobalReward \| list[GlobalReward] \| None` | `None` | Reward function(s) for data collection |
| `world_type` | `type[WorldModel] \| None` | auto-detected | Basilisk world model class |
| `world_args` | `dict[str, Any] \| None` | `{}` | Arguments for world model construction |
| `communicator` | `CommunicationMethod \| None` | `NoCommunication()` | Inter-satellite communication method |
| `sat_arg_randomizer` | `SatArgRandomizer \| None` | `None` | Function for correlated satellite randomization |
| `sim_rate` | `float` | `1.0` | [s] Simulation rate |
| `max_step_duration` | `float` | `1e9` | [s] Maximum step duration |
| `failure_penalty` | `float` | `-1.0` | Reward penalty for satellite failure |
| `time_limit` | `float \| Callable` | `inf` | [s] Episode time limit or generator function |
| `terminate_on_time_limit` | `bool` | `False` | Send termination (vs truncation) on timeout |
| `generate_obs_retasking_only` | `bool` | `False` | Only generate observations for satellites requiring retasking |
| `dtype` | `np.dtype \| None` | `None` | Data type for observations |
| `log_level` | `int \| str` | `WARNING` | Logging level |
| `log_dir` | `str \| None` | `None` | Directory for log files |
| `vizard_dir` | `str \| None` | `None` | Directory for Vizard visualization |
| `vizard_settings` | `dict[str, Any] \| None` | `None` | Vizard configuration settings |

**Sources:** [src/bsk_rl/gym.py:54-128]()

### Initialization Logic

The initialization process performs several key setup steps:

1. **Satellite Configuration** [gym.py:139-163](): 
   - Wraps single satellites into a list
   - Performs deep copy to avoid external mutations
   - Resolves name conflicts by appending indices
   - Sets dtype on observation builders

2. **World Model Selection** [gym.py:174-176]():
   - Auto-detects minimum required world model via `_minimum_world_model()` [gym.py:214-232]()
   - Allows explicit override via `world_type` parameter

3. **Component Linking** [gym.py:181-198]():
   - Links scenario to satellites
   - Links rewarder to scenario
   - Links communicator to satellites
   - Wraps multiple rewarders in `ComposedReward` [gym.py:187-191]()

**Sources:** [src/bsk_rl/gym.py:139-198]()

---

## Reset Lifecycle

The `reset()` method reconstructs the entire simulation from scratch, providing a clean episode initialization. It follows a four-phase lifecycle to ensure proper dependency ordering.

### Four-Phase Reset Process

```mermaid
sequenceDiagram
    participant Env as GeneralSatelliteTasking
    participant Sat as Satellites
    participant Sim as Simulator
    participant Comp as Components<br/>(Scenario, Rewarder, Comm)
    
    Note over Env,Comp: Phase 0: Pre-Reset Cleanup
    Env->>Env: delete_simulator()<br/>[gym.py:382-392]
    Env->>Env: Set seed, randomize time_limit
    
    Note over Env,Comp: Phase 1: reset_overwrite_previous()
    Env->>Comp: reset_overwrite_previous()
    Env->>Sat: reset_overwrite_previous()
    Env->>Env: Generate world_args, sat_args
    
    Note over Env,Comp: Phase 2: reset_pre_sim_init()
    Env->>Comp: reset_pre_sim_init()
    Env->>Sat: reset_pre_sim_init()
    Env->>Env: Create DataStores
    
    Note over Env,Comp: Phase 3: Simulator Construction
    Env->>Sim: Create Simulator<br/>[gym.py:353-367]
    Sim->>Sim: Build Basilisk models
    Env->>Comp: reset_during_sim_init()
    Sim->>Sim: finish_init()
    
    Note over Env,Comp: Phase 4: reset_post_sim_init()
    Env->>Comp: reset_post_sim_init()
    Env->>Sat: reset_post_sim_init()
    Env->>Sat: update_from_logs()
    
    Env->>Env: Generate initial observation
    Env-->>Env: Return (obs, info)
```

### Reset Phase Details

| Phase | Method | Purpose | Key Actions |
|-------|--------|---------|-------------|
| 0 | (initialization) | Clean up previous episode | Delete Basilisk objects, set seed, randomize parameters |
| 1 | `reset_overwrite_previous()` | Allow components to clear state | Reset counters, clear cached data |
| 2 | `reset_pre_sim_init()` | Prepare for simulation | Create data stores, add initial data to rewarder |
| 3 | (sim construction) | Build Basilisk simulation | Construct `Simulator`, build dynamics/FSW models |
| 4 | `reset_post_sim_init()` | Finalize after simulation exists | Calculate opportunities, update data stores |

The explicit deletion of the `Simulator` object [gym.py:382-392]() ensures that Basilisk C++ objects are properly destroyed before creating new ones, preventing memory leaks.

**Sources:** [src/bsk_rl/gym.py:291-380](), [docs/source/release_notes.rst:103-105]()

---

## Step Execution

The `step()` method propagates the simulation forward, executes actions, updates data, and calculates rewards.

### Step Execution Flow

```mermaid
graph TB
    START["step(actions)<br/>[gym.py:510-538]"]
    
    subgraph "_step() Internal Logic"
        VALIDATE["Validate action count<br/>[gym.py:478-479]"]
        SET_ACT["Set satellite actions<br/>[gym.py:480-493]"]
        RUN_SIM["simulator.run()<br/>[gym.py:494-496]"]
        UPDATE_DATA["Update DataStores<br/>[gym.py:498-501]"]
        CALC_REWARD["rewarder.reward()<br/>[gym.py:502]"]
        COMMUNICATE["communicator.communicate()<br/>[gym.py:504]"]
    end
    
    GET_OBS["_get_obs()<br/>[gym.py:524]"]
    GET_REWARD["_get_reward()<br/>[gym.py:525]"]
    GET_TERM["_get_terminated()<br/>[gym.py:526]"]
    GET_TRUNC["_get_truncated()<br/>[gym.py:527]"]
    GET_INFO["_get_info()<br/>[gym.py:528]"]
    
    RETURN["Return (obs, reward,<br/>terminated, truncated, info)"]
    
    START --> VALIDATE
    VALIDATE --> SET_ACT
    SET_ACT --> RUN_SIM
    RUN_SIM --> UPDATE_DATA
    UPDATE_DATA --> CALC_REWARD
    CALC_REWARD --> COMMUNICATE
    
    COMMUNICATE --> GET_OBS
    GET_OBS --> GET_REWARD
    GET_REWARD --> GET_TERM
    GET_TERM --> GET_TRUNC
    GET_TRUNC --> GET_INFO
    GET_INFO --> RETURN
```

### Action Handling and NO_ACTION

The `NO_ACTION` constant [gym.py:32]() is defined as `2^31 - 1` and serves as a sentinel value for asynchronous agent control. When an agent does not require retasking (i.e., `satellite.requires_retasking == False`), the environment can skip calling `set_action()` by passing `NO_ACTION` or `None`.

```python
# Helper functions for NO_ACTION
def is_no_action(action):  # [gym.py:35-43]
    """Check if action is NO_ACTION or None"""
    
def no_action_like(action):  # [gym.py:46-50]
    """Generate NO_ACTION with same type/shape as action"""
```

This mechanism enables variable-interval retasking where satellites operate autonomously until they explicitly request new commands. See [Asynchronous Agent Control](#9.3) for details on multi-agent usage.

**Sources:** [src/bsk_rl/gym.py:32-51](), [src/bsk_rl/gym.py:476-509]()

### Reward, Termination, and Truncation

The environment computes rewards, termination, and truncation signals separately:

| Signal | Method | Logic |
|--------|--------|-------|
| **Reward** | `_get_reward()` [gym.py:425-431]() | Sum of `reward_dict` values from rewarder, plus `failure_penalty` for dead satellites |
| **Terminated** | `_get_terminated()` [gym.py:433-441]() | `True` if any satellite dies or rewarder returns `is_terminated()` |
| **Truncated** | `_get_truncated()` [gym.py:443-447]() | `True` if `sim_time >= time_limit` or rewarder returns `is_truncated()` |

If `terminate_on_time_limit=True`, the environment sends a termination signal instead of truncation when the time limit is reached [gym.py:435-436]().

**Sources:** [src/bsk_rl/gym.py:425-447]()

---

## Action and Observation Spaces

The environment composes individual satellite spaces into tuple spaces for the multi-satellite environment.

### Space Composition

```mermaid
graph LR
    subgraph "Satellite Spaces"
        SAT1_ACT["satellite[0].action_space"]
        SAT2_ACT["satellite[1].action_space"]
        SAT3_ACT["satellite[2].action_space"]
        
        SAT1_OBS["satellite[0].observation_space"]
        SAT2_OBS["satellite[1].observation_space"]
        SAT3_OBS["satellite[2].observation_space"]
    end
    
    subgraph "Environment Spaces"
        ENV_ACT["action_space<br/>spaces.Tuple"]
        ENV_OBS["observation_space<br/>spaces.Tuple"]
    end
    
    SAT1_ACT --> ENV_ACT
    SAT2_ACT --> ENV_ACT
    SAT3_ACT --> ENV_ACT
    
    SAT1_OBS --> ENV_OBS
    SAT2_OBS --> ENV_OBS
    SAT3_OBS --> ENV_OBS
```

The `observation_space` property [gym.py:458-474]() may call `reset()` to determine observation sizes if the simulator doesn't exist yet. The `action_space` property [gym.py:449-456]() can be determined without simulation.

**Sources:** [src/bsk_rl/gym.py:449-474]()

### Observation Generation Modes

When `generate_obs_retasking_only=True` [gym.py:68](), the environment only generates observations for satellites with `requires_retasking=True`. Other satellites receive zero-filled observations [gym.py:400-410](). This optimization is useful for large constellations where most satellites continue their current action at each step.

**Sources:** [src/bsk_rl/gym.py:394-410](), [docs/source/release_notes.rst:86-87]()

---

## SatelliteTasking (Single-Agent)

`SatelliteTasking` is a specialization of `GeneralSatelliteTasking` for single-satellite scenarios. It unwraps the tuple-based action and observation spaces to provide a cleaner API for standard RL libraries.

### API Differences from GeneralSatelliteTasking

```mermaid
graph TB
    subgraph "GeneralSatelliteTasking API"
        GEN_ACT["action_space:<br/>Tuple of satellite spaces"]
        GEN_OBS["observation_space:<br/>Tuple of satellite spaces"]
        GEN_STEP["step(actions: tuple)<br/>→ (tuple, float, bool, bool, dict)"]
    end
    
    subgraph "SatelliteTasking API"
        SINGLE_ACT["action_space:<br/>Single satellite space"]
        SINGLE_OBS["observation_space:<br/>Single satellite space"]
        SINGLE_STEP["step(action: Any)<br/>→ (Any, float, bool, bool, dict)"]
    end
    
    GEN_ACT -.unwraps.-> SINGLE_ACT
    GEN_OBS -.unwraps.-> SINGLE_OBS
    GEN_STEP -.unwraps.-> SINGLE_STEP
```

### Key Method Overrides

| Method | Override Logic |
|--------|----------------|
| `__init__()` [gym.py:551-567]() | Ensures only one satellite is provided |
| `action_space` [gym.py:569-572]() | Returns `satellite.action_space` directly |
| `observation_space` [gym.py:574-578]() | Returns `satellite.observation_space` directly |
| `step()` [gym.py:585-587]() | Wraps `action` in list, calls `super().step([action])` |
| `_get_obs()` [gym.py:589-590]() | Returns `satellite.get_obs()` directly |
| `_get_info()` [gym.py:592-597]() | Flattens info dict to remove satellite name key |

The `satellite` property [gym.py:580-583]() provides convenient access to the single satellite: `env.satellite == env.satellites[0]`.

**Sources:** [src/bsk_rl/gym.py:550-598]()

---

## ConstellationTasking (Multi-Agent)

`ConstellationTasking` extends `GeneralSatelliteTasking` to implement the PettingZoo `ParallelEnv` API, enabling multi-agent RL with agent lifecycle management.

### Multi-Agent Architecture

```mermaid
graph TB
    subgraph "PettingZoo API"
        AGENTS["agents: list[AgentID]<br/>[gym.py:662-679]"]
        POSSIBLE["possible_agents: list[AgentID]<br/>[gym.py:687-689]"]
        OBS_SPACES["observation_spaces:<br/>dict[AgentID, Space]"]
        ACT_SPACES["action_spaces:<br/>dict[AgentID, Space]"]
    end
    
    subgraph "Agent State Tracking"
        ALIVE["Living agents<br/>(in self.agents)"]
        NEWLY_DEAD["newly_dead<br/>[gym.py:937]"]
        PREV_DEAD["previously_dead<br/>[gym.py:697-699]"]
    end
    
    subgraph "Meta-Agent Groupings"
        META["meta_agent_groupings:<br/>dict[AgentID, list[Satellite]]<br/>[gym.py:633-636]"]
        DECOMPOSE["_decompose_meta_action()<br/>[gym.py:878-906]"]
    end
    
    AGENTS -.updated each step.-> ALIVE
    ALIVE --> NEWLY_DEAD
    NEWLY_DEAD --> PREV_DEAD
    
    META --> DECOMPOSE
    DECOMPOSE -.maps actions to.-> ALIVE
```

### Agent Lifecycle Management

The environment tracks three agent states:

1. **`agents`** [gym.py:662-679](): Currently active agents (alive and not truncated)
2. **`newly_dead`** [gym.py:937](): Agents that died in the most recent step
3. **`previously_dead`** [gym.py:697-699](): Agents that died at least one step ago

This distinction is important for PettingZoo compatibility: agents that just died receive rewards/observations/termination signals one final time, but agents that died previously do not appear in the dictionaries returned by `step()`.

**Agent Caching:** The `agents` property uses caching [gym.py:664-679]() to avoid recomputing the alive agents multiple times per step, checking `_agents_last_compute_time` against `simulator.sim_time`.

**Sources:** [src/bsk_rl/gym.py:662-699]()

### Meta-Agent Groupings

Meta-agents [gym.py:606-636]() enable hierarchical control by grouping multiple satellites under a single agent ID. This is useful for:

- Training a single policy to control multiple similar satellites
- Implementing hierarchical/centralized control schemes
- Reducing the number of agents in large constellations

```python
# Example meta-agent configuration
meta_agent_groupings = {
    "imaging_squad": ["sat_0", "sat_1", "sat_2"],  # One policy controls 3 sats
    "comms_relay": ["sat_3"],                      # Single sat
}
```

For meta-agents with multiple members:
- **Observation space** [gym.py:707-725](): `spaces.Box` with concatenated satellite observations
- **Action space** [gym.py:733-756](): `spaces.MultiDiscrete` (for discrete actions) or `spaces.Box` (for continuous actions) with concatenated satellite actions
- **Action decomposition** [gym.py:878-906](): The `_decompose_meta_action()` method splits the meta-agent action into individual satellite actions

If `only_retask_idle_meta_agent_members=True` [gym.py:608](), the decomposer only assigns actions to satellites that require retasking, ignoring other action components [gym.py:892-901]().

**Sources:** [src/bsk_rl/gym.py:603-636](), [src/bsk_rl/gym.py:878-906](), [docs/source/release_notes.rst:63-64]()

### PettingZoo API Format

The `step()` method [gym.py:908-964]() returns dictionaries keyed by agent ID:

```python
observations: dict[AgentID, SatObs]
rewards: dict[AgentID, float]
terminations: dict[AgentID, bool]
truncations: dict[AgentID, bool]
infos: dict[AgentID, dict]
```

The `infos` dictionary includes a special `"__common__"` key [gym.py:874]() for information shared across all agents (e.g., `d_ts`), which is expected by RLlib's multi-agent interfaces.

**Reward Aggregation:** For meta-agents, rewards are summed across all constituent satellites [gym.py:805-808](), with failure penalties applied to dead satellites [gym.py:799-803]().

**Event Cleanup:** When agents die, their simulation events (e.g., imaging events) are deleted to prevent memory leaks [gym.py:939-947]().

**Sources:** [src/bsk_rl/gym.py:770-964](), [docs/source/release_notes.rst:100-102]()

---

## Configuration Patterns

### World Model Auto-Detection

If `world_type` is not specified, the environment automatically determines the minimum required world model by examining `satellite.dyn_type._requires_world()` for all satellites [gym.py:214-232]().

```mermaid
graph TB
    SAT1["satellite[0].dyn_type<br/>._requires_world()"]
    SAT2["satellite[1].dyn_type<br/>._requires_world()"]
    
    DETECT["_minimum_world_model()<br/>[gym.py:214-232]"]
    
    SINGLE["Single type:<br/>Return that type"]
    SUBCLASS["Multiple types:<br/>Find common subclass"]
    COMPOSE["No common subclass:<br/>Compose new class"]
    
    SAT1 --> DETECT
    SAT2 --> DETECT
    
    DETECT --> SINGLE
    DETECT --> SUBCLASS
    DETECT --> COMPOSE
```

**Sources:** [src/bsk_rl/gym.py:214-232]()

### Correlated Satellite Randomization

The `sat_arg_randomizer` parameter [gym.py:62]() enables correlated randomization of satellite arguments across the constellation. It should be a function with signature:

```python
def randomizer(satellites: list[Satellite]) -> dict[Satellite, dict[str, Any]]:
    """Return dict mapping each satellite to its argument overrides"""
```

This function is called during `reset()` [gym.py:335-340]() before satellite arguments are generated, allowing for:
- Shared orbital planes in Walker-delta constellations
- Correlated initial battery charges
- Synchronized initial true anomalies

**Sources:** [src/bsk_rl/gym.py:167-169](), [src/bsk_rl/gym.py:335-340](), [docs/source/release_notes.rst:118-120]()

### Time Limit Randomization

The `time_limit` parameter [gym.py:66]() can be either a float or a callable:

```python
# Fixed time limit
env = GeneralSatelliteTasking(..., time_limit=5700.0)

# Randomized time limit
env = GeneralSatelliteTasking(..., time_limit=lambda: np.random.uniform(5400, 6000))
```

The callable is invoked during `reset()` via `_randomize_time_limit()` [gym.py:286-289](), and the result is rounded to the nearest multiple of `sim_rate`.

**Sources:** [src/bsk_rl/gym.py:205-208](), [src/bsk_rl/gym.py:286-289](), [docs/source/release_notes.rst:41]()

### Multiple Rewarders

If `rewarder` is a list or tuple, the environment automatically wraps it in a `ComposedReward` [gym.py:187-191](), enabling multi-objective optimization. See [ComposedReward and Multi-Objective Rewards](#6.4) for details.

**Sources:** [src/bsk_rl/gym.py:184-192]()

---

## Environment Registration

All three environment classes are registered with Gymnasium and can be instantiated using `gym.make()`:

```python
import gymnasium as gym

# Direct instantiation
env = GeneralSatelliteTasking(satellites=[...], ...)

# Or via gym.make()
env = gym.make("GeneralSatelliteTasking-v1", satellites=[...], ...)
env = gym.make("SatelliteTasking-v1", satellite=..., ...)
env = gym.make("ConstellationTasking-v1", satellites=[...], ...)
```

The registration IDs are defined in `__init__.py` [__init__.py:17-30]() with entry points referencing `bsk_rl.gym` module.

**Sources:** [src/bsk_rl/__init__.py:1-31]()

---

