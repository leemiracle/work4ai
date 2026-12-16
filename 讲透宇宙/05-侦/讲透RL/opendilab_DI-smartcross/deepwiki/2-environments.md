<!-- source: DeepWiki mcp.deepwiki.com · repo opendilab/DI-smartcross · page 2 Environments · fetched 2026-12-07 -->

# Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/figs/qr.png](docs/figs/qr.png)
- [docs/source/index.rst](docs/source/index.rst)
- [docs/source/rl_environments.rst](docs/source/rl_environments.rst)
- [entry/cityflow_config/cityflow_grid_ppo_default_config.py](entry/cityflow_config/cityflow_grid_ppo_default_config.py)
- [setup.py](setup.py)

</details>



This document provides an overview of the environment system in DI-smartcross, which wraps traffic simulators (SUMO and CityFlow) to provide standardized Reinforcement Learning interfaces. Environments handle the complete lifecycle of traffic simulation episodes, including observation collection, action execution, reward calculation, and simulator state management.

For detailed information about specific environment types, see [SUMO Environments](#2.1) and [CityFlow Environments](#2.2). For information about training and evaluation workflows that use these environments, see [Training and Evaluation](#4).

## Purpose and Design

DI-smartcross environments serve as the bridge between traffic simulators and RL algorithms. They transform raw simulator state into structured observations, convert agent actions into simulator commands, and compute rewards based on traffic performance metrics. The environment system follows a modular architecture where observation, action, and reward logic are separated into independent, configurable components.

Both SUMO and CityFlow environments implement the standard OpenAI Gym interface (`reset()`, `step()`, `close()`) and are compatible with DI-engine's environment management system. They support both single-agent (centralized control) and multi-agent (distributed control) configurations through a unified interface.

**Sources:** [README.md:23-33](), [docs/source/rl_environments.rst:1-11]()

## Environment Hierarchy

```mermaid
graph TB
    subgraph "Base Interface"
        GymEnv["gym.Env<br/>(OpenAI Gym)"]
    end
    
    subgraph "DI-smartcross Environments"
        SumoEnv["SumoEnv<br/>smartcross.envs.sumo_env"]
        CityflowEnv["CityflowEnv<br/>smartcross.envs.cityflow_env"]
    end
    
    subgraph "Environment Components"
        Crossing["Crossing<br/>smartcross.envs.crossing"]
        ObsSystem["Observation System<br/>smartcross.envs.obs"]
        ActionSystem["Action System<br/>smartcross.envs.action"]
        RewardSystem["Reward System<br/>smartcross.envs.reward"]
    end
    
    subgraph "Traffic Simulators"
        SUMO["SUMO<br/>(traci API)"]
        CityFlow["CityFlow<br/>(CityFlow API)"]
    end
    
    GymEnv --> SumoEnv
    GymEnv --> CityflowEnv
    
    SumoEnv --> Crossing
    SumoEnv --> ObsSystem
    SumoEnv --> ActionSystem
    SumoEnv --> RewardSystem
    SumoEnv --> SUMO
    
    CityflowEnv --> Crossing
    CityflowEnv --> ObsSystem
    CityflowEnv --> ActionSystem
    CityflowEnv --> RewardSystem
    CityflowEnv --> CityFlow
    
    Crossing -.queries.-> SUMO
    Crossing -.queries.-> CityFlow
```

**Sources:** [smartcross/envs/__init__.py](), [README.md:101-152](), [setup.py:37-39]()

## Simulator Integration

DI-smartcross integrates two widely-used traffic simulators with different characteristics:

| Simulator | Interface | Granularity | Configuration Format | Use Cases |
|-----------|-----------|-------------|----------------------|-----------|
| **SUMO** | TraCI (Python API) | Microscopic (vehicle-level) | `.sumocfg`, `.net.xml`, `.rou.xml` | Detailed vehicle dynamics, real-world road networks |
| **CityFlow** | CityFlow Engine | Mesoscopic (lane-level) | `.json` config with roadnet and flow files | Large-scale networks, faster simulation |

Both simulators are accessed through environment wrappers that abstract simulator-specific details behind a common interface.

```mermaid
graph LR
    subgraph "RL Agent"
        Policy["Policy<br/>(DQN/PPO/etc)"]
    end
    
    subgraph "Environment Layer"
        EnvWrapper["SumoEnv or<br/>CityflowEnv"]
        ObsRunner["ObsRunner"]
        ActionRunner["ActionRunner"]
        RewardRunner["RewardRunner"]
    end
    
    subgraph "Simulator Layer"
        SimAPI["Simulator API<br/>(traci or CityFlow)"]
        SimEngine["Simulation Engine<br/>(SUMO or CityFlow)"]
    end
    
    Policy -->|"action"| EnvWrapper
    EnvWrapper -->|"obs, reward, done"| Policy
    
    EnvWrapper --> ObsRunner
    EnvWrapper --> ActionRunner
    EnvWrapper --> RewardRunner
    
    EnvWrapper --> SimAPI
    SimAPI --> SimEngine
    
    ObsRunner -.query state.-> SimAPI
    ActionRunner -.send commands.-> SimAPI
    RewardRunner -.query metrics.-> SimAPI
```

**Sources:** [README.md:25-26](), [docs/source/rl_environments.rst:8-28]()

## Environment Components

Each environment is composed of three modular subsystems that can be independently configured:

### Observation System

The observation system collects and processes simulator state into feature vectors for the RL agent. Components include:
- **Runners** (`SumoObsRunner`, `CityflowObsRunner`): Manage observation lifecycle and define `observation_space`
- **Core Logic** (`SumoObs`, `CityflowObs`): Extract specific observation types (phase, lane occupancy, vehicle counts, etc.)

Supported observation types vary by simulator but commonly include traffic light phase, lane vehicle counts, waiting vehicle counts, and queue lengths. See [Observation System](#2.4) for details.

### Action System

The action system converts agent decisions into simulator commands. Components include:
- **Runners** (`SumoActionRunner`, `CityflowActionRunner`): Manage action lifecycle and define `action_space`
- **Core Logic** (`SumoAction`, `CityflowAction`): Process actions and handle yellow phase transitions

Actions typically represent target traffic light phases. The system automatically inserts yellow (transition) phases between incompatible green phases. See [Action System](#2.5) for details.

### Reward System

The reward system computes scalar rewards based on traffic performance metrics. Components include:
- **Runners** (`SumoRewardRunner`, `CityflowRewardRunner`): Manage reward lifecycle and define `reward_space`
- **Core Logic** (`SumoReward`, `CityflowReward`): Calculate rewards using configurable metrics

Common reward metrics include queue length, wait time, delay time, and pressure. Rewards can be calculated per-crossing or aggregated across all crossings. See [Reward System](#2.6) for details.

**Sources:** [docs/source/rl_environments.rst:43-67](), [README.md:127-142]()

## Environment Lifecycle

The following diagram shows the complete lifecycle of an environment episode, including the interaction between components:

```mermaid
sequenceDiagram
    participant Agent as "RL Agent"
    participant Env as "SumoEnv/CityflowEnv"
    participant Sim as "Simulator"
    participant Obs as "ObsRunner"
    participant Act as "ActionRunner"
    participant Rew as "RewardRunner"
    participant Cross as "Crossings"
    
    Note over Agent,Cross: Episode Initialization
    Agent->>Env: reset()
    Env->>Sim: launch/reset simulator
    Env->>Cross: create/reset crossing objects
    Env->>Obs: reset()
    Obs->>Cross: query initial state
    Cross->>Sim: get phase, lane data
    Sim-->>Cross: state data
    Cross-->>Obs: processed state
    Obs-->>Env: initial observation
    Env-->>Agent: obs
    
    Note over Agent,Cross: Episode Loop
    loop Until done
        Agent->>Env: step(action)
        Env->>Act: get(action)
        Act->>Act: process with last_action
        Act-->>Env: processed_action
        
        Env->>Sim: set yellow phases
        Env->>Sim: simulationStep() × yellow_duration
        Env->>Sim: set green phases
        Env->>Sim: simulationStep() × green_duration
        
        Env->>Cross: update_timestep()
        Cross->>Sim: query vehicle data
        Sim-->>Cross: vehicle info
        
        Env->>Obs: get()
        Obs->>Cross: get metrics
        Cross-->>Obs: lane data
        Obs-->>Env: observation
        
        Env->>Rew: get()
        Rew->>Cross: get reward metrics
        Cross-->>Rew: performance data
        Rew-->>Env: reward
        
        Env-->>Agent: obs, reward, done, info
    end
    
    Note over Agent,Cross: Episode Termination
    Agent->>Env: close()
    Env->>Sim: close connection
```

**Sources:** [smartcross/envs/sumo_env.py](), [smartcross/envs/cityflow_env.py]()

## Configuration Structure

Environments are configured through YAML files (SUMO) or JSON files (CityFlow) that specify:

### SUMO Environment Configuration

```yaml
env:
  sumocfg_path: 'path/to/scenario.sumocfg'
  max_episode_steps: 1500
  green_duration: 10
  yellow_duration: 3
  obs:
    use_centrolized_obs: false
    obs_type: ['phase', 'lane_pos_vec', 'traffic_volume']
    lane_grid_num: 10
  action:
    action_type: 'phase'
  reward:
    reward_type: 'queue_len'
```

### CityFlow Environment Configuration

```python
env=dict(
    obs_type=['phase', 'lane_vehicle_num', 'lane_waiting_vehicle_num'],
    max_episode_duration=1000,
    green_duration=30,
    yellow_duration=5,
    red_duration=0,
)
```

See [Configuration](#5) for comprehensive configuration documentation.

**Sources:** [docs/source/rl_environments.rst:14-42](), [docs/source/rl_environments.rst:80-99]()

## Environment Registry

Environments are registered with DI-engine's environment management system through the `ENV_REGISTRY`:

```mermaid
graph TB
    subgraph "Environment Registration"
        Registry["ENV_REGISTRY<br/>(DI-engine)"]
    end
    
    subgraph "Registered Environments"
        SumoEnvReg["'sumo_env'<br/>→ SumoEnv"]
        CityflowEnvReg["'cityflow_env'<br/>→ CityflowEnv"]
    end
    
    subgraph "Simulator Availability Check"
        SimCheck["smartcross.SIMULATORS<br/>['sumo', 'cityflow']"]
    end
    
    subgraph "Environment Instances"
        WJ3["WJ3 Environment<br/>(3 crossings, real roadmap)"]
        Arterial7["Arterial7 Environment<br/>(7 crossings, synthetic)"]
        Grid["Grid Environment<br/>(6 crossings, CityFlow)"]
    end
    
    Registry --> SumoEnvReg
    Registry --> CityflowEnvReg
    
    SimCheck -.checks availability.-> SumoEnvReg
    SimCheck -.checks availability.-> CityflowEnvReg
    
    SumoEnvReg --> WJ3
    SumoEnvReg --> Arterial7
    CityflowEnvReg --> Grid
```

The `SIMULATORS` list contains only the simulators that are successfully imported. If SUMO or CityFlow is not installed, the corresponding environment will not be registered.

**Sources:** [smartcross/envs/__init__.py](), [smartcross/__init__.py]()

## Single-Agent vs Multi-Agent

Both environment types support single-agent and multi-agent modes through configuration:

| Mode | Configuration | Observation Space | Action Space | Reward |
|------|---------------|-------------------|--------------|--------|
| **Single-Agent** | `use_centrolized_obs: false` | Separate obs per crossing | MultiDiscrete per crossing | Sum of all crossing rewards |
| **Multi-Agent** | `use_centrolized_obs: true` (SUMO) or `multi_agent: true` (DI-engine config) | Concatenated obs vector | Combined action space | Aggregated reward |

In single-agent mode, one centralized policy controls all traffic lights. In multi-agent mode, each crossing has an independent agent with its own policy. The transition between modes requires minimal configuration changes.

**Sources:** [docs/source/rl_environments.rst:68-75](), [README.md:29]()

## Crossing Management

The `Crossing` class represents an individual traffic light intersection and manages:
- Current and historical traffic light phases
- Vehicle counts per lane (waiting, approaching, total)
- Lane-level metrics (queue length, wait time, delay)
- Traffic pressure calculations

Each environment maintains a list of `Crossing` objects corresponding to the traffic lights in the road network. These objects serve as the interface between environment components and simulator state. See [Crossing Management](#2.3) for implementation details.

**Sources:** [smartcross/envs/crossing.py]()

## Environment Usage

### Training Script Integration

Environments are instantiated by DI-engine's environment manager during training:

```python
# From sumo_train entry point
from smartcross.envs import SumoEnv
from ding.envs import BaseEnvManager

# Environment config merged with policy config
compiled_config = compile_config(env_config, ding_config)

# Create environment manager with multiple parallel environments
env_manager = BaseEnvManager(
    env_fn=lambda: SumoEnv(compiled_config.env),
    cfg=compiled_config.env.manager
)
```

### Evaluation Script Integration

Evaluation uses a single environment instance:

```python
# From sumo_eval entry point
env = SumoEnv(config=env_config)
obs = env.reset()

for step in range(max_steps):
    action = policy.forward(obs)
    obs, reward, done, info = env.step(action)
    if done:
        break
        
env.close()
```

**Sources:** [entry/sumo_train](), [entry/sumo_eval](), [entry/cityflow_train](), [entry/cityflow_eval]()

## Available Environments

DI-smartcross provides three pre-configured road network environments:

| Environment | Simulator | Crossings | Type | Config File |
|-------------|-----------|-----------|------|-------------|
| **WJ3** | SUMO | 3 | Real (Beijing Wangjing) | `smartcross/envs/sumo_wj3_default_config.yaml` |
| **Arterial7** | SUMO | 7 | Synthetic arterial | `smartcross/envs/sumo_arterial7_default_config.yaml` |
| **Grid 2×3** | CityFlow | 6 | Synthetic grid | `smartcross/envs/cityflow_grid/cityflow_grid_config.json` |

Each environment includes:
- Road network definition files
- Traffic flow/route specifications
- Default observation/action/reward configurations
- Multi-agent configuration variants (SUMO only)

See [WJ3 Environment](#2.1.2), [Arterial 7 Environment](#2.1.3), and [Grid Environment](#2.2.2) for detailed specifications.

**Sources:** [README.md:101-142](), [docs/source/rl_environments.rst:120-138]()

## Environment Spaces

Both environment types define three Gym spaces:

### Observation Space
- **Type**: `gym.spaces.Box` (continuous vector)
- **Shape**: Depends on `obs_type` configuration and number of crossings
- **Example**: `(264,)` for Grid environment with phase + vehicle counts

### Action Space
- **Type**: `gym.spaces.MultiDiscrete` 
- **Shape**: `[num_phases] * num_crossings`
- **Example**: `[4, 4, 4, 4, 4, 4]` for 6 crossings with 4 phases each

### Reward Space
- **Type**: `gym.spaces.Box` (scalar)
- **Range**: Depends on `reward_type` (typically negative for minimization)

**Sources:** [docs/source/rl_environments.rst:43-67](), [entry/cityflow_config/cityflow_grid_ppo_default_config.py:31-34]()

## Component Interaction

The following diagram shows how environment components interact during a single `step()` call:

```mermaid
graph TB
    subgraph "Environment Core"
        StepMethod["step(action)"]
    end
    
    subgraph "Action Processing"
        ActionRunner["ActionRunner.get(action)"]
        ProcessAction["Process with last_action<br/>Insert yellow phases"]
    end
    
    subgraph "Simulation Execution"
        SetYellow["Set yellow phases<br/>via simulator API"]
        StepYellow["simulationStep()<br/>× yellow_duration"]
        SetGreen["Set green phases<br/>via simulator API"]
        StepGreen["simulationStep()<br/>× green_duration"]
    end
    
    subgraph "State Update"
        UpdateCrossings["Crossings.update_timestep()"]
        QuerySim["Query vehicle data<br/>from simulator"]
    end
    
    subgraph "Observation Collection"
        ObsRunner["ObsRunner.get()"]
        QueryCrossings["Query crossing metrics"]
        FormatObs["Format observation vector"]
    end
    
    subgraph "Reward Calculation"
        RewardRunner["RewardRunner.get()"]
        GetMetrics["Get performance metrics<br/>from crossings"]
        ComputeReward["Compute reward value"]
    end
    
    subgraph "Return"
        ReturnStep["Return obs, reward, done, info"]
    end
    
    StepMethod --> ActionRunner
    ActionRunner --> ProcessAction
    ProcessAction --> SetYellow
    SetYellow --> StepYellow
    StepYellow --> SetGreen
    SetGreen --> StepGreen
    StepGreen --> UpdateCrossings
    UpdateCrossings --> QuerySim
    QuerySim --> ObsRunner
    ObsRunner --> QueryCrossings
    QueryCrossings --> FormatObs
    FormatObs --> RewardRunner
    RewardRunner --> GetMetrics
    GetMetrics --> ComputeReward
    ComputeReward --> ReturnStep
```

**Sources:** [smartcross/envs/sumo_env.py](), [smartcross/envs/cityflow_env.py]()

## Summary

DI-smartcross environments provide a modular, configurable interface between traffic simulators and RL algorithms. Key characteristics:

- **Dual Simulator Support**: SUMO for microscopic simulation, CityFlow for large-scale scenarios
- **Modular Architecture**: Separate, configurable observation/action/reward systems
- **Flexible Control Modes**: Single-agent or multi-agent with minimal configuration changes
- **Standard Interface**: OpenAI Gym-compatible API for seamless DI-engine integration
- **Rich Configuration**: Extensive options for customizing environment behavior

For implementation details of specific environment types, see [SUMO Environments](#2.1) and [CityFlow Environments](#2.2). For details on individual components, see [Crossing Management](#2.3), [Observation System](#2.4), [Action System](#2.5), and [Reward System](#2.6).

**Sources:** [README.md:19-33](), [docs/source/rl_environments.rst:1-138]()

---

