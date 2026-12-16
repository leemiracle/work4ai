<!-- source: DeepWiki mcp.deepwiki.com · repo AminHP/gym-anytrading · page 3 Market Environments · fetched 2026-12-07 -->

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

