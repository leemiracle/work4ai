<!-- source: DeepWiki mcp.deepwiki.com · repo Replicable-MARL/MARLlib · page 4 Environments · fetched 2026-11-13 -->

# Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [ROADMAP.md](ROADMAP.md)
- [docs/CNAME](docs/CNAME)
- [docs/Makefile](docs/Makefile)
- [docs/make.bat](docs/make.bat)
- [docs/source/images/env_voltage.png](docs/source/images/env_voltage.png)
- [marllib/envs/base_env/__init__.py](marllib/envs/base_env/__init__.py)
- [marllib/envs/base_env/config/gymnasium_mpe.yaml](marllib/envs/base_env/config/gymnasium_mpe.yaml)
- [marllib/envs/base_env/config/sisl.yaml](marllib/envs/base_env/config/sisl.yaml)
- [marllib/envs/base_env/gymnasium_mpe.py](marllib/envs/base_env/gymnasium_mpe.py)
- [marllib/envs/base_env/mpe.py](marllib/envs/base_env/mpe.py)
- [marllib/envs/base_env/sisl.py](marllib/envs/base_env/sisl.py)
- [marllib/envs/global_reward_env/__init__.py](marllib/envs/global_reward_env/__init__.py)
- [marllib/envs/global_reward_env/gymnasium_mpe_fcoop.py](marllib/envs/global_reward_env/gymnasium_mpe_fcoop.py)
- [marllib/envs/global_reward_env/sisl_fcoop.py](marllib/envs/global_reward_env/sisl_fcoop.py)

</details>



