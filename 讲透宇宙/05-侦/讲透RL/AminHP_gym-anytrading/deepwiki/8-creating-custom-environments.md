<!-- source: DeepWiki mcp.deepwiki.com · repo AminHP/gym-anytrading · page 8 Creating Custom Environments · fetched 2026-12-07 -->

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