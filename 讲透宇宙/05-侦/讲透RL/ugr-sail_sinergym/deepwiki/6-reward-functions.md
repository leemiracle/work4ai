<!-- source: DeepWiki mcp.deepwiki.com · repo ugr-sail/sinergym · page 6 Reward Functions · fetched 2026-12-07 -->

# Reward Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/pages/environments_registration.rst](docs/source/pages/environments_registration.rst)
- [docs/source/pages/rewards.rst](docs/source/pages/rewards.rst)
- [sinergym/utils/rewards.py](sinergym/utils/rewards.py)
- [tests/test_reward.py](tests/test_reward.py)

</details>



This document covers Sinergym's reward function system, which provides multi-objective reward signals for reinforcement learning agents operating in building energy simulation environments. The reward system balances energy consumption optimization with thermal comfort maintenance through configurable, seasonal-aware penalty functions.

For information about environment configuration and registration including reward specification, see [Environment Configuration](#4). For details about the wrapper system that can modify reward behavior, see [Wrapper System](#5).

## Overview

Sinergym's reward system implements multi-objective reward functions that combine **energy consumption** and **thermal comfort** penalties. All pre-implemented rewards follow a negative reward paradigm where optimal behavior results in a cumulative reward approaching zero. The system supports seasonal comfort ranges, customizable weighting schemes, and extensible reward architectures.

### Core Reward Architecture

```mermaid
graph TD
    A["obs_dict"] --> B["BaseReward.__call__()"]
    B --> C["_get_energy_consumed()"]
    B --> D["_get_temperature_violation()"]
    C --> E["Energy Penalty Calculation"]
    D --> F["Comfort Penalty Calculation"]
    E --> G["_get_reward()"]
    F --> G
    G --> H["Weighted Sum"]
    H --> I["reward_value"]
    H --> J["reward_terms_dict"]
    
    subgraph "Energy Processing"
        C --> C1["Extract energy_variables"]
        C1 --> C2["Sum energy values"]
        C2 --> E
    end
    
    subgraph "Comfort Processing"
        D --> D1["Determine season"]
        D1 --> D2["Select comfort range"]
        D2 --> D3["Calculate temperature violations"]
        D3 --> F
    end
```

Sources: [sinergym/utils/rewards.py:12-32](), [sinergym/utils/rewards.py:97-131]()

## Reward Function Classes

### BaseReward

The `BaseReward` class provides the abstract foundation for all reward implementations. It defines the required interface and logging infrastructure.

| Method | Purpose | Returns |
|--------|---------|---------|
| `__call__(obs_dict)` | Calculate reward from observations | `(reward_value, terms_dict)` |

Sources: [sinergym/utils/rewards.py:12-32]()

### LinearReward

The fundamental reward implementation using linear penalty functions:

```math
R = -W \cdot \lambda_E \cdot P - (1-W) \cdot \lambda_T \cdot (max(T-T_{low}, 0) + max(T_{up}-T, 0))
```

```mermaid
graph LR
    A["LinearReward"] --> A1["temperature_variables"]
    A --> A2["energy_variables"] 
    A --> A3["range_comfort_winter"]
    A --> A4["range_comfort_summer"]
    A --> A5["energy_weight"]
    A --> A6["lambda_energy"]
    A --> A7["lambda_temperature"]
    
    A1 --> B["_get_temperature_violation()"]
    A2 --> C["_get_energy_consumed()"]
    A3 --> B
    A4 --> B
    A5 --> D["_get_reward()"]
    A6 --> D
    A7 --> D
    B --> D
    C --> D
```

Sources: [sinergym/utils/rewards.py:34-184]()

### Specialized Reward Functions

#### ExpReward
Applies exponential penalty for temperature violations, creating steeper penalties for larger deviations:

```math
R = -W \cdot \lambda_E \cdot P - (1-W) \cdot \lambda_T \cdot \sum exp(violation)
```

Sources: [sinergym/utils/rewards.py:317-397]()

#### EnergyCostLinearReward
Extends `LinearReward` with energy cost considerations:

```math
R = -W_E \cdot \lambda_E \cdot P - W_T \cdot \lambda_T \cdot comfort - (1-W_E-W_T) \cdot \lambda_{EC} \cdot cost
```

Sources: [sinergym/utils/rewards.py:187-314]()

#### HourlyLinearReward
Dynamically adjusts energy weighting based on time of day, emphasizing comfort during occupied hours.

Sources: [sinergym/utils/rewards.py:400-484]()

#### MultiZoneReward
Handles buildings with zone-specific comfort ranges derived from setpoint observations rather than fixed seasonal ranges.

Sources: [sinergym/utils/rewards.py:556-696]()

## Reward Calculation Flow

```mermaid
flowchart TD
    A["Environment Step"] --> B["Generate obs_dict"]
    B --> C["reward_fn(obs_dict)"]
    
    C --> D["Extract Energy Variables"]
    D --> D1["energy_names list"]
    D1 --> D2["total_energy = sum(energy_values)"]
    D2 --> D3["energy_penalty = -total_energy"]
    
    C --> E["Extract Temperature Variables"]
    E --> E1["temp_names list"]
    E1 --> E2["Determine Season"]
    E2 --> E3["Select Comfort Range"]
    E3 --> E4["Calculate Violations"]
    E4 --> E5["comfort_penalty = -violations"]
    
    D3 --> F["Apply Weighting"]
    E5 --> F
    F --> F1["energy_term = W_energy * energy_penalty"]
    F --> F2["comfort_term = (1-W_energy) * comfort_penalty"]
    F1 --> G["reward = energy_term + comfort_term"]
    F2 --> G
    
    G --> H["Return (reward, terms_dict)"]
    
    subgraph "Seasonal Logic"
        E2 --> S1["current_dt = datetime(year, month, day)"]
        S1 --> S2["summer_start_date <= current_dt <= summer_final_date"]
        S2 --> S3["range_comfort_summer OR range_comfort_winter"]
    end
```

Sources: [sinergym/utils/rewards.py:97-131](), [sinergym/utils/rewards.py:145-168]()

## Reward Terms and Metadata

All reward functions return detailed component information through the `reward_terms` dictionary:

| Term | Description | Example Value |
|------|-------------|---------------|
| `energy_term` | Weighted energy penalty component | `-2.5` |
| `comfort_term` | Weighted comfort penalty component | `-1.2` |
| `total_power_demand` | Raw energy consumption | `5000.0` |
| `total_temperature_violation` | Raw comfort violation | `2.4` |
| `reward_weight` | Current energy weighting | `0.5` |

Sources: [sinergym/utils/rewards.py:121-129]()

## Integration with Environment System

```mermaid
graph TD
    A["gym.make()"] --> B["Environment Configuration"]
    B --> C["Reward Class Selection"]
    C --> C1["reward parameter"]
    C --> C2["reward_kwargs parameter"]
    
    C1 --> D["Reward Class Instantiation"]
    C2 --> D
    D --> E["env.reward_fn"]
    
    F["Environment Step"] --> G["Generate Observations"]
    G --> H["obs_dict creation"]
    H --> I["env.reward_fn(obs_dict)"]
    I --> J["(reward, terms)"]
    J --> K["Add terms to info dict"]
    K --> L["Return to Agent"]
    
    subgraph "YAML Configuration"
        M["reward: 'sinergym.utils.rewards:LinearReward'"]
        N["reward_kwargs: {...}"]
        M --> C1
        N --> C2
    end
```

Sources: [docs/source/pages/environments_registration.rst:57-60](), [sinergym/utils/rewards.py:27-31]()

## Custom Reward Development

### Basic Custom Reward

```python
from sinergym.utils.rewards import BaseReward

class CustomReward(BaseReward):
    def __init__(self):
        super().__init__()
    
    def __call__(self, obs_dict):
        return -1.0, {}
```

### Advanced Custom Reward

Extend `LinearReward` for sophisticated reward functions:

```python
from sinergym.utils.rewards import LinearReward

class CustomLinearReward(LinearReward):
    def _get_reward(self):
        # Override reward calculation logic
        energy_term = self.lambda_energy * self.W_energy * self.energy_penalty
        comfort_term = self.lambda_temp * (1 - self.W_energy) * self.comfort_penalty
        # Add custom logic here
        reward = energy_term + comfort_term
        return reward, energy_term, comfort_term
```

Sources: [docs/source/pages/rewards.rst:85-108]()

## Testing and Validation

The reward system includes comprehensive testing for:

- Reward function correctness and bounds
- Seasonal behavior validation
- Exception handling for invalid observation variables
- Weight parameter validation
- Multi-zone reward calculation accuracy

Sources: [tests/test_reward.py:1-144]()

---

