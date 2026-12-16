<!-- source: DeepWiki mcp.deepwiki.com · repo semitable/robotic-warehouse · page 5 Utilities · fetched 2026-11-13 -->

# Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rware/utils/__init__.py](rware/utils/__init__.py)
- [rware/utils/spaces.py](rware/utils/spaces.py)
- [rware/utils/wrappers.py](rware/utils/wrappers.py)

</details>



This page provides a comprehensive overview of the utility components in the RWARE (Robotic Warehouse) codebase that enhance the environment's functionality. The utilities include specialized multi-agent spaces and wrappers that facilitate the handling of observations and actions in multi-agent reinforcement learning scenarios. For information about the core environment components, see [Core Environment](#3).

## Overview of Utility Components

The RWARE utilities consist of two main categories:
1. Multi-agent space definitions that handle observations and actions for multiple agents
2. Wrappers that transform observations and actions between different formats

These components are designed to make the multi-agent environment more flexible and compatible with various reinforcement learning algorithms.

```mermaid
graph TD
    subgraph "Utility Components"
        MASpaces["MultiAgentSpaces<br>(spaces.py)"]
        Wrappers["Observation/Action Wrappers<br>(wrappers.py)"]
    end
    
    subgraph "Multi-Agent Spaces"
        MAOS["MultiAgentObservationSpace"]
        MAAS["MultiAgentActionSpace"]
    end
    
    subgraph "Wrappers"
        FA["FlattenAgents"]
        DA["DictAgents"]
        FSAO["FlattenSAObservation"]
    end
    
    MASpaces --> MAOS
    MASpaces --> MAAS
    Wrappers --> FA
    Wrappers --> DA
    Wrappers --> FSAO
    
    subgraph "Core Environment"
        Warehouse["Warehouse Environment"]
    end
    
    MAOS --> Warehouse: "defines observation space"
    MAAS --> Warehouse: "defines action space"
    Warehouse --> FA: "wrapped by"
    Warehouse --> DA: "wrapped by"
    Warehouse --> FSAO: "wrapped by"
```

*RWARE Utility Components and Their Relationships*

Sources: [rware/utils/__init__.py](), [rware/utils/spaces.py](), [rware/utils/wrappers.py]()

## Multi-Agent Spaces

The Multi-Agent Spaces module provides specialized space definitions for multi-agent reinforcement learning environments. These classes extend Python's list type and implement the necessary methods to be compatible with the Gymnasium API.

### MultiAgentObservationSpace

This class manages observation spaces for multiple agents in the environment. It extends the Python list class and contains a list of observation spaces, one for each agent.

Key features:
- Validates that each element is a Gymnasium space object
- Provides a `sample()` method that samples from each agent's observation space
- Implements a `contains()` method to check if observations are valid for each agent

### MultiAgentActionSpace

This class manages action spaces for multiple agents. Similar to the observation space, it extends the Python list class and contains a list of action spaces, one for each agent.

Key features:
- Validates that each element is a Gymnasium space object
- Provides a `sample()` method that samples from each agent's action space

```mermaid
classDiagram
    class list {
        +append()
        +extend()
        +__getitem__()
        +__iter__()
    }
    
    class MultiAgentObservationSpace {
        +__init__(ma_space)
        +sample()
        +contains(obs)
    }
    
    class MultiAgentActionSpace {
        +__init__(ma_space)
        +sample()
    }
    
    class gym.spaces.Space {
        +sample()
        +contains(x)
    }
    
    list <|-- MultiAgentObservationSpace
    list <|-- MultiAgentActionSpace
    MultiAgentObservationSpace o-- "many" gym.spaces.Space
    MultiAgentActionSpace o-- "many" gym.spaces.Space
```

*Multi-Agent Spaces Class Structure*

Sources: [rware/utils/spaces.py:4-34]()

## Wrappers

