<!-- source: DeepWiki mcp.deepwiki.com · repo wondertrader/wtpy · page 4 Strategy Development · fetched 2026-11-12 -->

# Strategy Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [wtpy/CodeHelper.py](wtpy/CodeHelper.py)
- [wtpy/ContractMgr.py](wtpy/ContractMgr.py)
- [wtpy/CtaContext.py](wtpy/CtaContext.py)
- [wtpy/ExtToolDefs.py](wtpy/ExtToolDefs.py)
- [wtpy/HftContext.py](wtpy/HftContext.py)
- [wtpy/ProductMgr.py](wtpy/ProductMgr.py)
- [wtpy/SelContext.py](wtpy/SelContext.py)
- [wtpy/SessionMgr.py](wtpy/SessionMgr.py)
- [wtpy/StrategyDefs.py](wtpy/StrategyDefs.py)
- [wtpy/WtBtEngine.py](wtpy/WtBtEngine.py)
- [wtpy/WtCoreDefs.py](wtpy/WtCoreDefs.py)
- [wtpy/WtDataDefs.py](wtpy/WtDataDefs.py)
- [wtpy/WtEngine.py](wtpy/WtEngine.py)
- [wtpy/wrapper/WtBtWrapper.py](wtpy/wrapper/WtBtWrapper.py)
- [wtpy/wrapper/WtWrapper.py](wtpy/wrapper/WtWrapper.py)

</details>



