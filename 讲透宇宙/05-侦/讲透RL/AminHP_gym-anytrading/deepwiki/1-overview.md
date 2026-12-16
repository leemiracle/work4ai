<!-- source: DeepWiki mcp.deepwiki.com · repo AminHP/gym-anytrading · page 1 Overview · fetched 2026-12-07 -->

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

