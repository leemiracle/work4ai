<!-- source: DeepWiki mcp.deepwiki.com · repo AminHP/gym-anytrading · page 2 Core Architecture · fetched 2026-12-07 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gym_anytrading/__init__.py](gym_anytrading/__init__.py)
- [gym_anytrading/envs/__init__.py](gym_anytrading/envs/__init__.py)
- [gym_anytrading/envs/trading_env.py](gym_anytrading/envs/trading_env.py)

</details>



## Purpose and Scope

This document describes the core architecture of the gym-anytrading framework, focusing on the fundamental components that power the trading environments. It covers the abstract base class (`TradingEnv`), environment lifecycle, action and position management, observation handling, and the extension points for creating customized environments. For specific market environment implementations, see [Market Environments](#3).

## Architecture Overview

The gym-anytrading framework is built upon the Gymnasium (formerly Gym) reinforcement learning interface, providing a standardized way to develop and test trading algorithms. The architecture follows an object-oriented design with an abstract base class that defines the interface and common functionality, with concrete subclasses implementing market-specific behavior.

```mermaid
classDiagram
    gym.Env <|-- TradingEnv
    TradingEnv <|-- ForexEnv
    TradingEnv <|-- StocksEnv
    
    class gym.Env {
        +reset()
        +step(action)
        +render()
        +close()
    }
    
    class TradingEnv {
        <<abstract>>
        +df: DataFrame
        +window_size: int
        +prices: array
        +signal_features: array
        +reset()
        +step(action)
        +render()
        +_process_data()*
        +_calculate_reward(action)*
        +_update_profit(action)*
    }
    
    class ForexEnv {
        +_process_data()
        +_calculate_reward(action)
        +_update_profit(action)
    }
    
    class StocksEnv {
        +_process_data()
        +_calculate_reward(action)
        +_update_profit(action)
    }
```

**Core Architecture Class Hierarchy**

Sources: [gym_anytrading/envs/trading_env.py:23-211](), [gym_anytrading/envs/__init__.py:1-3]()

## The TradingEnv Base Class

The `TradingEnv` class is the abstract base class at the heart of the gym-anytrading architecture. It inherits from `gym.Env` and provides the essential structure for creating trading environments.

### Key Properties and Components

| Property | Type | Purpose |
|----------|------|---------|
| `df` | DataFrame | Source financial data |
| `window_size` | int | Number of time steps in each observation |
| `prices` | numpy array | Processed price data from the source |
| `signal_features` | numpy array | Features used for trading decisions |
| `action_space` | Discrete | Available actions (Buy/Sell) |
| `observation_space` | Box | State representation (window of features) |

Sources: [gym_anytrading/envs/trading_env.py:27-43]()

### Environment State Management

The `TradingEnv` maintains various internal state variables to track the progress of a trading episode:

```mermaid
flowchart TD
    subgraph "TradingEnv State"
        A["_current_tick"] --> B["Current time step"]
        C["_position"] --> D["Current position (Long/Short)"]
        E["_total_reward"] --> F["Accumulated reward"]
        G["_total_profit"] --> H["Current profit"]
        I["_position_history"] --> J["History of positions"]
        K["_last_trade_tick"] --> L["Last trading action time"]
    end
```

**Environment State Variables**

Sources: [gym_anytrading/envs/trading_env.py:45-56]()

## Environment Lifecycle

### Initialization

When a trading environment is created, it:
1. Validates input data
2. Stores configuration parameters
3. Processes the financial data
4. Sets up action and observation spaces

```python
def __init__(self, df, window_size, render_mode=None):
    # Initialize environment with data and configuration
```

Sources: [gym_anytrading/envs/trading_env.py:27-43]()

### Reset

The `reset()` method initializes a new trading episode:
1. Sets the current tick to the start tick
2. Initializes the position to Short
3. Resets rewards and profits
4. Returns initial observation

```python
def reset(self, seed=None, options=None):
    # Reset environment state for a new episode
```

Sources: [gym_anytrading/envs/trading_env.py:58-78]()

### Step

The `step(action)` method advances the environment by one time step:
1. Updates the current tick
2. Calculates reward based on the action
3. Updates profit based on the action
4. Changes position if a trade occurs
5. Returns observation, reward, termination flags, and info

```mermaid
sequenceDiagram
    participant Agent
    participant TradingEnv
    
    Agent->>TradingEnv: step(action)
    Note over TradingEnv: Increment current_tick
    Note over TradingEnv: Check if episode is done
    Note over TradingEnv: Calculate reward
    Note over TradingEnv: Update profit
    Note over TradingEnv: Update position if needed
    Note over TradingEnv: Build observation
    TradingEnv->>Agent: observation, reward, terminated, truncated, info
```

**Step Method Sequence**

Sources: [gym_anytrading/envs/trading_env.py:80-111]()

## Observations and Information

### Observation Construction

Observations are windows of signal features:

```python
def _get_observation(self):
    return self.signal_features[(self._current_tick-self.window_size+1):self._current_tick+1]
```

This creates a sliding window of features that moves forward with each step, allowing the agent to see recent market history.

Sources: [gym_anytrading/envs/trading_env.py:120-121]()

### Information Dictionary

The environment provides additional information at each step:

```python
def _get_info(self):
    return dict(
        total_reward=self._total_reward,
        total_profit=self._total_profit,
        position=self._position
    )
```

Sources: [gym_anytrading/envs/trading_env.py:113-118]()

## Visualization Capabilities

The `TradingEnv` includes visualization methods to display trading activity:

1. `render()` - Shows the current state during trading
2. `render_all()` - Displays the entire trading history after an episode

These methods plot price data and mark positions as either red (Short) or green (Long) points.

Sources: [gym_anytrading/envs/trading_env.py:133-198]()

## Abstract Methods (Extension Points)

The `TradingEnv` defines several abstract methods that must be implemented by subclasses:

```mermaid
graph TD
    subgraph "Abstract Methods"
        A["_process_data()"] --> A1["Convert raw data to usable format"]
        B["_calculate_reward(action)"] --> B1["Determine reward for an action"]
        C["_update_profit(action)"] --> C1["Update profit based on action"]
        D["max_possible_profit()"] --> D1["Calculate maximum theoretical profit"]
    end
```

**Abstract Methods for Customization**

Sources: [gym_anytrading/envs/trading_env.py:200-210]()

### _process_data

This method transforms the input DataFrame into the price array and signal features used for trading. Subclasses can implement different data processing strategies based on the market type.

```python
def _process_data(self):
    raise NotImplementedError
```

### _calculate_reward

This method determines the reward signal for a given action, allowing different reward structures for different markets.

```python
def _calculate_reward(self, action):
    raise NotImplementedError
```

### _update_profit

This method updates the total profit based on the current action and position, accounting for market-specific factors like fees.

```python
def _update_profit(self, action):
    raise NotImplementedError
```

### max_possible_profit

This utility method calculates the theoretical maximum profit possible for the given data.

```python
def max_possible_profit(self):
    raise NotImplementedError
```

## Environment Registration

The trading environments are registered with Gymnasium using the standard registration mechanism:

```mermaid
flowchart LR
    A["gym_anytrading/__init__.py"] -->|registers| B["forex-v0"]
    A -->|registers| C["stocks-v0"]
    B -->|uses| D["ForexEnv"]
    C -->|uses| E["StocksEnv"]
    D -->|extends| F["TradingEnv"]
    E -->|extends| F
```

**Environment Registration Flow**

Sources: [gym_anytrading/__init__.py:7-25]()

The registration includes default parameters like the dataset, window size, and frame bounds:

```python
register(
    id='forex-v0',
    entry_point='gym_anytrading.envs:ForexEnv',
    kwargs={
        'df': deepcopy(datasets.FOREX_EURUSD_1H_ASK),
        'window_size': 24,
        'frame_bound': (24, len(datasets.FOREX_EURUSD_1H_ASK))
    }
)
```

## Data Flow Architecture

The following diagram illustrates the data flow through the trading environment:

```mermaid
flowchart TD
    subgraph "Input Data"
        A["Financial DataFrame"]
    end
    
    subgraph "Processing"
        B["_process_data()"]
        C["prices"]
        D["signal_features"]
    end
    
    subgraph "Environment Cycle"
        E["reset()"]
        F["step(action)"]
        G["_get_observation()"]
        H["_calculate_reward()"]
        I["_update_profit()"]
    end
    
    subgraph "Output"
        J["observation"]
        K["reward"]
        L["terminated/truncated"]
        M["info"]
    end
    
    A --> B
    B --> C
    B --> D
    E --> G
    F --> H
    F --> I
    F --> G
    G --> J
    H --> K
    I --> M
    F --> L
    
    style A fill:#f9f9f9
    style J fill:#f9f9f9
    style K fill:#f9f9f9
    style L fill:#f9f9f9
    style M fill:#f9f9f9
```

**Data Flow in TradingEnv**

Sources: [gym_anytrading/envs/trading_env.py:27-211]()

## Summary

The core architecture of gym-anytrading revolves around the abstract `TradingEnv` class, which provides:

1. A standardized interface compatible with Gymnasium
2. Common functionality for trading simulations
3. Flexible extension points for market-specific implementations
4. Visualization capabilities for trading activity

This architecture enables the creation of diverse trading environments while maintaining a consistent interface for reinforcement learning agents.

---

