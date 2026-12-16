<!-- source: DeepWiki mcp.deepwiki.com · repo opendilab/DI-smartcross · page 7 Advanced Topics · fetched 2026-12-07 -->

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [smartcross/envs/action/__init__.py](smartcross/envs/action/__init__.py)
- [smartcross/envs/action/sumo_action.py](smartcross/envs/action/sumo_action.py)
- [smartcross/envs/action/sumo_action_runner.py](smartcross/envs/action/sumo_action_runner.py)
- [smartcross/envs/obs/sumo_obs.py](smartcross/envs/obs/sumo_obs.py)
- [smartcross/envs/reward/__init__.py](smartcross/envs/reward/__init__.py)
- [smartcross/envs/reward/sumo_reward.py](smartcross/envs/reward/sumo_reward.py)
- [smartcross/envs/reward/sumo_reward_runner.py](smartcross/envs/reward/sumo_reward_runner.py)

</details>



This page provides an overview of DI-smartcross's customization capabilities, explaining the modular architecture that enables developers to extend the platform with custom environment components. This section is intended for advanced users who need to go beyond the provided environments, observations, actions, and rewards.

For step-by-step guides on implementing specific customizations, see:
- Custom Environments: [7.1](#7.1)
- Custom Observations: [7.2](#7.2)
- Custom Actions: [7.3](#7.3)
- Custom Rewards: [7.4](#7.4)

For configuration of existing components, see the Configuration section [5](#5).

## Modular Component Architecture

DI-smartcross employs a two-tier component architecture that separates state management from core processing logic. This design enables component reusability and independent customization of each environment subsystem.

### Component Hierarchy

```mermaid
graph TB
    subgraph "DI-engine Base Classes"
        EnvElement["EnvElement<br/>(ding.envs.common)"]
        EnvElementRunner["EnvElementRunner<br/>(ding.envs.common)"]
    end
    
    subgraph "Observation Components"
        SumoObs["SumoObs<br/>smartcross/envs/obs/sumo_obs.py"]
        SumoObsRunner["SumoObsRunner<br/>smartcross/envs/obs/sumo_obs_runner.py"]
    end
    
    subgraph "Action Components"
        SumoAction["SumoAction<br/>smartcross/envs/action/sumo_action.py"]
        SumoActionRunner["SumoActionRunner<br/>smartcross/envs/action/sumo_action_runner.py"]
    end
    
    subgraph "Reward Components"
        SumoReward["SumoReward<br/>smartcross/envs/reward/sumo_reward.py"]
        SumoRewardRunner["SumoRewardRunner<br/>smartcross/envs/reward/sumo_reward_runner.py"]
    end
    
    subgraph "Environment Integration"
        SumoEnv["SumoEnv / CityflowEnv<br/>Uses runners in reset() and step()"]
    end
    
    EnvElement --> SumoObs
    EnvElement --> SumoAction
    EnvElement --> SumoReward
    
    EnvElementRunner --> SumoObsRunner
    EnvElementRunner --> SumoActionRunner
    EnvElementRunner --> SumoRewardRunner
    
    SumoObsRunner --> SumoObs
    SumoActionRunner --> SumoAction
    SumoRewardRunner --> SumoReward
    
    SumoEnv --> SumoObsRunner
    SumoEnv --> SumoActionRunner
    SumoEnv --> SumoRewardRunner
```

**Component Hierarchy Diagram**: Shows the inheritance and composition relationships between base classes, component implementations, and environment integration.

Sources: [smartcross/envs/obs/sumo_obs.py:14](), [smartcross/envs/action/sumo_action.py:10](), [smartcross/envs/reward/sumo_reward.py:10](), [smartcross/envs/action/sumo_action_runner.py:11](), [smartcross/envs/reward/sumo_reward_runner.py:10]()

### Two-Tier Pattern: Core and Runner

Each environment component follows a consistent two-tier pattern:

| Tier | Base Class | Responsibilities | Example |
|------|-----------|------------------|---------|
| **Core** | `EnvElement` | Defines spaces, processes data, implements core logic | `SumoObs`, `SumoAction`, `SumoReward` |
| **Runner** | `EnvElementRunner` | Manages state, handles lifecycle (reset/get), wraps Core | `SumoObsRunner`, `SumoActionRunner`, `SumoRewardRunner` |

**Core Components** (`EnvElement` subclasses):
- Define the `space` property (observation_space, action_space, reward_space)
- Implement `_init(env, cfg)` to initialize from configuration
- Provide data processing methods (`_to_agent_processor`, `_from_agent_processor`)
- Remain stateless or maintain minimal internal state

**Runner Components** (`EnvElementRunner` subclasses):
- Wrap a Core component instance
- Maintain episode state (e.g., `_last_action`, `_final_eval_reward`)
- Provide `reset()` method to clear episode state
- Provide `get()` method to retrieve processed data
- Expose the Core's `space` property

Sources: [smartcross/envs/obs/sumo_obs.py:14-25](), [smartcross/envs/action/sumo_action_runner.py:11-24](), [smartcross/envs/reward/sumo_reward_runner.py:10-28]()

## Customizable Component Types

DI-smartcross supports customization of four primary component types:

```mermaid
graph LR
    subgraph "Customizable Components"
        Obs["Observation<br/>What the agent sees"]
        Action["Action<br/>How the agent acts"]
        Reward["Reward<br/>What the agent optimizes"]
        Env["Environment<br/>Complete simulation wrapper"]
    end
    
    subgraph "Observation Features"
        ObsPhase["phase: Current signal phases"]
        ObsLanePos["lane_pos_vec: Vehicle positions"]
        ObsVolume["traffic_volumn: Lane occupancy"]
        ObsQueue["queue_len: Queue lengths"]
        ObsCustom["Custom features..."]
    end
    
    subgraph "Action Types"
        ActionChange["change: Phase selection"]
        ActionSwitch["switch: Next phase toggle"]
        ActionCustom["Custom actions..."]
    end
    
    subgraph "Reward Metrics"
        RewardQueue["queue_len: Minimize queues"]
        RewardWait["wait_time: Minimize waiting"]
        RewardDelay["delay_time: Minimize delays"]
        RewardPressure["pressure: Balance flow"]
        RewardCustom["Custom metrics..."]
    end
    
    Obs --> ObsPhase
    Obs --> ObsLanePos
    Obs --> ObsVolume
    Obs --> ObsQueue
    Obs --> ObsCustom
    
    Action --> ActionChange
    Action --> ActionSwitch
    Action --> ActionCustom
    
    Reward --> RewardQueue
    Reward --> RewardWait
    Reward --> RewardDelay
    Reward --> RewardPressure
    Reward --> RewardCustom
```

**Customizable Components Diagram**: Shows the four main component types and their extensible features.

### 1. Observation Components

Observations define what information the RL agent receives about the traffic state. The `SumoObs` class demonstrates the supported observation types:

- `phase`: One-hot encoded current traffic light phase [smartcross/envs/obs/sumo_obs.py:38-39]()
- `lane_pos_vec`: Discretized vehicle positions on lanes [smartcross/envs/obs/sumo_obs.py:40-42]()
- `traffic_volumn`: Number of vehicles per lane [smartcross/envs/obs/sumo_obs.py:43-44]()
- `queue_len`: Queue length per lane [smartcross/envs/obs/sumo_obs.py:45-47]()

The observation configuration also controls:
- **Centralized vs. Decentralized**: `use_centralized_obs` determines whether agents receive global or local observations [smartcross/envs/obs/sumo_obs.py:31]()
- **Padding**: `padding` enables feature dimension alignment across heterogeneous intersections [smartcross/envs/obs/sumo_obs.py:32]()

For implementation details, see [7.2](#7.2).

### 2. Action Components

Actions define how the RL agent controls traffic lights. The `SumoAction` class shows the action processing pattern:

- `change`: Select a specific phase index from available phases [smartcross/envs/action/sumo_action.py:34-35]()
- Yellow phase transitions: Automatically inserted when changing phases [smartcross/envs/action/sumo_action_runner.py:29-32]()

Action encoding supports:
- **Multi-Discrete**: Separate action dimension per traffic light [smartcross/envs/action/sumo_action.py:39-41]()
- **Naive Discrete**: Single discrete action (not implemented) [smartcross/envs/action/sumo_action.py:43-44]()

For implementation details, see [7.3](#7.3).

### 3. Reward Components

Rewards define the optimization objective for the RL agent. The `SumoReward` class implements four reward types:

- `queue_len`: Negative average queue length across lanes [smartcross/envs/reward/sumo_reward.py:42-44]()
- `wait_time`: Negative average wait time per vehicle [smartcross/envs/reward/sumo_reward.py:45-47]()
- `delay_time`: Negative average delay time per vehicle [smartcross/envs/reward/sumo_reward.py:48-50]()
- `pressure`: Negative difference between incoming and outgoing flows [smartcross/envs/reward/sumo_reward.py:51-53]()

Rewards can be:
- **Weighted combinations**: Multiple metrics with configurable coefficients [smartcross/envs/reward/sumo_reward.py:29-30]()
- **Centralized**: Sum across all intersections [smartcross/envs/reward/sumo_reward.py:54-55]()

For implementation details, see [7.4](#7.4).

### 4. Environment Components

Complete environment wrappers integrate observations, actions, and rewards with traffic simulators. Custom environments can:
- Wrap new simulators beyond SUMO and CityFlow
- Implement custom simulation logic
- Define new traffic scenarios

For implementation details, see [7.1](#7.1).

Sources: [smartcross/envs/obs/sumo_obs.py:11](), [smartcross/envs/action/sumo_action.py:7](), [smartcross/envs/reward/sumo_reward.py:7]()

## Component Integration Flow

The following diagram shows how custom components integrate into the environment execution cycle:

```mermaid
sequenceDiagram
    participant Env as "SumoEnv<br/>(environment wrapper)"
    participant ObsRunner as "SumoObsRunner<br/>(state manager)"
    participant ObsCore as "SumoObs<br/>(processing logic)"
    participant ActionRunner as "SumoActionRunner<br/>(state manager)"
    participant ActionCore as "SumoAction<br/>(processing logic)"
    participant RewardRunner as "SumoRewardRunner<br/>(state manager)"
    participant RewardCore as "SumoReward<br/>(processing logic)"
    participant Crossing as "Crossing objects<br/>(traffic lights)"
    
    Note over Env,Crossing: Initialization Phase
    Env->>ObsRunner: _init(env, cfg)
    ObsRunner->>ObsCore: create SumoObs(env, cfg)
    ObsCore->>ObsCore: Define observation_space
    
    Env->>ActionRunner: _init(env, cfg)
    ActionRunner->>ActionCore: create SumoAction(env, cfg)
    ActionCore->>ActionCore: Define action_space
    
    Env->>RewardRunner: _init(env, cfg)
    RewardRunner->>RewardCore: create SumoReward(env, cfg)
    
    Note over Env,Crossing: Episode Reset
    Env->>ObsRunner: reset()
    ObsRunner->>ObsRunner: Clear episode state
    Env->>ActionRunner: reset()
    ActionRunner->>ActionRunner: _last_action = None
    Env->>RewardRunner: reset()
    RewardRunner->>RewardRunner: _final_eval_reward = 0
    
    Env->>ObsRunner: get()
    ObsRunner->>ObsCore: _to_agent_processor()
    ObsCore->>Crossing: get_onehot_phase(), get_lane_queue_len()
    Crossing-->>ObsCore: traffic state data
    ObsCore-->>ObsRunner: processed observation
    ObsRunner-->>Env: observation
    
    Note over Env,Crossing: Episode Step
    Env->>ActionRunner: get(raw_action)
    ActionRunner->>ActionCore: _from_agent_processor(data)
    ActionCore->>Crossing: get_yellow_phase_index(), get_green_phase_index()
    Crossing-->>ActionCore: phase indices
    ActionCore-->>ActionRunner: yellow/green phases
    ActionRunner-->>Env: processed action
    
    Env->>Env: Execute simulation steps
    Env->>Crossing: update_timestep()
    
    Env->>ObsRunner: get()
    ObsRunner->>ObsCore: _to_agent_processor()
    ObsCore->>Crossing: Query new state
    ObsCore-->>ObsRunner: new observation
    ObsRunner-->>Env: observation
    
    Env->>RewardRunner: get()
    RewardRunner->>RewardCore: _to_agent_processor()
    RewardCore->>Crossing: get_lane_queue_len(), get_lane_wait_time()
    Crossing-->>RewardCore: reward metrics
    RewardCore-->>RewardRunner: reward value
    RewardRunner->>RewardRunner: Accumulate to _final_eval_reward
    RewardRunner-->>Env: reward
```

**Component Integration Flow Diagram**: Shows the complete lifecycle of component initialization, reset, and step execution with actual method names and classes.

This flow demonstrates several key integration points:

1. **Initialization**: Runners instantiate Core components with environment and configuration [smartcross/envs/action/sumo_action_runner.py:13-23]()
2. **Reset**: Runners clear episode-specific state [smartcross/envs/action/sumo_action_runner.py:35-36](), [smartcross/envs/reward/sumo_reward_runner.py:35-36]()
3. **Observation Collection**: Core extracts features from Crossing objects [smartcross/envs/obs/sumo_obs.py:83-96]()
4. **Action Processing**: Runner maintains `_last_action` for yellow phase logic [smartcross/envs/action/sumo_action_runner.py:25-33]()
5. **Reward Calculation**: Core aggregates metrics across intersections [smartcross/envs/reward/sumo_reward.py:38-56]()

Sources: [smartcross/envs/obs/sumo_obs.py:25-82](), [smartcross/envs/action/sumo_action_runner.py:13-36](), [smartcross/envs/reward/sumo_reward_runner.py:19-36]()

## Configuration-Driven Instantiation

Custom components are instantiated through configuration dictionaries passed to their `_init()` methods. This pattern enables component customization without code changes:

```mermaid
graph TB
    subgraph "Configuration Files"
        YAMLConfig["YAML/JSON Config<br/>envs/sumo_wj3_default_config.yaml"]
    end
    
    subgraph "Configuration Parsing"
        EnvCfg["env_cfg = config.env<br/>Contains obs, action, reward sub-configs"]
        ObsCfg["obs_cfg = env_cfg.obs"]
        ActionCfg["action_cfg = env_cfg.action"]
        RewardCfg["reward_cfg = env_cfg.reward"]
    end
    
    subgraph "Component Instantiation"
        ObsInit["SumoObsRunner._init(engine, obs_cfg)"]
        ActionInit["SumoActionRunner._init(engine, action_cfg)"]
        RewardInit["SumoRewardRunner._init(engine, reward_cfg)"]
    end
    
    subgraph "Configuration Parameters"
        ObsParams["obs_type: ['phase', 'queue_len']<br/>use_centralized_obs: True<br/>padding: False<br/>lane_grid_num: 20"]
        ActionParams["action_type: 'change'<br/>use_multi_discrete: True"]
        RewardParams["reward_type:<br/>  queue_len: -0.25<br/>  wait_time: -0.01<br/>use_centralized_reward: True"]
    end
    
    YAMLConfig --> EnvCfg
    
    EnvCfg --> ObsCfg
    EnvCfg --> ActionCfg
    EnvCfg --> RewardCfg
    
    ObsCfg --> ObsParams
    ActionCfg --> ActionParams
    RewardCfg --> RewardParams
    
    ObsParams --> ObsInit
    ActionParams --> ActionInit
    RewardParams --> RewardInit
```

**Configuration-Driven Instantiation Diagram**: Shows how configuration files map to component initialization parameters.

Key configuration patterns:

| Component | Key Configuration Parameters | File Reference |
|-----------|------------------------------|----------------|
| **Observation** | `obs_type`, `use_centralized_obs`, `padding`, `lane_grid_num`, `queue_len_ratio` | [smartcross/envs/obs/sumo_obs.py:25-32]() |
| **Action** | `action_type`, `use_multi_discrete` | [smartcross/envs/action/sumo_action.py:20-32]() |
| **Reward** | `reward_type` (dict with weights), `use_centralized_reward` | [smartcross/envs/reward/sumo_reward.py:20-31]() |

The `_init()` method signature is standardized across all components:

```python
def _init(self, env: BaseEnv, cfg: Dict) -> None:
    self._env = env  # or self._engine for runners
    self._cfg = cfg
    # Component-specific initialization using cfg parameters
```

This pattern allows custom components to:
- Accept arbitrary configuration parameters
- Validate parameters against allowed values (e.g., `ALL_OBS_TYPE`, `ALL_ACTION_TYPE`, `ALL_REWARD_TYPE`)
- Dynamically construct spaces based on configuration
- Share configuration structure with built-in components

Sources: [smartcross/envs/obs/sumo_obs.py:25-82](), [smartcross/envs/action/sumo_action.py:20-49](), [smartcross/envs/reward/sumo_reward.py:20-36]()

## Space Definition Requirements

Each component type must define appropriate Gym spaces that the RL framework can query:

| Component Type | Required Space | Typical Implementation |
|---------------|---------------|------------------------|
| **Observation** | `observation_space` | `gym.spaces.Box` for continuous features<br/>`gym.spaces.Dict` for multi-agent with agent_state, global_state, action_mask |
| **Action** | `action_space` | `gym.spaces.MultiDiscrete` for per-agent discrete actions<br/>`gym.spaces.Discrete` for centralized discrete actions |
| **Reward** | `reward_space` (optional) | Typically unbounded, defined by `_value` dict with min/max/dtype |

Example space definitions from existing components:

**Observation Space** [smartcross/envs/obs/sumo_obs.py:55-76]():
```python
# Centralized
self._space = gym.spaces.Box(low=0, high=1, shape=(self._shape,), dtype=np.float32)

# Multi-agent
self._space = gym.spaces.Dict({
    'agent_state': gym.spaces.Box(low=0, high=1, shape=(agent_state_shape,)),
    'global_state': gym.spaces.Box(low=0, high=1, shape=(global_state_shape,)),
    'action_mask': gym.spaces.Box(low=0, high=1, shape=(self._tl_num,))
})
```

**Action Space** [smartcross/envs/action/sumo_action.py:39-44]():
```python
# Multi-discrete (per-agent discrete actions)
self._space = gym.spaces.MultiDiscrete(action_shape)  # e.g., [8, 8, 8] for 3 agents with 8 phases each
```

Sources: [smartcross/envs/obs/sumo_obs.py:55-81](), [smartcross/envs/action/sumo_action.py:29-49]()

## Extension Points Summary

The following table summarizes the primary extension points for customizing DI-smartcross:

| Customization Goal | Implementation Approach | Key Classes to Extend | Configuration Parameters |
|-------------------|------------------------|----------------------|-------------------------|
| **New observation features** | Add to `obs_type` set, implement extraction in `_get_tls_feature()` | `SumoObs` [7.2](#7.2) | `obs_type`, feature-specific params |
| **New action types** | Add to `action_type` set, implement processing in `_from_agent_processor()` | `SumoAction` [7.3](#7.3) | `action_type`, encoding params |
| **New reward metrics** | Add to `reward_type` dict, implement calculation in `_to_agent_processor()` | `SumoReward` [7.4](#7.4) | `reward_type` (metric: weight) |
| **New environment** | Implement environment wrapper with standard RL interface | `BaseEnv` subclass [7.1](#7.1) | Environment-specific config |

For detailed implementation guides, see the corresponding sub-pages:
- [7.1 Custom Environments](#7.1)
- [7.2 Custom Observations](#7.2)
- [7.3 Custom Actions](#7.3)
- [7.4 Custom Rewards](#7.4)

Sources: [smartcross/envs/obs/sumo_obs.py](), [smartcross/envs/action/sumo_action.py](), [smartcross/envs/reward/sumo_reward.py](), [smartcross/envs/action/__init__.py](), [smartcross/envs/reward/__init__.py]()

---

