<!-- source: DeepWiki mcp.deepwiki.com · repo opendilab/DI-smartcross · page 5 Configuration · fetched 2026-12-07 -->

# Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/index.rst](docs/source/index.rst)
- [docs/source/rl_environments.rst](docs/source/rl_environments.rst)
- [entry/cityflow_config/cityflow_grid_dqn_default_config.py](entry/cityflow_config/cityflow_grid_dqn_default_config.py)
- [entry/cityflow_config/cityflow_grid_ppo_default_config.py](entry/cityflow_config/cityflow_grid_ppo_default_config.py)
- [smartcross/envs/sumo_wj3_default_config.yaml](smartcross/envs/sumo_wj3_default_config.yaml)
- [smartcross/envs/tests/test_sumo_env.py](smartcross/envs/tests/test_sumo_env.py)
- [smartcross/utils/config_utils.py](smartcross/utils/config_utils.py)

</details>



This document provides an overview of the configuration system in DI-smartcross. Configuration controls all aspects of training and evaluation, including environment setup, observation/action/reward definitions, policy hyperparameters, and training parameters.

For detailed information on specific configuration topics, see:
- [Configuration System](#5.1) - Configuration loading, merging, and compilation mechanisms
- [Environment Configuration](#5.2) - Environment-specific parameters (observations, actions, rewards)
- [Policy Configuration](#5.3) - Policy architecture and learning parameters
- [Multi-Agent Configuration](#5.4) - Single-agent vs multi-agent setup

## Configuration System Overview

DI-smartcross uses a two-level configuration architecture that separates concerns between the RL framework (DI-engine) and the traffic simulation environment:

```mermaid
graph TB
    subgraph "Configuration Sources"
        DingConfig["DI-engine Config<br/>(Python/YAML)"]
        EnvConfig["Environment Config<br/>(YAML)"]
        SUMOConfig["SUMO Config<br/>(XML .sumocfg)"]
    end
    
    subgraph "Configuration Processing"
        ReadDing["read_ding_config()"]
        LoadEnv["yaml.safe_load()"]
        MergeConfig["deep_merge_dicts()"]
    end
    
    subgraph "Configuration Outputs"
        MainConfig["main_config"]
        CreateConfig["create_config"]
    end
    
    subgraph "Runtime Components"
        EnvManager["Environment Manager"]
        Policy["Policy Instance"]
        Learner["Learner"]
        Collector["Collector"]
        Evaluator["Evaluator"]
    end
    
    DingConfig --> ReadDing
    EnvConfig --> LoadEnv
    
    ReadDing --> MainConfig
    ReadDing --> CreateConfig
    LoadEnv --> MergeConfig
    MainConfig --> MergeConfig
    
    MergeConfig --> MainConfig
    
    MainConfig --> EnvManager
    MainConfig --> Policy
    MainConfig --> Learner
    MainConfig --> Collector
    MainConfig --> Evaluator
    
    CreateConfig --> EnvManager
    CreateConfig --> Policy
    
    SUMOConfig -.referenced by.-> EnvConfig
    
    style MainConfig fill:#f9f9f9
    style CreateConfig fill:#f9f9f9
```

**Diagram 1: Configuration System Architecture**

Sources: [smartcross/utils/config_utils.py:10-26](), [entry/cityflow_config/cityflow_grid_dqn_default_config.py:1-117]()

### Two-Level Configuration Architecture

The configuration system separates **DI-engine configuration** (policy, training loop, replay buffer) from **environment configuration** (observations, actions, rewards, simulator settings).

**DI-engine Configuration** includes:
- `main_config`: Policy parameters, training hyperparameters, evaluation settings
- `create_config`: Component instantiation instructions (environment type, policy type, manager type)

**Environment Configuration** includes:
- Simulator settings (SUMO/CityFlow paths, episode duration, phase durations)
- Observation definitions (types, grid sizes, normalization)
- Action definitions (action space type, multi-discrete encoding)
- Reward definitions (reward types, weighting)

Sources: [smartcross/utils/config_utils.py:10-38](), [docs/source/rl_environments.rst:11-42]()

### Configuration File Formats

DI-smartcross supports multiple configuration file formats:

| Format | Extension | Use Case | Required Variables |
|--------|-----------|----------|-------------------|
| Python | `.py` | DI-engine policy configs | `main_config`, `create_config` |
| YAML | `.yaml` | Environment configs | `env` dictionary |
| JSON | `.json` | CityFlow simulator configs | CityFlow-specific schema |
| XML | `.sumocfg` | SUMO simulator configs | SUMO-specific schema |

The `read_ding_config()` function [smartcross/utils/config_utils.py:10-26]() handles both Python and YAML formats for DI-engine configurations, dynamically importing Python modules or parsing YAML files as needed.

Sources: [smartcross/utils/config_utils.py:10-26]()

## Configuration Structure

```mermaid
graph TB
    subgraph "DI-engine Config File"
        MainConfig["main_config dict"]
        CreateConfig["create_config dict"]
    end
    
    subgraph "main_config Structure"
        EnvSection["env:<br/>- manager settings<br/>- obs_type<br/>- durations<br/>- collector/evaluator nums"]
        PolicySection["policy:<br/>- cuda<br/>- model<br/>- learn<br/>- collect<br/>- eval<br/>- other"]
    end
    
    subgraph "create_config Structure"
        EnvManagerType["env_manager:<br/>- type"]
        EnvType["env:<br/>- import_names<br/>- type"]
        PolicyType["policy:<br/>- import_names<br/>- type"]
    end
    
    subgraph "Environment Config File"
        EnvDict["env dict"]
    end
    
    subgraph "env dict Structure"
        SimSettings["Simulator Settings:<br/>- sumocfg_path/cityflow_cfg<br/>- gui<br/>- max_episode_steps<br/>- green_duration<br/>- yellow_duration"]
        ObsSettings["obs:<br/>- obs_type<br/>- lane_grid_num<br/>- use_centralized_obs"]
        ActionSettings["action:<br/>- action_type<br/>- use_multi_discrete"]
        RewardSettings["reward:<br/>- reward_type<br/>- use_centralized_reward"]
    end
    
    MainConfig --> EnvSection
    MainConfig --> PolicySection
    CreateConfig --> EnvManagerType
    CreateConfig --> EnvType
    CreateConfig --> PolicyType
    
    EnvDict --> SimSettings
    EnvDict --> ObsSettings
    EnvDict --> ActionSettings
    EnvDict --> RewardSettings
    
    EnvDict -.merged into.-> EnvSection
    
    style MainConfig fill:#f9f9f9
    style CreateConfig fill:#f9f9f9
    style EnvDict fill:#f9f9f9
```

**Diagram 2: Configuration Structure Hierarchy**

Sources: [entry/cityflow_config/cityflow_grid_dqn_default_config.py:4-117](), [smartcross/envs/sumo_wj3_default_config.yaml:1-24]()

### Main Configuration Components

The `main_config` dictionary contains two primary sections:

**`env` section**: Environment and data collection parameters
- `manager`: Subprocess management settings (`shared_memory`, `context`, `retry_type`)
- `obs_type`: List of observation types (e.g., `['phase', 'lane_vehicle_num']`)
- `max_episode_steps` or `max_episode_duration`: Episode length
- `green_duration`, `yellow_duration`: Traffic phase durations
- `collector_env_num`: Number of parallel data collection environments
- `evaluator_env_num`: Number of parallel evaluation environments
- `n_evaluator_episode`: Episodes per evaluation
- `stop_value`: Training convergence threshold

**`policy` section**: Policy architecture and training parameters
- `cuda`: GPU usage flag
- `model`: Neural network architecture specification
- `learn`: Learning hyperparameters (batch size, learning rate, etc.)
- `collect`: Data collection parameters (unroll length, sample count)
- `eval`: Evaluation frequency and settings
- `other`: Algorithm-specific parameters (epsilon decay, replay buffer)

Sources: [entry/cityflow_config/cityflow_grid_dqn_default_config.py:4-98](), [entry/cityflow_config/cityflow_grid_ppo_default_config.py:3-76]()

### Environment Configuration Section

Environment configurations define simulator-specific and RL interface parameters:

**SUMO Environment Configuration** [smartcross/envs/sumo_wj3_default_config.yaml:1-24]():
```yaml
env:
  sumocfg_path: 'sumo_wj3/rl_wj.sumocfg'
  gui: False
  inference: False
  max_episode_steps: 1500
  green_duration: 10
  yellow_duration: 3
  tls: ['ftddj_wjj', 'ftddj_frj', 'htddj_gsndj']
  obs:
    obs_type: [phase, lane_pos_vec]
    lane_grid_num: 10
    queue_len_ratio: 7.5
    use_centralized_obs: True
    padding: False
  action:
    action_type: change
    use_multi_discrete: True
  reward:
    use_centralized_reward: True
    reward_type:
      queue_len: 1.0
```

**CityFlow Environment Configuration** [entry/cityflow_config/cityflow_grid_dqn_default_config.py:6-23]():
```python
env=dict(
    obs_type=['phase', 'lane_vehicle_num', 'lane_waiting_vehicle_num'],
    max_episode_duration=1000,
    green_duration=30,
    yellow_duration=5,
    red_duration=0,
    n_evaluator_episode=1,
    stop_value=0,
    collector_env_num=15,
    evaluator_env_num=1,
)
```

Sources: [smartcross/envs/sumo_wj3_default_config.yaml:1-24](), [entry/cityflow_config/cityflow_grid_dqn_default_config.py:6-23](), [docs/source/rl_environments.rst:29-41]()

### Policy Configuration Section

Policy configuration includes model architecture and training algorithm parameters:

**DQN Policy Configuration** [entry/cityflow_config/cityflow_grid_dqn_default_config.py:25-97]():
- `model`: Network architecture (observation shape, action shape, dueling head)
- `learn`: Training parameters (update frequency, batch size, target network update)
- `collect`: Data collection (unroll length, sample count per collect)
- `other`: DQN-specific settings (epsilon decay, replay buffer size)

**PPO Policy Configuration** [entry/cityflow_config/cityflow_grid_ppo_default_config.py:24-76]():
- `model`: Actor-critic architecture specification
- `learn`: On-policy training (epochs per collect, clip ratio, entropy weight)
- `collect`: GAE parameters (discount factor, lambda)

Sources: [entry/cityflow_config/cityflow_grid_dqn_default_config.py:25-97](), [entry/cityflow_config/cityflow_grid_ppo_default_config.py:24-76]()

### Create Configuration Section

The `create_config` dictionary specifies how components are instantiated:

```python
create_config = dict(
    env_manager=dict(type='subprocess'),
    env=dict(
        import_names=['smartcross.envs.cityflow_env'],
        type='cityflow_env',
    ),
    policy=dict(
        import_names=['dizoo.common.policy.md_dqn'],
        type='md_dqn',
    ),
)
```

- `env_manager.type`: Environment manager type (`'subprocess'` or `'base'`)
- `env.import_names`: Module paths to import for environment registration
- `env.type`: Environment registry key
- `policy.import_names`: Module paths to import for policy registration
- `policy.type`: Policy registry key

Sources: [entry/cityflow_config/cityflow_grid_dqn_default_config.py:101-113](), [entry/cityflow_config/cityflow_grid_ppo_default_config.py:79-91]()

## Configuration Loading Process

```mermaid
sequenceDiagram
    participant User
    participant ConfigUtils["config_utils"]
    participant DingEngine["DI-engine"]
    participant EnvFactory["Environment Factory"]
    participant PolicyFactory["Policy Factory"]
    
    Note over User,PolicyFactory: Configuration Loading Phase
    User->>ConfigUtils: get_sumo_config(args)
    ConfigUtils->>ConfigUtils: read_ding_config(ding_cfg)
    
    alt Config is .py file
        ConfigUtils->>ConfigUtils: import_module(cfg_module)
        ConfigUtils->>ConfigUtils: Extract main_config, create_config
    else Config is .yaml file
        ConfigUtils->>ConfigUtils: yaml.safe_load()
        ConfigUtils->>ConfigUtils: EasyDict conversion
    end
    
    ConfigUtils->>ConfigUtils: yaml.safe_load(env_cfg)
    ConfigUtils->>ConfigUtils: deep_merge_dicts(env_cfg, main_cfg)
    ConfigUtils-->>User: main_config, create_config
    
    Note over User,PolicyFactory: Component Instantiation
    User->>DingEngine: compile_config(main_config, create_config)
    DingEngine-->>User: compiled_config
    
    User->>EnvFactory: create_env_manager(compiled_config)
    EnvFactory->>EnvFactory: Import from env.import_names
    EnvFactory->>EnvFactory: Create env instances
    EnvFactory-->>User: env_manager
    
    User->>PolicyFactory: create_policy(compiled_config)
    PolicyFactory->>PolicyFactory: Import from policy.import_names
    PolicyFactory->>PolicyFactory: Instantiate policy
    PolicyFactory-->>User: policy
```

**Diagram 3: Configuration Loading and Component Instantiation Sequence**

Sources: [smartcross/utils/config_utils.py:10-38]()

### Reading Configuration Files

The `read_ding_config()` function handles DI-engine configuration loading:

1. **Determine file type** from extension (`.py` or `.yaml`)
2. **Python files**: Import module dynamically, extract `main_config` and `create_config` from module namespace
3. **YAML files**: Use `yaml.safe_load()` to parse, convert to `EasyDict` for dot notation access
4. **Validation**: Ensure both `main_config` and `create_config` are present

```python
# Example usage from tests
with open('smartcross/envs/sumo_wj3_default_config.yaml') as f:
    cfg = yaml.safe_load(f)
cfg = EasyDict(cfg)
env = SumoEnv(config=cfg.env)
```

Sources: [smartcross/utils/config_utils.py:10-26](), [smartcross/envs/tests/test_sumo_env.py:12-16](), [docs/source/rl_environments.rst:16-25]()

### Configuration Merging

The `get_sumo_config()` function merges environment configuration with DI-engine configuration:

1. **Load DI-engine config** using `read_ding_config(args.ding_cfg)`
2. **Load environment config** from YAML file using `yaml.safe_load(args.env_cfg)`
3. **Merge configurations** using `deep_merge_dicts(sumoenv_cfg, main_cfg)`
   - Environment config values override DI-engine config for conflicting keys
   - Nested dictionaries are merged recursively
4. **Return merged config** for environment instantiation

The merging ensures environment-specific settings (observations, actions, rewards) take precedence while preserving policy and training settings from the DI-engine config.

Sources: [smartcross/utils/config_utils.py:29-38]()

## Configuration Examples

### SUMO Environment Configuration

**WJ3 Environment** [smartcross/envs/sumo_wj3_default_config.yaml:1-24]():

| Parameter | Value | Description |
|-----------|-------|-------------|
| `sumocfg_path` | `'sumo_wj3/rl_wj.sumocfg'` | Path to SUMO configuration XML |
| `gui` | `False` | Disable SUMO GUI for training |
| `max_episode_steps` | `1500` | Maximum steps per episode |
| `green_duration` | `10` | Green phase duration (seconds) |
| `yellow_duration` | `3` | Yellow phase duration (seconds) |
| `tls` | `['ftddj_wjj', 'ftddj_frj', 'htddj_gsndj']` | Traffic light IDs |
| `obs.obs_type` | `[phase, lane_pos_vec]` | Observation types |
| `obs.lane_grid_num` | `10` | Grid subdivisions for lane occupancy |
| `obs.use_centralized_obs` | `True` | Concatenate all crossing observations |
| `action.use_multi_discrete` | `True` | Use MultiDiscrete action space |
| `reward.reward_type.queue_len` | `1.0` | Queue length reward weight |

Sources: [smartcross/envs/sumo_wj3_default_config.yaml:1-24](), [docs/source/rl_environments.rst:29-66]()

### CityFlow Environment Configuration

**Grid 2x3 DQN Configuration** [entry/cityflow_config/cityflow_grid_dqn_default_config.py:4-98]():

**Environment Section**:
- `obs_type`: `['phase', 'lane_vehicle_num', 'lane_waiting_vehicle_num']`
- `max_episode_duration`: `1000` steps
- `green_duration`: `30` seconds
- `yellow_duration`: `5` seconds
- `collector_env_num`: `15` parallel environments
- `evaluator_env_num`: `1` evaluation environment

**Policy Section**:
- `model.obs_shape`: `264` (observation dimension)
- `model.action_shape`: `[4] * 6` (4 phases × 6 crossings)
- `model.dueling`: `True` (dueling DQN architecture)
- `learn.batch_size`: `64`
- `learn.learning_rate`: `1e-4`
- `learn.target_update_freq`: `100` steps
- `collect.n_sample`: `600` samples per collect
- `other.eps.start`: `0.95` (initial exploration)
- `other.eps.end`: `0.1` (final exploration)
- `other.replay_buffer.replay_buffer_size`: `400000`

Sources: [entry/cityflow_config/cityflow_grid_dqn_default_config.py:4-98]()

### Policy Configuration

**PPO Multi-Agent Configuration** [entry/cityflow_config/cityflow_grid_ppo_default_config.py:3-76]():

Key differences from DQN:
- `learn.epoch_per_collect`: `4` (on-policy learning)
- `learn.clip_ratio`: `0.2` (PPO clipping)
- `learn.entropy_weight`: `0.01` (exploration bonus)
- `collect.gae_lambda`: `0.95` (GAE parameter)
- No replay buffer (on-policy algorithm)

Sources: [entry/cityflow_config/cityflow_grid_ppo_default_config.py:3-76](), [docs/source/rl_environments.rst:68-74]()

## Configuration Best Practices

### Observation Configuration
- Use `use_centralized_obs: True` for single-agent control of multiple crossings
- Set `use_centralized_obs: False` with `multi_agent` policy config for multi-agent training
- Choose `obs_type` based on environment complexity (simple: `phase` only, complex: add `lane_pos_vec`, `queue_len`)

### Action Configuration
- Set `use_multi_discrete: True` to reduce action space dimensionality
- Use `action_type: change` for explicit phase change actions

### Reward Configuration
- Weight multiple reward types (e.g., `queue_len: 1.0, wait_time: 0.5`)
- Use `use_centralized_reward: True` for single-agent scenarios
- Set `use_centralized_reward: False` for independent multi-agent rewards

### Training Configuration
- Increase `collector_env_num` for faster data collection (15-30 typical)
- Set `evaluator_env_num: 1` (single environment sufficient for evaluation)
- Adjust `max_episode_steps` based on traffic pattern complexity (1000-3000 typical)

Sources: [docs/source/rl_environments.rst:11-74](), [smartcross/envs/sumo_wj3_default_config.yaml:1-24]()

---

