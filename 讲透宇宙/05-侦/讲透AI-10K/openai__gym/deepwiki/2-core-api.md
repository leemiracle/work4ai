<!-- source: DeepWiki mcp.deepwiki.com · repo openai/gym · page 2 Core API · fetched 2026-11-19 -->

# Core API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gym/core.py](gym/core.py)
- [gym/envs/registration.py](gym/envs/registration.py)
- [tests/test_core.py](tests/test_core.py)

</details>



The Core API provides the fundamental components and interfaces that form the backbone of the OpenAI Gym architecture. It defines how environments are structured, how they interact with agents, and how they can be modified through wrappers. This page documents the core classes and interfaces that all Gym environments and wrappers are built upon.

For detailed documentation on specific components, see [Env Class](#2.1), [Wrapper System](#2.2), and [Spaces](#2.3).

## Overview

The Core API consists of several key components:

1. **Environment Interface** (`Env` class) - The base class that all environments must implement
2. **Wrapper System** - Allows modifying environment behavior through composition
3. **Environment Registration and Creation** - Mechanism for registering and instantiating environments

```mermaid
classDiagram
    class "Env[ObsType, ActType]" {
        +observation_space: Space
        +action_space: Space
        +metadata: dict
        +reward_range: tuple
        +render_mode: str
        +step(action) → obs, reward, terminated, truncated, info
        +reset(seed, options) → obs, info
        +render() → Optional[RenderFrame]
        +close()
        +unwrapped: Env
    }
    
    class "Wrapper" {
        +env: Env
        +step(action)
        +reset(seed, options)
        +render()
        +close()
        +unwrapped: Env
    }
    
    class "ObservationWrapper" {
        +observation(obs)
    }
    
    class "ActionWrapper" {
        +action(action)
        +reverse_action(action)
    }
    
    class "RewardWrapper" {
        +reward(reward)
    }
    
    "Env[ObsType, ActType]" <|-- "Wrapper"
    "Wrapper" <|-- "ObservationWrapper"
    "Wrapper" <|-- "ActionWrapper"
    "Wrapper" <|-- "RewardWrapper"
```

Sources: [gym/core.py:35-209](), [gym/core.py:213-347](), [gym/core.py:349-389](), [gym/core.py:392-423](), [gym/core.py:426-468]()

## Environment Interface

The `Env` class is the foundational interface that all Gym environments must implement. It encapsulates an environment with arbitrary dynamics, which can be partially or fully observed.

### Key Methods

- **`step(action)`** - Takes an action and returns the next state, reward, termination and truncation flags, and additional info
- **`reset(seed=None, options=None)`** - Resets the environment to an initial state
- **`render()`** - Renders the environment (if applicable)
- **`close()`** - Performs cleanup when the environment is no longer needed

### Key Attributes

- **`action_space`** - Defines the structure of valid actions
- **`observation_space`** - Defines the structure of valid observations
- **`reward_range`** - Specifies the minimum and maximum possible rewards
- **`metadata`** - Contains environment metadata (e.g., render modes)

```mermaid
sequenceDiagram
    participant "Agent" as agent
    participant "Env" as env
    
    agent->>env: reset(seed=42)
    env-->>agent: observation, info
    
    loop Until terminated or truncated
        agent->>env: step(action)
        env-->>agent: observation, reward, terminated, truncated, info
    end
    
    agent->>env: close()
```

Sources: [gym/core.py:35-209]()

## Wrapper System

The Wrapper System allows for modifying environment behavior through composition rather than inheritance. All wrappers inherit from the base `Wrapper` class, which acts as a transparent proxy to the wrapped environment.

### Key Wrapper Types

1. **`ObservationWrapper`** - Modifies observations returned by the environment
2. **`ActionWrapper`** - Modifies actions before they're passed to the environment
3. **`RewardWrapper`** - Modifies rewards returned by the environment

```mermaid
flowchart TD
    subgraph "Wrapper Architecture"
        Agent["Agent"] --> Wrapper1["ActionWrapper"]
        Wrapper1 --> Wrapper2["ObservationWrapper"]
        Wrapper2 --> Wrapper3["RewardWrapper"]
        Wrapper3 --> BaseEnv["Base Environment"]
        
        BaseEnv -- "obs, reward, terminated, truncated, info" --> Wrapper3
        Wrapper3 -- "modified reward" --> Wrapper2
        Wrapper2 -- "modified observation" --> Wrapper1
        Wrapper1 --> Agent
        
        Agent -- "action" --> Wrapper1
        Wrapper1 -- "modified action" --> Wrapper2
        Wrapper2 --> Wrapper3
        Wrapper3 --> BaseEnv
    end
```

Sources: [gym/core.py:213-468]()

## Environment Registration and Creation

Gym uses a registry system to manage environment specifications and create environment instances. This allows environments to be created using a simple string identifier.

### Registration Process

Environments are registered with a unique ID using `gym.register()`, which creates an `EnvSpec` entry in the global registry. This specification includes details like the environment entry point, default parameters, and wrapper configurations.

### Environment Creation Flow

The `gym.make()` function creates environment instances based on registered specifications. It applies default wrappers, handles versioning, and ensures proper initialization.

```mermaid
flowchart TD
    subgraph "Environment Creation"
        Make["gym.make('EnvID')"] --> Registry["registry lookup"]
        Registry --> EnvSpec["EnvSpec"]
        EnvSpec --> Creator["env_creator"]
        Creator --> BaseEnv["base environment"]
        
        BaseEnv --> Wrappers["apply wrappers"]
        Wrappers --> Final["final wrapped environment"]
        
        subgraph "Applied Wrappers"
            W1["PassiveEnvChecker"]
            W2["OrderEnforcing"]
            W3["TimeLimit"]
            W4["AutoReset"]
            W5["HumanRendering"]
        end
        
        Wrappers --- W1
        Wrappers --- W2
        Wrappers --- W3
        Wrappers --- W4
        Wrappers --- W5
    end
```

Sources: [gym/envs/registration.py:117-161](), [gym/envs/registration.py:434-499](), [gym/envs/registration.py:502-691]()

## Example Usage

Here's a simple example showing how to use the Core API to create and interact with an environment:

```python
import gym

# Create an environment
env = gym.make('CartPole-v1')

# Initialize the environment
observation, info = env.reset(seed=42)

# Run one episode
terminated = truncated = False
while not (terminated or truncated):
    # Take a random action
    action = env.action_space.sample()
    
    # Step the environment
    observation, reward, terminated, truncated, info = env.step(action)

# Clean up
env.close()
```

Sources: [gym/core.py:86-115](), [gym/core.py:117-152](), [gym/envs/registration.py:502-691]()

## Type Variables

The Core API uses generic type variables to provide type hints for observations and actions:

- **`ObsType`** - Type of observations returned by the environment
- **`ActType`** - Type of actions accepted by the environment
- **`RenderFrame`** - Type of frames returned by render method

This allows for type checking when using specific environments with known observation and action types.

Sources: [gym/core.py:30-32]()

## Environment Properties

Environments and wrappers define several properties that provide access to important attributes:

- **`unwrapped`** - Returns the base non-wrapped environment
- **`np_random`** - Provides access to the environment's random number generator
- **`observation_space`** - Defines the structure of valid observations
- **`action_space`** - Defines the structure of valid actions
- **`reward_range`** - Specifies the minimum and maximum possible rewards
- **`metadata`** - Contains environment metadata

```mermaid
flowchart LR
    subgraph "Environment Property Delegation"
        Agent["Agent Code"] --> Wrapper["Wrapped Environment"]
        Wrapper --> BaseEnv["Base Environment"]
        
        Agent -- "env.action_space" --> Wrapper
        Wrapper -- "delegated if not overridden" --> BaseEnv
        BaseEnv -- "action_space" --> Agent
        
        Agent -- "env.unwrapped" --> Wrapper
        Wrapper -- "env.unwrapped" --> BaseEnv
        BaseEnv -- "returns self" --> Agent
    end
```

Sources: [gym/core.py:186-193](), [gym/core.py:253-277](), [gym/core.py:287-315](), [gym/core.py:344-346]()

## Common Implementation Patterns

When implementing a custom environment using the Core API, certain patterns should be followed:

1. **Defining Spaces**: All environments must define `observation_space` and `action_space`
2. **Implementing Core Methods**: Must implement `step()`, `reset()`, and should override `render()` and `close()` if needed
3. **Reset Seeding**: `reset()` should handle seeding the environment's random number generator
4. **Proper Termination**: `step()` should return appropriate termination and truncation signals

Sources: [gym/core.py:35-209](), [tests/test_core.py:9-64]()

---