This document provides a comprehensive overview of the environment system in MARLlib, a framework for Multi-Agent Reinforcement Learning. Environments are the simulated worlds in which agents interact and learn. This page explains the environment architecture, supported environments, and how to use or extend them within MARLlib. For information about adding new environments, see [Adding New Environments](#4.2).

## Environment Architecture

MARLlib provides a unified interface to various multi-agent reinforcement learning environments. The framework uses a registry system to manage environments, with two main registries:

```mermaid
graph TD
    User["User"] --> MakeEnv["marl.make_env()"]
    
    MakeEnv -->|"Standard Environment"| EnvRegistry["ENV_REGISTRY"]
    MakeEnv -->|"Cooperative Environment"| CoopEnvRegistry["COOP_ENV_REGISTRY"]
    
    EnvRegistry --> EnvClasses["Environment Classes"]
    CoopEnvRegistry --> CoopEnvClasses["Cooperative Environment Classes"]
    
    EnvClasses --> MPE["RLlibMPE"]
    EnvClasses --> SMAC["RLlibSMAC"]
    EnvClasses --> MAMuJoCo["RLlibMAMujoco"]
    EnvClasses --> OtherEnvs["Other Environments..."]
    
    CoopEnvClasses --> MPE_FCOOP["RLlibMPE_FCOOP"]
    CoopEnvClasses --> SMAC_FCOOP["RLlibSMAC_FCOOP"]
    CoopEnvClasses --> Other_FCOOP["Other FCOOP Environments..."]
    
    EnvClasses --> EnvInterface["Common Interface:
    - reset()
    - step(action_dict)
    - get_env_info()
    - close()
    - render()"]
    
    CoopEnvClasses --> CoopStep["Modified step() for 
    global reward distribution"]
```

Sources: [marllib/envs/base_env/__init__.py:23-162](), [marllib/envs/global_reward_env/__init__.py:23-136]()

Each environment class in MARLlib inherits from RLlib's `MultiAgentEnv` and implements a standardized interface while wrapping underlying environment libraries like PettingZoo, Gymnasium, or custom implementations.

## Environment Interface

All environment classes in MARLlib implement these key methods:

1. **reset()**: Initializes environment state and returns initial observations
2. **step(action_dict)**: Processes agent actions and returns observations, rewards, dones, and info
3. **get_env_info()**: Provides metadata about observation space, action space, number of agents, etc.
4. **close()**: Releases resources
5. **render()**: Visualizes the environment (when applicable)

Here's an example of the interface implementation for MPE (Multi-Particle Environment):

```mermaid
classDiagram
    class MultiAgentEnv {
        <<RLlib>>
    }
    
    class RLlibMPE {
        +observation_space
        +action_space
        +agents
        +num_agents
        +env_config
        +reset()
        +step(action_dict)
        +close()
        +render(mode)
        +get_env_info()
    }
    
    MultiAgentEnv <|-- RLlibMPE
```

Sources: [marllib/envs/base_env/mpe.py:94-153](), [marllib/envs/base_env/gymnasium_mpe.py:95-154]()

## Supported Environments

MARLlib includes a growing list of multi-agent environments. The current set of supported environments includes:

| Environment | Description | Type |
|-------------|-------------|------|
| MPE (Multi-Particle Environment) | Simple scenarios with particle agents | Cooperative/Competitive |
| SMAC (StarCraft Multi-Agent Challenge) | Combat scenarios in StarCraft II | Cooperative |
| MAMuJoCo (Multi-Agent MuJoCo) | Multi-agent physics simulations | Cooperative |
| GFootball (Google Football) | Football/soccer simulation | Competitive |
| MAgent | Large-scale grid-based environment | Competitive |
| RWARE (Robotic Warehouse) | Warehouse simulation with robots | Cooperative |
| LBF (Level-Based Foraging) | Foraging task with agent cooperation | Cooperative |
| Pommerman | Multi-agent Bomberman game | Competitive |
| Hanabi | Cooperative card game | Cooperative |
| MetaDrive | Traffic simulation | Mixed |
| MATE | Multi-agent tracking environment | Mixed |
| GoBigger | Cell-eating game | Mixed |
| Overcooked | Cooking coordination game | Cooperative |
| Voltage Control | Electrical grid control | Cooperative |
| CloseAirCombat | Air combat simulation | Competitive |
| HideAndSeek | Game with hiders and seekers | Mixed |
| SISL | Stanford Intelligent Systems Laboratory environments | Cooperative |

Sources: [marllib/envs/base_env/__init__.py:23-162](), [ROADMAP.md:1-25]()

Each environment has specific configuration parameters defined in YAML files within the `marllib/envs/base_env/config/` directory.

## Environment Instantiation

To use an environment in MARLlib, you typically call `marl.make_env()` with the appropriate environment name and parameters. This function checks if the environment is registered and instantiates it with the provided configuration.

```mermaid
sequenceDiagram
    participant User
    participant MakeEnv as "marl.make_env()"
    participant Registry as "ENV_REGISTRY/COOP_ENV_REGISTRY"
    participant EnvClass as "Environment Class"
    
    User->>MakeEnv: make_env("mpe", map_name="simple_spread")
    MakeEnv->>Registry: Look up "mpe"
    Registry-->>MakeEnv: Return RLlibMPE class
    MakeEnv->>EnvClass: Instantiate with config
    EnvClass-->>MakeEnv: Return environment instance
    MakeEnv-->>User: Return environment instance
```

Sources: [marllib/envs/base_env/mpe.py:94-153](), [marllib/envs/base_env/gymnasium_mpe.py:95-154]()

## Policy Mapping

Environments in MARLlib provide policy mapping information that helps the framework understand how to assign policies to agents. This is particularly important for environments with multiple teams or agent types.

For example, in the MPE environment, each scenario has its own policy mapping information:

```python
policy_mapping_dict = {
    "simple_spread": {
        "description": "one team cooperate",
        "team_prefix": ("agent_",),
        "all_agents_one_policy": True,
        "one_agent_one_policy": True,
    },
    "simple_adversary": {
        "description": "one team attack, one team survive",
        "team_prefix": ("adversary_", "agent_"),
        "all_agents_one_policy": False,
        "one_agent_one_policy": True,
    },
    # ... other scenarios
}
```

This mapping information is returned as part of the `get_env_info()` method.

Sources: [marllib/envs/base_env/mpe.py:42-91](), [marllib/envs/base_env/gymnasium_mpe.py:43-92](), [marllib/envs/base_env/sisl.py:35-54]()

## Cooperative Environment Wrappers

MARLlib provides special wrappers for cooperative environments through the `COOP_ENV_REGISTRY`. These wrappers modify the reward function to promote cooperative behavior:

```mermaid
graph TD
    StandardEnv["Standard Environment"] --> CoopEnv["Cooperative Environment"]
    CoopEnv --> ModifiedStep["Modified step() method"]
    ModifiedStep --> AggregateRewards["Sum all agent rewards"]
    AggregateRewards --> DistributeRewards["Distribute total reward equally to all agents"]
```

In standard environments, each agent receives its individual reward. In cooperative variants, all agent rewards are summed and equally distributed among agents, encouraging teamwork.

Here's a simplified cooperative environment step method:

```python
def step(self, action_dict):
    o, r, d, info = self.env.step(action_dict)
    reward = 0
    for key in r.keys():
        reward += r[key]  # Sum all rewards
    rewards = {}
    obs = {}
    for agent in self.agents:
        rewards[agent] = reward/self.num_agents  # Equal distribution
        obs[agent] = {"obs": o[agent]}
    dones = {"__all__": d["__all__"]}
    return obs, rewards, dones, info
```

Sources: [marllib/envs/global_reward_env/gymnasium_mpe_fcoop.py:28-48](), [marllib/envs/global_reward_env/sisl_fcoop.py:25-40]()

## Environment Configuration

Each environment has default configuration parameters specified in YAML files. These parameters can be overridden when instantiating the environment.

Example configuration for SISL environments:

```yaml
env: sisl

env_args:
  map_name: "multiwalker"  # others can be found in sisl.py
  max_cycles: 100

mask_flag: False
global_state_flag: False
opp_action_in_cc: True
agent_level_batch_update: False
```

Common configuration parameters across environments include:
- `map_name`: Specific scenario within the environment
- `max_cycles`: Maximum episode length
- `mask_flag`: Whether to use action masking
- `global_state_flag`: Whether to include global state information
- `opp_action_in_cc`: Whether to include opponent actions in centralized critic

Sources: [marllib/envs/base_env/config/sisl.yaml:1-32](), [marllib/envs/base_env/config/gymnasium_mpe.yaml:1-33]()

## Future Developments

According to the roadmap, MARLlib plans to continue expanding its environment support. The project has already integrated many environments mentioned in the roadmap, such as MATE, GoBigger, Voltage Control, Overcooked, CloseAirCombat, HideAndSeek, and SISL.

Future additions may include:
- Melting Pot (from DeepMind)
- Additional environments that support Multi-Discrete action spaces

Sources: [ROADMAP.md:1-25]()

---