This page explains how to develop trading strategies using the WonderTrader Python Framework (wtpy). It covers the strategy classes, lifecycle methods, and the APIs available to interact with market data and execute trades. For information about backtesting strategies, see [Backtesting](#5).

## Strategy Types in wtpy

WonderTrader supports three main types of trading strategies, each designed for specific trading approaches:

| Strategy Type | Description | Base Class | Use Case |
|--------------|-------------|------------|----------|
| CTA | Commodity Trading Advisor | BaseCtaStrategy | Traditional technical analysis strategies with lower frequency trading |
| HFT | High-Frequency Trading | BaseHftStrategy | Ultra-low latency trading with direct market access |
| SEL | Stock Selection | BaseSelStrategy | Portfolio-based stock selection strategies |

Sources: [wtpy/StrategyDefs.py:3-101](wtpy/StrategyDefs.py:3-101), [wtpy/StrategyDefs.py:101-211](wtpy/StrategyDefs.py:101-211), [wtpy/StrategyDefs.py:363-431](wtpy/StrategyDefs.py:363-431)

## Strategy Architecture Overview

```mermaid
classDiagram
    class "BaseCtaStrategy" {
        +name()
        +on_init(context)
        +on_calculate(context)
        +on_tick(context, stdCode, newTick)
        +on_bar(context, stdCode, period, newBar)
        +on_session_begin(context, curTDate)
        +on_session_end(context, curTDate)
    }
    
    class "BaseHftStrategy" {
        +name()
        +on_init(context)
        +on_tick(context, stdCode, newTick)
        +on_bar(context, stdCode, period, newBar)
        +on_session_begin(context, curTDate)
        +on_session_end(context, curTDate)
        +on_channel_ready(context)
        +on_channel_lost(context)
        +on_entrust(context, localid, stdCode, bSucc, msg, userTag)
        +on_order(context, localid, stdCode, isBuy, totalQty, leftQty, price, isCanceled, userTag)
        +on_trade(context, localid, stdCode, isBuy, qty, price, userTag)
    }
    
    class "BaseSelStrategy" {
        +name()
        +on_init(context)
        +on_calculate(context)
        +on_tick(context, stdCode, newTick)
        +on_bar(context, stdCode, period, newBar)
        +on_session_begin(context, curTDate)
        +on_session_end(context, curTDate)
    }
    
    class "CtaContext" {
        +enter_long(stdCode, qty, usertag, limitprice, stopprice)
        +exit_long(stdCode, qty, usertag, limitprice, stopprice)
        +enter_short(stdCode, qty, usertag, limitprice, stopprice)
        +exit_short(stdCode, qty, usertag, limitprice, stopprice)
        +set_position(stdCode, qty, usertag, limitprice, stopprice)
        +get_position(stdCode, bonlyvalid, usertag)
        +get_bars(stdCode, period, count, isMain)
        +get_ticks(stdCode, count)
        +log_text(message, level)
    }
    
    class "HftContext" {
        +buy(stdCode, price, qty, userTag, flag)
        +sell(stdCode, price, qty, userTag, flag)
        +cancel(localid)
        +cancel_all(stdCode, isBuy)
        +get_position(stdCode, bonlyvalid)
        +get_undone(stdCode)
        +get_bars(stdCode, period, count)
        +get_ticks(stdCode, count)
        +log_text(message, level)
    }
    
    class "SelContext" {
        +set_position(stdCode, qty, usertag)
        +get_position(stdCode, bonlyvalid, usertag)
        +get_bars(stdCode, period, count)
        +get_ticks(stdCode, count)
        +log_text(message, level)
    }
    
    "BaseCtaStrategy" --> "CtaContext" : uses
    "BaseHftStrategy" --> "HftContext" : uses
    "BaseSelStrategy" --> "SelContext" : uses
```

Sources: [wtpy/StrategyDefs.py:3-101](wtpy/StrategyDefs.py:3-101), [wtpy/CtaContext.py:8-567](wtpy/CtaContext.py:8-567), [wtpy/HftContext.py:6-396](wtpy/HftContext.py:6-396), [wtpy/SelContext.py:5-275](wtpy/SelContext.py:5-275)

## Strategy Development Process

The process of developing a trading strategy in wtpy follows these general steps:

1. **Choose a strategy type**: Determine whether you need a CTA, HFT, or SEL strategy based on your trading approach
2. **Create a strategy class**: Inherit from the appropriate base class (BaseCtaStrategy, BaseHftStrategy, or BaseSelStrategy)
3. **Implement required callback methods**: At minimum, implement `on_init` and the main calculation methods
4. **Initialize data and indicators**: Set up data subscriptions and prepare indicators in the `on_init` method
5. **Define trading logic**: Implement your trading logic in `on_calculate`, `on_bar`, or `on_tick` methods
6. **Register the strategy**: Add the strategy to the engine using appropriate methods

```mermaid
flowchart TD
    start["Start Strategy Development"] --> choose["Choose Strategy Type"]
    choose --> inherit["Inherit from Base Strategy Class"]
    inherit --> implement["Implement Required Methods"]
    implement --> onInit["Implement on_init():\n- Subscribe to data\n- Initialize indicators\n- Load historical data"]
    implement --> onCalc["Implement on_calculate():\n- Main strategy logic\n- Generate signals"]
    implement --> onBar["Implement on_bar():\n- Handle bar events\n- Update indicators"]
    implement --> onTick["Implement on_tick():\n- Handle tick data\n- Real-time decision making"]
    onInit --> register["Register Strategy with Engine"]
    onCalc --> register
    onBar --> register
    onTick --> register
    register --> test["Test in Backtest Engine"]
    test --> deploy["Deploy to Live Trading"]
```

Sources: [wtpy/StrategyDefs.py:3-101](wtpy/StrategyDefs.py:3-101), [wtpy/StrategyDefs.py:101-211](wtpy/StrategyDefs.py:101-211), [wtpy/StrategyDefs.py:363-431](wtpy/StrategyDefs.py:363-431)

## Strategy Base Classes

### BaseCtaStrategy

The `BaseCtaStrategy` class is the foundation for traditional technical analysis strategies. It provides the following key methods:

| Method | Description |
|--------|-------------|
| `__init__(name)` | Constructor that sets the strategy name |
| `name()` | Returns the strategy name |
| `on_init(context)` | Called when strategy is initialized, used for data preparation |
| `on_calculate(context)` | Called when K-line closes, the main calculation method |
| `on_tick(context, stdCode, newTick)` | Called for each new tick received |
| `on_bar(context, stdCode, period, newBar)` | Called when a new K-line is formed |
| `on_session_begin(context, curTDate)` | Called at the beginning of a trading session |
| `on_session_end(context, curTDate)` | Called at the end of a trading session |
| `on_backtest_end(context)` | Called when a backtest is complete (only in backtest mode) |

Sources: [wtpy/StrategyDefs.py:3-101](wtpy/StrategyDefs.py:3-101)

### BaseHftStrategy

The `BaseHftStrategy` class is designed for high-frequency trading with additional methods for handling detailed market data and order management:

| Method | Description |
|--------|-------------|
| `__init__(name)` | Constructor that sets the strategy name |
| `name()` | Returns the strategy name |
| `on_init(context)` | Called when strategy is initialized |
| `on_tick(context, stdCode, newTick)` | Called for each new tick received |
| `on_bar(context, stdCode, period, newBar)` | Called when a new K-line is formed |
| `on_order_queue(context, stdCode, newOrdQue)` | Called for order queue updates |
| `on_order_detail(context, stdCode, newOrdDtl)` | Called for detailed order information |
| `on_transaction(context, stdCode, newTrans)` | Called for each transaction |
| `on_channel_ready(context)` | Called when trading channel is ready |
| `on_channel_lost(context)` | Called when trading channel is lost |
| `on_entrust(context, localid, stdCode, bSucc, msg, userTag)` | Called when an order is submitted |
| `on_order(context, localid, stdCode, isBuy, totalQty, leftQty, price, isCanceled, userTag)` | Called when an order status changes |
| `on_trade(context, localid, stdCode, isBuy, qty, price, userTag)` | Called when a trade is executed |

Sources: [wtpy/StrategyDefs.py:101-211](wtpy/StrategyDefs.py:101-211)

### BaseSelStrategy

The `BaseSelStrategy` class is used for portfolio-based stock selection strategies:

| Method | Description |
|--------|-------------|
| `__init__(name)` | Constructor that sets the strategy name |
| `name()` | Returns the strategy name |
| `on_init(context)` | Called when strategy is initialized |
| `on_calculate(context)` | Called periodically for portfolio rebalancing |
| `on_tick(context, stdCode, newTick)` | Called for each new tick received |
| `on_bar(context, stdCode, period, newBar)` | Called when a new K-line is formed |
| `on_session_begin(context, curTDate)` | Called at the beginning of a trading session |
| `on_session_end(context, curTDate)` | Called at the end of a trading session |

Sources: [wtpy/StrategyDefs.py:363-431](wtpy/StrategyDefs.py:363-431)

## Strategy Context Objects

Strategy contexts are the bridge between strategies and the trading engine. They provide methods for accessing market data, placing orders, and managing positions.

```mermaid
flowchart LR
    subgraph "Strategy Layer"
        strategy["User Strategy"]
    end
    
    subgraph "Context Layer"
        ctaContext["CtaContext"]
        hftContext["HftContext"]
        selContext["SelContext"]
    end
    
    subgraph "Wrapper Layer"
        wrapper["WtWrapper/WtBtWrapper"]
    end
    
    subgraph "Engine Layer"
        engine["WtEngine/WtBtEngine"]
    end
    
    subgraph "C++ Core Layer"
        cppCore["C++ Core Libraries"]
    end
    
    strategy -->|"Uses"| ctaContext
    strategy -->|"Uses"| hftContext
    strategy -->|"Uses"| selContext
    
    ctaContext -->|"Calls"| wrapper
    hftContext -->|"Calls"| wrapper
    selContext -->|"Calls"| wrapper
    
    wrapper -->|"Interfaces with"| engine
    engine -->|"Uses"| cppCore
```

Sources: [wtpy/CtaContext.py:8-567](wtpy/CtaContext.py:8-567), [wtpy/HftContext.py:6-396](wtpy/HftContext.py:6-396), [wtpy/SelContext.py:5-275](wtpy/SelContext.py:5-275)

### CtaContext

The `CtaContext` provides the following key methods for CTA strategies:

#### Data Access Methods
- `get_bars(stdCode, period, count, isMain)`: Get historical K-line data
- `get_ticks(stdCode, count)`: Get tick data
- `get_price(stdCode)`: Get the latest price
- `get_all_position()`: Get all current positions
- `get_position(stdCode, bonlyvalid, usertag)`: Get position for a specific contract

#### Order Management Methods
- `set_position(stdCode, qty, usertag, limitprice, stopprice)`: Set target position
- `enter_long(stdCode, qty, usertag, limitprice, stopprice)`: Enter long position
- `exit_long(stdCode, qty, usertag, limitprice, stopprice)`: Exit long position
- `enter_short(stdCode, qty, usertag, limitprice, stopprice)`: Enter short position
- `exit_short(stdCode, qty, usertag, limitprice, stopprice)`: Exit short position

#### Other Utility Methods
- `log_text(message, level)`: Output log message
- `get_date()`: Get current date
- `get_time()`: Get current time
- `get_raw_code(stdCode)`: Get the actual contract code for a continuous contract
- `sub_ticks(stdCode)`: Subscribe to tick data

Sources: [wtpy/CtaContext.py:132-567](wtpy/CtaContext.py:132-567)

### HftContext

The `HftContext` provides methods specifically designed for high-frequency trading:

#### Data Access Methods
- `get_bars(stdCode, period, count)`: Get historical K-line data
- `get_ticks(stdCode, count)`: Get tick data
- `get_order_queue(stdCode, count)`: Get order queue data
- `get_order_detail(stdCode, count)`: Get detailed order data
- `get_transaction(stdCode, count)`: Get transaction data

#### Order Management Methods
- `buy(stdCode, price, qty, userTag, flag)`: Submit a buy order
- `sell(stdCode, price, qty, userTag, flag)`: Submit a sell order
- `cancel(localid)`: Cancel a specific order
- `cancel_all(stdCode, isBuy)`: Cancel all orders for a contract

Sources: [wtpy/HftContext.py:132-396](wtpy/HftContext.py:132-396)

### SelContext

The `SelContext` provides methods for portfolio management:

#### Data Access Methods
- `get_bars(stdCode, period, count)`: Get historical K-line data
- `get_ticks(stdCode, count)`: Get tick data
- `get_position(stdCode, bonlyvalid, usertag)`: Get position for a specific stock

#### Position Management Methods
- `set_position(stdCode, qty, usertag)`: Set target position for a stock

Sources: [wtpy/SelContext.py:143-275](wtpy/SelContext.py:143-275)

## Strategy Lifecycle

The lifecycle of a strategy in wtpy includes several key events:

```mermaid
sequenceDiagram
    participant Engine as "WtEngine/WtBtEngine"
    participant Wrapper as "WtWrapper/WtBtWrapper"
    participant Context as "CtaContext/HftContext/SelContext"
    participant Strategy as "User Strategy"
    
    Engine->>Wrapper: initialize engine
    Wrapper->>Context: create context
    Context->>Strategy: on_init()
    
    loop Trading Session
        Engine->>Context: on_session_begin(date)
        Context->>Strategy: on_session_begin(context, date)
        
        loop Trading Day
            alt Tick Data
                Engine->>Wrapper: on_tick(id, code, tick)
                Wrapper->>Context: on_tick(code, tick)
                Context->>Strategy: on_tick(context, code, tick)
            end
            
            alt Bar Data
                Engine->>Wrapper: on_bar(id, code, period, bar)
                Wrapper->>Context: on_bar(code, period, bar)
                Context->>Strategy: on_bar(context, code, period, bar)
            end
            
            alt CTA/SEL Strategy
                Engine->>Wrapper: on_calculate(id, date, time)
                Wrapper->>Context: on_calculate()
                Context->>Strategy: on_calculate(context)
            end
        end
        
        Engine->>Context: on_session_end(date)
        Context->>Strategy: on_session_end(context, date)
    end
    
    alt Backtest Mode
        Engine->>Context: on_backtest_end()
        Context->>Strategy: on_backtest_end(context)
    end
```

Sources: [wtpy/wrapper/WtBtWrapper.py:107-118](wtpy/wrapper/WtBtWrapper.py:107-118), [wtpy/wrapper/WtWrapper.py:107-117](wtpy/wrapper/WtWrapper.py:107-117), [wtpy/WtBtEngine.py:448-466](wtpy/WtBtEngine.py:448-466)

## Data Access in Strategies

wtpy provides several methods to access market data within strategies:

### Historical Data Access
For historical data preparation in `on_init()`:
- `prepare_bars(stdCode, period, count)`: Load historical K-line data
- `get_bars(stdCode, period, count)`: Get K-line data as numpy array
- `get_ticks(stdCode, count)`: Get tick data as numpy array

### Real-time Data Subscription
For real-time data processing:
- `sub_ticks(stdCode)`: Subscribe to tick data
- `sub_bar_events(stdCode, period)`: Subscribe to K-line closing events

### Data Structures
Data is returned in specialized numpy array wrappers:
- `WtNpKline`: Wrapper for K-line data with properties like `opens`, `highs`, `lows`, `closes`, `volumes`
- `WtNpTicks`: Wrapper for tick data

Sources: [wtpy/CtaContext.py:246-291](wtpy/CtaContext.py:246-291), [wtpy/HftContext.py:168-246](wtpy/HftContext.py:168-246), [wtpy/WtDataDefs.py:36-138](wtpy/WtDataDefs.py:36-138)

## Position and Order Management

### CTA Strategy Order Methods

CTA strategies can use the following methods for position management:

1. **Target Position Mode**:
   - `set_position(stdCode, qty, usertag, limitprice, stopprice)`: Set a target position for a contract

2. **Direct Order Mode**:
   - `enter_long(stdCode, qty, usertag, limitprice, stopprice)`: Enter a long position
   - `exit_long(stdCode, qty, usertag, limitprice, stopprice)`: Exit a long position
   - `enter_short(stdCode, qty, usertag, limitprice, stopprice)`: Enter a short position
   - `exit_short(stdCode, qty, usertag, limitprice, stopprice)`: Exit a short position

### HFT Strategy Order Methods

HFT strategies use more granular order methods:

1. **Direct Order Methods**:
   - `buy(stdCode, price, qty, userTag, flag)`: Place a buy order with detailed parameters
   - `sell(stdCode, price, qty, userTag, flag)`: Place a sell order with detailed parameters

2. **Order Management**:
   - `cancel(localid)`: Cancel a specific order by local ID
   - `cancel_all(stdCode, isBuy)`: Cancel all buy/sell orders for a specific contract

### Position Query Methods

All strategy types can query positions using:
- `get_position(stdCode, bonlyvalid, usertag)`: Get position for a specific contract
- `get_all_position()`: Get all current positions

Sources: [wtpy/CtaContext.py:319-367](wtpy/CtaContext.py:319-367), [wtpy/HftContext.py:335-396](wtpy/HftContext.py:335-396)

## Example Strategy Implementation

Here's a simplified example of a CTA strategy implementation:

```python
from wtpy import BaseCtaStrategy, CtaContext

class DemoStrategy(BaseCtaStrategy):
    
    def __init__(self, name):
        BaseCtaStrategy.__init__(self, name)
        
        # Strategy parameters
        self.period = "m5"       # 5-minute K-line
        self.bar_cnt = 60        # Number of bars to load
        self.sma_period = 20     # SMA period
        
    def on_init(self, context:CtaContext):
        """
        Called when strategy is initialized
        """
        context.stra_log_text("DemoStrategy initialing...")
        
        # Subscribe to bar closing events
        context.stra_sub_bar_events("CFFEX.IF.HOT", self.period)
        
        # Load historical bars for calculation
        context.stra_prepare_bars("CFFEX.IF.HOT", self.period, self.bar_cnt)
        
        context.stra_log_text("DemoStrategy initialized")
        
    def on_calculate(self, context:CtaContext):
        """
        Main calculation method, called when K-line closes
        """
        context.stra_log_text("on_calculate called")
        
        # Get historical bars
        bars = context.stra_get_bars("CFFEX.IF.HOT", self.period, self.bar_cnt)
        if bars is None:
            return
        
        # Calculate indicators
        closes = bars.closes
        sma = sum(closes[-self.sma_period:]) / self.sma_period
        
        # Get current position
        curr_pos = context.stra_get_position("CFFEX.IF.HOT")
        
        # Trading logic
        if closes[-1] > sma and curr_pos <= 0:
            # Bullish signal, go long
            context.stra_enter_long("CFFEX.IF.HOT", 1, "enter_long_signal")
            context.stra_log_text("Long signal triggered")
        elif closes[-1] < sma and curr_pos >= 0:
            # Bearish signal, go short
            context.stra_enter_short("CFFEX.IF.HOT", 1, "enter_short_signal")
            context.stra_log_text("Short signal triggered")
```

Sources: [wtpy/StrategyDefs.py:3-101](wtpy/StrategyDefs.py:3-101), [wtpy/CtaContext.py:8-567](wtpy/CtaContext.py:8-567)

## Registering Strategies with the Engine

After implementing a strategy, you need to register it with the appropriate engine for execution:

### For Backtesting
```python
from wtpy import WtBtEngine, EngineType
from strategies.demo_strategy import DemoStrategy

# Create backtest engine
engine = WtBtEngine(EngineType.ET_CTA)

# Initialize engine with data directory and config file
engine.init("./data/", "configbt.yaml")

# Set backtest period
engine.configBacktest(202101010930, 202112311500)

# Create and add strategy
strategy = DemoStrategy("demo")
engine.set_cta_strategy(strategy, slippage=1)

# Run backtest
engine.run_backtest()
```

### For Live Trading
```python
from wtpy import WtEngine, EngineType
from strategies.demo_strategy import DemoStrategy

# Create live trading engine
engine = WtEngine(EngineType.ET_CTA)

# Initialize engine with data directory and config file
engine.init("./data/", "config.yaml")

# Create and add strategy
strategy = DemoStrategy("demo")
engine.add_cta_strategy(strategy)

# Run the engine
engine.run()
```

Sources: [wtpy/WtBtEngine.py:371-382](wtpy/WtBtEngine.py:371-382), [wtpy/WtEngine.py:388-396](wtpy/WtEngine.py:388-396)

## Strategy Development Best Practices

1. **Separation of Signal Generation and Execution**: Keep your signal generation logic separate from execution logic for easier testing and maintenance.

2. **Risk Management**: Implement proper risk management within your strategies, such as position sizing and stop-loss mechanisms.

3. **Error Handling**: Add appropriate error handling to prevent strategy crashes during execution.

4. **Logging**: Use `context.log_text()` to log important events and debug information.

5. **Data Preprocessing**: Preprocess and validate data before making trading decisions.

6. **Parameter Optimization**: Test different parameter sets to find optimal values (see [Strategy Optimizers](#8.1)).

7. **Backtest First**: Always backtest strategies thoroughly before deploying to live trading.

8. **Performance Monitoring**: Monitor strategy performance regularly and adjust as needed.

Sources: [wtpy/CtaContext.py:170-176](wtpy/CtaContext.py:170-176), [wtpy/WtBtEngine.py:371-382](wtpy/WtBtEngine.py:371-382)

---

