<!-- source: DeepWiki mcp.deepwiki.com · repo zihaosheng/VLM-RL · page 2 Configuration System · fetched 2026-12-07 -->

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [carla_env/rewards.py](carla_env/rewards.py)
- [config.py](config.py)

</details>



## Purpose and Scope

The Configuration System serves as the centralized management hub for all experimental parameters, algorithm settings, and environment configurations in the VLM-RL framework. This system enables researchers to easily switch between different experimental setups, algorithm combinations, and reward functions through a unified configuration interface.

For information about specific RL algorithm implementations, see [Algorithm Configurations](#2.1). For details about reward function implementations, see [Reward Functions](#2.2). For observation space and neural network configurations, see [State Space and Observations](#2.3).

## Core Architecture

The configuration system is built around a global configuration object that provides centralized access to all system parameters. The architecture consists of four main components:

```mermaid
graph TB
    subgraph "Configuration Management Core"
        CONFIGS["CONFIGS Dictionary<br/>Global Registry"]
        set_config["set_config()<br/>Configuration Loader"]
        CONFIG["CONFIG<br/>Global Object (Box)"]
    end
    
    subgraph "Parameter Categories"
        algorithm_params["algorithm_params<br/>RL Algorithm Settings"]
        states["states<br/>Observation Space Definitions"] 
        reward_params["reward_params<br/>Reward Function Parameters"]
        network_classes["CustomCNN<br/>CustomMultiInputExtractor<br/>Neural Network Classes"]
    end
    
    subgraph "Predefined Configurations"
        _CONFIG_1["_CONFIG_1<br/>Basic PPO Setup"]
        _CONFIG_vlm_rl["_CONFIG_vlm_rl<br/>VLM-RL SAC Setup"]
        _CONFIG_lord["_CONFIG_lord<br/>LORD Algorithm Setup"]
        other_configs["...<br/>Additional Configurations"]
    end
    
    CONFIGS --> _CONFIG_1
    CONFIGS --> _CONFIG_vlm_rl  
    CONFIGS --> _CONFIG_lord
    CONFIGS --> other_configs
    
    _CONFIG_1 --> algorithm_params
    _CONFIG_1 --> states
    _CONFIG_1 --> reward_params
    
    _CONFIG_vlm_rl --> algorithm_params
    _CONFIG_vlm_rl --> states
    _CONFIG_vlm_rl --> reward_params
    
    algorithm_params --> network_classes
    
    set_config --> CONFIGS
    set_config --> CONFIG
```

**Sources:** [config.py:492-510](), [config.py:515-518]()

### Global Configuration Object

The system centers around a global `CONFIG` object that provides unified access to all configuration parameters. This object is created using the `Box` library, which enables both dictionary-style and attribute-style access to configuration values.

| Component | Type | Purpose |
|-----------|------|---------|
| `CONFIG` | `Box` object | Global configuration instance providing unified parameter access |
| `set_config()` | Function | Loads a named configuration from the `CONFIGS` registry |
| `CONFIGS` | Dictionary | Registry of all predefined configuration objects |

**Sources:** [config.py:512-518]()

### Configuration Lifecycle

The configuration system follows a simple lifecycle pattern where configurations are loaded at runtime and accessed globally throughout the system:

```mermaid
sequenceDiagram
    participant User as "User/Script"
    participant set_config as "set_config()"
    participant CONFIGS as "CONFIGS Dictionary" 
    participant CONFIG as "Global CONFIG"
    participant Modules as "System Modules"
    
    User->>set_config: "set_config('vlm_rl')"
    set_config->>CONFIGS: "CONFIGS['vlm_rl']"
    CONFIGS-->>set_config: "Configuration Dict"
    set_config->>CONFIG: "Box(config_dict)"
    set_config-->>User: "CONFIG object"
    
    loop "Runtime Access"
        Modules->>CONFIG: "CONFIG.algorithm_params"
        CONFIG-->>Modules: "Algorithm Parameters"
        Modules->>CONFIG: "CONFIG.reward_params"
        CONFIG-->>Modules: "Reward Parameters"
    end
```

**Sources:** [config.py:515-518](), [carla_env/rewards.py:5-15]()

## Parameter Categories

The configuration system organizes parameters into distinct categories, each serving specific aspects of the VLM-RL framework:

### Algorithm Parameters

The `algorithm_params` dictionary defines hyperparameters for different reinforcement learning algorithms:

| Algorithm | Key Parameters | Purpose |
|-----------|---------------|---------|
| `PPO` | `learning_rate`, `gamma`, `clip_range`, `n_epochs` | Proximal Policy Optimization settings |
| `SAC` | `learning_rate`, `buffer_size`, `tau`, `ent_coef` | Soft Actor-Critic configuration |
| `SAC_CLIP` | Extended SAC parameters + custom feature extractors | CLIP-enhanced SAC for VLM rewards |
| `DDPG` | `action_noise`, `gradient_steps`, `buffer_size` | Deep Deterministic Policy Gradient setup |

**Sources:** [config.py:92-150]()

### State Space Definitions

The `states` dictionary defines different observation space configurations for various experimental scenarios:

```mermaid
graph LR
    states["states Dictionary"]
    
    states --> state1["'1': Basic Control States"]
    states --> state2["'2': Simplified States"] 
    states --> state3["'3': Waypoint States"]
    states --> state4["'4': Goal-Oriented States"]
    states --> state5["'5': Vision-Enhanced States"]
    
    state1 --> basic["steer, throttle, speed<br/>angle_next_waypoint, maneuver"]
    state2 --> simple["steer, throttle, speed<br/>maneuver"]
    state3 --> waypoint["steer, throttle, speed<br/>waypoints"]
    state4 --> goal["steer, throttle, speed<br/>angle_next_waypoint, maneuver<br/>distance_goal"]
    state5 --> vision["steer, throttle, speed<br/>waypoints, seg_camera"]
```

**Sources:** [config.py:152-158]()

### Reward Function Parameters

The `reward_params` dictionary contains parameters for both traditional and VLM-based reward functions:

| Reward Type | Key Parameters | Usage |
|-------------|---------------|-------|
| `reward_fn_5_default` | `target_speed`, `max_distance`, `penalty_reward` | Standard driving rewards |
| `reward_clg` | `target_prompts`, `pretrained_model` | CLIP-based VLM-RL rewards |
| `reward_lord` | `target_prompts`, `batch_size` | LORD algorithm rewards |
| `reward_vlm_rm` | `target_prompts`, `baseline_prompts`, `alpha` | VLM reward modeling |

**Sources:** [config.py:160-237]()

### Neural Network Architectures

The system includes custom neural network architectures for processing different types of observations:

| Class | Purpose | Key Features |
|-------|---------|--------------|
| `CustomCNN` | Image processing | Convolutional layers for RGB/segmentation cameras |
| `CustomMultiInputExtractor` | Multi-modal observations | Combines CNN features with scalar observations |

**Sources:** [config.py:14-89]()

## Predefined Configurations

The system provides multiple predefined configurations for different experimental scenarios and research comparisons:

### Standard RL Configurations

| Configuration | Algorithm | State Space | Purpose |
|---------------|-----------|-------------|---------|
| `"1"` | PPO | Vision + control states | Basic PPO baseline |
| `"2"` | SAC | Vision + control states | Basic SAC baseline |

**Sources:** [config.py:239-263]()

### VLM-Enhanced Configurations

| Configuration | Algorithm | VLM Reward Type | Special Features |
|---------------|-----------|-----------------|------------------|
| `"vlm_rl"` | CLIP-SAC | VLM-RL | RGB + segmentation BEV |
| `"vlm_rl_ppo"` | CLIP-PPO | VLM-RL | Discrete action space |
| `"lord"` | CLIP-SAC | LORD | RGB BEV only |
| `"vlm_rm"` | CLIP-SAC | VLM-RM | Reward modeling approach |
| `"vlm_sr"` | CLIP-SAC | VLM-SR | Sparse reward variant |

**Sources:** [config.py:265-366]()

### Research Comparison Configurations

The system includes configurations for comparing against other research approaches:

| Configuration | Purpose | Key Differences |
|---------------|---------|----------------|
| `"tirl_sac"`, `"tirl_ppo"` | TIRL comparison | Simple reward function |
| `"chatscene_sac"`, `"chatscene_ppo"` | ChatScene comparison | ChatScene reward function |
| `"revolve"`, `"revolve_auto"` | Revolve comparison | Revolve-style rewards |

**Sources:** [config.py:385-461]()

## Usage Patterns

The configuration system is designed to be accessed globally throughout the VLM-RL framework. Here's how different modules utilize the configuration:

### Environment Integration

The CARLA environment system accesses configuration parameters to set up reward functions and observation spaces:

```python
# In carla_env/rewards.py
from config import CONFIG

min_speed = CONFIG.reward_params.min_speed
max_speed = CONFIG.reward_params.max_speed
target_speed = CONFIG.reward_params.target_speed
```

**Sources:** [carla_env/rewards.py:5-15]()

### Algorithm Initialization

Training scripts use configuration parameters to initialize RL algorithms with appropriate hyperparameters and network architectures:

```python
# Algorithm parameters are accessed through CONFIG.algorithm_params
# Network architectures use CONFIG.algorithm_params.policy_kwargs
```

**Sources:** [config.py:102-106](), [config.py:144-148]()

### Runtime Configuration Selection

Users can switch between different experimental setups by specifying configuration names:

```python
# Example usage pattern
CONFIG = set_config("vlm_rl")  # Load VLM-RL configuration
CONFIG = set_config("lord")    # Switch to LORD configuration
```

**Sources:** [config.py:515-518]()

---

