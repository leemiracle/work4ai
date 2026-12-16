<!-- source: DeepWiki mcp.deepwiki.com · repo oxwhirl/smac · page 5 Framework Integrations · fetched 2026-11-13 -->

# Framework Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [smac/env/pettingzoo/StarCraft2PZEnv.py](smac/env/pettingzoo/StarCraft2PZEnv.py)
- [smac/examples/rllib/env.py](smac/examples/rllib/env.py)
- [smac/examples/rllib/model.py](smac/examples/rllib/model.py)

</details>



This page documents how SMAC (StarCraft Multi-Agent Challenge) integrates with popular reinforcement learning frameworks, enabling researchers and practitioners to leverage various algorithms and tools for multi-agent reinforcement learning. SMAC's core environment can be adapted for use with different frameworks through wrapper classes that translate between SMAC's interface and the target framework's expected format.

For information about the core SMAC environment itself, see [Core Environment](#3).

## Overview

SMAC provides integrations with two major reinforcement learning frameworks:

1. **PettingZoo** - A common API for multi-agent reinforcement learning environments
2. **RLlib** - Ray's scalable reinforcement learning library

These integrations allow users to leverage the algorithms and tools provided by these frameworks while using SMAC's StarCraft II multi-agent scenarios.

```mermaid
flowchart TD
    subgraph "SMAC Core"
        SC2Env["StarCraft2Env"]
        MultiEnv["MultiAgentEnv"]
        MultiEnv --> SC2Env
    end
    
    subgraph "Framework Integrations"
        PZEnv["StarCraft2PZEnv"]
        RLEnv["RLlibStarCraft2Env"]
        MaskedModel["MaskedActionsModel"]
        
        SC2Env --> PZEnv
        SC2Env --> RLEnv
        RLEnv --> MaskedModel
    end
    
    subgraph "External Frameworks"
        PZ["PettingZoo API"]
        RL["RLlib API"]
        
        PZEnv --> PZ
        RLEnv --> RL
    end
```

*Diagram: SMAC Framework Integration Architecture*

Sources: [README.md:190-197](), [smac/env/pettingzoo/StarCraft2PZEnv.py](), [smac/examples/rllib/env.py]()

## PettingZoo Integration

[PettingZoo](https://pettingzoo.farama.org/) is a Python library that provides a common API for multi-agent reinforcement learning environments. SMAC integrates with PettingZoo through the `StarCraft2PZEnv` wrapper class.

### Architecture

The PettingZoo integration transforms SMAC's environment interface to conform to PettingZoo's `ParallelEnv` API. This allows SMAC environments to be used with any algorithm or tool compatible with PettingZoo.

```mermaid
classDiagram
    class ParallelEnv {
        <<PettingZoo>>
        +reset()
        +step(actions)
        +observation_space(agent)
        +action_space(agent)
    }
    
    class StarCraft2Env {
        <<SMAC>>
        +reset()
        +step(actions)
        +get_obs()
        +get_state()
        +get_avail_agent_actions()
    }
    
    class smac_parallel_env {
        -env: StarCraft2Env
        -agents: list
        -action_spaces: dict
        -observation_spaces: dict
        +reset()
        +step(all_actions)
        +observation_space(agent)
        +action_space(agent)
        +state()
        -_observe_all()
        -_all_rewards()
        -_all_terms_truncs()
    }
    
    class _parallel_env {
        <<EzPickle>>
        +__init__(max_cycles, **smac_args)
    }
    
    ParallelEnv <|-- smac_parallel_env
    StarCraft2Env --o smac_parallel_env: Contains
    smac_parallel_env <|-- _parallel_env
```

*Diagram: PettingZoo Integration Class Structure*

Sources: [smac/env/pettingzoo/StarCraft2PZEnv.py:36-208]()

### Key Components

1. **`parallel_env` function**: Creates a PettingZoo parallel environment from SMAC arguments.
2. **`raw_env` function**: Converts the parallel environment to an AEC (Agent Environment Cycle) environment.
3. **`smac_parallel_env` class**: Main wrapper that adapts SMAC to PettingZoo's parallel environment interface.
4. **`_parallel_env` class**: The final environment class that inherits from `smac_parallel_env` and `EzPickle`.

The wrapper handles:

- Agent naming and identification
- Observation and action space conversion
- Reward distribution
- Termination conditions
- State management

### Observation and Action Space

The PettingZoo integration transforms SMAC's observations into a dictionary format with:

- `observation`: The agent's observation vector
- `action_mask`: Binary vector indicating valid actions

```python
self.observation_spaces = {
    name: spaces.Dict(
        {
            "observation": spaces.Box(
                low=-1,
                high=1,
                shape=(observation_size,),
                dtype="float32",
            ),
            "action_mask": spaces.Box(
                low=0,
                high=1,
                shape=(self.action_spaces[name].n,),
                dtype=np.int8,
            ),
        }
    )
    for name in self.agents
}
```

Sources: [smac/env/pettingzoo/StarCraft2PZEnv.py:46-64]()

### Usage

To use SMAC with PettingZoo:

```python
from smac.env.pettingzoo import parallel_env

# Create a PettingZoo environment from SMAC
env = parallel_env(map_name="8m")

# Reset and get initial observations
observations = env.reset()

# Step through environment
actions = {agent: env.action_space(agent).sample() for agent in env.agents}
observations, rewards, terminations, truncations, infos = env.step(actions)
```

Sources: [README.md:195-197]()

## RLlib Integration

[RLlib](https://docs.ray.io/en/latest/rllib/index.html) is a scalable reinforcement learning library that provides implementations of many reinforcement learning algorithms. SMAC integrates with RLlib through the `RLlibStarCraft2Env` wrapper class.

### Architecture

The RLlib integration adapts SMAC to be compatible with RLlib's multi-agent environment interface, allowing users to train agents using algorithms like PPO, IMPALA, and QMIX.

```mermaid
classDiagram
    class MultiAgentEnv {
        <<RLlib>>
        +reset()
        +step(action_dict)
    }
    
    class StarCraft2Env {
        <<SMAC>>
        +reset()
        +step(actions)
        +get_obs()
        +get_avail_agent_actions()
    }
    
    class RLlibStarCraft2Env {
        -_env: StarCraft2Env
        -_ready_agents: list
        +observation_space: Dict
        +action_space: Discrete
        +reset()
        +step(action_dict)
        +close()
        +seed()
    }
    
    class MaskedActionsModel {
        -_build_layers_v2(input_dict, num_outputs, options)
    }
    
    MultiAgentEnv <|-- RLlibStarCraft2Env
    StarCraft2Env --o RLlibStarCraft2Env: Contains
    RLlibStarCraft2Env --> MaskedActionsModel: Uses
```

*Diagram: RLlib Integration Class Structure*

Sources: [smac/examples/rllib/env.py:16-116](), [smac/examples/rllib/model.py:11-50]()

### Key Components

1. **`RLlibStarCraft2Env` class**: Wraps the SMAC environment to be compatible with RLlib's `MultiAgentEnv` interface.
2. **`MaskedActionsModel` class**: Custom model that handles action masking for StarCraft's variable-length action space.

The wrapper handles:

- Dictionary-based observation and action spaces
- Action masking
- Reward distribution
- Termination conditions

### Action Masking

A key feature of the RLlib integration is action masking, which prevents agents from taking invalid actions. This is implemented using the `MaskedActionsModel` class:

```mermaid
flowchart TD
    Input["Input Dict"] --> Extract["Extract Action Mask"]
    Extract --> Process["Process Neural Network"]
    Process --> Mask["Mask Invalid Actions"]
    Mask --> Output["Output Action Logits"]
    
    subgraph "MaskedActionsModel"
        Extract
        Process
        Mask
    end
```

*Diagram: Action Masking Flow*

Sources: [smac/examples/rllib/model.py:17-50]()

The model sets the logits for invalid actions to a large negative value, effectively giving them zero probability during action sampling:

```python
# Mask out invalid actions (use tf.float32.min for stability)
inf_mask = tf.maximum(tf.log(action_mask), tf.float32.min)
masked_logits = inf_mask + action_logits
```

Sources: [smac/examples/rllib/model.py:47-48]()

### Observation and Action Space

The RLlib integration formats SMAC's observations as dictionaries containing:

```python
self.observation_space = Dict(
    {
        "obs": Box(-1, 1, shape=(self._env.get_obs_size(),)),
        "action_mask": Box(
            0, 1, shape=(self._env.get_total_actions(),)
        ),
    }
)
self.action_space = Discrete(self._env.get_total_actions())
```

Sources: [smac/examples/rllib/env.py:34-42]()

### Usage

To use SMAC with RLlib:

```python
from ray import tune
from smac.examples.rllib import RLlibStarCraft2Env
from smac.examples.rllib.model import MaskedActionsModel

# Register the environment and model
tune.register_env(
    "sc2", lambda config: RLlibStarCraft2Env(**config)
)

# Configure training
config = {
    "env": "sc2",
    "env_config": {
        "map_name": "8m",
    },
    "model": {
        "custom_model": MaskedActionsModel,
    },
    "framework": "tf",
    "multiagent": {
        "policies": {"shared_policy"},
        "policy_mapping_fn": lambda agent_id: "shared_policy",
    },
}

# Run training
tune.run("PPO", config=config)
```

Sources: [README.md:190-194]()

## Comparison of Integrations

Here's a comparison of the two framework integrations:

| Feature | PettingZoo Integration | RLlib Integration |
|---------|------------------------|-------------------|
| Interface | Adapts to PettingZoo's ParallelEnv | Adapts to RLlib's MultiAgentEnv |
| Agent IDs | Named based on unit type (e.g., "marine_0") | Numeric indices (0, 1, 2, ...) |
| Observation | Dict with observation and action_mask | Dict with obs and action_mask |
| Action Space | Discrete | Discrete |
| Action Masking | Handled in environment | Handled in custom model |
| Algorithms | Any compatible with PettingZoo | RLlib algorithms (PPO, IMPALA, QMIX, etc.) |
| Scalability | Limited to single process | Scalable (distributed training) |
| Rendering | Supported via SC2 client | Supported via SC2 client |

Sources: [smac/env/pettingzoo/StarCraft2PZEnv.py](), [smac/examples/rllib/env.py]()

## Environment Interaction Flow

The following sequence diagram illustrates how agents interact with SMAC through these framework integrations:

```mermaid
sequenceDiagram
    participant Agent
    participant Framework as Framework (PettingZoo/RLlib)
    participant Wrapper as Integration Wrapper
    participant SMAC as StarCraft2Env
    
    Agent->>Framework: Initialize
    Framework->>Wrapper: Create environment
    Wrapper->>SMAC: Initialize
    
    Agent->>Framework: Reset environment
    Framework->>Wrapper: reset()
    Wrapper->>SMAC: reset()
    SMAC-->>Wrapper: Initial observations
    Wrapper-->>Framework: Formatted observations
    Framework-->>Agent: Initial observations
    
    loop Until episode ends
        Agent->>Framework: Select actions
        Framework->>Wrapper: step(actions)
        Wrapper->>SMAC: step(converted_actions)
        SMAC-->>Wrapper: observations, rewards, done
        Wrapper-->>Framework: Formatted observations, rewards, dones, infos
        Framework-->>Agent: Results
    end
    
    Agent->>Framework: Close environment
    Framework->>Wrapper: close()
    Wrapper->>SMAC: close()
```

*Diagram: Framework Integration Interaction Flow*

Sources: [smac/env/pettingzoo/StarCraft2PZEnv.py:179-202](), [smac/examples/rllib/env.py:62-107]()

## Conclusion

SMAC's framework integrations provide flexibility in how researchers and practitioners can use the environment. The PettingZoo integration offers compatibility with a standardized multi-agent API, while the RLlib integration enables scalable training with state-of-the-art algorithms.

These integrations make SMAC more accessible to the wider reinforcement learning community and allow users to leverage existing tools and algorithms without having to write custom adapters.

For detailed information about using these integrations, see [PettingZoo Examples](#6.2) and [RLlib Examples](#6.3).

---