The RWARE environment includes several wrappers that modify the observation and action spaces to make them compatible with different reinforcement learning algorithms. These wrappers transform the native multi-agent representations into formats that are easier to process.

### FlattenAgents

This wrapper transforms the multi-agent observation and action space into a single flattened representation. It's useful for algorithms that don't natively support multi-agent environments.

Key features:
- Flattens the action space into a single `MultiDiscrete` space
- Concatenates agent observations into a single vector
- Aggregates rewards into a single scalar value

### DictAgents

This wrapper transforms the list-based observation and action spaces into dictionary-based representations, with keys like "agent_0", "agent_1", etc. This is useful for algorithms that expect dictionary-based inputs.

Key features:
- Converts list observations to dictionaries with agent-specific keys
- Expects dictionary-based actions and converts them to lists
- Returns dictionary-based rewards and done flags

### FlattenSAObservation

This observation wrapper flattens the structure of each individual agent's observation without combining them. It's useful when each agent's observation has a complex structure that needs to be simplified.

Key features:
- Transforms each agent's observation into a flattened vector
- Maintains the separate observations for each agent
- Compatible with algorithms that expect vector observations

```mermaid
graph TD
    subgraph "Raw Environment"
        RawObs["List of Agent Observations"]
        RawAct["List of Agent Actions"]
    end
    
    subgraph "FlattenAgents Wrapper"
        FA["FlattenAgents"]
        FA_Out["Single Concatenated Observation Vector"]
        FA_Act["Single MultiDiscrete Action"]
    end
    
    subgraph "DictAgents Wrapper"
        DA["DictAgents"]
        DA_Out["Dictionary of Agent Observations"]
        DA_Act["Dictionary of Agent Actions"]
    end
    
    subgraph "FlattenSAObservation Wrapper"
        FSAO["FlattenSAObservation"]
        FSAO_Out["List of Flattened Observations"]
    end
    
    RawObs --> FA
    FA --> FA_Out
    RawAct --> FA
    FA --> FA_Act
    
    RawObs --> DA
    DA --> DA_Out
    RawAct --> DA
    DA --> DA_Act
    
    RawObs --> FSAO
    FSAO --> FSAO_Out
    
    classDef wrapper fill:#f9f9f9,stroke:#333;
    classDef data fill:#f9f9f9,stroke:#333;
    
    class FA,DA,FSAO wrapper;
    class RawObs,RawAct,FA_Out,FA_Act,DA_Out,DA_Act,FSAO_Out data;
```

*RWARE Wrapper Transformations*

Sources: [rware/utils/wrappers.py:9-108]()

### Wrapper Class Structure

```mermaid
classDiagram
    class gym.Wrapper {
        +env
        +__init__(env)
        +reset(**kwargs)
        +step(action)
    }
    
    class gym.ObservationWrapper {
        +env
        +__init__(env)
        +observation(observation)
    }
    
    class FlattenAgents {
        +__init__(env)
        +reset(**kwargs)
        +step(action)
    }
    
    class DictAgents {
        +reset(**kwargs)
        +step(action)
    }
    
    class FlattenSAObservation {
        +__init__(env)
        +observation(observation)
    }
    
    gym.Wrapper <|-- FlattenAgents
    gym.Wrapper <|-- DictAgents
    gym.ObservationWrapper <|-- FlattenSAObservation
```

*RWARE Wrapper Class Hierarchy*

Sources: [rware/utils/wrappers.py:9-108]()

## Usage Examples

Here are examples of how to use these utilities with the RWARE environment:

### Using Multi-Agent Spaces

Multi-agent spaces are automatically used by the Warehouse environment, but you can also create them manually:

```python
from gymnasium import spaces
from rware.utils.spaces import MultiAgentObservationSpace, MultiAgentActionSpace

# Create observation spaces for 3 agents
agent_obs_spaces = [spaces.Box(low=-1, high=1, shape=(4,)) for _ in range(3)]
ma_obs_space = MultiAgentObservationSpace(agent_obs_spaces)

# Create action spaces for 3 agents
agent_action_spaces = [spaces.Discrete(5) for _ in range(3)]
ma_action_space = MultiAgentActionSpace(agent_action_spaces)

# Sample from spaces
sample_obs = ma_obs_space.sample()
sample_actions = ma_action_space.sample()
```

### Using Wrappers

Wrappers can be applied to the environment to transform observations and actions:

```python
import gymnasium as gym
from rware.utils.wrappers import FlattenAgents, DictAgents, FlattenSAObservation

# Create and wrap environment with FlattenAgents
env = gym.make("rware-tiny-2ag-v2")
flat_env = FlattenAgents(env)
obs, info = flat_env.reset()
# obs is now a single flattened vector

# Create and wrap environment with DictAgents
env = gym.make("rware-tiny-2ag-v2")
dict_env = DictAgents(env)
obs, info = dict_env.reset()
# obs is now a dictionary with keys "agent_0", "agent_1"

# Create and wrap environment with FlattenSAObservation
env = gym.make("rware-tiny-2ag-v2")
flat_sa_env = FlattenSAObservation(env)
obs, info = flat_sa_env.reset()
# Each agent's observation is now a flattened vector
```

### Wrapper Interactions

The table below summarizes how each wrapper transforms observations and actions:

| Wrapper | Input Observation | Output Observation | Input Action | Output Action | Reward Handling |
|---------|-------------------|-------------------|--------------|---------------|-----------------|
| FlattenAgents | List of agent observations | Single concatenated vector | Single vector or MultiDiscrete | Split into list of agent actions | Sum of all agent rewards |
| DictAgents | List of agent observations | Dictionary with agent keys | Dictionary with agent keys | List of agent actions | Dictionary with agent keys |
| FlattenSAObservation | List of agent observations | List of flattened vectors | N/A (observation only) | N/A (observation only) | Unchanged |

Sources: [rware/utils/wrappers.py:9-108]()

## Integration with Environment

The utility components integrate with the main RWARE environment as follows:

1. The environment uses `MultiAgentObservationSpace` and `MultiAgentActionSpace` to define its observation and action spaces.
2. Wrappers can be applied to the environment to transform these spaces according to the needs of different algorithms.
3. The environment's step and reset methods return observations in a format compatible with these spaces, which can then be transformed by wrappers.

```mermaid
sequenceDiagram
    participant Agent as "RL Algorithm"
    participant Wrapper as "Wrapper"
    participant Env as "Warehouse Environment"
    participant Spaces as "MultiAgentSpaces"
    
    Agent->>Wrapper: reset()
    Wrapper->>Env: reset()
    Env->>Spaces: sample() or empty observation
    Spaces-->>Env: List of agent observations
    Env-->>Wrapper: List of agent observations
    Wrapper-->>Agent: Transformed observations
    
    Agent->>Wrapper: step(transformed_action)
    Wrapper->>Env: step(original_format_action)
    Env->>Env: Process actions
    Env-->>Wrapper: List of observations, rewards, done flags
    Wrapper-->>Agent: Transformed observations, rewards, done flags
```

*Interaction Flow Between Components*

Sources: [rware/utils/spaces.py:4-34](), [rware/utils/wrappers.py:9-108]()

## Summary

The RWARE utility components provide essential functionality for handling multi-agent reinforcement learning scenarios:

1. **Multi-Agent Spaces** define the structure for observations and actions in multi-agent environments, extending the Gymnasium spaces API.

2. **Wrappers** transform observations and actions between different formats to accommodate various reinforcement learning algorithms:
   - `FlattenAgents` for single-agent algorithms
   - `DictAgents` for algorithms expecting dictionary-based inputs
   - `FlattenSAObservation` for simplifying complex observation structures

These utilities make the RWARE environment more flexible and compatible with a wider range of reinforcement learning approaches, especially in the context of multi-agent systems.

---

