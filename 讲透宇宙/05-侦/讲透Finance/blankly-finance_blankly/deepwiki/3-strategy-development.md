<!-- source: DeepWiki mcp.deepwiki.com · repo blankly-finance/blankly · page 3 Strategy Development · fetched 2026-11-12 -->

# Strategy Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [blankly/frameworks/multiprocessing/blankly_bot.py](blankly/frameworks/multiprocessing/blankly_bot.py)
- [blankly/frameworks/strategy/strategy_state.py](blankly/frameworks/strategy/strategy_state.py)
- [blankly/utils/scheduler.py](blankly/utils/scheduler.py)
- [examples/custom_model.py](examples/custom_model.py)
- [examples/golden_cross.py](examples/golden_cross.py)
- [examples/macd.py](examples/macd.py)
- [examples/mlp_model.py](examples/mlp_model.py)
- [examples/multicore_bot.py](examples/multicore_bot.py)
- [examples/rsi.py](examples/rsi.py)

</details>



This page documents Blankly's strategy development framework, which provides a structured approach for creating, testing, and deploying trading algorithms. The framework abstracts away exchange-specific implementations, allowing you to write strategies that work across multiple exchanges while providing tools for backtesting and deployment.

For information about backtesting strategies, see [Backtesting System](#4). For deployment details, see [Deployment](#5).

## Strategy Framework Overview

The strategy framework in Blankly provides a unified approach to implementing trading algorithms through an event-driven architecture. Strategies respond to market events (primarily price updates) and maintain state between events.

```mermaid
graph TD
    A["User Strategy Code"] --> B["Strategy Class"]
    B --> C["Price Events"]
    B --> D["Strategy State"]
    B --> E["Exchange Interface"]
    
    C --- F["Backtesting Mode"]
    C --- G["Live Trading Mode"]
    
    E --> H["Exchange Implementations"]
    H --> I["Coinbase Pro"]
    H --> J["Binance"]
    H --> K["Alpaca"]
    H --> L["Other Exchanges"]
    
    D --> M["Variables Dictionary"]
    D --> N["Symbol Information"]
    D --> O["Time Management"]
```

Sources: [examples/rsi.py](), [examples/golden_cross.py](), [blankly/frameworks/strategy/strategy_state.py]()

## Core Components

### Strategy Class

The `Strategy` class is the main entry point for defining a trading algorithm. It manages the lifecycle of your strategy, including:

- Registering price events
- Managing state
- Connecting to exchange interfaces
- Handling backtesting and live trading

```mermaid
classDiagram
    class Strategy {
        +add_price_event(function, symbol, resolution, init)
        +start()
        +backtest(to, initial_values)
        +time()
    }
    
    class StrategyState {
        +interface
        +variables
        +resolution
        +symbol
        +base_asset
        +quote_asset
        +time
    }
    
    class Interface {
        +market_order()
        +limit_order()
        +history()
        +account
        +cash
    }
    
    Strategy -- StrategyState : creates
    StrategyState -- Interface : provides access to
```

Sources: [examples/rsi.py:31-35](), [examples/golden_cross.py:44-48](), [blankly/frameworks/strategy/strategy_state.py]()

### The Strategy State

The `StrategyState` object is passed to your strategy functions, providing:

1. Access to the exchange interface
2. A variables dictionary for persistent state
3. Symbol information (base and quote assets)
4. Time management (especially important during backtesting)

The state object ensures your strategy maintains context between price events and provides a consistent interface regardless of the execution mode (live or backtesting).

Sources: [blankly/frameworks/strategy/strategy_state.py](), [examples/golden_cross.py:10-16]()

## Creating a Strategy

### Basic Structure

A Blankly strategy consists of three main components:

1. **Initialization function**: Sets up the initial state
2. **Price event function**: Executes on each price update
3. **Strategy setup**: Configures and starts the strategy

Here's the typical pattern:

```python
# 1. Initialization function
def init(symbol, state: StrategyState):
    # Initialize variables that persist between price events
    state.variables['history'] = state.interface.history(symbol, 150, return_as='deque', 
                                                       resolution=state.resolution)['close']
    state.variables['owns_position'] = False

# 2. Price event function
def price_event(price, symbol, state: StrategyState):
    # Add current price to history
    state.variables['history'].append(price)
    
    # Strategy logic
    if some_condition:
        state.interface.market_order(symbol, 'buy', size)
    elif other_condition:
        state.interface.market_order(symbol, 'sell', size)

# 3. Strategy setup
exchange = blankly.CoinbasePro()
strategy = blankly.Strategy(exchange)
strategy.add_price_event(price_event, 'BTC-USD', resolution='1d', init=init)

# Run live or backtest
strategy.start()  # For live trading
# OR
results = strategy.backtest(to='1y', initial_values={'USD': 10000})  # For backtesting
```

Sources: [examples/rsi.py](), [examples/golden_cross.py]()

### The Initialization Function

The `init` function is called once per symbol when the strategy starts. It's responsible for:

1. Setting up initial state variables
2. Loading historical data
3. Initializing any models or indicators

```python
def init(symbol, state: StrategyState):
    # Initialize historical data
    state.variables['history'] = state.interface.history(symbol, 150, return_as='deque',
                                                       resolution=state.resolution)['close']
    # Initialize state tracking
    state.variables['owns_position'] = False
    
    # Optional: Initialize models or other complex objects
    state.variables['model'] = SomeModel()
```

Sources: [examples/rsi.py:20-24](), [examples/golden_cross.py:10-16](), [examples/mlp_model.py:20-29]()

### The Price Event Function

The `price_event` function is called each time a new price is available, at the frequency specified by the `resolution` parameter. This function contains your trading logic:

```python
def price_event(price, symbol, state: StrategyState):
    # Update state with the latest price
    state.variables['history'].append(price)
    
    # Calculate indicators or signals
    rsi = blankly.indicators.rsi(state.variables['history'])
    
    # Trading logic
    if rsi[-1] < 30 and not state.variables['owns_position']:
        # Buy logic
        buy_amount = state.interface.cash / price
        state.interface.market_order(symbol, side='buy', size=buy_amount)
        state.variables['owns_position'] = True
    elif rsi[-1] > 70 and state.variables['owns_position']:
        # Sell logic
        sell_amount = state.interface.account[state.base_asset].available
        state.interface.market_order(symbol, side='sell', size=sell_amount)
        state.variables['owns_position'] = False
```

Sources: [examples/rsi.py:4-17](), [examples/golden_cross.py:19-41]()

## Event-Driven Architecture

Blankly's strategy framework uses an event-driven architecture where price events trigger your strategy's logic. Behind the scenes, this is managed by the `Scheduler` class.

```mermaid
sequenceDiagram
    participant S as "Strategy"
    participant Sch as "Scheduler"
    participant PE as "price_event()"
    participant I as "Interface"
    
    S->>Sch: Create scheduler for price_event
    Sch->>Sch: Start timer thread
    
    loop At each interval
        Sch->>I: Get current price
        I-->>Sch: Return price
        Sch->>PE: Call with price data
        PE->>I: Execute orders if needed
        I-->>PE: Order confirmation
    end
```

Sources: [blankly/utils/scheduler.py]()

### Resolution Types

The `resolution` parameter in `add_price_event` determines how frequently your `price_event` function is called:

| Resolution Format | Example | Description |
|-------------------|---------|-------------|
| String with unit  | `'15m'`, `'1h'`, `'1d'` | Time interval with units (s=seconds, m=minutes, h=hours, d=days, w=weeks, M=months, y=years) |
| Integer/Float     | `15`, `3600` | Number of seconds between events |

The scheduler can also be synchronized with time intervals in UTC using the `synced` parameter, ensuring events occur at specific times (e.g., on the hour).

Sources: [blankly/utils/scheduler.py:28-70]()

## Working with Exchange Interfaces

The `StrategyState` object provides access to the exchange interface through `state.interface`. This interface offers a consistent API across different exchanges.

### Common Interface Methods

| Method | Description |
|--------|-------------|
| `market_order(symbol, side, size)` | Place a market order |
| `limit_order(symbol, side, price, size)` | Place a limit order |
| `history(symbol, to, resolution)` | Get historical price data |
| `get_account()` | Get account information |
| `get_products()` | Get available trading pairs |
| `get_price(symbol)` | Get current price |

### Account Properties

| Property | Description |
|----------|-------------|
| `interface.cash` | Available cash balance |
| `interface.account` | Full account information including positions |

Sources: [examples/rsi.py:10-11](), [examples/golden_cross.py:36-40](), [examples/macd.py:49-55]()

## Strategy Examples

### Simple RSI Strategy

This example uses the Relative Strength Index (RSI) indicator to make trading decisions:

```python
def price_event(price, symbol, state: blankly.StrategyState):
    state.variables['history'].append(price)
    rsi = blankly.indicators.rsi(state.variables['history'])
    
    if rsi[-1] < 30 and not state.variables['owns_position']:
        # Buy when RSI is below 30 (oversold)
        buy = blankly.trunc(state.interface.cash/price, 2)
        state.interface.market_order(symbol, side='buy', size=buy)
        state.variables['owns_position'] = True
    elif rsi[-1] > 70 and state.variables['owns_position']:
        # Sell when RSI is above 70 (overbought)
        curr_value = state.interface.account[state.base_asset].available
        state.interface.market_order(symbol, side='sell', size=curr_value)
        state.variables['owns_position'] = False
```

Sources: [examples/rsi.py:4-17]()

### Golden Cross Strategy

This example implements a golden cross strategy that buys when the 50-day moving average crosses above the 200-day moving average:

```python
def price_event(price, symbol, state: StrategyState):
    variables = state.variables
    variables['history'].append(price)

    sma200 = sma(variables['history'], period=200)
    sma50 = sma(variables['history'], period=50)[-len(sma200):]
    diff = sma200 - sma50
    slope_sma50 = (sma50[-1] - sma50[-5]) / 5
    prev_diff = diff[-2]
    curr_diff = diff[-1]
    
    is_cross_up = slope_sma50 > 0 > prev_diff and curr_diff >= 0
    is_cross_down = slope_sma50 < 0 < prev_diff and curr_diff <= 0
    
    if is_cross_up and not variables['owns_position']:
        interface.market_order(symbol, 'buy', int(interface.cash/price))
        variables['owns_position'] = True
    elif is_cross_down and variables['owns_position']:
        interface.market_order(symbol, 'sell', int(interface.account[symbol].available))
        variables['owns_position'] = False
```

Sources: [examples/golden_cross.py:19-41]()

### Machine Learning Strategy

Blankly also supports more advanced strategies using machine learning models:

```python
def price_event(price, symbol, state: StrategyState):
    variables = state.variables
    variables['history'].append(price)
    
    model = variables['model']
    
    # Feature engineering
    rsi_value = rsi(variables['history'], period=14)[-1]
    ma_value = sma(variables['history'], period=50)[-1]
    ma100_value = sma(variables['history'], period=100)[-1]
    
    # Normalize and predict
    features = process_features(rsi_value, ma_value, ma100_value)
    prediction = model.predict_proba(features)[0][1]
    
    # Trade based on prediction
    if prediction > 0.4 and not variables['has_bought']:
        interface.market_order(symbol, 'buy', trunc(interface.cash/price, 8))
        variables['has_bought'] = True
    elif prediction <= 0.4 and variables['has_bought']:
        interface.market_order(symbol, 'sell', interface.account[state.base_asset]['available'])
        variables['has_bought'] = False
```

Sources: [examples/mlp_model.py:32-57]()

## Backtesting Strategies

Backtesting is a critical part of strategy development. Blankly makes it easy to test your strategies on historical data:

```python
# Initialize the strategy
exchange = blankly.CoinbasePro()
strategy = blankly.Strategy(exchange)
strategy.add_price_event(price_event, 'BTC-USD', resolution='1d', init=init)

# Run a backtest
results = strategy.backtest(
    to='1y',                    # Test on the last year of data
    initial_values={'USD': 10000},  # Start with $10,000
    metrics=['sharpe_ratio', 'max_drawdown']  # Optional metrics to calculate
)

# Analyze results
print(results)
```

The key parameters for backtesting are:

| Parameter | Description |
|-----------|-------------|
| `to` | Time period to backtest (e.g., '1y', '6m', '30d') |
| `initial_values` | Starting portfolio values |
| `metrics` | Performance metrics to calculate |

Sources: [examples/rsi.py:40-41](), [examples/golden_cross.py:49](), [examples/macd.py:72]()

## Multi-Symbol Strategies

You can add multiple price events to a single strategy, allowing you to trade multiple assets with the same logic:

```python
# Create a strategy on Alpaca
alpaca = blankly.Alpaca()
strategy = blankly.Strategy(alpaca)

# Add multiple symbols with the same price_event function
strategy.add_price_event(price_event, 'AAPL', resolution='1d', init=init)
strategy.add_price_event(price_event, 'MSFT', resolution='1d', init=init)
strategy.add_price_event(price_event, 'GOOGL', resolution='1d', init=init)

# Backtest across all symbols
results = strategy.backtest(to='1y', initial_values={'USD': 10000})
```

This allows you to easily diversify your strategy across multiple assets.

Sources: [examples/macd.py:64-70](), [examples/golden_cross.py:47-48]()

## Running Strategies Live

To run a strategy live, use the `start()` method instead of `backtest()`:

```python
# Initialize the strategy
exchange = blankly.CoinbasePro()
strategy = blankly.Strategy(exchange)
strategy.add_price_event(price_event, 'BTC-USD', resolution='15m', init=init)

# Start live trading
strategy.start()
```

When running live, the strategy will automatically connect to the exchange, authenticate using your API keys, and execute trades based on your `price_event` function.

For more advanced deployment options, see the [Deployment](#5) section.

Sources: [examples/rsi.py:37-38]()

## Multi-Process Strategies with BlanklyBot

For more advanced use cases, Blankly provides the `BlanklyBot` class that allows running strategies in separate processes:

```mermaid
graph TD
    A["Main Process"] --> B["Portfolio"]
    B --> C["Model 1 (BTC-USD)"]
    B --> D["Model 2 (ETH-USD)"]
    B --> E["Model 3 (AAPL)"]
    
    C --> F["Separate Process"]
    D --> G["Separate Process"]
    E --> H["Separate Process"]
    
    F --> I["Ticker Manager"]
    F --> J["Orderbook Manager"]
    F --> K["Interface"]
```

This approach is useful for:

1. CPU-intensive strategies that need dedicated resources
2. Running multiple independent strategies simultaneously
3. Isolating strategies for better fault tolerance

Sources: [examples/multicore_bot.py](), [blankly/frameworks/multiprocessing/blankly_bot.py]()

## Best Practices

1. **Separate Logic from State**: Keep your trading logic separate from state management by using the `state.variables` dictionary.

2. **Error Handling**: Add error handling to your `price_event` functions to prevent crashes during live trading.

3. **Test Thoroughly**: Always backtest strategies before deploying them live, and test across different market conditions.

4. **Use Reusable Components**: Create reusable functions for indicators and common trading patterns.

5. **Leverage Initialization**: Use the `init` function to load historical data and setup indicators rather than doing it repeatedly in each price event.

6. **Optimize Data Structures**: Use efficient data structures like `deque` for price history to improve performance.

7. **Modularize**: For complex strategies, consider breaking down logic into multiple functions or even separate models.

Sources: [examples/custom_model.py](), [examples/rsi.py](), [examples/mlp_model.py]()

---

