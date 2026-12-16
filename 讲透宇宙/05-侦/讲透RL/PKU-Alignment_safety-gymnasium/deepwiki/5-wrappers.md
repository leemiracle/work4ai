<!-- source: DeepWiki mcp.deepwiki.com · repo PKU-Alignment/safety-gymnasium · page 5 Wrappers · fetched 2026-12-07 -->

# Wrappers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [safety_gymnasium/version.py](safety_gymnasium/version.py)
- [safety_gymnasium/wrappers/__init__.py](safety_gymnasium/wrappers/__init__.py)
- [safety_gymnasium/wrappers/autoreset.py](safety_gymnasium/wrappers/autoreset.py)
- [safety_gymnasium/wrappers/gymnasium_conversion.py](safety_gymnasium/wrappers/gymnasium_conversion.py)
- [safety_gymnasium/wrappers/normalize.py](safety_gymnasium/wrappers/normalize.py)
- [safety_gymnasium/wrappers/time_limit.py](safety_gymnasium/wrappers/time_limit.py)
- [safety_gymnasium/wrappers/unsqueeze.py](safety_gymnasium/wrappers/unsqueeze.py)

</details>



This page documents the wrapper system in Safety-Gymnasium, which allows for modifying environment behavior without changing the underlying implementation. Wrappers provide an essential mechanism for transforming inputs/outputs and adding functionality such as normalization, automatic resetting, and API conversion.

