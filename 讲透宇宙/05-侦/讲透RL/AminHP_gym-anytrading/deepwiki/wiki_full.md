# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.ipynb](README.ipynb)
- [README.md](README.md)
- [setup.py](setup.py)

</details>



## Purpose and Scope

Gym-anytrading is a collection of [OpenAI Gym](http://github.com/openai/gym) environments designed for developing and testing reinforcement learning-based trading algorithms. The library provides a structured framework for simulating trading in FOREX (Foreign Exchange) and Stock markets through environments that follow the standard Gym interface.

The primary goal of gym-anytrading is to simplify the complex domain of financial trading for reinforcement learning applications by providing:

1. Well-defined observation and action spaces
2. Simplified trading positions and actions
3. Built-in visualization capabilities
4. Ready-to-use datasets for testing

This overview page provides a high-level understanding of the library architecture, components, and usage patterns.

## Architecture Overview

Gym-anytrading follows a hierarchical architecture with three main environment classes:

```mermaid
classDiagram
    class "gym.Env" {
        +reset()
        +step(action)
        +render()
        +close()
    }
    class "TradingEnv" {
        <<abstract>>
        +df: DataFrame
        +window_size: int
        +prices: array
        +signal_features: array
        +reset()
        +step(action)
        +render()
        +render_all()
        +_process_data()*
        +_calculate_reward(action)*
        +_update_profit(action)*
        +max_possible_profit()*
    }
    class "ForexEnv" {
        +frame_bound: tuple
        +unit_side: str
        +trade_fee: float
        +_process_data()
        +_calculate_reward(action)
        +_update_profit(action)
        +max_possible_profit()
    }
    class "StocksEnv" {
        +frame_bound: tuple
        +trade_fee_bid_percent: float
        +trade_fee_ask_percent: float
        +_process_data()
        +_calculate_reward(action)
        +_update_profit(action)
        +max_possible_profit()
    }
    
    "gym.Env" <|-- "TradingEnv"
    "TradingEnv" <|-- "ForexEnv"
    "TradingEnv" <|-- "StocksEnv"
```

The architecture follows a clear inheritance pattern where:
- `TradingEnv` inherits from the OpenAI Gym's base `Env` class and serves as an abstract base class
- `ForexEnv` and `StocksEnv` extend `TradingEnv` with market-specific implementations

Sources: [README.md:51-114](), [setup.py:1-23]()

## Key Components

### TradingEnv

`TradingEnv` is the abstract base class for all trading environments. It defines:

- A common observation and action space for trading environments
- Core Gym methods (`reset`, `step`, `render`)
- Additional trading-specific methods (`render_all`, `max_possible_profit`)
- Abstract methods that need to be implemented by subclasses:
  - `_process_data`: Prepares price and feature data for the environment
  - `_calculate_reward`: Defines the reward function for the agent
  - `_update_profit`: Updates the total profit based on actions

TradingEnv operates on a sliding window approach, where each observation consists of a window of historical price and feature data, and the agent takes actions (Buy/Sell) based on this window.

Sources: [README.md:51-91]()

### Trading Workflow

```mermaid
sequenceDiagram
    participant "Agent" as agent
    participant "TradingEnv" as env
    participant "DataProcessor" as data
    
    agent->>env: Create environment (forex-v0/stocks-v0)
    env->>data: _process_data()
    data->>env: prices, signal_features
    agent->>env: reset()
    env->>agent: initial observation
    
    loop Until episode ends
        agent->>agent: Decide action (Buy/Sell)
        agent->>env: step(action)
        env->>env: _calculate_reward(action)
        env->>env: _update_profit(action)
        env->>agent: observation, reward, done, info
        
        opt visualization
            agent->>env: render()
            env->>agent: Display current state
        end
    end
    
    agent->>env: render_all()
    env->>agent: Display complete trading history
```

This diagram illustrates the interaction between a reinforcement learning agent and a TradingEnv instance. The environment processes financial data, provides observations to the agent, and updates the state based on the agent's actions.

Sources: [README.md:119-143](), [README.md:251-274]()

### Action and Position Spaces

A key design decision in gym-anytrading is the simplification of action and position spaces:

- **Actions**: Limited to `Sell=0` and `Buy=1`
  - This simplification avoids the complexity of actions like "Hold", which can make learning more difficult
  
- **Positions**: Only `Short=0` and `Long=1`
  - Long position: Buy assets when prices are low, profit when their value increases
  - Short position: Sell assets at a high value, buy them back at a lower value

This simplified representation makes it easier for reinforcement learning algorithms to learn effective trading strategies while still capturing the essential dynamics of trading markets.

Sources: [README.md:29-44]()

### ForexEnv

`ForexEnv` extends `TradingEnv` to provide a concrete implementation for the FOREX (Foreign Exchange) market. Key features include:

- A specific `_process_data` implementation that extracts relevant features from FOREX data
- A `unit_side` parameter that specifies which side of a currency pair you trade with
- A fixed trade fee mechanism that subtracts a constant fee from prices on every trade

Sources: [README.md:93-101]()

### StocksEnv

`StocksEnv` extends `TradingEnv` for stock market trading with:

- Stock-specific data processing
- Percentage-based trade fees:
  - `trade_fee_bid_percent`: Fee percentage when selling shares
  - `trade_fee_ask_percent`: Fee percentage when buying shares

Sources: [README.md:104-112]()

## Data Flow Overview

```mermaid
flowchart TB
    subgraph "Data Sources"
        df["Financial DataFrame"]
        forex["FOREX_EURUSD_1H_ASK"]
        stocks["STOCKS_GOOGL"]
    end
    
    subgraph "Environment Creation"
        make["gym.make(environment_id, **kwargs)"]
        process["_process_data()"]
    end
    
    subgraph "Environment State"
        prices["prices"]
        signal["signal_features"]
        window["observation (window of features)"]
        position["position (Short/Long)"]
        profit["total_profit"]
    end
    
    subgraph "Agent Interaction"
        agent["RL Agent"]
        action["action (Buy/Sell)"]
        reward["reward"]
    end
    
    df --> make
    forex --> make
    stocks --> make
    make --> process
    process --> prices
    process --> signal
    signal --> window
    
    window --> agent
    agent --> action
    action --> position
    
    position --> reward
    prices --> reward
    reward --> agent
    
    action --> profit
    prices --> profit
    profit --> reward
```

This diagram illustrates how data flows through the gym-anytrading system. Financial data is processed into prices and signal features, which form the observation space. The agent receives observations and returns actions, which update the environment's state and generate rewards.

Sources: [README.md:51-91](), [README.md:160-189]()

## Usage Examples

### Basic Usage

To create and use a trading environment:

```python
import gymnasium as gym
import gym_anytrading

# Create a default environment
env = gym.make('forex-v0')
# Or for stocks
# env = gym.make('stocks-v0')

# Create a custom environment
from gym_anytrading.datasets import FOREX_EURUSD_1H_ASK

custom_env = gym.make(
    'forex-v0',
    df=FOREX_EURUSD_1H_ASK,
    window_size=10,
    frame_bound=(10, 300),
    unit_side='right'
)

# Reset the environment
observation = env.reset()

# Run a single episode
while True:
    # Take random action
    action = env.action_space.sample()
    observation, reward, terminated, truncated, info = env.step(action)
    done = terminated or truncated
    
    # Visualize current state
    env.render()
    
    if done:
        break
        
# Visualize the complete episode
env.render_all()
```

Sources: [README.md:119-156](), [README.md:251-339]()

## Customization and Extension

One of the strengths of gym-anytrading is its flexibility for customization. Users can:

1. Create custom environments by extending the base classes
2. Implement custom reward functions by overriding `_calculate_reward`
3. Define custom data processing by providing a new `_process_data` implementation
4. Implement custom profit calculation by overriding `_update_profit`

Example of a custom environment:

```python
def my_process_data(env):
    start = env.frame_bound[0] - env.window_size
    end = env.frame_bound[1]
    prices = env.df.loc[:, 'Low'].to_numpy()[start:end]
    signal_features = env.df.loc[:, ['Close', 'Open', 'High', 'Low']].to_numpy()[start:end]
    return prices, signal_features

class MyForexEnv(ForexEnv):
    _process_data = my_process_data

env = MyForexEnv(df=FOREX_EURUSD_1H_ASK, window_size=12, frame_bound=(12, len(FOREX_EURUSD_1H_ASK)))
```

Sources: [README.md:363-403]()

## Environment Details

The following table summarizes key parameters of the trading environments:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `df` | DataFrame containing financial data | Default dataset for each environment |
| `window_size` | Number of time steps in each observation | 10 |
| `frame_bound` | Start and end indices for the time frame | Depends on dataset |
| `unit_side` | Trading side for FOREX (left/right) | 'left' |
| `trade_fee` | Fixed fee for FOREX trades | 0.0 |
| `trade_fee_bid_percent` | Percentage fee for stock selling | 0.01 (1%) |
| `trade_fee_ask_percent` | Percentage fee for stock buying | 0.005 (0.5%) |

Sources: [README.md:51-112](), [README.md:135-152]()

## Package Structure

```mermaid
flowchart LR
    subgraph "gym_anytrading Package"
        init["__init__.py (Environment Registration)"]
        
        subgraph "envs Module"
            trading["trading_env.py (TradingEnv)"]
            forex["forex_env.py (ForexEnv)"]
            stocks["stocks_env.py (StocksEnv)"]
        end
        
        subgraph "datasets Module"
            data["data/ (CSV files)"]
            loader["__init__.py (Dataset Loading)"]
        end
    end
    
    init --> trading
    init --> forex
    init --> stocks
    forex --> trading
    stocks --> trading
    loader --> data
```

The package structure follows a modular design with:
- Environment registration in the main `__init__.py`
- Base and specific environment implementations in the `envs` module
- Dataset loading and storage in the `datasets` module

Sources: [setup.py:1-23](), [README.md:119-152]()

In summary, gym-anytrading provides a flexible and extensible framework for applying reinforcement learning to trading problems, with simplified action and observation spaces, built-in visualization, and customization options.

---

# Page: Core Architecture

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

# Page: Actions and Positions

# Actions and Positions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [gym_anytrading/envs/trading_env.py](gym_anytrading/envs/trading_env.py)

</details>



This document explains the action space and position management in the gym-anytrading environments. Understanding these components is essential for working with the trading simulation and developing reinforcement learning agents for trading tasks.

For information about how observations are constructed from market data, see [Observation Space](#2.2). For details on how rewards are calculated based on actions and positions, see [Reward Calculation](#2.3).

## Action Space Definition

The gym-anytrading environment uses a simplified action space with only two possible actions: Buy and Sell. This minimalist approach allows reinforcement learning agents to learn more efficiently.

```mermaid
classDiagram
    class Actions {
        <<enum>>
        Sell = 0
        Buy = 1
    }
    
    class TradingEnv {
        action_space: gym.spaces.Discrete(2)
        step(action)
    }
    
    Actions <-- TradingEnv : "uses"
```

Sources: [gym_anytrading/envs/trading_env.py:10-12](), [gym_anytrading/envs/trading_env.py:39]()

The action space is defined as an Enum in the `TradingEnv` class and exposed as a `gym.spaces.Discrete` space with two values:

| Action | Value | Description |
|--------|-------|-------------|
| Sell   | 0     | Instruction to sell the asset |
| Buy    | 1     | Instruction to buy the asset |

This simplification is intentional. As noted in the README:

> These actions just make things complicated with no real positive impact. In fact, they just increase the learning time and an action like **Hold** will be barely used by a well-trained agent because it doesn't want to miss a single penny.

## Position Space Definition

Positions in gym-anytrading represent the trader's current market stance. The environment uses two possible positions: Short and Long.

```mermaid
classDiagram
    class Positions {
        <<enum>>
        Short = 0
        Long = 1
        opposite()
    }
    
    class TradingEnv {
        _position: Positions
        _position_history: list
        reset()
    }
    
    Positions <-- TradingEnv : "uses"
```

Sources: [gym_anytrading/envs/trading_env.py:15-20](), [gym_anytrading/envs/trading_env.py:51-52](), [gym_anytrading/envs/trading_env.py:65-66]()

The position space is defined as an Enum with an additional helper method:

| Position | Value | Description |
|----------|-------|-------------|
| Short    | 0     | Trader has sold an asset and profits when its value decreases |
| Long     | 1     | Trader has bought an asset and profits when its value increases |

The `Positions` enum includes an `opposite()` method that returns the opposite position:

```python
def opposite(self):
    return Positions.Short if self == Positions.Long else Positions.Long
```

This method simplifies position switching during trades.

## Position Management

The environment tracks the current position in `self._position` and maintains a history of positions in `self._position_history`. These variables are initialized during the environment reset:

```mermaid
sequenceDiagram
    participant TradingEnv
    participant Positions
    
    TradingEnv->>TradingEnv: "reset()"
    TradingEnv->>Positions: "Initialize with Short"
    TradingEnv->>TradingEnv: "_position = Positions.Short"
    TradingEnv->>TradingEnv: "_position_history = window_size * [None] + [_position]"
    Note over TradingEnv: "Position history starts with None values for the initial window"
```

Sources: [gym_anytrading/envs/trading_env.py:58-70]()

Key aspects of position management:

1. The initial position is always `Positions.Short`
2. The position history starts with `window_size` number of `None` values (since no trading occurs during the initial observation window), followed by the initial position
3. The position history grows as the agent takes actions in the environment

## Trading Logic

A trade occurs when the action and current position are opposite. The trading logic is implemented in the `step` method:

```mermaid
flowchart TD
    A["step(action)"] --> B{"action == Actions.Buy.value &&\n_position == Positions.Short"}
    A --> C{"action == Actions.Sell.value &&\n_position == Positions.Long"}
    
    B -- "True" --> D["trade = True"]
    C -- "True" --> D
    B -- "False" --> E["trade = False"]
    C -- "False" --> E
    
    D --> F["_position = _position.opposite()"]
    D --> G["_last_trade_tick = _current_tick"]
    
    E --> H["No position change"]
    
    F --> I["_position_history.append(_position)"]
    G --> I
    H --> I
```

Sources: [gym_anytrading/envs/trading_env.py:80-106]()

The trading logic follows these rules:
- **Buy action + Short position**: Trade occurs → Switch to Long position
- **Sell action + Long position**: Trade occurs → Switch to Short position
- **Buy action + Long position**: No trade occurs (already in the desired position)
- **Sell action + Short position**: No trade occurs (already in the desired position)

After determining whether a trade should occur, the environment:
1. Updates the position if a trade occurs
2. Updates the last trade tick if a trade occurs
3. Appends the (possibly updated) position to the position history

## Position Visualization

The environment visualizes positions using different colors in the rendering methods:

```mermaid
sequenceDiagram
    participant TradingEnv
    participant Positions
    participant plt as "matplotlib.pyplot"
    
    TradingEnv->>TradingEnv: "render() or render_all()"
    
    loop "For each position in _position_history"
        TradingEnv->>Positions: "Check position type"
        alt "position == Positions.Short"
            TradingEnv->>plt: "Plot red dot at (tick, prices[tick])"
        else "position == Positions.Long"
            TradingEnv->>plt: "Plot green dot at (tick, prices[tick])"
        end
    end
    
    plt-->>TradingEnv: "Display the visualization"
```

Sources: [gym_anytrading/envs/trading_env.py:133-142](), [gym_anytrading/envs/trading_env.py:168-181]()

The color-coding helps in visualizing the trading behavior:
- **Red dots**: Short positions (agent expects the price to decrease)
- **Green dots**: Long positions (agent expects the price to increase)

This visualization makes it easy to analyze the trading strategy employed by the agent.

## Complete System Interactions

The following diagram illustrates the relationships between actions, positions, and the trading environment:

```mermaid
classDiagram
    class Actions {
        <<enum>>
        Sell = 0
        Buy = 1
    }
    
    class Positions {
        <<enum>>
        Short = 0
        Long = 1
        opposite()
    }
    
    class TradingEnv {
        action_space: gym.spaces.Discrete
        _position: Positions
        _position_history: list
        _last_trade_tick: int
        
        reset() : Sets initial position to Short
        step(action) : Processes action and updates position
        render() : Visualizes current position
        render_all() : Visualizes all positions
    }
    
    Actions <-- TradingEnv : "uses action to decide trading"
    Positions <-- TradingEnv : "tracks current position"
    Positions <-- TradingEnv : "uses opposite() to switch positions"
```

Sources: [gym_anytrading/envs/trading_env.py:10-20](), [gym_anytrading/envs/trading_env.py:23-57](), [gym_anytrading/envs/trading_env.py:80-106]()

## Summary

The gym-anytrading environment implements a simplified trading model:

1. **Binary Actions**: Limited to Buy (1) and Sell (0)
2. **Binary Positions**: Limited to Long (1) and Short (0)
3. **Trade Logic**: A trade occurs when action and position are opposite
4. **Visual Feedback**: Positions are color-coded in visualizations

This simplified approach creates an efficient framework for reinforcement learning in trading environments while still capturing the fundamental dynamics of trading markets.

---

# Page: Observation Space

# Observation Space

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.ipynb](README.ipynb)
- [README.md](README.md)
- [gym_anytrading/envs/trading_env.py](gym_anytrading/envs/trading_env.py)

</details>



## Purpose and Scope

This page explains the observation space mechanism in gym-anytrading, which defines what the agent observes from the environment at each time step. Understanding the observation space is crucial for developing effective trading agents, as it determines what information is available for making trading decisions.

For information about actions and positions, see [Actions and Positions](#2.1).

## Overview

In reinforcement learning, the observation space specifies the format and constraints of observations provided to the agent. In gym-anytrading, observations consist of windows of financial data features that capture the market state over a specified number of time steps.

Sources: [gym_anytrading/envs/trading_env.py:35-43]()

## Structure of the Observation Space

The observation space in gym-anytrading is defined as a `Box` space from Gymnasium, representing a multi-dimensional array of floating-point values:

```python
self.observation_space = gym.spaces.Box(
    low=-INF, high=INF, shape=self.shape, dtype=np.float32,
)
```

where:
- `low` and `high` are set to `-INF` and `INF` respectively, allowing for unbounded feature values
- `shape` is determined by `(window_size, signal_features.shape[1])`
- `dtype` is `np.float32`

This structure allows for flexibility across different trading markets and feature extraction methods while maintaining a consistent interface for RL agents.

Sources: [gym_anytrading/envs/trading_env.py:35-43](), [README.md:64-66]()

## Observation Construction

### Window-Based Approach

The observation at each time step is a window of historical data, enabling the agent to make decisions based on recent price movements and other market indicators.

```
Observation Window Structure
```
```mermaid
graph LR
    subgraph "Observation at time t"
        W1["t - window_size + 1"] --> W2["t - window_size + 2"]
        W2 --> D["..."]
        D --> Wn1["t - 1"]
        Wn1 --> Wn["t (current tick)"]
    end
```

Sources: [gym_anytrading/envs/trading_env.py:120-121](), [README.md:64-65]()

### From Raw Data to Observations

The process of constructing observations follows these steps:

```
Observation Construction Flow
```
```mermaid
flowchart TD
    A["Raw Financial Data (df)"] -->|"_process_data()"| B["Signal Features"]
    B -->|"Slicing based on current_tick and window_size"| C["Observation Window"]
    
    subgraph "Feature Extraction"
        B
    end
    
    subgraph "Observation Creation"
        C -->|"_get_observation()"| D["Final Observation"]
    end
```

Sources: [gym_anytrading/envs/trading_env.py:120-121](), [gym_anytrading/envs/trading_env.py:200-201]()

## Components and Dimensions

### Window Size

The `window_size` parameter determines how many time steps (ticks) are included in each observation. A larger window size provides more historical context but increases the input dimensionality.

### Signal Features

Signal features are the processed market data used as inputs for the agent. These are derived from the raw financial data through the `_process_data` method, which is specific to each trading environment (ForexEnv or StocksEnv).

### Observation Dimensions

The observation returned to the agent has a shape of `(window_size, num_features)` where:
- `window_size` is the number of historical time steps
- `num_features` is the number of features extracted for each time step

Sources: [gym_anytrading/envs/trading_env.py:35-36](), [README.md:64-66]()

## Technical Implementation

### The `_get_observation` Method

The actual observation is constructed by the `_get_observation` method:

```python
def _get_observation(self):
    return self.signal_features[(self._current_tick-self.window_size+1):self._current_tick+1]
```

This method returns a window of signal features starting from `(current_tick - window_size + 1)` up to and including the current tick.

Sources: [gym_anytrading/envs/trading_env.py:120-121]()

### Initialization and Reset

When initializing or resetting the environment:

1. The first valid observation occurs at `_start_tick = window_size`
2. The `_current_tick` is set to `_start_tick`
3. The first observation window includes data from index 0 to `window_size-1`

```
Environment Timeline and Observation Windows
```
```mermaid
graph LR
    subgraph "Raw Data Timeline"
        T0["0"] --> T1["1"] --> T2["..."] --> Tw["window_size-1"] --> Tw1["window_size (start_tick)"] --> Tw2["..."] --> Te["end_tick"]
    end
    
    subgraph "Initial Observation"
        O0["0"] --> O1["1"] --> O2["..."] --> Ow["window_size-1"]
    end
    
    subgraph "Next Observation"
        N1["1"] --> N2["2"] --> N3["..."] --> Nw["window_size"]
    end
    
    T0 -.-> O0
    T1 -.-> O1
    Tw -.-> Ow
    
    T1 -.-> N1
    T2 -.-> N2
    Tw1 -.-> Nw
```

Sources: [gym_anytrading/envs/trading_env.py:46-47](), [gym_anytrading/envs/trading_env.py:58-64](), [gym_anytrading/envs/trading_env.py:72]()

## Visualization of an Observation

The following diagram illustrates the structure of a single observation:

```
Observation Structure
```
```mermaid
graph TD
    subgraph "Observation [window_size × num_features]"
        subgraph "Time t-window_size+1"
            F11["Feature 1"] 
            F12["Feature 2"]
            F13["..."]
            F1n["Feature n"]
        end
        
        subgraph "Time t-window_size+2"
            F21["Feature 1"]
            F22["Feature 2"]
            F23["..."]
            F2n["Feature n"]
        end
        
        subgraph "..."
            D1["..."]
            D2["..."]
            D3["..."]
            D4["..."]
        end
        
        subgraph "Time t (current)"
            Ft1["Feature 1"]
            Ft2["Feature 2"]
            Ft3["..."]
            Ftn["Feature n"]
        end
    end
```

Sources: [gym_anytrading/envs/trading_env.py:120-121](), [gym_anytrading/envs/trading_env.py:35-36]()

## Environment-Specific Implementations

Different trading environments implement the abstract `_process_data` method to extract relevant features for their specific markets:

### ForexEnv Signal Features

In the ForexEnv, signal features typically include:
- Opening price
- Closing price
- Price movements (differences between consecutive prices)

### StocksEnv Signal Features

In the StocksEnv, signal features may include:
- Opening price
- Closing price
- Stock-specific indicators (e.g., volume, high/low prices)

Sources: [README.md:85-91]()

## Usage Example

The following code snippet demonstrates how to access the observation space properties and dimensions:

```python
env = gym.make('forex-v0')

# Print observation space information
print("Observation space shape:", env.observation_space.shape)
print("Sample observation shape:", env.reset()[0].shape)
```

## Practical Considerations

### Feature Engineering

The quality of the signal features significantly impacts the agent's performance. Custom environments can extend the base classes to include additional technical indicators or market features.

### Normalization

Since the observation space has unbounded values (`low=-INF, high=INF`), it's often beneficial to normalize the features before training an RL agent. This isn't done automatically by the environment.

### Window Size Selection

- **Smaller window sizes**: Less historical context but simpler input space
- **Larger window sizes**: More historical context but more complex input space and potentially slower training

## Summary

The observation space in gym-anytrading provides a flexible and consistent window-based view of the market that enables RL agents to learn trading strategies based on historical data. By understanding how observations are constructed and what they represent, researchers and practitioners can design more effective trading algorithms and feature extraction methods.

---

# Page: Reward Calculation

# Reward Calculation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gym_anytrading/envs/forex_env.py](gym_anytrading/envs/forex_env.py)
- [gym_anytrading/envs/stocks_env.py](gym_anytrading/envs/stocks_env.py)
- [gym_anytrading/envs/trading_env.py](gym_anytrading/envs/trading_env.py)

</details>



This page documents how rewards are calculated in the gym-anytrading environments. Rewards are a critical component of reinforcement learning trading environments as they provide the signal that guides agent learning. In gym-anytrading, reward calculation differs between environment types (forex vs. stocks) to reflect the different trading mechanics of these markets.

For information about the observation space structure, see [Observation Space](#2.2). For details about actions and positions, see [Actions and Positions](#2.1).

## Reward Calculation Framework

The reward calculation in gym-anytrading follows a defined pattern implemented in the abstract `TradingEnv` class. This class provides the framework, but delegates the actual reward calculation to concrete environment implementations.

```mermaid
flowchart TD
    A["step(action)"] --> B["_calculate_reward(action)"]
    B --> C["Update total_reward"]
    A --> D["_update_profit(action)"]
    C --> E["Return observation, reward, done, info"]
    D --> E
    
    subgraph "Abstract TradingEnv"
    A
    B
    C
    D
    E
    end
    
    F["ForexEnv._calculate_reward"] -.-> B
    G["StocksEnv._calculate_reward"] -.-> B
    
    style B stroke:#333,stroke-width:2px
```

Sources: [gym_anytrading/envs/trading_env.py:80-111]()

Key points:
- The `_calculate_reward(action)` method is declared as abstract in the base `TradingEnv` class
- Each environment type implements its own version of this method
- Rewards are calculated during each step of the environment
- The calculated reward is added to the total reward for the episode

## Reward Calculation Process

The general reward calculation process follows these steps:

```mermaid
flowchart LR
    A["Agent takes action"] --> B["Environment processes action"]
    B --> C["Check if position changed"]
    C -->|"Yes (Trade occurred)"| D["Calculate reward based on price difference"]
    C -->|"No (No trade)"| E["Return zero or baseline reward"]
    D --> F["Return calculated reward"]
    E --> F
```

Sources: [gym_anytrading/envs/forex_env.py:29-49](), [gym_anytrading/envs/stocks_env.py:28-46]()

### Key Components of Reward Calculation

1. **Trade Detection**: Both environments calculate meaningful rewards only when a trade occurs (position change)
2. **Price Difference**: Rewards are based on the difference between the current price and the price at the last trade
3. **Position Context**: The current position (Long/Short) affects how the price difference is interpreted

## ForexEnv Reward Calculation

The `ForexEnv` implements reward calculation with a focus on pip values, a standard unit in foreign exchange trading.

```mermaid
flowchart TB
    Start["_calculate_reward(action)"] --> Check{"Is this a trade?"}
    Check -->|"No"| ReturnZero["Return 0"]
    Check -->|"Yes"| GetPrices["Get current and last trade prices"]
    GetPrices --> CalcDiff["Calculate price difference"]
    CalcDiff --> CheckPos{"Check position"}
    CheckPos -->|"Short"| ShortCalc["reward = -price_diff * 10000"]
    CheckPos -->|"Long"| LongCalc["reward = price_diff * 10000"]
    ShortCalc --> Return["Return reward"]
    LongCalc --> Return
```

Sources: [gym_anytrading/envs/forex_env.py:29-49]()

Key aspects of ForexEnv reward calculation:

1. Rewards are measured in pips (multiplication by 10000 converts price difference to pips)
2. For a short position:
   - Negative price difference (price went down) = positive reward
   - Positive price difference (price went up) = negative reward
3. For a long position:
   - Positive price difference (price went up) = positive reward
   - Negative price difference (price went down) = negative reward
4. Rewards are only given when a trade occurs

## StocksEnv Reward Calculation

The `StocksEnv` implements a simpler reward calculation focused primarily on long positions.

```mermaid
flowchart TB
    Start["_calculate_reward(action)"] --> Check{"Is this a trade?"}
    Check -->|"No"| ReturnZero["Return 0"]
    Check -->|"Yes"| GetPrices["Get current and last trade prices"]
    GetPrices --> CalcDiff["Calculate price difference"]
    CalcDiff --> CheckPos{"Check position"}
    CheckPos -->|"Long"| LongCalc["reward = price_diff"]
    CheckPos -->|"Short"| ShortCalc["No explicit reward"]
    ShortCalc --> Return["Return reward"]
    LongCalc --> Return
```

Sources: [gym_anytrading/envs/stocks_env.py:28-46]()

Key aspects of StocksEnv reward calculation:

1. Rewards are based directly on price differences (no scaling factor)
2. Only long positions receive explicit rewards based on price difference
3. Short positions don't have an explicit reward calculation in the implementation
4. Like ForexEnv, rewards are only given when a trade occurs

## Reward and Profit Relationship

It's important to note that rewards differ from profit calculation in the environments:

```mermaid
flowchart LR
    A["step(action)"] --> B["_calculate_reward(action)"]
    A --> C["_update_profit(action)"]
    B --> D["Used for agent learning"]
    C --> E["Tracks trading performance"]
    
    subgraph "Learning Signal"
    B
    D
    end
    
    subgraph "Performance Metric"
    C
    E
    end
```

Sources: [gym_anytrading/envs/trading_env.py:80-111]()

Key differences:
- **Reward calculation** (`_calculate_reward`): 
  - Focused on providing a learning signal
  - Usually simpler calculation
  - May not account for trading fees

- **Profit calculation** (`_update_profit`):
  - Tracks actual trading performance
  - Incorporates trading fees
  - Accounts for position changes and inventory management
  - More complex calculation that reflects actual trading mechanics

## Trade-Based Reward Design

The reward structure is designed around trades rather than simply holding positions:

```mermaid
flowchart TD
    Start["Step begins"] --> ActionCheck{"Does action\nchange position?"}
    ActionCheck -->|"Yes"| Trade["Trade occurs"]
    ActionCheck -->|"No"| NoTrade["No trade"]
    
    Trade --> PriceDiff["Calculate price difference\nsince last trade"]
    PriceDiff --> PositionCheck{"Current position?"}
    
    PositionCheck -->|"Long"| LongReward["Calculate reward\nbased on long position"]
    PositionCheck -->|"Short"| ShortReward["Calculate reward\nbased on short position"]
    
    NoTrade --> ZeroReward["No reward\n(or baseline reward)"]
    
    LongReward --> Return["Return reward value"]
    ShortReward --> Return
    ZeroReward --> Return
```

Sources: [gym_anytrading/envs/forex_env.py:29-49](), [gym_anytrading/envs/stocks_env.py:28-46]()

This trade-based design has important implications:
1. Agents are incentivized to trade when profitable, not just hold positions
2. The reward signal is sparse - only received when trades occur
3. The exact mechanics differ between environment types

## Comparison of Reward Calculations

The following table summarizes the key differences in reward calculation between environments:

| Aspect | ForexEnv | StocksEnv |
|--------|----------|-----------|
| Reward Unit | Pips (price diff × 10000) | Direct price difference |
| Long Position | price_diff × 10000 | price_diff |
| Short Position | -price_diff × 10000 | Not explicitly rewarded |
| Trade Fee | 0.0003 (used in profit calculation) | bid: 0.01, ask: 0.005 (used in profit calculation) |
| When Rewarded | Only on trade | Only on trade |

Sources: [gym_anytrading/envs/forex_env.py:29-49](), [gym_anytrading/envs/stocks_env.py:28-46]()

## Implementation Details

### ForexEnv

In the `ForexEnv`, reward calculation is implemented as:

```
def _calculate_reward(self, action):
    step_reward = 0  # pip
    
    trade = False
    if (
        (action == Actions.Buy.value and self._position == Positions.Short) or
        (action == Actions.Sell.value and self._position == Positions.Long)
    ):
        trade = True
    
    if trade:
        current_price = self.prices[self._current_tick]
        last_trade_price = self.prices[self._last_trade_tick]
        price_diff = current_price - last_trade_price
        
        if self._position == Positions.Short:
            step_reward += -price_diff * 10000
        elif self._position == Positions.Long:
            step_reward += price_diff * 10000
    
    return step_reward
```

Sources: [gym_anytrading/envs/forex_env.py:29-49]()

### StocksEnv

In the `StocksEnv`, reward calculation is implemented as:

```
def _calculate_reward(self, action):
    step_reward = 0
    
    trade = False
    if (
        (action == Actions.Buy.value and self._position == Positions.Short) or
        (action == Actions.Sell.value and self._position == Positions.Long)
    ):
        trade = True
    
    if trade:
        current_price = self.prices[self._current_tick]
        last_trade_price = self.prices[self._last_trade_tick]
        price_diff = current_price - last_trade_price
        
        if self._position == Positions.Long:
            step_reward += price_diff
    
    return step_reward
```

Sources: [gym_anytrading/envs/stocks_env.py:28-46]()

## Conclusion

The reward calculation mechanism in gym-anytrading:

1. Is designed around trade events rather than continuous position valuation
2. Varies by environment type to reflect different market mechanics
3. Is separate from profit calculation, which incorporates trading fees and inventory management
4. Creates a sparse reward signal that incentivizes agents to make profitable trades

When creating custom trading environments by extending the `TradingEnv` class, you would need to implement your own `_calculate_reward` method that fits your specific trading scenario. For more information on creating custom environments, see [Creating Custom Environments](#8).

---

# Page: Market Environments

# Market Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.ipynb](README.ipynb)
- [README.md](README.md)
- [gym_anytrading/__init__.py](gym_anytrading/__init__.py)

</details>



This document provides an overview of the specific market environments available in the gym-anytrading package. These environments simulate different financial markets for reinforcement learning-based trading algorithms. For information about the core architecture of trading environments, see [Core Architecture](#2).

## Overview

The gym-anytrading package provides specialized market environments that implement the abstract TradingEnv class for specific financial markets. Currently, two market environments are available:

1. **ForexEnv**: Simulates trading in the foreign exchange (Forex) market
2. **StocksEnv**: Simulates trading in the stock market

These environments have specific implementations for handling the unique characteristics of their respective markets, including different fee structures, price data processing, and profit calculation methods.

Sources: [README.md:93-113]()

## Environment Registration

The market environments are registered in the Gymnasium registry system, making them accessible through the standard `gym.make()` interface:

```mermaid
graph TD
    subgraph "Environment Registration"
        Register["Register Environments"]
        ForexReg["forex-v0"]
        StocksReg["stocks-v0"]
        
        Register --> ForexReg
        Register --> StocksReg
        
        ForexReg --> ForexEnv["ForexEnv class"]
        StocksReg --> StocksEnv["StocksEnv class"]
        
        ForexReg --> ForexData["FOREX_EURUSD_1H_ASK dataset"]
        StocksReg --> StocksData["STOCKS_GOOGL dataset"]
    end
```

The environment registration provides default configuration for each environment:

```python
# ForexEnv registration
register(
    id='forex-v0',
    entry_point='gym_anytrading.envs:ForexEnv',
    kwargs={
        'df': deepcopy(datasets.FOREX_EURUSD_1H_ASK),
        'window_size': 24,
        'frame_bound': (24, len(datasets.FOREX_EURUSD_1H_ASK))
    }
)

# StocksEnv registration
register(
    id='stocks-v0',
    entry_point='gym_anytrading.envs:StocksEnv',
    kwargs={
        'df': deepcopy(datasets.STOCKS_GOOGL),
        'window_size': 30,
        'frame_bound': (30, len(datasets.STOCKS_GOOGL))
    }
)
```

This registration enables users to create instances of these environments with default settings using `gym.make('forex-v0')` or `gym.make('stocks-v0')`.

Sources: [gym_anytrading/__init__.py:1-25]()

## Market Environment Architecture

The market environments follow an inheritance hierarchy, with specialized environments inheriting from a base abstract class:

```mermaid
classDiagram
    class "gym.Env" {
        +reset()
        +step(action)
        +render()
        +close()
    }
    
    class "TradingEnv" {
        <<abstract>>
        +Actions: Enum
        +Positions: Enum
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
        +max_possible_profit()*
    }
    
    class "ForexEnv" {
        +frame_bound: tuple
        +unit_side: str
        +trade_fee: float
        +_process_data()
        +_calculate_reward(action)
        +_update_profit(action)
        +max_possible_profit()
    }
    
    class "StocksEnv" {
        +frame_bound: tuple
        +trade_fee_bid_percent: float
        +trade_fee_ask_percent: float
        +_process_data()
        +_calculate_reward(action)
        +_update_profit(action)
        +max_possible_profit()
    }
    
    "gym.Env" <|-- "TradingEnv"
    "TradingEnv" <|-- "ForexEnv"
    "TradingEnv" <|-- "StocksEnv"
```

Each specialized environment implements the abstract methods from TradingEnv according to the characteristics of its specific market.

Sources: [README.md:47-113]()

## ForexEnv: Forex Trading Environment

ForexEnv simulates trading in the foreign exchange (Forex) market, where currencies are traded in pairs (e.g., EUR/USD).

### Key Properties

| Property | Type | Description |
|----------|------|-------------|
| `frame_bound` | tuple | Specifies the start and end indices of the DataFrame to use |
| `unit_side` | str | Specifies which side of the currency pair to use as the unit ('left' or 'right') |
| `trade_fee` | float | Constant fee subtracted from prices on every trade |

### Key Implementation Details

1. **Data Processing**: 
   - Processes the input DataFrame to extract prices and signal features
   - By default, uses the 'Close' price as the main price and ['Open', 'High', 'Low', 'Close'] as signal features

2. **Reward Calculation**:
   - Based on price movements and position changes
   - Takes into account the trade fees

3. **Profit Calculation**:
   - Updates the profit based on price changes, positions, and fees
   - Profit is calculated differently based on the `unit_side` parameter

### Example Usage

```python
import gymnasium as gym
import gym_anytrading
from gym_anytrading.datasets import FOREX_EURUSD_1H_ASK

# Create default forex environment
env = gym.make('forex-v0')

# Create custom forex environment
custom_env = gym.make(
    'forex-v0',
    df=FOREX_EURUSD_1H_ASK,
    window_size=10,
    frame_bound=(10, 300),
    unit_side='right'
)
```

In this environment, you start with 1 unit of the base currency (determined by `unit_side`), and your goal is to maximize your profit by making buy/sell decisions.

Sources: [README.md:93-101]()

## StocksEnv: Stock Trading Environment

StocksEnv simulates trading in the stock market, where shares of companies are bought and sold.

### Key Properties

| Property | Type | Description |
|----------|------|-------------|
| `frame_bound` | tuple | Specifies the start and end indices of the DataFrame to use |
| `trade_fee_bid_percent` | float | Fee percentage for selling shares (e.g., 0.01 = 1% fee) |
| `trade_fee_ask_percent` | float | Fee percentage for buying shares (e.g., 0.005 = 0.5% fee) |

### Key Implementation Details

1. **Data Processing**: 
   - Similar to ForexEnv, processes the input DataFrame to extract prices and signal features
   - By default, uses the 'Close' price as the main price and ['Open', 'High', 'Low', 'Close'] as signal features

2. **Fee Structure**:
   - Uses percentage-based fees for both buying (ask) and selling (bid) operations
   - Fees are calculated as a percentage of the transaction value

3. **Reward and Profit Calculation**:
   - Similar approach to ForexEnv but adapted for stock market dynamics
   - Takes into account the percentage-based fees

### Example Usage

```python
import gymnasium as gym
import gym_anytrading
from gym_anytrading.datasets import STOCKS_GOOGL

# Create default stocks environment
env = gym.make('stocks-v0')

# Create custom stocks environment
custom_env = gym.make(
    'stocks-v0',
    df=STOCKS_GOOGL,
    window_size=10,
    frame_bound=(10, 300)
)
```

In this environment, you start with an initial investment of 1.0 (which can be thought of as $1 or 100%), and your goal is to maximize your return through buying and selling shares.

Sources: [README.md:104-113]()

## Trading Workflow

The following diagram illustrates the workflow of a trading episode in either environment:

```mermaid
sequenceDiagram
    participant "Agent" as Agent
    participant "Environment" as Env
    participant "Data" as Data
    
    Agent->>Env: Create environment (forex-v0/stocks-v0)
    Env->>Data: Load financial data
    Env->>Env: Process data (_process_data)
    Agent->>Env: reset()
    Env->>Agent: Initial observation
    
    loop until episode ends
        Agent->>Agent: Decide action (Buy/Sell)
        Agent->>Env: step(action)
        Env->>Env: Calculate reward (_calculate_reward)
        Env->>Env: Update profit (_update_profit)
        Env->>Env: Update position
        Env->>Agent: observation, reward, done, info
        
        opt rendering
            Agent->>Env: render()
            Env->>Agent: Display current state
        end
    end
    
    Agent->>Env: render_all()
    Env->>Agent: Display complete trading history
```

This workflow is common to both ForexEnv and StocksEnv, with the specific implementations of data processing, reward calculation, and profit updating differing between the two environments.

Sources: [README.md:51-104]()

## Environment Customization

Both market environments can be customized and extended to suit specific needs:

### Method 1: Override `_process_data`

```python
def my_process_data(env):
    start = env.frame_bound[0] - env.window_size
    end = env.frame_bound[1]
    prices = env.df.loc[:, 'Low'].to_numpy()[start:end]
    signal_features = env.df.loc[:, ['Close', 'Open', 'High', 'Low']].to_numpy()[start:end]
    return prices, signal_features

class MyForexEnv(ForexEnv):
    _process_data = my_process_data

env = MyForexEnv(df=FOREX_EURUSD_1H_ASK, window_size=12, frame_bound=(12, len(FOREX_EURUSD_1H_ASK)))
```

### Method 2: Process Data Externally

```python
def my_process_data(df, window_size, frame_bound):
    start = frame_bound[0] - window_size
    end = frame_bound[1]
    prices = df.loc[:, 'Low'].to_numpy()[start:end]
    signal_features = df.loc[:, ['Close', 'Open', 'High', 'Low']].to_numpy()[start:end]
    return prices, signal_features

class MyStocksEnv(StocksEnv):
    def __init__(self, prices, signal_features, **kwargs):
        self._prices = prices
        self._signal_features = signal_features
        super().__init__(**kwargs)

    def _process_data(self):
        return self._prices, self._signal_features

prices, signal_features = my_process_data(df=STOCKS_GOOGL, window_size=30, frame_bound=(30, len(STOCKS_GOOGL)))
env = MyStocksEnv(prices, signal_features, df=STOCKS_GOOGL, window_size=30, frame_bound=(30, len(STOCKS_GOOGL)))
```

These customization options allow users to tailor the environments to their specific needs, such as using different features or implementing alternative data processing strategies.

Sources: [README.md:259-307]()

## Environment Information

When creating an environment, you can access various pieces of information about its state and structure:

```python
env = gym.make('forex-v0')
custom_env = gym.make('forex-v0', df=FOREX_EURUSD_1H_ASK, window_size=10, frame_bound=(10, 300))

print("env information:")
print("> shape:", env.unwrapped.shape)  # Shape of a single observation
print("> df.shape:", env.unwrapped.df.shape)  # Shape of the full DataFrame
print("> prices.shape:", env.unwrapped.prices.shape)  # Shape of the price array
print("> signal_features.shape:", env.unwrapped.signal_features.shape)  # Shape of the features array
print("> max_possible_profit:", env.unwrapped.max_possible_profit())  # Maximum possible profit
```

This information can be useful for understanding the structure of the environment and the potential for profit in the given dataset.

Sources: [README.md:157-190]()

## Summary

The market environments in gym-anytrading provide specialized implementations for simulating trading in different financial markets. Each environment has its own characteristics:

1. **ForexEnv**:
   - Simulates currency pair trading
   - Uses a constant fee structure
   - Offers the option to choose which side of the currency pair to use as the unit

2. **StocksEnv**:
   - Simulates stock trading
   - Uses percentage-based fees for buying and selling
   - Separate fee rates for bid (sell) and ask (buy) operations

Both environments implement the abstract methods defined in TradingEnv and provide a common interface for reinforcement learning algorithms to interact with them. They can be customized and extended to suit specific needs, such as using different features or implementing alternative data processing strategies.

Sources: [README.md:47-113]()

---

# Page: Forex Environment

# Forex Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gym_anytrading/datasets/data/FOREX_EURUSD_1H_ASK.csv](gym_anytrading/datasets/data/FOREX_EURUSD_1H_ASK.csv)
- [gym_anytrading/envs/forex_env.py](gym_anytrading/envs/forex_env.py)

</details>



This page documents the Forex Environment (`ForexEnv`) in gym-anytrading, which provides a simulation environment for foreign exchange market trading. This environment is specifically designed for reinforcement learning agents to practice forex trading strategies without real-world financial risk.

For information about the base trading environment architecture, see [Core Architecture](#2). For details on the stock market environment, see [Stocks Environment](#3.2).

## Overview

The Forex Environment simulates trading in foreign exchange markets, where currencies are traded in pairs (e.g., EUR/USD). The environment implements specific forex trading dynamics, including:

- Pricing in currency pairs
- Profit calculation in either the base or quote currency
- Reward calculation in pips (price interest points)
- Trading fees specific to forex markets

```mermaid
classDiagram
    TradingEnv <|-- ForexEnv
    
    class TradingEnv {
        <<abstract>>
        +df: DataFrame
        +window_size: int
        +prices: array
        +signal_features: array
        +_position: Positions
        +_total_profit: float
        +reset()
        +step(action)
        +render()
    }
    
    class ForexEnv {
        +frame_bound: tuple
        +unit_side: str
        +trade_fee: float
        +_process_data()
        +_calculate_reward(action)
        +_update_profit(action)
        +max_possible_profit()
    }
```

Sources: [gym_anytrading/envs/forex_env.py:6-16]()

## Initialization Parameters

The Forex Environment takes several parameters during initialization:

| Parameter    | Type         | Description                                                 | Default   |
|--------------|--------------|-------------------------------------------------------------|-----------|
| df           | DataFrame    | Pandas DataFrame containing OHLCV (Open, High, Low, Close, Volume) data | Required  |
| window_size  | int          | Number of past observations to include in each state        | Required  |
| frame_bound  | tuple(int, int) | Start and end indices for the time series data           | Required  |
| unit_side    | str          | Determines profit denomination ('left' or 'right' currency) | 'left'    |
| render_mode  | str          | Mode for visualization of the environment                   | None      |

The environment also sets a trade fee of 0.0003 units, which represents the typical spread in forex trading.

Sources: [gym_anytrading/envs/forex_env.py:8-16]()

## Data Processing

The Forex Environment processes input data to create the price array and signal features:

```mermaid
flowchart TD
    A["DataFrame (df)"] --> B["Extract Close prices"]
    B --> C["Slice prices using frame_bound and window_size"]
    C --> D["Calculate price differences (diff)"]
    C --> E["prices array (float32)"]
    D --> F["Stack prices and diffs"]
    F --> G["signal_features array (float32)"]
```

The `_process_data` method:
1. Extracts 'Close' prices from the input DataFrame
2. Validates and slices the data using the frame bounds
3. Calculates price differences (first difference is 0)
4. Creates the signal features by combining prices and differences

Sources: [gym_anytrading/envs/forex_env.py:18-27]()

## Reward Calculation

The Forex Environment calculates rewards in pips (0.0001 units in forex), reflecting the standard measurement unit in forex trading.

```mermaid
flowchart TD
    A["_calculate_reward(action)"] --> B{"Is it a trade?"}
    B -->|"Yes"| C["Get current price and last trade price"]
    C --> D["Calculate price difference"]
    D --> E{"Position?"}
    E -->|"Short"| F["reward = -price_diff * 10000"]
    E -->|"Long"| G["reward = price_diff * 10000"]
    B -->|"No"| H["reward = 0"]
```

Key points about reward calculation:
- A trade occurs when the agent changes position (buy while short or sell while long)
- For a short position, the reward equals the negative price difference multiplied by 10000
- For a long position, the reward equals the positive price difference multiplied by 10000
- Multiplication by 10000 converts the price difference to pips

Sources: [gym_anytrading/envs/forex_env.py:29-49]()

## Profit Update Mechanism

The profit update mechanism in the Forex Environment depends on the `unit_side` parameter, which determines whether profits are calculated in the base currency ('left') or quote currency ('right').

```mermaid
flowchart TD
    A["_update_profit(action)"] --> B{"Is it a trade or done?"}
    B -->|"No"| C["Return"]
    B -->|"Yes"| D["Get current price and last trade price"]
    D --> E{"unit_side?"}
    E -->|"left"| F{"Position?"}
    F -->|"Short"| G["quantity = profit * (last_price - fee)
                     profit = quantity / current_price"]
    E -->|"right"| H{"Position?"}
    H -->|"Long"| I["quantity = profit / last_price
                    profit = quantity * (current_price - fee)"]
```

The unit side affects how profits are calculated:
- With `unit_side='left'`, profits are denominated in the base currency
- With `unit_side='right'`, profits are denominated in the quote currency

This reflects the reality of forex trading, where profit can be measured in either currency of the pair.

Sources: [gym_anytrading/envs/forex_env.py:51-71]()

## Maximum Possible Profit

The `max_possible_profit` method calculates the theoretical maximum profit achievable with perfect market timing. This is useful for evaluating the performance of trading algorithms.

```mermaid
flowchart TD
    A["max_possible_profit()"] --> B["Initialize variables"]
    B --> C["Loop through ticks"]
    C --> D{"Price trend?"}
    D -->|"Decreasing"| E["Find minimum price point"]
    E --> F["Take Short position"]
    D -->|"Increasing"| G["Find maximum price point"]
    G --> H["Take Long position"]
    F --> I{"unit_side?"}
    H --> I
    I -->|"left"| J{"Position?"}
    J -->|"Short"| K["Calculate profit for short position"]
    I -->|"right"| L{"Position?"}
    L -->|"Long"| M["Calculate profit for long position"]
    K --> N["Continue to next price trend"]
    M --> N
    N --> C
    C -->|"All ticks processed"| O["Return final profit"]
```

This method:
1. Follows price trends to make perfect trading decisions
2. Takes a short position when prices are decreasing
3. Takes a long position when prices are increasing
4. Calculates profit based on the unit side and position
5. Returns the final profit after traversing all price points

Sources: [gym_anytrading/envs/forex_env.py:73-106]()

## Unit Side Comparison

The unit side parameter significantly impacts how profits are calculated. Here's a comparison:

| Aspect | Left Unit Side | Right Unit Side |
|--------|---------------|----------------|
| Profit Denomination | Base currency (first in pair) | Quote currency (second in pair) |
| Short Position Profit | Calculated | Not calculated (implicit) |
| Long Position Profit | Not calculated (implicit) | Calculated |
| Example | In EUR/USD, profit in EUR | In EUR/USD, profit in USD |

```mermaid
graph TD
    subgraph "Currency Pair EUR/USD"
        A["EUR (Base/Left Currency)"] ---|"Exchange Rate"| B["USD (Quote/Right Currency)"]
    end
    
    subgraph "Unit Side = 'left'"
        C["Profit calculated in EUR"]
        D["Short position profit explicit"]
        E["Long position profit implicit"]
    end
    
    subgraph "Unit Side = 'right'"
        F["Profit calculated in USD"]
        G["Long position profit explicit"]
        H["Short position profit implicit"]
    end
    
    A --- C
    B --- F
```

Sources: [gym_anytrading/envs/forex_env.py:63-71](), [gym_anytrading/envs/forex_env.py:94-102]()

## Example Usage

To create and use a Forex Environment:

```python
import gym
import gym_anytrading
import pandas as pd

# Load data
df = pd.read_csv('forex_data.csv')

# Create environment
env = gym.make('forex-v0', 
               df=df,
               window_size=10,
               frame_bound=(10, 300),
               unit_side='left')

# Reset environment
observation = env.reset()

# Trading loop
for _ in range(100):
    action = env.action_space.sample()  # Replace with your agent's action
    observation, reward, done, info = env.step(action)
    
    if done:
        print("info:", info)
        break
        
# Visualize trading
env.render_all()
```

Sources: [gym_anytrading/envs/forex_env.py:6-16]()

## Conclusion

The Forex Environment provides a realistic simulation of forex trading with features specific to the foreign exchange market. It calculates rewards in pips and allows profits to be denominated in either the base or quote currency. The environment is designed to be used with reinforcement learning algorithms to develop and test trading strategies.

---

# Page: Stocks Environment

# Stocks Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gym_anytrading/datasets/data/STOCKS_GOOGL.csv](gym_anytrading/datasets/data/STOCKS_GOOGL.csv)
- [gym_anytrading/envs/stocks_env.py](gym_anytrading/envs/stocks_env.py)

</details>



## Overview

The StocksEnv is a specialized trading environment that simulates stock market trading within the gym-anytrading framework. This environment extends the abstract TradingEnv class to provide specific implementation details relevant to stock trading, including appropriate data processing, reward calculation, and profit tracking mechanisms. For information about the forex trading environment, see [Forex Environment](#3.1).

Sources: [gym_anytrading/envs/stocks_env.py:6-90]()

## Class Structure

StocksEnv inherits from the TradingEnv abstract class and implements the required abstract methods for stock trading simulation.

```mermaid
classDiagram
    TradingEnv <|-- StocksEnv
    
    class TradingEnv {
        <<abstract>>
        +reset()
        +step(action)
        +render()
        +_process_data()*
        +_calculate_reward(action)*
        +_update_profit(action)*
    }
    
    class StocksEnv {
        +frame_bound: tuple
        +trade_fee_bid_percent: float
        +trade_fee_ask_percent: float
        +_process_data()
        +_calculate_reward(action)
        +_update_profit(action)
        +max_possible_profit()
    }
```

Sources: [gym_anytrading/envs/stocks_env.py:6-16]()

## Initialization Parameters

The StocksEnv constructor takes the following parameters:

| Parameter | Type | Description |
|-----------|------|-------------|
| df | DataFrame | Pandas DataFrame containing stock price data with at least a 'Close' column |
| window_size | int | Number of time steps to include in each observation |
| frame_bound | tuple | (start, end) tuple defining the subset of data to use |
| render_mode | str | Optional parameter controlling visualization mode |

Additionally, the class initializes the following trading fee attributes:
- `trade_fee_bid_percent`: 0.01 (1%) - fee for selling stocks
- `trade_fee_ask_percent`: 0.005 (0.5%) - fee for buying stocks

Sources: [gym_anytrading/envs/stocks_env.py:8-15]()

## Data Processing

The StocksEnv implements the abstract `_process_data` method to prepare the stock data for use in the environment:

```mermaid
flowchart TD
    A["DataFrame with 'Close' column"] --> B["Extract close prices"]
    B --> C["Validate frame bounds"]
    C --> D["Slice price data by frame_bound"]
    D --> E["Calculate price differences"]
    E --> F["Combine prices and differences\nas signal_features"]
    F --> G["Return prices and signal_features"]
```

Key steps in the data processing:
1. Extract 'Close' prices from the DataFrame
2. Validate that the frame_bound indices are valid
3. Slice the price data based on the frame_bound and window_size
4. Calculate the difference between consecutive prices
5. Create signal features by stacking prices and their differences
6. Return both prices and signal features as NumPy arrays

Sources: [gym_anytrading/envs/stocks_env.py:17-26]()

## Reward Calculation

The reward calculation in StocksEnv is based on price differences when positions are closed:

```mermaid
flowchart TD
    A["_calculate_reward(action)"] --> B{"Is this a trade?"}
    B -->|"No"| C["Return 0 reward"]
    B -->|"Yes"| D{"Position == Long?"}
    D -->|"Yes"| E["Calculate price difference\nbetween current and last trade"]
    E --> F["Return price difference as reward"]
    D -->|"No"| C
```

A trade occurs when:
- Action is Buy and position is Short, or
- Action is Sell and position is Long

For long positions, the reward is the difference between the current price and the price at the last trade. This rewards the agent for selling at a higher price than it bought.

Sources: [gym_anytrading/envs/stocks_env.py:28-46]()

## Profit Update Mechanism

The StocksEnv implements a profit updating mechanism that accounts for trading fees:

```mermaid
flowchart TD
    A["_update_profit(action)"] --> B{"Is this a trade or episode end?"}
    B -->|"No"| C["Return without\nupdating profit"]
    B -->|"Yes"| D{"Position == Long?"}
    D -->|"Yes"| E["Calculate shares owned\nafter asking fee"]
    E --> F["Calculate new total profit\nafter bidding fee"]
    D -->|"No"| C
```

For long positions, the profit calculation:
1. Calculates the number of shares that could be purchased with the current profit after applying the asking fee
2. Updates the total profit based on the current price of those shares after applying the bidding fee

Sources: [gym_anytrading/envs/stocks_env.py:48-62]()

## Maximum Possible Profit Calculation

The `max_possible_profit` method calculates the theoretical maximum profit achievable if perfect trading decisions were made:

```mermaid
flowchart TD
    A["max_possible_profit()"] --> B["Initialize profit = 1.0"]
    B --> C["Loop through price data"]
    C --> D{"Price decreasing?"}
    D -->|"Yes"| E["Skip until price starts\nincreasing (Short position)"]
    D -->|"No"| F["Skip until price starts\ndecreasing (Long position)"]
    F --> G{"Was position Long?"}
    G -->|"Yes"| H["Calculate profit from\nperfect trade"]
    H --> C
    E --> C
    G -->|"No"| C
    C --> I["Return final profit"]
```

This method simulates a perfect trading strategy that:
1. Goes long when prices are about to increase
2. Goes short when prices are about to decrease
3. Calculates the profit from perfect long positions

Sources: [gym_anytrading/envs/stocks_env.py:64-89]()

## Trading Session Workflow

The following diagram illustrates the workflow of a complete trading session using StocksEnv:

```mermaid
sequenceDiagram
    participant Agent
    participant StocksEnv
    
    Agent->>StocksEnv: Create environment with stock data
    StocksEnv->>StocksEnv: _process_data()
    Agent->>StocksEnv: reset()
    StocksEnv->>Agent: Initial observation
    
    loop Until episode ends
        Agent->>Agent: Decide action (Buy/Sell)
        Agent->>StocksEnv: step(action)
        StocksEnv->>StocksEnv: Update position
        StocksEnv->>StocksEnv: _calculate_reward(action)
        StocksEnv->>StocksEnv: _update_profit(action)
        StocksEnv->>Agent: observation, reward, done, info
        
        opt Visualization
            Agent->>StocksEnv: render()
            StocksEnv->>Agent: Display current state
        end
    end
```

Sources: [gym_anytrading/envs/stocks_env.py:6-90]()

## Example Usage

To create and use a StocksEnv instance:

```python
import gym
import gym_anytrading
import pandas as pd

# Load your stock data
df = pd.read_csv('path/to/stock_data.csv')

# Create the environment
env = gym.make('stocks-v0', 
               df=df, 
               window_size=10, 
               frame_bound=(10, 100))

# Reset the environment
observation = env.reset()

# Run a trading session
done = False
while not done:
    action = env.action_space.sample()  # Replace with your agent's action
    observation, reward, done, info = env.step(action)
    
    # Optionally render the current state
    env.render()

# Render the entire trading session
env.render_all()
```

Note: In newer versions of Gymnasium, the `step` method returns an additional `truncated` parameter.

## Technical Considerations

1. **Data Requirements**: The provided DataFrame must contain at least a 'Close' column with stock prices.

2. **Frame Bounds**: The `frame_bound` parameter defines the subset of data to use, allowing you to focus on specific time periods. The first value should be greater than or equal to `window_size`.

3. **Trading Fees**: The environment simulates realistic trading by incorporating fees for both buying and selling. These can be adjusted by modifying the `trade_fee_bid_percent` and `trade_fee_ask_percent` attributes.

4. **Position Management**: The environment internally tracks the current position (Long or Short) and handles position changes based on the actions taken.

5. **Signal Features**: By default, the environment uses close prices and their differences as features, but this can be extended by subclassing and overriding the `_process_data` method.

Sources: [gym_anytrading/envs/stocks_env.py:6-90]()

---

# Page: Data Management

# Data Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gym_anytrading/datasets/__init__.py](gym_anytrading/datasets/__init__.py)
- [gym_anytrading/datasets/utils.py](gym_anytrading/datasets/utils.py)
- [gym_anytrading/envs/trading_env.py](gym_anytrading/envs/trading_env.py)

</details>



## Purpose and Scope

This document details how data is managed, loaded, processed, and utilized within the gym-anytrading framework. Data management is a critical component of the trading environment system as it provides the financial time series data that drives the simulation of trading environments. For information about specific market environments that use this data, see [Market Environments](#3).

## Data Flow Overview

The data management system in gym-anytrading follows a straightforward pipeline from source data to environment usage:

```mermaid
flowchart TD
    subgraph "Data Sources"
        A["Included Datasets (.csv files)"] 
        B["Custom External Data"]
    end
    
    subgraph "Data Loading"
        C["load_dataset() function"]
        D["pandas DataFrame"]
    end
    
    subgraph "Environment Processing"
        E["_process_data()"]
        F["prices array"]
        G["signal_features array"]
    end
    
    subgraph "Environment Usage"
        H["Observations"]
        I["Reward Calculation"]
        J["Profit Tracking"]
        K["Visualization"]
    end
    
    A --> C
    B --> D
    C --> D
    D --> E
    E --> F
    E --> G
    F --> I
    F --> J
    F --> K
    G --> H
```

Sources: [gym_anytrading/datasets/utils.py:5-9](), [gym_anytrading/envs/trading_env.py:200-201]()

## Data Sources

### Included Datasets

The library includes pre-packaged datasets for both forex and stock markets:

| Dataset | Description | Index Column | File |
|---------|-------------|--------------|------|
| FOREX_EURUSD_1H_ASK | EUR/USD forex data with 1-hour intervals (Ask prices) | 'Time' | FOREX_EURUSD_1H_ASK.csv |
| STOCKS_GOOGL | Google (GOOGL) stock price data | 'Date' | STOCKS_GOOGL.csv |

These datasets are automatically loaded and exposed as constants in the `gym_anytrading.datasets` module.

```mermaid
classDiagram
    class "gym_anytrading.datasets" {
        +FOREX_EURUSD_1H_ASK: DataFrame
        +STOCKS_GOOGL: DataFrame
    }
    
    class "load_dataset()" {
        +name: str
        +index_name: str
        -returns: DataFrame
    }
    
    "gym_anytrading.datasets" --> "load_dataset()"
```

Sources: [gym_anytrading/datasets/__init__.py:1-8]()

### Custom Data

Users can provide their own financial data in the form of a pandas DataFrame. The DataFrame must contain the necessary price information and any additional features required for trading signals.

## Data Loading

Data is loaded using the `load_dataset` utility function from the `utils` module:

```mermaid
flowchart LR
    A["load_dataset(name, index_name)"] --> B["Find CSV file path"]
    B --> C["Read CSV with pandas"]
    C --> D["Parse dates"]
    D --> E["Set index column"]
    E --> F["Return DataFrame"]
```

The function accepts two parameters:
- `name`: The name of the dataset file (without .csv extension)
- `index_name`: The column to use as the DataFrame index (typically 'Time' for forex or 'Date' for stocks)

Sources: [gym_anytrading/datasets/utils.py:5-9]()

## Data Processing in Environment

### Data Initialization

When a trading environment is created, it takes a DataFrame as input and immediately processes it to extract price data and signal features:

```mermaid
flowchart TD
    A["TradingEnv.__init__(df, window_size, ...)"] --> B["Store df and window_size"]
    B --> C["Call self._process_data()"]
    C --> D["Extract prices array"]
    C --> E["Extract signal_features array"]
    D --> F["Used for reward calculation\nand visualization"]
    E --> G["Used for observation space"]
```

Sources: [gym_anytrading/envs/trading_env.py:27-43]()

### The `_process_data()` Method

The `_process_data()` method is an abstract method in the `TradingEnv` class that must be implemented by concrete environment subclasses:

```mermaid
classDiagram
    class "TradingEnv" {
        +df: DataFrame
        +window_size: int
        +prices: array
        +signal_features: array
        +_process_data()* abstract
    }
    
    class "ForexEnv" {
        +_process_data() implementation
    }
    
    class "StocksEnv" {
        +_process_data() implementation
    }
    
    TradingEnv <|-- ForexEnv
    TradingEnv <|-- StocksEnv
```

This method:
- Takes no parameters (uses `self.df` from the environment)
- Transforms the raw DataFrame into useful data structures
- Returns a tuple of `(prices, signal_features)`

Sources: [gym_anytrading/envs/trading_env.py:200-201]()

## Data Usage in Environment

### Observations

The environment uses a sliding window approach to provide observations:

```mermaid
flowchart LR
    A["signal_features array"] --> B["_get_observation() method"]
    B --> C["Extract window of size window_size\nending at current_tick"]
    C --> D["Return observation for agent"]
```

Each observation is a window of the signal features array, with the window size determined by the `window_size` parameter.

Sources: [gym_anytrading/envs/trading_env.py:120-121]()

### Reward and Profit Calculation

The environment uses the price data to calculate rewards and update profit based on the agent's actions:

```mermaid
flowchart TD
    A["Agent action"] --> B["step(action)"]
    B --> C["_calculate_reward(action)"]
    B --> D["_update_profit(action)"]
    C --> E["Update total_reward"]
    D --> F["Update total_profit"]
    E --> G["Return to agent"]
    F --> H["Store in info dictionary"]
```

The specific implementations of `_calculate_reward()` and `_update_profit()` vary by environment type.

Sources: [gym_anytrading/envs/trading_env.py:80-111](), [gym_anytrading/envs/trading_env.py:203-207]()

### Visualization

The price data is also used for visualization through the `render()` and `render_all()` methods:

```mermaid
flowchart TD
    A["prices array"] --> B["render() / render_all()"]
    B --> C["Plot price chart"]
    B --> D["Mark positions (Short/Long)"]
    B --> E["Show total reward and profit"]
```

The visualization shows the price chart with colored markers indicating the agent's positions at different time points.

Sources: [gym_anytrading/envs/trading_env.py:133-189]()

## Using External Data

To use custom data with gym-anytrading:

1. Prepare a pandas DataFrame with the necessary price and feature columns
2. Pass this DataFrame to the environment constructor
3. Ensure that the environment's `_process_data()` method can correctly extract prices and signal features from your data format

For more details on included datasets, see [Included Datasets](#4.1).

---

# Page: Included Datasets

# Included Datasets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gym_anytrading/datasets/__init__.py](gym_anytrading/datasets/__init__.py)
- [gym_anytrading/datasets/data/FOREX_EURUSD_1H_ASK.csv](gym_anytrading/datasets/data/FOREX_EURUSD_1H_ASK.csv)
- [gym_anytrading/datasets/data/STOCKS_GOOGL.csv](gym_anytrading/datasets/data/STOCKS_GOOGL.csv)

</details>



This document provides a detailed overview of the datasets included in the gym-anytrading library. These datasets serve as default financial data for training and testing trading algorithms within the provided trading environments. For information about loading custom datasets or creating your own datasets, see [Data Management](#4).

## 1. Available Datasets

The gym-anytrading package comes bundled with two pre-processed financial datasets that are ready to use:

| Dataset | Market Type | Ticker | Timeframe | Period | Description |
|---------|------------|--------|-----------|--------|-------------|
| FOREX_EURUSD_1H_ASK | Forex | EUR/USD | 1 hour | Jan-Mar 2017 | Euro vs US Dollar exchange rate (ask prices) |
| STOCKS_GOOGL | Stocks | GOOGL | Daily | N/A | Google stock prices |

These datasets are automatically loaded and made available as constants when importing the library, allowing for quick experimentation without the need to obtain external data.

Sources: [gym_anytrading/datasets/__init__.py:4-8]()

## 2. Dataset Format and Structure

Both datasets follow a consistent format with standardized columns, making them compatible with the trading environments:

```mermaid
classDiagram
    class "Dataset Format" {
        Time/Date: datetime
        Open: float
        High: float
        Low: float 
        Close: float
        Volume: float
    }
```

### 2.1 FOREX_EURUSD_1H_ASK Dataset

The FOREX_EURUSD dataset contains hourly data for the EUR/USD currency pair:

- **Time Column**: "Time" (format: "DD.MM.YYYY HH:MM:SS.mmm")
- **Price Columns**: Open, High, Low, Close (exchange rates)
- **Volume Column**: Trading volume
- **Timeframe**: 1-hour candles
- **Date Range**: January 1, 2017 to March 27, 2017
- **Records**: ~1,450 data points

Example of the first few rows from FOREX_EURUSD_1H_ASK:

| Time | Open | High | Low | Close | Volume |
|------|------|------|-----|-------|--------|
| 01.01.2017 22:00:00.000 | 1.05236 | 1.05253 | 1.05221 | 1.05227 | 143539993.3 |
| 01.01.2017 23:00:00.000 | 1.05227 | 1.05426 | 1.05226 | 1.05282 | 253139999.4 |
| 02.01.2017 00:00:00.000 | 1.05283 | 1.05283 | 1.05268 | 1.05281 | 131399993.9 |

Sources: [gym_anytrading/datasets/data/FOREX_EURUSD_1H_ASK.csv:1-20]()

### 2.2 STOCKS_GOOGL Dataset

The STOCKS_GOOGL dataset contains historical data for Google (Alphabet) stock:

- **Time Column**: "Date"
- **Price Columns**: Open, High, Low, Close (stock prices in USD)
- **Volume Column**: Trading volume
- **Timeframe**: Daily candles

## 3. Data Loading Mechanism

The datasets are loaded using the internal `load_dataset` function from the `utils` module. This function handles the parsing of date/time columns and ensures the data is properly formatted for use in trading environments.

```mermaid
flowchart TD
    A["_load_dataset() function"] --> B["Load CSV file"]
    B --> C["Parse date/time column"]
    C --> D["Convert to DataFrame"]
    D --> E["Return ready-to-use dataset"]
    
    F["FOREX_EURUSD_1H_ASK"] --> |"references"| A
    G["STOCKS_GOOGL"] --> |"references"| A
```

The datasets are automatically loaded when the package is imported and assigned to constants:

```python
# Load FOREX datasets
FOREX_EURUSD_1H_ASK = _load_dataset('FOREX_EURUSD_1H_ASK', 'Time')

# Load Stocks datasets
STOCKS_GOOGL = _load_dataset('STOCKS_GOOGL', 'Date')
```

This approach makes the datasets immediately available for use without requiring explicit loading by the user.

Sources: [gym_anytrading/datasets/__init__.py:1-8]()

## 4. Integration with Trading Environments

The included datasets are designed to work seamlessly with the trading environments provided by the gym-anytrading library. The relationship between the datasets and environments is illustrated below:

```mermaid
graph TD
    subgraph "Datasets"
        A["FOREX_EURUSD_1H_ASK"] --> |"used by"| C
        B["STOCKS_GOOGL"] --> |"used by"| D
    end
    
    subgraph "Environments"
        C["ForexEnv"]
        D["StocksEnv"]
    end
    
    C --> E["TradingEnv"]
    D --> E
    
    E --> F["gym.Env"]
```

### 4.1 Default Dataset Registration

The datasets are registered as default data sources when creating environment instances:

```mermaid
flowchart LR
    subgraph "Environment Registration"
        A["gym.register"] --> B["forex-v0"]
        A --> C["stocks-v0"]
        
        B --> |"default dataset"| D["FOREX_EURUSD_1H_ASK"]
        C --> |"default dataset"| E["STOCKS_GOOGL"]
    end
```

When creating environments using the registered IDs (e.g., `forex-v0` or `stocks-v0`), the appropriate dataset is automatically used unless a custom dataset is explicitly provided.

## 5. Using the Datasets

The datasets can be accessed directly after importing the gym-anytrading package:

```python
import gym_anytrading
from gym_anytrading.datasets import FOREX_EURUSD_1H_ASK, STOCKS_GOOGL

# Print the first 5 rows of the FOREX_EURUSD_1H_ASK dataset
print(FOREX_EURUSD_1H_ASK.head())

# Create a trading environment using the default dataset
env = gym.make('forex-v0')

# Create a trading environment with a custom frame_bound
env = gym.make('forex-v0', frame_bound=(50, 100))

# Create a trading environment with a custom dataset
import pandas as pd
custom_data = pd.read_csv('my_data.csv')
env = gym.make('forex-v0', df=custom_data)
```

The datasets are pandas DataFrames and can be manipulated using standard pandas operations before being passed to the trading environments.

## 6. Data Structure Impact on Trading Environments

The structure of the dataset directly influences how trading environments process observations and compute rewards:

```mermaid
flowchart TD
    A["Dataset"] --> B["TradingEnv._process_data()"]
    B --> C["prices"]
    B --> D["signal_features"]
    
    C --> E["profit calculation"]
    D --> F["observation window"]
    
    F --> G["Agent's observation space"]
    E --> H["reward calculation"]
```

The dataset's OHLC (Open, High, Low, Close) values are used to calculate the `prices` array, which determines potential profits. The `signal_features` (default: Close prices) are used to construct the observation window that agents receive to make trading decisions.

---

# Page: Visualization

# Visualization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/output_11_0.png](docs/output_11_0.png)
- [docs/output_14_1.png](docs/output_14_1.png)
- [gym_anytrading/envs/trading_env.py](gym_anytrading/envs/trading_env.py)

</details>



This page documents the visualization capabilities of the gym-anytrading environments. These capabilities allow users to observe and understand agent behavior during trading simulations, visualize complete trading histories, and save rendering results for later analysis.

## Overview

The gym-anytrading library provides visualization features through its rendering system. This enables users to:

1. Monitor trading positions and price movements in real-time as the agent interacts with the environment
2. View a complete history of trades after an episode completes
3. Save visualizations to files for documentation or analysis

The visualization system is built on matplotlib and provides a clear way to see when buys and sells occur, along with the resulting profit/loss.

Sources: [gym_anytrading/envs/trading_env.py:133-196]()

## Visualization System Architecture

The visualization system in gym-anytrading is built into the base `TradingEnv` class, with rendering functionality automatically available to all derived environments like `ForexEnv` and `StocksEnv`.

```mermaid
classDiagram
    direction TB
    class TradingEnv {
        +render(mode="human")
        +render_all(title=None)
        +save_rendering(filepath)
        +pause_rendering()
        -_render_frame()
        -_first_rendering: bool
    }
    
    class TrainingLoop {
        +step()
        +reset()
    }
    
    class Matplotlib {
        +plot()
        +scatter()
        +pause()
        +savefig()
        +show()
    }
    
    TrainingLoop --> TradingEnv: calls
    TradingEnv --> Matplotlib: uses
```

The rendering system is automatically triggered during training if the `render_mode` parameter is set to "human", which causes the environment to render after each step and reset. Alternatively, users can manually call rendering functions as needed.

Sources: [gym_anytrading/envs/trading_env.py:25-31](), [gym_anytrading/envs/trading_env.py:75-76](), [gym_anytrading/envs/trading_env.py:108-109]()

## Real-time Visualization with `render()`

The `render()` method displays the current state of the environment, showing:

1. A plot of the price history
2. The current position (Long/Short) marked with color (green for Long, red for Short)
3. Total reward and profit information

```mermaid
sequenceDiagram
    participant Agent
    participant Environment as TradingEnv
    participant Visualization as Matplotlib
    
    Agent->>Environment: step(action)
    Environment->>Environment: Update state & position
    Environment->>Environment: _position_history.append()
    opt render_mode is "human"
        Environment->>Environment: _render_frame()
        Environment->>Environment: render()
        Environment->>Visualization: plot(prices)
        Environment->>Visualization: scatter(tick, price, color)
        Environment->>Visualization: suptitle(reward and profit)
        Environment->>Visualization: pause(pause_time)
    end
    Environment->>Agent: observation, reward, done, info
```

The visualization is updated in real-time according to the `render_fps` setting in the environment's metadata. By default, this is set to 3 FPS.

Sources: [gym_anytrading/envs/trading_env.py:133-167](), [gym_anytrading/envs/trading_env.py:25]()

## Complete History Visualization with `render_all()`

The `render_all()` method provides a comprehensive view of the entire trading session, showing:

1. The complete price history
2. All positions taken during the session (Long positions in green, Short positions in red)
3. Total reward and profit information

This method is typically called after a trading episode concludes, allowing for analysis of the agent's complete performance.

```mermaid
flowchart TD
    subgraph "render_all() Function"
        A["Plot price history"] --> B["Get position history"]
        B --> C["Extract Short positions"]
        B --> D["Extract Long positions"]
        C --> E["Plot Short positions in red"]
        D --> F["Plot Long positions in green"]
        E --> G["Add optional title"]
        F --> G
        G --> H["Display total reward and profit"]
    end
```

Sources: [gym_anytrading/envs/trading_env.py:168-189]()

## Visualization Options

The gym-anytrading environments support several options for customizing and saving visualizations:

| Method | Purpose | Parameters |
|--------|---------|------------|
| `render()` | Real-time visualization of current state | `mode`: Render mode (default "human") |
| `render_all()` | Visualization of complete trading history | `title`: Optional title for the plot |
| `save_rendering()` | Save current visualization to file | `filepath`: Path to save the image |
| `pause_rendering()` | Pause the visualization display | None |

Sources: [gym_anytrading/envs/trading_env.py:133-198]()

## Render Mode and FPS

The TradingEnv class defines render modes and FPS in its metadata:

```python
metadata = {'render_modes': ['human'], 'render_fps': 3}
```

The environment supports only the 'human' render mode, which displays visualization to the screen with a default frame rate of 3 FPS. This ensures smooth visualization while allowing time to observe each step.

Sources: [gym_anytrading/envs/trading_env.py:25]()

## Position Visualization

Positions are visualized using color-coded scatter points:

```mermaid
flowchart TD
    subgraph "_plot_position Function"
        A["Input: position, tick"] --> B{"Check position type"}
        B -->|"Position.Short"| C["Set color to red"]
        B -->|"Position.Long"| D["Set color to green"]
        C --> E["Plot scatter point at (tick, price)"]
        D --> E
    end
```

This color coding makes it easy to identify when the agent is in a Short position (red) or a Long position (green).

Sources: [gym_anytrading/envs/trading_env.py:135-142]()

## Saving Visualizations

The `save_rendering()` method allows saving the current visualization to a file:

```python
def save_rendering(self, filepath):
    plt.savefig(filepath)
```

This is useful for:
- Documenting agent performance
- Comparing different agents or strategies
- Including visualizations in reports or publications

Sources: [gym_anytrading/envs/trading_env.py:194-195]()

## Example Visualization Output

Below is an example of how the visualization appears, showing price history with trading positions marked:

![Example Visualization](docs/output_11_0.png)
![Another Example](docs/output_14_1.png)

The graphs show:
- A price line chart over time
- Red dots indicating Short positions
- Green dots indicating Long positions
- Title showing total reward and profit

Sources: [docs/output_11_0.png](), [docs/output_14_1.png]()

## Using Visualization in Training

To enable visualization during training, specify the render mode when creating the environment:

```python
# Create environment with visualization enabled
env = gym.make('forex-v0', df=df, window_size=window_size, render_mode='human')

# Training loop with visualization
observation, info = env.reset()
for _ in range(steps):
    action = agent.predict(observation)
    observation, reward, terminated, truncated, info = env.step(action)
    
    if terminated or truncated:
        break

# Show complete trading history at the end
env.render_all(title="Agent Performance")
```

For non-interactive environments (such as when training in the background), use `render_mode=None` and call `render_all()` only when needed.

Sources: [gym_anytrading/envs/trading_env.py:27-31](), [gym_anytrading/envs/trading_env.py:168-189]()

## Visualization Data Flow

The visualization system accesses and displays several key pieces of data from the TradingEnv:

```mermaid
flowchart TD
    subgraph "TradingEnv Data"
        A["prices: Price history"] 
        B["_position_history: Trading positions"]
        C["_total_reward: Cumulative reward"]
        D["_total_profit: Cumulative profit"]
    end
    
    subgraph "Visualization Functions"
        E["render()"]
        F["render_all()"]
    end
    
    A --> E
    B --> E
    C --> E
    D --> E
    
    A --> F
    B --> F
    C --> F
    D --> F
    
    E --> G["Current state visualization"]
    F --> H["Complete history visualization"]
```

This data flow shows how the environment maintains state information that is accessed by the visualization methods to create graphical representations.

Sources: [gym_anytrading/envs/trading_env.py:133-189]()

## Integration with Gymnasium

The visualization system is fully integrated with the Gymnasium interface, automatically rendering when appropriate based on the `render_mode` parameter:

```mermaid
sequenceDiagram
    participant Agent
    participant Gymnasium
    participant TradingEnv
    participant Renderer
    
    Agent->>Gymnasium: make('forex-v0', render_mode='human')
    Gymnasium->>TradingEnv: __init__(render_mode='human')
    Agent->>TradingEnv: reset()
    TradingEnv->>Renderer: _render_frame() if render_mode=='human'
    Agent->>TradingEnv: step(action)
    TradingEnv->>Renderer: _render_frame() if render_mode=='human'
    
    Agent->>TradingEnv: render_all()
    TradingEnv->>Renderer: Show complete trading history
```

This integration follows the standard Gymnasium API, making it easy for users familiar with Gymnasium to use the visualization capabilities.

Sources: [gym_anytrading/envs/trading_env.py:75-76](), [gym_anytrading/envs/trading_env.py:108-109]()

## Performance Considerations

When using visualization in training loops:

1. Setting `render_mode='human'` will significantly slow down training due to the rendering overhead
2. For faster training, use `render_mode=None` and call `render_all()` only after episodes or when needed
3. The `render_fps` parameter controls the frame rate and affects training speed when rendering is enabled

Sources: [gym_anytrading/envs/trading_env.py:164-166]()

---

# Page: Usage Examples

# Usage Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.ipynb](README.ipynb)
- [examples/SB3_a2c_ppo.ipynb](examples/SB3_a2c_ppo.ipynb)
- [examples/SB3_a2c_quantstats.ipynb](examples/SB3_a2c_quantstats.ipynb)

</details>



This page provides practical examples of how to use the gym-anytrading library for developing and testing reinforcement learning-based trading algorithms. These examples demonstrate how to create environments, run simulations, visualize results, and integrate with popular reinforcement learning frameworks.

## Basic Environment Creation

The first step in using gym-anytrading is creating a trading environment. The library provides two main types of environments: `ForexEnv` and `StocksEnv`, both of which inherit from the abstract `TradingEnv` class.

```python
import gymnasium as gym
import gym_anytrading

# Creating a default forex environment
env = gym.make('forex-v0')

# Creating a default stocks environment
env = gym.make('stocks-v0')
```

You can customize environments by providing additional parameters:

```python
from gym_anytrading.datasets import FOREX_EURUSD_1H_ASK, STOCKS_GOOGL

# Custom forex environment
custom_env = gym.make(
    'forex-v0',
    df=FOREX_EURUSD_1H_ASK,
    window_size=10,
    frame_bound=(10, 300),
    unit_side='right'
)

# Custom stocks environment
custom_env = gym.make(
    'stocks-v0',
    df=STOCKS_GOOGL,
    window_size=10,
    frame_bound=(10, 300)
)
```

Sources: [README.ipynb:128-148](), [README.ipynb:160-181]()

## Environment Information

After creating an environment, you can examine its properties:

```python
print("env information:")
print("> shape:", env.unwrapped.shape)
print("> df.shape:", env.unwrapped.df.shape)
print("> prices.shape:", env.unwrapped.prices.shape)
print("> signal_features.shape:", env.unwrapped.signal_features.shape)
print("> max_possible_profit:", env.unwrapped.max_possible_profit())
```

Sources: [README.ipynb:224-237]()

### Environment Structure

The following diagram illustrates the key components and their relationships in a gym-anytrading environment:

```mermaid
flowchart TD
    subgraph "Environment Creation"
        A["gym.make('forex-v0' or 'stocks-v0')"] --> B["TradingEnv"]
        B --> C["ForexEnv or StocksEnv"]
    end
    
    subgraph "Environment Properties"
        C --> D["df: DataFrame"]
        C --> E["window_size: int"]
        C --> F["prices: array"]
        C --> G["signal_features: array"]
        C --> H["frame_bound: tuple"]
    end
    
    subgraph "Environment Methods"
        C --> I["reset()"]
        C --> J["step(action)"]
        C --> K["render()"]
        C --> L["render_all()"]
        C --> M["max_possible_profit()"]
    end
```

Sources: [README.ipynb:56-79](), [README.ipynb:80-99](), [README.ipynb:100-122]()

## Running a Simple Simulation

Here's how to run a simple simulation using random actions:

```python
# Reset the environment
observation = env.reset()

# Run a simulation with random actions
total_reward = 0
done = False

while not done:
    action = env.action_space.sample()  # Random action (0 = Sell, 1 = Buy)
    observation, reward, terminated, truncated, info = env.step(action)
    done = terminated or truncated
    total_reward += reward

print(f"Total reward: {total_reward}")
print(f"Info: {info}")
```

Sources: [README.ipynb:296-316]()

## Visualization

### Rendering the Current State

You can visualize the current state of the environment:

```python
env.reset()
env.render()
```

This will display a chart showing price movements and positions (short or long). Short positions are shown in red, and long positions in green. The starting position is always short.

Sources: [README.ipynb:270-273](), [README.ipynb:279-281]()

### Rendering the Complete Trading History

To visualize the complete trading history after a simulation:

```python
env.render_all()
```

This function produces a comprehensive visualization showing all price movements and trading positions throughout the simulation.

Sources: [README.ipynb:252]()

### Environment Workflow Diagram

The following diagram illustrates the typical workflow when using a gym-anytrading environment:

```mermaid
sequenceDiagram
    participant User
    participant Environment as TradingEnv
    participant Agent

    User->>Environment: Create environment (gym.make)
    User->>Environment: reset()
    Environment->>Agent: initial observation
    
    loop until episode ends
        Agent->>Agent: Decide action (Buy/Sell)
        Agent->>Environment: step(action)
        Environment->>Environment: Calculate reward
        Environment->>Environment: Update position
        Environment->>Agent: observation, reward, done, info
        
        opt visualization
            User->>Environment: render()
            Environment->>User: Display current state
        end
    end
    
    User->>Environment: render_all()
    Environment->>User: Display complete trading history
```

Sources: [README.ipynb:252-269](), [README.ipynb:283-316]()

## Integration with Reinforcement Learning Libraries

gym-anytrading is designed to be compatible with popular reinforcement learning libraries. This section shows how to use it with Stable Baselines 3.

### Using with Stable Baselines 3

The following example demonstrates how to use gym-anytrading with Stable Baselines 3's A2C and PPO algorithms:

```python
import gymnasium as gym
import gym_anytrading
from stable_baselines3 import A2C, PPO
import numpy as np

# Create environment
env = gym.make('stocks-v0')

# Initialize A2C agent
model = A2C('MlpPolicy', env, verbose=0)

# Train the agent
model.learn(total_timesteps=25000)

# Evaluate the trained agent
obs = env.reset()
total_reward = 0
done = False

while not done:
    action, _states = model.predict(obs)
    obs, reward, terminated, truncated, info = env.step(action)
    done = terminated or truncated
    total_reward += reward

print(f"Total reward: {total_reward}")
```

Sources: [examples/SB3_a2c_ppo.ipynb:18-169]()

### Reinforcement Learning Integration Diagram

The following diagram illustrates how gym-anytrading integrates with reinforcement learning libraries:

```mermaid
flowchart LR
    subgraph "gym-anytrading"
        A["Environment (forex-v0/stocks-v0)"]
        B["reset()"]
        C["step(action)"]
        D["render()"]
    end
    
    subgraph "RL Library (Stable Baselines 3)"
        E["RL Agent (A2C/PPO)"]
        F["model.learn()"]
        G["model.predict()"]
    end
    
    A --> B
    B --> E
    E --> G
    G --> C
    C --> E
    E --> F
    F --> E
```

Sources: [examples/SB3_a2c_ppo.ipynb:48-127](), [examples/SB3_a2c_ppo.ipynb:261-311]()

## Comparing Different RL Algorithms

You can compare different reinforcement learning algorithms using gym-anytrading:

```python
# Dictionary to store results
results = {}

# Run random agent as baseline
env = gym.make('stocks-v0')
random_rewards = run_random_agent(env)
results['Random'] = random_rewards

# Run A2C agent
model_a2c = A2C('MlpPolicy', env, verbose=0)
model_a2c.learn(total_timesteps=25000)
a2c_rewards = run_agent(model_a2c, env)
results['A2C'] = a2c_rewards

# Run PPO agent
model_ppo = PPO('MlpPolicy', env, verbose=0)
model_ppo.learn(total_timesteps=25000)
ppo_rewards = run_agent(model_ppo, env)
results['PPO'] = ppo_rewards

# Compare results
for name, rewards in results.items():
    print(f"{name} - Avg Reward: {np.mean(rewards):.2f}, Max Reward: {np.max(rewards):.2f}")
```

Sources: [examples/SB3_a2c_ppo.ipynb:261-314]()

## Custom Environment Creation

You can create custom trading environments by modifying the default parameters or by extending the base classes.

### Customizing Environment Parameters

```python
import pandas as pd
from gym_anytrading.envs import StocksEnv, ForexEnv

# Load your own dataset
df = pd.read_csv('your_dataset.csv')

# Create custom environment
custom_env = gym.make(
    'stocks-v0',
    df=df,
    window_size=20,  # Observation window
    frame_bound=(20, 500),  # Start and end indices
    trade_fee_bid_percent=0.01,  # Fee when selling
    trade_fee_ask_percent=0.005  # Fee when buying
)
```

Sources: [README.ipynb:160-181]()

### Environment Customization Diagram

The following diagram shows how to customize trading environments:

```mermaid
flowchart TD
    A["Custom Trading Environment"] --> B["Choose Base Class"]
    B --> B1["ForexEnv"]
    B --> B2["StocksEnv"]
    
    A --> C["Customize Parameters"]
    C --> C1["df: Custom DataFrame"]
    C --> C2["window_size: Observation Window"]
    C --> C3["frame_bound: (start, end)"]
    
    A --> D["Custom Trading Fees"]
    D --> D1["trade_fee_bid_percent (Stocks)"]
    D --> D2["trade_fee_ask_percent (Stocks)"]
    D --> D3["trade_fee (Forex)"]
    
    A --> E["Other Parameters"]
    E --> E1["unit_side (Forex only)"]
```

Sources: [README.ipynb:98-122]()

## Performance Metrics and Analysis

After running simulations, you can analyze the performance of your trading strategy:

```python
# Calculate basic statistics
rewards = []
for _ in range(episodes):
    rewards.append(run_episode(env, model))

avg_reward = np.mean(rewards)
max_reward = np.max(rewards)
min_reward = np.min(rewards)

print(f"Average reward: {avg_reward:.2f}")
print(f"Maximum reward: {max_reward:.2f}")
print(f"Minimum reward: {min_reward:.2f}")

# Compare with max possible profit
max_possible = env.unwrapped.max_possible_profit()
achieved_percent = (avg_reward / max_possible) * 100

print(f"Max possible profit: {max_possible:.2f}")
print(f"Achieved: {achieved_percent:.2f}%")
```

Sources: [examples/SB3_a2c_ppo.ipynb:64-77](), [README.ipynb:226-237]()

## Conclusion

The gym-anytrading library provides a flexible and extensible framework for developing and testing reinforcement learning-based trading algorithms. By following the examples in this guide, you can create custom trading environments, visualize trading strategies, and integrate with popular reinforcement learning libraries to develop sophisticated trading agents.

For more information on the core architecture of the library, see [Core Architecture](#2), and for details on specific market environments, see [Market Environments](#3).

---

# Page: Using with Stable Baselines 3

# Using with Stable Baselines 3

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/SB3_a2c_ppo.ipynb](examples/SB3_a2c_ppo.ipynb)
- [examples/SB3_a2c_quantstats.html](examples/SB3_a2c_quantstats.html)
- [examples/SB3_a2c_quantstats.ipynb](examples/SB3_a2c_quantstats.ipynb)

</details>



This page explains how to integrate gym-anytrading with Stable Baselines 3 (SB3) to develop and evaluate reinforcement learning algorithms for trading. This covers setting up environments, training models, evaluating performance, and analyzing results.

## Overview of Integration

The integration between gym-anytrading and Stable Baselines 3 allows you to apply state-of-the-art reinforcement learning algorithms to trading environments. This integration leverages gym-anytrading's Gymnasium compatibility to work seamlessly with SB3's implementation of algorithms like A2C and PPO.

```mermaid
graph TD
    subgraph "gym-anytrading"
        TradingEnv["TradingEnv"]
        StocksEnv["StocksEnv"]
        ForexEnv["ForexEnv"]
    end
    
    subgraph "Stable Baselines 3"
        A2C["A2C"]
        PPO["PPO"]
        Policy["MlpPolicy"]
    end
    
    subgraph "Training & Evaluation"
        Train["Model.learn()"]
        Predict["Model.predict()"]
        Metrics["Performance Metrics"]
    end
    
    TradingEnv --> StocksEnv
    TradingEnv --> ForexEnv
    StocksEnv --> A2C
    StocksEnv --> PPO
    ForexEnv --> A2C
    ForexEnv --> PPO
    A2C --> Policy
    PPO --> Policy
    Policy --> Train
    Train --> Predict
    Predict --> Metrics
```

Sources: [examples/SB3_a2c_ppo.ipynb:16-32]()

## Required Libraries and Setup

To use Stable Baselines 3 with gym-anytrading, you need to import the following libraries:

```python
from tqdm import tqdm
import random
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

import gymnasium as gym
import gym_anytrading

from stable_baselines3 import A2C, PPO
from stable_baselines3.common.callbacks import BaseCallback

import torch
```

Creating a trading environment is simple:

```python
env_name = 'stocks-v0'  # or 'forex-v0'
env = gym.make(env_name)
```

Sources: [examples/SB3_a2c_ppo.ipynb:16-32](), [examples/SB3_a2c_ppo.ipynb:43-49]()

## Training Workflow

The workflow for training and testing SB3 models with gym-anytrading environments is outlined below:

```mermaid
sequenceDiagram
    participant User
    participant Environment as gym-anytrading
    participant Agent as SB3 Agent
    participant Evaluation as Evaluation
    
    User->>Environment: gym.make('stocks-v0')
    User->>Agent: Initialize model (A2C/PPO)
    User->>Agent: model.learn()
    Agent->>Environment: Interact during training
    Environment->>Agent: Observations, rewards
    User->>Evaluation: Test trained model
    Evaluation->>Environment: Run episodes
    Environment->>Evaluation: Results
    Evaluation->>User: Performance metrics
```

Sources: [examples/SB3_a2c_ppo.ipynb:43-49](), [examples/SB3_a2c_ppo.ipynb:104-170]()

## Custom Progress Bar Callback

To monitor training progress, you can use a custom callback that displays a progress bar:

```python
class ProgressBarCallback(BaseCallback):
    def __init__(self, check_freq: int, verbose: int = 1):
        super().__init__(verbose)
        self.check_freq = check_freq

    def _on_training_start(self):
        self.progress_bar = tqdm(total=self.model._total_timesteps, desc="model.learn()")

    def _on_step(self):
        if self.n_calls % self.check_freq == 0:
            self.progress_bar.update(self.check_freq)
        return True
    
    def _on_training_end(self):
        self.progress_bar.close()
```

This callback displays a progress bar during the model training process, making it easier to track progress.

Sources: [examples/SB3_a2c_ppo.ipynb:78-101]()

## Comprehensive Training and Testing Function

The example notebook provides a comprehensive function for training and testing models with reproducible results:

```python
def train_test_model(model, env, seed, total_num_episodes, total_learning_timesteps=10_000):
    # Set seeds for reproducibility
    obs = env.reset(seed=seed)
    torch.manual_seed(seed)
    random.seed(seed)
    np.random.seed(seed)

    vec_env = None

    if model is not None:
        # Train the model
        model.learn(total_timesteps=total_learning_timesteps, callback=ProgressBarCallback(100))
        vec_env = model.get_env()
        obs = vec_env.reset()
    else:
        print("RANDOM actions")

    reward_over_episodes = []

    for episode in range(total_num_episodes):
        # Reset environment
        if vec_env: 
            obs = vec_env.reset()
        else:
            obs, info = env.reset()

        total_reward = 0
        done = False

        # Run episode
        while not done:
            if model is not None:
                action, _states = model.predict(obs)
                obs, reward, done, info = vec_env.step(action)
            else: # random
                action = env.action_space.sample()
                obs, reward, terminated, truncated, info = env.step(action)
                done = terminated or truncated

            total_reward += reward
            if done:
                break

        reward_over_episodes.append(total_reward)

    return reward_over_episodes
```

This function handles both training and testing, and works with both SB3 models and a random action baseline for comparison.

Sources: [examples/SB3_a2c_ppo.ipynb:104-170]()

## Training and Testing Models

Here's how to train and test different models using the provided function:

```python
# Set parameters
seed = 42
total_num_episodes = 50

# Test with random actions (baseline)
model = None 
rewards_random = train_test_model(model, env, seed, total_num_episodes)

# Train and test A2C
model = A2C('MlpPolicy', env, verbose=0)
rewards_a2c = train_test_model(model, env, seed, total_num_episodes, total_learning_timesteps=25000)

# Train and test PPO
model = PPO('MlpPolicy', env, verbose=0)
rewards_ppo = train_test_model(model, env, seed, total_num_episodes, total_learning_timesteps=25000)
```

The example trains A2C and PPO models with the default `MlpPolicy` and compares them to a random action baseline.

Sources: [examples/SB3_a2c_ppo.ipynb:262-310]()

## Performance Analysis

To analyze the performance of your trained models, you can use the following function:

```python
def print_stats(reward_over_episodes):
    avg = np.mean(reward_over_episodes)
    min = np.min(reward_over_episodes)
    max = np.max(reward_over_episodes)
    
    print(f'Min. Reward          : {min:>10.3f}')
    print(f'Avg. Reward          : {avg:>10.3f}')
    print(f'Max. Reward          : {max:>10.3f}')
    
    return min, avg, max
```

You can then plot the results to compare the performance of different models:

```python
# Print statistics
min_random, avg_random, max_random = print_stats(rewards_random)
min_a2c, avg_a2c, max_a2c = print_stats(rewards_a2c)
min_ppo, avg_ppo, max_ppo = print_stats(rewards_ppo)

# Plot results
plt.figure(figsize=(10, 6))
plt.plot(rewards_random, label=f'Random (Avg: {avg_random:.2f})')
plt.plot(rewards_a2c, label=f'A2C (Avg: {avg_a2c:.2f})')
plt.plot(rewards_ppo, label=f'PPO (Avg: {avg_ppo:.2f})')
plt.legend()
plt.xlabel('Episode')
plt.ylabel('Total Reward')
plt.title('Model Comparison')
plt.show()
```

This allows you to visually compare the performance of different algorithms.

Sources: [examples/SB3_a2c_ppo.ipynb:65-76](), [examples/SB3_a2c_ppo.ipynb:274-310]()

## Advanced Analysis with QuantStats

For more advanced trading performance analysis, you can use QuantStats to generate comprehensive reports:

```python
import quantstats as qs

# Convert your rewards to a pandas Series of returns
returns = pd.Series(daily_returns)

# Generate HTML report
qs.reports.html(returns, "SPY", output="SB3_a2c_quantstats.html")
```

This creates an HTML report with detailed trading metrics, comparing your strategy to a benchmark like SPY (S&P 500 ETF).

Sources: [examples/SB3_a2c_quantstats.html:1-20]()

## Example Results

The example notebook demonstrates that both A2C and PPO significantly outperform the random action baseline:

| Model   | Min Reward | Avg Reward | Max Reward |
|---------|------------|------------|------------|
| Random  | 284.550    | 284.550    | 284.550    |
| A2C     | 53.153     | 550.280    | 963.165    |
| PPO     | 346.549    | 651.505    | 1128.497   |

These results show that reinforcement learning algorithms can learn effective trading strategies in gym-anytrading environments.

Sources: [examples/SB3_a2c_ppo.ipynb:188-250]()

## Conclusion

Integrating Stable Baselines 3 with gym-anytrading provides a powerful framework for developing and testing reinforcement learning algorithms for trading. The examples on this page demonstrate how to create environments, train models, evaluate performance, and analyze results.

Both A2C and PPO show promising results compared to random actions, with PPO generally performing better in the examples. For more advanced analysis, QuantStats can provide detailed trading metrics and visualizations.

This integration is straightforward thanks to gym-anytrading's compliance with the Gymnasium interface, which allows direct use with Stable Baselines 3's implementations of reinforcement learning algorithms.

---

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [setup.py](setup.py)

</details>



This document provides detailed instructions for installing the gym-anytrading package, a collection of environments for reinforcement learning-based trading algorithms built on the Gymnasium framework. For an overview of the package and its core architecture, see [Overview](#1) and [Core Architecture](#2).

## Prerequisites

Before installing gym-anytrading, ensure you have:

1. Python 3.6 or later installed
2. Pip package manager
3. (Optional) A virtual environment for isolation

## Installation Methods

There are two primary methods to install the gym-anytrading package:

### Via Pip

The simplest way to install the package is directly from PyPI:

```bash
pip install gym-anytrading
```

This will install the stable release version along with all required dependencies.

Sources: [README.md:14-16]()

### From Repository

For the latest development version or to contribute to the project, you can install directly from the repository:

```bash
git clone https://github.com/AminHP/gym-anytrading
cd gym-anytrading
pip install -e .
```

Alternatively, you can install directly from GitHub without cloning:

```bash
pip install --upgrade --no-deps --force-reinstall https://github.com/AminHP/gym-anytrading/archive/master.zip
```

Sources: [README.md:18-27]()

## Dependencies

The gym-anytrading package has the following dependencies, which will be automatically installed when using pip:

| Dependency | Minimum Version | Purpose |
|------------|-----------------|---------|
| gymnasium  | 0.29.1          | Base framework for reinforcement learning environments |
| numpy      | 1.16.4          | Numerical operations and data structures |
| pandas     | 0.24.2          | Data manipulation and analysis |
| matplotlib | 3.1.1           | Visualization of trading environments |

Sources: [setup.py:12-17]()

## Dependency Structure

The following diagram illustrates the dependency structure of gym-anytrading:

```mermaid
flowchart TD
    subgraph "gym-anytrading"
        A["gym_anytrading package"]
        B["Environments"]
        C["Datasets"]
        D["Utilities"]
    end
    
    subgraph "Dependencies"
        E["gymnasium >= 0.29.1"]
        F["numpy >= 1.16.4"]
        G["pandas >= 0.24.2"]
        H["matplotlib >= 3.1.1"]
    end
    
    A --> B
    A --> C
    A --> D
    
    B --> E
    B --> F
    B --> G
    B --> H
    
    C --> G
    D --> F
```

Sources: [setup.py:12-17]()

## Package Structure

This diagram shows the main components included in the gym-anytrading package and their relationships:

```mermaid
graph TD
    subgraph "gym_anytrading"
        A["__init__.py"]
        
        subgraph "envs"
            B["trading_env.py"]
            C["forex_env.py"]
            D["stocks_env.py"]
            E["__init__.py"]
        end
        
        subgraph "datasets"
            F["__init__.py"]
            G["data/*.csv"]
        end
    end
    
    A --> E
    E --> B
    E --> C
    E --> D
    B <-- "inherits" --> C
    B <-- "inherits" --> D
    A --> F
    F --> G
```

Sources: [setup.py:19-21]()

## Verifying Installation

To verify that gym-anytrading has been installed correctly, you can run the following Python code:

```python
import gymnasium as gym
import gym_anytrading

# Try to create an environment
env = gym.make('forex-v0')
# or
env = gym.make('stocks-v0')

# Print some information
print("Environment created successfully!")
print(f"Observation space: {env.observation_space}")
print(f"Action space: {env.action_space}")
```

If the code runs without errors, the installation is successful. For more detailed usage examples, see [Usage Examples](#6).

## Troubleshooting

### Common Installation Issues

1. **Dependency Conflicts**: If you encounter dependency conflicts, consider using a virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   pip install gym-anytrading
   ```

2. **ImportError**: If you get an ImportError when trying to use gym-anytrading, ensure all dependencies are correctly installed:
   ```bash
   pip install -U gymnasium numpy pandas matplotlib
   ```

3. **Version Incompatibility**: If you experience issues with newer versions of dependencies, you can install specific versions:
   ```bash
   pip install gymnasium==0.29.1 numpy==1.16.4 pandas==0.24.2 matplotlib==3.1.1
   ```

## Package Metadata

The package is maintained by AminHP (mdan.hagh@gmail.com) and distributed under the MIT license. The current version is 2.0.0.

Sources: [setup.py:3-11]()

---

# Page: Creating Custom Environments

# Creating Custom Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.ipynb](README.ipynb)
- [README.md](README.md)
- [gym_anytrading/envs/trading_env.py](gym_anytrading/envs/trading_env.py)

</details>



This guide explains how to create custom trading environments by extending the base classes provided by gym-anytrading. While the library comes with pre-built environments for Forex and Stock trading, you may need to create your own custom environment for specific trading scenarios, custom reward functions, or to incorporate additional data features.

## Environment Class Hierarchy

Understanding the class hierarchy is essential for creating custom environments. The gym-anytrading framework follows a simple inheritance structure:

```mermaid
classDiagram
    gym.Env <|-- TradingEnv
    TradingEnv <|-- ForexEnv
    TradingEnv <|-- StocksEnv
    TradingEnv <|-- CustomEnv
    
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
        +max_possible_profit()*
    }
    
    class ForexEnv {
        +frame_bound: tuple
        +unit_side: str
        +trade_fee: float
        +_process_data()
        +_calculate_reward(action)
        +_update_profit(action)
        +max_possible_profit()
    }
    
    class StocksEnv {
        +frame_bound: tuple
        +trade_fee_bid_percent: float
        +trade_fee_ask_percent: float
        +_process_data()
        +_calculate_reward(action)
        +_update_profit(action)
        +max_possible_profit()
    }
    
    class CustomEnv {
        +custom_properties
        +_process_data()
        +_calculate_reward(action)
        +_update_profit(action)
        +max_possible_profit()
    }
```

Sources: [gym_anytrading/envs/trading_env.py:23-211]()

## Understanding TradingEnv Abstract Methods

Before creating your custom environment, it's crucial to understand the abstract methods that must be implemented:

1. **`_process_data()`**: This method processes the input DataFrame and returns two arrays:
   - `prices`: Used for calculating profit and rendering the environment
   - `signal_features`: Used to create observations

2. **`_calculate_reward(action)`**: Defines the reward function for the agent.

3. **`_update_profit(action)`**: Calculates and updates the total profit based on the current action.

4. **`max_possible_profit()`**: Calculates the maximum possible profit that could be achieved with perfect knowledge.

Sources: [gym_anytrading/envs/trading_env.py:200-210]()

## Creating a Custom Environment

The process of creating a custom environment involves the following steps:

```mermaid
flowchart TD
    A["Choose Base Class"] --> B["Implement Required Methods"]
    B --> C["Define Custom Parameters"]
    C --> D["Override Default Methods (Optional)"]
    D --> E["Test and Refine the Environment"]
    
    subgraph "Required Methods"
        B1["_process_data()"]
        B2["_calculate_reward()"]
        B3["_update_profit()"]
        B4["max_possible_profit()"]
    end
    
    B --- B1
    B --- B2
    B --- B3
    B --- B4
```

Sources: [gym_anytrading/envs/trading_env.py:200-210](), [README.md:84-91]()

### 1. Choosing the Base Class

You have two options:

- **Inherit from `TradingEnv`**: Create a completely new type of trading environment.
- **Inherit from `ForexEnv` or `StocksEnv`**: Extend the existing environments with custom behavior.

### 2. Implementing Required Methods

#### _process_data Method

This method should extract prices and signal features from your input DataFrame:

```python
def _process_data(self):
    # Extract price data for profit calculation and rendering
    prices = self.df.loc[:, 'price'].to_numpy()
    
    # Extract features for observations
    # For example, using closing price and volume as features
    signal_features = self.df.loc[:, ['price', 'volume']].to_numpy()
    
    return prices, signal_features
```

#### _calculate_reward Method

This method defines how the agent is rewarded for its actions:

```python
def _calculate_reward(self, action):
    # Example: Reward based on price difference
    current_price = self.prices[self._current_tick]
    last_trade_price = self.prices[self._last_trade_tick]
    
    if action == Actions.Buy.value:
        return current_price - last_trade_price
    else:  # sell
        return last_trade_price - current_price
```

#### _update_profit Method

Updates the total profit based on the action:

```python
def _update_profit(self, action):
    # Example implementation
    current_price = self.prices[self._current_tick]
    last_trade_price = self.prices[self._last_trade_tick]
    
    if action == Actions.Buy.value:
        if self._position == Positions.Short:
            self._total_profit *= (2 - current_price / last_trade_price)
    else:  # sell
        if self._position == Positions.Long:
            self._total_profit *= (current_price / last_trade_price)
```

#### max_possible_profit Method

Calculates the maximum possible profit achievable:

```python
def max_possible_profit(self):
    # Example implementation
    max_profit = 1.0
    for i in range(self._start_tick + 1, self._end_tick):
        current_price = self.prices[i]
        prev_price = self.prices[i-1]
        if current_price > prev_price:
            max_profit *= current_price / prev_price
    return max_profit
```

Sources: [gym_anytrading/envs/trading_env.py:200-210]()

### 3. Custom Parameters and Constructor

Define any custom parameters your environment needs:

```python
class CustomEnv(TradingEnv):
    def __init__(self, df, window_size, frame_bound, custom_param=None):
        super().__init__(df, window_size)
        self.frame_bound = frame_bound
        self.custom_param = custom_param
        
        # Additional initialization as needed
        self._start_tick = self.frame_bound[0]
        self._end_tick = self.frame_bound[1]
```

## Example: Cryptocurrency Trading Environment

Here's a comprehensive example of creating a custom cryptocurrency trading environment:

```mermaid
sequenceDiagram
    participant Agent as "Trading Agent"
    participant CryptoEnv as "CryptoTradingEnv"
    participant Data as "Cryptocurrency Data"
    
    Agent->>CryptoEnv: reset()
    CryptoEnv->>Data: process_data()
    Data-->>CryptoEnv: prices, signal_features
    CryptoEnv-->>Agent: initial observation
    
    loop Trading
        Agent->>CryptoEnv: step(action)
        CryptoEnv->>CryptoEnv: _calculate_reward(action)
        CryptoEnv->>CryptoEnv: _update_profit(action)
        CryptoEnv-->>Agent: observation, reward, done, info
    end
```

```python
class CryptoTradingEnv(TradingEnv):
    """
    Custom environment for cryptocurrency trading with unique characteristics:
    - Higher volatility than traditional assets
    - 24/7 trading (no market close)
    - Custom fees structure
    """
    
    def __init__(self, df, window_size, frame_bound, maker_fee=0.001, taker_fee=0.002):
        super().__init__(df, window_size)
        self.frame_bound = frame_bound
        self.maker_fee = maker_fee  # Fee for limit orders (patient trades)
        self.taker_fee = taker_fee  # Fee for market orders (immediate trades)
        
        # Set start and end ticks based on frame_bound
        self._start_tick = self.frame_bound[0]
        self._end_tick = self.frame_bound[1]
        
    def _process_data(self):
        # Extract prices (e.g., closing prices) for profit calculation
        prices = self.df.loc[:, 'close'].to_numpy()
        
        # Create signal features (e.g., OHLCV data)
        signal_features = self.df.loc[:, ['open', 'high', 'low', 'close', 'volume']].to_numpy()
        
        return prices, signal_features
    
    def _calculate_reward(self, action):
        # Custom reward function for cryptocurrency trading
        # For example, incorporating volatility-adjusted returns
        
        current_price = self.prices[self._current_tick]
        last_trade_price = self.prices[self._last_trade_tick]
        
        # Calculate price change percentage
        price_change = (current_price - last_trade_price) / last_trade_price
        
        # Calculate volatility (using a simple measure)
        recent_prices = self.prices[max(0, self._current_tick-10):self._current_tick+1]
        volatility = np.std(recent_prices) / np.mean(recent_prices)
        
        # Volatility-adjusted reward
        if action == Actions.Buy.value:
            if self._position == Positions.Short:
                return -price_change / (volatility + 1e-9)  # Adjust for volatility
        else:  # sell
            if self._position == Positions.Long:
                return price_change / (volatility + 1e-9)  # Adjust for volatility
        
        return 0
    
    def _update_profit(self, action):
        # Update profit with cryptocurrency-specific fee structure
        current_price = self.prices[self._current_tick]
        last_trade_price = self.prices[self._last_trade_tick]
        
        if action == Actions.Buy.value:
            if self._position == Positions.Short:
                # Apply taker fee when changing position
                fee = current_price * self.taker_fee
                self._total_profit *= (2 - (current_price + fee) / last_trade_price)
        else:  # sell
            if self._position == Positions.Long:
                # Apply taker fee when changing position
                fee = current_price * self.taker_fee
                self._total_profit *= ((current_price - fee) / last_trade_price)
    
    def max_possible_profit(self):
        # Calculate maximum profit taking fees into account
        max_profit = 1.0
        
        for i in range(self._start_tick + 1, self._end_tick):
            current_price = self.prices[i]
            prev_price = self.prices[i-1]
            
            if current_price > prev_price:
                # Apply maker fee (assuming limit orders for optimal strategy)
                fee = current_price * self.maker_fee
                max_profit *= (current_price - fee) / prev_price
        
        return max_profit - 1.0  # Return as percentage gain
```

## Best Practices for Custom Environments

1. **Understanding data requirements**: Make sure your dataset has the necessary columns for your environment.

2. **Realistic reward functions**: Design rewards that align with actual trading goals and constraints.

3. **Fee modeling**: Accurately model trading fees, spreads, and slippage for realistic simulation.

4. **Risk management**: Consider incorporating risk metrics in your environment.

5. **Validation**: Compare environment performance with real-world scenarios.

## Using Your Custom Environment

To use your custom environment:

```python
import gymnasium as gym
import pandas as pd
from custom_environments import CryptoTradingEnv

# Load data
crypto_data = pd.read_csv('bitcoin_daily.csv')

# Create environment
env = CryptoTradingEnv(
    df=crypto_data,
    window_size=10,
    frame_bound=(10, 100),
    maker_fee=0.0010,
    taker_fee=0.0020
)

# Use the environment with any RL algorithm
observation = env.reset()
for _ in range(200):
    action = env.action_space.sample()  # Replace with your agent's policy
    observation, reward, done, info = env.step(action)
    
    if done:
        observation = env.reset()
```

## Conclusion

Creating custom environments allows you to tailor the trading simulation to specific markets, strategies, or requirements. By understanding the base architecture and implementing the required methods, you can create environments that realistically model various trading scenarios.

Remember that besides creating custom environments, you can also extend existing environments (`ForexEnv` and `StocksEnv`) with your desired policies for calculating reward, profit, and fees.

Sources: [README.md:119-120]()