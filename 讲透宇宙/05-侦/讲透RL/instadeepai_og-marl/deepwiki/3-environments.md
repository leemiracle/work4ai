<!-- source: DeepWiki mcp.deepwiki.com · repo instadeepai/og-marl · page 3 Environments · fetched 2026-12-07 -->

# Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [docs/datasets.md](docs/datasets.md)
- [docs/html_from_dict.py](docs/html_from_dict.py)
- [examples/download_dataset.py](examples/download_dataset.py)
- [mkdocs.yml](mkdocs.yml)
- [og_marl/environments.py](og_marl/environments.py)
- [og_marl/wrapped_environments/mamujoco.py](og_marl/wrapped_environments/mamujoco.py)
- [og_marl/wrapped_environments/mamujoco_omar.py](og_marl/wrapped_environments/mamujoco_omar.py)
- [og_marl/wrapped_environments/mamujoco_omiga.py](og_marl/wrapped_environments/mamujoco_omiga.py)

</details>



## Purpose and Scope

This page provides an overview of the multi-agent reinforcement learning environments supported by OG-MARL, their characteristics, and the unified interface for accessing them. OG-MARL supports diverse environments spanning cooperative, competitive, and mixed-scenario tasks with discrete and continuous action spaces, vector and pixel observations, and dense and sparse reward structures.