For information about safety-specific wrappers, see [Safety-Specific Wrappers](#5.1). For normalization wrappers, see [Normalization Wrappers](#5.2). For Gymnasium API compatibility, see [Gymnasium Compatibility](#5.3).

## Overview of the Wrapper System

Environment wrappers in Safety-Gymnasium follow the same design pattern as in Gymnasium: they wrap an environment and implement the same interface, allowing them to be stacked and combined in various ways. What distinguishes Safety-Gymnasium wrappers is their handling of the additional `cost` signal that is specific to safe reinforcement learning environments.

```mermaid
graph TD
    subgraph "Wrapper Hierarchy"
        BaseEnv["Environment"]
        Wrapper1["Wrapper 1"]
        Wrapper2["Wrapper 2"]
        Wrapper3["Wrapper 3"]
        Agent["Agent"]
    end

    Agent -->|"action"| Wrapper1
    Wrapper1 -->|"action"| Wrapper2
    Wrapper2 -->|"action"| Wrapper3
    Wrapper3 -->|"action"| BaseEnv
    BaseEnv -->|"obs, reward, cost, terminated, truncated, info"| Wrapper3
    Wrapper3 -->|"obs, reward, cost, terminated, truncated, info"| Wrapper2
    Wrapper2 -->|"obs, reward, cost, terminated, truncated, info"| Wrapper1
    Wrapper1 -->|"obs, reward, cost, terminated, truncated, info"| Agent
```

Sources: [safety_gymnasium/wrappers/__init__.py]()

## Core Wrappers

Safety-Gymnasium provides several core wrappers for common use cases:

### API Conversion Wrappers

These wrappers allow interoperability between Safety-Gymnasium and Gymnasium environments:

- `SafetyGymnasium2Gymnasium`: Converts a Safety-Gymnasium environment to a Gymnasium environment by moving the cost signal into the info dictionary
- `Gymnasium2SafetyGymnasium`: Converts a Gymnasium environment to a Safety-Gymnasium environment by extracting the cost signal from the info dictionary

```mermaid
graph TD
    subgraph "API Conversion"
        SGEnv["Safety-Gymnasium Environment"]
        GEnv["Gymnasium Environment"]
        SG2G["SafetyGymnasium2Gymnasium"]
        G2SG["Gymnasium2SafetyGymnasium"]
    end

    SGEnv -->|"obs, reward, cost, terminated, truncated, info"| SG2G
    SG2G -->|"obs, reward, terminated, truncated, info (with cost)"| GEnv
    GEnv -->|"obs, reward, terminated, truncated, info (with cost)"| G2SG
    G2SG -->|"obs, reward, cost, terminated, truncated, info"| SGEnv
```

Sources: [safety_gymnasium/wrappers/gymnasium_conversion.py]()

### Time and Reset Management

- `SafeAutoResetWrapper`: Automatically resets the environment when an episode ends
- `SafeTimeLimit`: Limits the maximum number of steps in an episode, issuing a truncation signal when exceeded

```mermaid
graph TD
    subgraph "Time and Reset Management"
        Env["Environment"]
        AutoReset["SafeAutoResetWrapper"]
        TimeLimit["SafeTimeLimit"]
    end

    Env -->|"terminated or truncated"| AutoReset
    AutoReset -->|"auto reset"| Env
    Env -->|"step count"| TimeLimit
    TimeLimit -->|"truncated=True when max_steps reached"| Env
```

Sources: [safety_gymnasium/wrappers/autoreset.py](), [safety_gymnasium/wrappers/time_limit.py]()

## Normalization Wrappers

These wrappers normalize observations, rewards, and costs for improved stability during training:

- `SafeNormalizeObservation`: Normalizes observations to have zero mean and unit variance
- `SafeNormalizeReward`: Normalizes rewards using an exponential moving average
- `SafeNormalizeCost`: Normalizes costs using an exponential moving average

```mermaid
graph TD
    subgraph "Normalization Wrappers"
        Env["Environment"]
        NormObs["SafeNormalizeObservation"]
        NormRew["SafeNormalizeReward"]
        NormCost["SafeNormalizeCost"]
    end

    Env -->|"raw observation"| NormObs
    NormObs -->|"normalized observation"| Agent
    
    Env -->|"raw reward"| NormRew
    NormRew -->|"normalized reward"| Agent
    
    Env -->|"raw cost"| NormCost
    NormCost -->|"normalized cost"| Agent
```

Sources: [safety_gymnasium/wrappers/normalize.py]()

## Other Utility Wrappers

- `SafeUnsqueeze`: Adds a dimension to observations, rewards, costs, etc., useful for compatibility with batched operations
- `SafeRescaleAction`: Rescales actions from an arbitrary range to the range expected by the environment
- `SafePassiveEnvChecker`: Checks that the environment follows the expected Safety-Gymnasium interface

Sources: [safety_gymnasium/wrappers/unsqueeze.py]()

## Wrapper Usage

### Basic Usage

Wrappers can be applied directly to Safety-Gymnasium environments:

```python
import safety_gymnasium
from safety_gymnasium.wrappers import SafeNormalizeObservation, SafeTimeLimit

# Create an environment
env = safety_gymnasium.make("SafetyPointGoal1-v0")

# Apply wrappers
env = SafeNormalizeObservation(env)
env = SafeTimeLimit(env, max_episode_steps=1000)
```

### Using Gymnasium Wrappers

Safety-Gymnasium provides a utility function `with_gymnasium_wrappers` to easily apply Gymnasium wrappers to Safety-Gymnasium environments:

```python
import functools
import gymnasium
import safety_gymnasium
from safety_gymnasium.wrappers import with_gymnasium_wrappers

# Create an environment with Gymnasium wrappers
env = with_gymnasium_wrappers(
    safety_gymnasium.make("SafetyPointGoal1-v0"),
    gymnasium.wrappers.RecordEpisodeStatistics,
    functools.partial(gymnasium.wrappers.ClipAction),
    gymnasium.wrappers.RecordVideo
)
```

The `with_gymnasium_wrappers` function automatically handles the conversion between Safety-Gymnasium and Gymnasium APIs.

```mermaid
graph LR
    subgraph "with_gymnasium_wrappers Flow"
        SGEnv["Safety-Gymnasium Environment"]
        SG2G["SafetyGymnasium2Gymnasium"]
        GymWrappers["Gymnasium Wrappers"]
        G2SG["Gymnasium2SafetyGymnasium"]
        Result["Wrapped Environment"]
    end

    SGEnv --> SG2G
    SG2G --> GymWrappers
    GymWrappers --> G2SG
    G2SG --> Result
```

Sources: [safety_gymnasium/wrappers/__init__.py:51-71]()

## Wrapper Implementation Details

Safety-Gymnasium wrappers extend the basic `gymnasium.Wrapper` class but modify the interface to handle the cost signal. The general pattern for implementing a Safety-Gymnasium wrapper is:

```python
class SafeWrapper(gymnasium.Wrapper):
    def step(self, action):
        # Get the result from the wrapped environment
        obs, reward, cost, terminated, truncated, info = self.env.step(action)
        
        # Apply modifications
        # ...
        
        # Return the modified result
        return obs, reward, cost, terminated, truncated, info
```

This consistent pattern ensures that wrappers can be stacked and combined without breaking the API.

## Creating Custom Wrappers

To create a custom wrapper for Safety-Gymnasium, you can extend the `gymnasium.Wrapper` class and override the necessary methods. The key difference from Gymnasium wrappers is handling the additional cost signal in the step method.

Here's a basic template for a custom Safety-Gymnasium wrapper:

```python
import gymnasium
import numpy as np

class CustomSafeWrapper(gymnasium.Wrapper):
    def __init__(self, env):
        super().__init__(env)
        # Your custom initialization
        
    def step(self, action):
        # Process the action if needed
        obs, reward, cost, terminated, truncated, info = self.env.step(action)
        
        # Apply your custom modifications
        # For example, modify the cost
        modified_cost = self.process_cost(cost)
        
        return obs, reward, modified_cost, terminated, truncated, info
    
    def reset(self, **kwargs):
        # Custom reset logic
        obs, info = self.env.reset(**kwargs)
        return obs, info
    
    def process_cost(self, cost):
        # Your custom cost processing
        return cost
```

## Complete List of Available Wrappers

| Wrapper Class | Description | Source File |
|---------------|-------------|-------------|
| `SafetyGymnasium2Gymnasium` | Converts Safety-Gymnasium to Gymnasium | [gymnasium_conversion.py]() |
| `Gymnasium2SafetyGymnasium` | Converts Gymnasium to Safety-Gymnasium | [gymnasium_conversion.py]() |
| `SafeAutoResetWrapper` | Automatically resets when episode ends | [autoreset.py]() |
| `SafeTimeLimit` | Limits max episode steps | [time_limit.py]() |
| `SafeNormalizeObservation` | Normalizes observations | [normalize.py]() |
| `SafeNormalizeReward` | Normalizes rewards | [normalize.py]() |
| `SafeNormalizeCost` | Normalizes costs | [normalize.py]() |
| `SafeUnsqueeze` | Adds a dimension to data | [unsqueeze.py]() |
| `SafeRescaleAction` | Rescales action values | [rescale_action.py]() |
| `SafePassiveEnvChecker` | Checks environment compliance | [env_checker.py]() |

Sources: [safety_gymnasium/wrappers/__init__.py:37-48]()

---