For detailed information about:
- The factory function and base interface implementation, see [Environment Factory and Base Interface](#3.1)
- Specific environment implementations:
  - SMAC environments: [SMAC Environments](#3.2)
  - MAMuJoCo environments: [MAMuJoCo Environments](#3.3)
  - PettingZoo and MPE: [PettingZoo and MPE Environments](#3.4)
  - Flatland: [Flatland Environment](#3.5)
  - RWARE: [RWARE Environment](#3.6)

## Environment Factory Pattern

OG-MARL provides a unified entry point for all environments through the `get_environment` factory function. This function routes to appropriate environment wrappers based on the `source`, `env_name`, and `scenario` parameters.

**Environment Factory Routing**

```mermaid
graph TB
    GetEnv["get_environment(source, env_name, scenario, seed)"]
    
    GetEnv --> |"env_name='smac_v1'<br/>source!='omiga'"| SMACv1["SMACv1(scenario, seed)"]
    GetEnv --> |"env_name='smac_v1'<br/>source='omiga'"| SMACv1OMIGA["SMACv1OMIGA(scenario, seed)"]
    GetEnv --> |"env_name='smac_v2'"| SMACv2["SMACv2(scenario, seed)"]
    GetEnv --> |"env_name='mpe'<br/>source='omar'"| MPEOMAR["MPEOMAR(scenario, seed)"]
    GetEnv --> |"env_name='mamujoco'<br/>source='og_marl'"| MAMuJoCo["MAMuJoCo(scenario, seed)"]
    GetEnv --> |"env_name='mamujoco'<br/>source='omar'"| MAMuJoCoOMAR["MAMuJoCo (OMAR variant)"]
    GetEnv --> |"env_name='gymnasium_mamujoco'"| GymnasiumMA["WrappedGymnasiumMAMuJoCo(scenario, seed)"]
    GetEnv --> |"env_name='mamujoco'<br/>source='omiga'"| MAMuJoCoOMIGA["MAMuJoCoOMIGA(scenario, seed)"]
    GetEnv --> |"env_name='flatland'"| Flatland["Flatland(scenario)"]
    GetEnv --> |"env_name='rware'<br/>source='alberdice'"| RWAREAlberDICE["RWAREAlberDICE(scenario)"]
    
    SMACv1 --> BaseEnv["BaseEnvironment"]
    SMACv1OMIGA --> BaseEnv
    SMACv2 --> BaseEnv
    MPEOMAR --> BaseEnv
    MAMuJoCo --> BaseEnv
    MAMuJoCoOMAR --> BaseEnv
    GymnasiumMA --> BaseEnv
    MAMuJoCoOMIGA --> BaseEnv
    Flatland --> BaseEnv
    RWAREAlberDICE --> BaseEnv
```

Sources: [og_marl/environments.py:1-47]()

**Factory Function Signature**

The `get_environment` function is the primary interface for instantiating environments:

```python
def get_environment(source: str, env_name: str, scenario: str, seed: int = 42) -> BaseEnvironment
```

- `source`: Dataset source identifier (e.g., `"og_marl"`, `"omiga"`, `"omar"`, `"alberdice"`)
- `env_name`: Environment family (e.g., `"smac_v1"`, `"mamujoco"`, `"flatland"`)
- `scenario`: Specific scenario within the environment (e.g., `"3m"`, `"2halfcheetah"`)
- `seed`: Random seed for reproducibility
- Returns: Instance of `BaseEnvironment` subclass

Sources: [og_marl/environments.py:4]()

## Supported Environments

OG-MARL supports environments across multiple frameworks, each providing different multi-agent coordination challenges.

**Environment Summary Table**

| Environment | Scenarios | Agents | Action Space | Observation | Reward | Agent Types | Repository |
|-------------|-----------|--------|--------------|-------------|--------|-------------|------------|
| SMAC v1 | 3m, 8m, 2s3z, 5m_vs_6m, 27m_vs_30m, 3s5z_vs_3s6z, 2c_vs_64zg | 2-27 | Discrete | Vector | Dense | Homogeneous / Heterogeneous | [oxwhirl/smac](https://github.com/oxwhirl/smac) |
| SMAC v2 | terran_5_vs_5, zerg_5_vs_5, terran_10_vs_10 | 5-10 | Discrete | Vector | Dense | Heterogeneous | [oxwhirl/smacv2](https://github.com/oxwhirl/smacv2) |
| Flatland | 3_trains, 5_trains | 3-5 | Discrete | Vector | Sparse | Homogeneous | [flatland.aicrowd.com](https://flatland.aicrowd.com/intro.html) |
| MAMuJoCo | 2x3 HalfCheetah, 2x4 Ant, 4x2 Ant | 2-4 | Continuous | Vector | Dense | Homogeneous / Heterogeneous | [schroederdewitt/multiagent_mujoco](https://github.com/schroederdewitt/multiagent_mujoco) |
| PettingZoo | Pursuit, Co-op Pong | 2-8 | Discrete | Pixels | Dense | Homogeneous / Heterogeneous | [pettingzoo.farama.org](https://pettingzoo.farama.org/) |

Sources: [README.md:130-138]()

**Environment Characteristics by Category**

```mermaid
graph LR
    subgraph "Discrete Action Spaces"
        SMAC1["SMAC v1<br/>3-27 agents<br/>Vector obs<br/>Dense reward"]
        SMAC2["SMAC v2<br/>5-10 agents<br/>Vector obs<br/>Dense reward"]
        Flatland["Flatland<br/>3-5 agents<br/>Vector obs<br/>Sparse reward"]
        PZ["PettingZoo<br/>2-8 agents<br/>Pixel obs<br/>Dense reward"]
    end
    
    subgraph "Continuous Action Spaces"
        MAMuJoCo["MAMuJoCo<br/>2-4 agents<br/>Vector obs<br/>Dense reward"]
    end
    
    DiscreteEnvs["Discrete Environments"] --> SMAC1
    DiscreteEnvs --> SMAC2
    DiscreteEnvs --> Flatland
    DiscreteEnvs --> PZ
    
    ContinuousEnvs["Continuous Environments"] --> MAMuJoCo
```

Sources: [README.md:130-138]()

## Source Variants

Different research initiatives have created variants of environments with modified observation spaces, state representations, and normalization schemes. OG-MARL supports these variants through the `source` parameter in `get_environment`.

**Source-Environment Compatibility Matrix**

| Source | SMAC v1 | MAMuJoCo | MPE | RWARE |
|--------|---------|----------|-----|-------|
| `og_marl` | ✓ | ✓ | ✗ | ✗ |
| `omiga` | ✓ (modified obs) | ✓ (agent ID + normalization) | ✗ | ✗ |
| `omar` | ✗ | ✓ (reduced visibility) | ✓ | ✗ |
| `alberdice` | ✗ | ✗ | ✗ | ✓ |
| `cfcql` | ✓ | ✗ | ✗ | ✗ |

Sources: [og_marl/environments.py:5-46](), [README.md:140-149]()

**Key Differences Between Variants**

### OG-MARL Variant
- Standard environment implementations
- MAMuJoCo: `agent_obsk=1` (agents see k nearest neighbors)
- Default normalization and observation spaces

Sources: [og_marl/wrapped_environments/mamujoco.py:22-39]()

### OMIGA Variant
- **MAMuJoCo**: Agents receive no neighbor observations (`agent_obsk=None`)
- Agent ID one-hot encoding appended to observations
- Per-agent observation normalization: `(obs - mean) / std`
- Modified observation and state shapes to account for agent IDs

Sources: [og_marl/wrapped_environments/mamujoco_omiga.py:22-100]()

### OMAR Variant
- **MAMuJoCo**: `agent_obsk=0` (no neighbor observations)
- Different scenarios available (e.g., 2x3 HalfCheetah)
- Provides MPE (Multi-agent Particle Environment) support

Sources: [og_marl/wrapped_environments/mamujoco_omar.py:24-34]()

## Environment Wrapper Architecture

All environment wrappers inherit from `BaseEnvironment` and implement a consistent interface for multi-agent interaction.

**Wrapper Class Hierarchy**

```mermaid
graph TB
    BaseEnvironment["BaseEnvironment<br/>Abstract Base Class"]
    
    BaseEnvironment --> SMACv1["SMACv1<br/>wrapped_environments.smacv1"]
    BaseEnvironment --> SMACv1OMIGA["SMACv1OMIGA<br/>wrapped_environments.smacv1_omiga"]
    BaseEnvironment --> SMACv2["SMACv2<br/>wrapped_environments.smacv2"]
    BaseEnvironment --> MAMuJoCo["MAMuJoCo<br/>wrapped_environments.mamujoco"]
    BaseEnvironment --> MAMuJoCoOMAR["MAMuJoCo (OMAR)<br/>wrapped_environments.mamujoco_omar"]
    BaseEnvironment --> MAMuJoCoOMIGA["MAMuJoCoOMIGA<br/>wrapped_environments.mamujoco_omiga"]
    BaseEnvironment --> GymnasiumMA["WrappedGymnasiumMAMuJoCo<br/>wrapped_environments.gymnasium_mamujoco"]
    BaseEnvironment --> MPEOMAR["MPEOMAR<br/>wrapped_environments.mpe_omar"]
    BaseEnvironment --> Flatland["Flatland<br/>wrapped_environments.flatland_wrapper"]
    BaseEnvironment --> RWAREAlberDICE["RWAREAlberDICE<br/>wrapped_environments.rware_alberdice"]
    
    SMACv1 -.-> |wraps| SMACEnv["pymarl SMAC Environment"]
    MAMuJoCo -.-> |wraps| MujocoMulti["MujocoMulti"]
    Flatland -.-> |wraps| FlatlandEnv["Flatland RailEnv"]
```

Sources: [og_marl/environments.py:1-47]()

**Standard Interface Methods**

Each wrapper implements the following methods from `BaseEnvironment`:

- `reset() -> ResetReturn`: Initialize episode, return observations and info
- `step(actions: Dict[str, np.ndarray]) -> StepReturn`: Execute actions, return observations, rewards, terminals, truncations, info
- `agents`: List of agent identifiers
- `num_actions`: Number of actions per agent (action space size)
- `observation_shape`: Tuple defining observation dimensions
- `state_shape`: Tuple defining global state dimensions (if available)

Sources: [og_marl/wrapped_environments/mamujoco.py:42-96](), [og_marl/wrapped_environments/mamujoco_omar.py:10-77]()

## Return Type Structures

Environments return data in standardized dictionary formats keyed by agent identifiers.

**Reset Return Structure**

```python
observations: Dict[str, np.ndarray]  # {agent_id: observation_array}
info: Dict[str, Any]                 # {"state": global_state, ...}
```

**Step Return Structure**

```python
observations: Dict[str, np.ndarray]  # {agent_id: observation_array}
rewards: Dict[str, float]            # {agent_id: reward_value}
terminals: Dict[str, bool]           # {agent_id: episode_done}
truncations: Dict[str, bool]         # {agent_id: time_limit_reached}
info: Dict[str, Any]                 # {"state": global_state, ...}
```

Sources: [og_marl/wrapped_environments/mamujoco.py:55-88](), [og_marl/wrapped_environments/mamujoco_omar.py:36-70]()

## Environment-Specific Configuration

Different environments require specific configuration parameters passed through `env_args` dictionaries.

**MAMuJoCo Configuration Example**

```python
env_args = {
    "agent_obsk": 1,              # Number of nearest neighbors visible
    "episode_limit": 1000,        # Maximum episode length
    "scenario": "HalfCheetah-v2", # Base MuJoCo environment
    "agent_conf": "2x3"           # Agent decomposition pattern
}
```

- `agent_obsk`: Controls agent visibility (0=none, 1=nearest neighbor, None=no neighbors)
- `agent_conf`: Defines how the robot is decomposed (e.g., "2x3" = 2 agents, 3 joints each)
- `scenario`: Base MuJoCo environment name

Sources: [og_marl/wrapped_environments/mamujoco.py:22-39](), [og_marl/wrapped_environments/mamujoco_omar.py:24-34](), [og_marl/wrapped_environments/mamujoco_omiga.py:22-38]()

## Agent Naming Convention

All environments follow a consistent agent naming pattern:

```python
self.agents = [f"agent_{n}" for n in range(self._environment.n_agents)]
```

This creates agent identifiers like `["agent_0", "agent_1", "agent_2", ...]` used as keys in observation, action, and reward dictionaries.

Sources: [og_marl/wrapped_environments/mamujoco.py:50](), [og_marl/wrapped_environments/mamujoco_omar.py:19](), [og_marl/wrapped_environments/mamujoco_omiga.py:49]()

## Downloading and Using Environments

Environments are instantiated through the factory function, typically called during training system initialization:

```python
from og_marl.environments import get_environment

# Example: Get SMAC v1 environment
env = get_environment(
    source="og_marl",
    env_name="smac_v1", 
    scenario="3m",
    seed=42
)

# Example: Get MAMuJoCo with OMIGA variant
env = get_environment(
    source="omiga",
    env_name="mamujoco",
    scenario="6halfcheetah", 
    seed=42
)
```

For dataset downloads and training examples, see:
- Dataset downloading: [Downloading Datasets](#2.2)
- Training with environments: [Training Workflow](#4.5)

Sources: [og_marl/environments.py:4-47](), [examples/download_dataset.py:1-33]()

---

