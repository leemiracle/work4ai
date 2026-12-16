<!-- source: DeepWiki mcp.deepwiki.com · repo kernc/backtesting.py · page 3 Strategy Development · fetched 2026-11-12 -->

# Strategy Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backtesting/lib.py](backtesting/lib.py)
- [doc/examples/Strategies Library.py](doc/examples/Strategies Library.py)

</details>



This page provides a comprehensive guide to developing trading strategies using the backtesting.py framework. It covers the fundamental concepts, patterns, and best practices for implementing custom strategies from simple to complex implementations.

For information about specialized strategy base classes (SignalStrategy, TrailingStrategy), see [Built-in Strategy Types](#3.1). For details on using technical indicators, see [Technical Indicators](#3.2). For parameter optimization techniques, see [Strategy Optimization](#3.3).

---

## Overview of Strategy Development

A trading strategy in backtesting.py is implemented by subclassing the `Strategy` base class and overriding two abstract methods: `init()` and `next()`. The `Strategy` class provides the interface between your trading logic and the backtesting engine, exposing market data, order placement methods, and position information.

The core workflow is:
1. **Initialization** (`init()`): Declare indicators and precompute vectorized calculations [backtesting/backtesting.py:125-179]().
2. **Iteration** (`next()`): Execute trading logic bar-by-bar as new data becomes available [backtesting/backtesting.py:196-210]().
3. **Order execution**: Place buy/sell orders that are managed by the internal broker simulator [backtesting/backtesting.py:216-268]().
4. **Position tracking**: Monitor open trades and manage stop-loss/take-profit levels [backtesting/backtesting.py:304-323]().

Sources: [backtesting/backtesting.py:40-323]()

---

## Strategy Base Class Architecture

```mermaid
classDiagram
    class Strategy {
        <<abstract>>
        -_broker: _Broker
        -_data: _Data
        -_params: dict
        -_indicators: list
        +init()* 
        +next()* 
        +I(func, *args, **kwargs) np.ndarray
        +buy(size, limit, stop, sl, tp, tag) Order
        +sell(size, limit, stop, sl, tp, tag) Order
        +data: _Data
        +position: Position
        +orders: Tuple[Order]
        +trades: Tuple[Trade]
        +closed_trades: Tuple[Trade]
        +equity: float
    }
    
    class UserStrategy {
        +init()
        +next()
        +param1: float
        +param2: int
    }
    
    class SignalStrategy {
        +set_signal(entry_size, exit_portion)
        +next()
    }
    
    class TrailingStrategy {
        +set_atr_periods(periods)
        +set_trailing_sl(n_atr)
        +set_trailing_pct(pct)
        +next()
    }
    
    Strategy <|-- UserStrategy
    Strategy <|-- SignalStrategy
    Strategy <|-- TrailingStrategy
    UserStrategy --|> SignalStrategy : can extend
    UserStrategy --|> TrailingStrategy : can extend
```

**Strategy Class Hierarchy**

The `Strategy` base class is abstract and requires subclasses to implement `init()` and `next()`. Users create custom strategies by extending `Strategy` directly [backtesting/backtesting.py:40-42]() or by building upon specialized base classes like `SignalStrategy` [backtesting/lib.py:375-377]() or `TrailingStrategy` [backtesting/lib.py:447-449]().

Sources: [backtesting/backtesting.py:40-323](), [backtesting/lib.py:375-507]()

---

## Strategy Lifecycle and Execution Flow

```mermaid
sequenceDiagram
    participant BT as "Backtest"
    participant Broker as "_Broker"
    participant Strat as "Strategy"
    participant Data as "_Data"
    
    Note over BT,Data: Initialization Phase
    BT->>Strat: "__init__(broker, data, params)"
    BT->>Strat: "init()"
    activate Strat
    Strat->>Strat: "I(SMA, data.Close, 50)"
    Strat->>Strat: "I(RSI, data.Close, 14)"
    Note over Strat: Declare all indicators
    deactivate Strat
    BT->>Data: "_update()"
    
    Note over BT,Data: Iteration Phase (for each bar)
    loop For bar i = start to end
        BT->>Data: "_set_length(i+1)"
        Note over Data: Reveal data up to bar i
        BT->>Broker: "next()"
        activate Broker
        Broker->>Broker: "_process_orders()"
        Note over Broker: Execute pending orders
        deactivate Broker
        BT->>Strat: "next()"
        activate Strat
        Strat->>Data: "data.Close[-1]"
        Strat->>Strat: Check trading conditions
        alt Entry signal
            Strat->>Broker: "buy(size=0.5, sl=100)"
            Broker-->>Strat: "Order"
        else Exit signal
            Strat->>Strat: "position.close()"
        end
        deactivate Strat
    end
    
    Note over BT,Data: Finalization
    BT->>Broker: Get closed_trades
    BT->>BT: "compute_stats()"
```

**Strategy Execution Lifecycle**

The backtest engine orchestrates strategy execution through distinct phases. During initialization, `init()` is called once [backtesting/backtesting.py:1312](). Then, for each bar in the data, the broker processes pending orders [backtesting/backtesting.py:1335]() before `next()` is invoked with gradually revealed data [backtesting/backtesting.py:1342]().

Sources: [backtesting/backtesting.py:1256-1369](), [backtesting/backtesting.py:854-1093]()

---

## The Strategy.init() Method

The `init()` method is called once at the beginning of the backtest. Its primary purposes are:

| Purpose | Description | Example |
|---------|-------------|---------|
| **Declare indicators** | Use `Strategy.I()` to register technical indicators | `self.sma = self.I(SMA, self.data.Close, 20)` |
| **Vectorized computation** | Precompute values that don't depend on iterative state | `self.signals = (pd.Series(sma1) > sma2)` |
| **Initialize state** | Set up instance variables for tracking | `self.entry_bar = None` |
| **Parameter validation** | Check parameter validity early | `assert self.n1 < self.n2` |

### Indicator Declaration with Strategy.I()

The `I()` method wraps indicator functions and manages their lifecycle [backtesting/backtesting.py:125-179](). It ensures indicators are gradually revealed in `next()`, matching the progressive data disclosure pattern.

```python
def I(self, func: Callable, *args, 
      name=None, plot=True, overlay=None, 
      color=None, scatter=False, **kwargs) -> np.ndarray
```

Key characteristics:
- `func` must return an array of the same length as the data [backtesting/backtesting.py:145-146]().
- Indicators with NaN warm-up values delay backtest start until all indicators are valid [backtesting/backtesting.py:118-122]().
- Returns an array that can be indexed like `self.sma[-1]` for the most recent value [backtesting/backtesting.py:179]().
- Automatically plotted unless `plot=False` [backtesting/backtesting.py:133-134]().

Sources: [backtesting/backtesting.py:74-179](), [backtesting/backtesting.py:182-194]()

---

## The Strategy.next() Method

The `next()` method is called iteratively for each bar of data [backtesting/backtesting.py:1342](). This is where trading decisions are made based on the current market state.

```mermaid
graph TB
    subgraph "Strategy.next() Execution"
        Start["next() called"]
        CheckData["Access data via self.data"]
        CheckIndicators["Check indicator values"]
        CheckPosition["Examine self.position"]
        
        Decision{"Trading condition?"}
        
        EntryLong["self.buy(size, sl, tp)"]
        EntryShort["self.sell(size, sl, tp)"]
        ExitPosition["self.position.close()"]
        ModifySL["trade.sl = new_value"]
        NoAction["No action"]
        
        End["Return to backtest loop"]
    end
    
    Start --> CheckData
    CheckData --> CheckIndicators
    CheckIndicators --> CheckPosition
    CheckPosition --> Decision
    
    Decision -->|"Enter long"| EntryLong
    Decision -->|"Enter short"| EntryShort
    Decision -->|"Exit position"| ExitPosition
    Decision -->|"Modify stops"| ModifySL
    Decision -->|"No signal"| NoAction
    
    EntryLong --> End
    EntryShort --> End
    ExitPosition --> End
    ModifySL --> End
    NoAction --> End
```

**Strategy.next() Decision Flow**

Each call to `next()` provides access to market data up to the current bar. The strategy examines this data, evaluates indicators, checks position status [backtesting/backtesting.py:304-307](), and makes trading decisions.

### Data Access in next()

Within `next()`, data arrays appear to grow incrementally [backtesting/backtesting.py:270-271]():

| Access Pattern | Meaning | Example |
|----------------|---------|---------|
| `self.data.Close[-1]` | Most recent close price | Current bar's close |
| `self.data.Close[-2]` | Previous close price | One bar ago |
| `self.data.Close` | All data up to current bar | Array of length `i+1` at bar `i` |
| `len(self.data.Close)` | Number of bars seen so far | Increases each iteration |

Sources: [backtesting/backtesting.py:196-210](), [backtesting/backtesting.py:270-302]()

---

## Implementing a Complete Strategy

Example of a typical strategy implementation:

```python
class MyStrategy(Strategy):
    # Class-level parameters (optimizable)
    fast_period = 10
    slow_period = 20
    
    def init(self):
        # Declare indicators using Strategy.I()
        self.sma1 = self.I(SMA, self.data.Close, self.fast_period)
        self.sma2 = self.I(SMA, self.data.Close, self.slow_period)
        
    def next(self):
        # Access current values
        if crossover(self.sma1, self.sma2):
            self.buy()
        elif crossover(self.sma2, self.sma1):
            self.position.close()
```

### Strategy Parameter System

Parameters are defined as class attributes [backtesting/backtesting.py:64-67]() and can be overridden at runtime [backtesting/backtesting.py:1287-1290]():

```python
# Run with custom parameters
stats = Backtest(data, MyStrategy).run(fast_period=5, slow_period=30)

# Optimize parameters
stats = Backtest(data, MyStrategy).optimize(
    fast_period=range(5, 20, 5),
    slow_period=range(20, 50, 10)
)
```

Sources: [backtesting/backtesting.py:64-72](), [backtesting/backtesting.py:1256-1305]()

---

## Order Placement and Execution

```mermaid
graph LR
    subgraph "Order Types"
        Market["Market Order<br/>limit=None, stop=None"]
        Limit["Limit Order<br/>limit=price"]
        Stop["Stop Order<br/>stop=price"]
        StopLimit["Stop-Limit Order<br/>stop=price, limit=price"]
    end
    
    subgraph "Order Placement"
        Buy["Strategy.buy()"]
        Sell["Strategy.sell()"]
    end
    
    subgraph "Contingent Orders"
        SL["Stop-Loss<br/>sl=price"]
        TP["Take-Profit<br/>tp=price"]
    end
    
    subgraph "Execution"
        Broker["_Broker._process_orders()"]
        Trade["Trade created"]
    end
    
    Buy --> Market
    Buy --> Limit
    Buy --> Stop
    Buy --> StopLimit
    Sell --> Market
    Sell --> Limit
    Sell --> Stop
    Sell --> StopLimit
    
    Buy --> SL
    Buy --> TP
    Sell --> SL
    Sell --> TP
    
    Market --> Broker
    Limit --> Broker
    Stop --> Broker
    StopLimit --> Broker
    
    Broker --> Trade
    
    SL -.->|"Attached to"| Trade
    TP -.->|"Attached to"| Trade
```

### Order Placement Methods

The `Strategy` class provides two methods for placing orders:

**`buy(size, limit=None, stop=None, sl=None, tp=None, tag=None)`** [backtesting/backtesting.py:216-240]()
- Places a long order.
- If `size` is between 0 and 1, it's interpreted as a fraction of available equity [backtesting/backtesting.py:221-222]().

**`sell(size, limit=None, stop=None, sl=None, tp=None, tag=None)`** [backtesting/backtesting.py:242-268]()
- Places a short order. Same size semantics as `buy()`.

### Order Execution Timing

| Configuration | Market Order Fills At | Other Orders Fill When |
|---------------|----------------------|----------------------|
| `trade_on_close=False` (default) | Next bar's open [backtesting/backtesting.py:1269]() | Price condition met [backtesting/backtesting.py:905]() |
| `trade_on_close=True` | Current bar's close [backtesting/backtesting.py:1269]() | Price condition met [backtesting/backtesting.py:905]() |

Sources: [backtesting/backtesting.py:216-268](), [backtesting/backtesting.py:782-1093]()

---

## Position and Trade Management

```mermaid
graph TB
    subgraph "Position Access"
        StrategyPosition["self.position"]
        PosSize["position.size<br/>(+ long, - short)"]
        PosPL["position.pl"]
        PosPLPct["position.pl_pct"]
        PosIsLong["position.is_long"]
        PosIsShort["position.is_short"]
        PosClose["position.close(portion)"]
    end
    
    subgraph "Trade Access"
        StrategyTrades["self.trades<br/>(active)"]
        StrategyClosedTrades["self.closed_trades<br/>(settled)"]
        
        Trade1["Trade"]
        TradeSize["trade.size"]
        TradeEntry["trade.entry_price"]
        TradeExit["trade.exit_price"]
        TradeSL["trade.sl<br/>(read/write)"]
        TradeTP["trade.tp<br/>(read/write)"]
        TradeClose["trade.close(portion)"]
        TradeTag["trade.tag"]
    end
    
    subgraph "Order Access"
        StrategyOrders["self.orders<br/>(pending)"]
        Order1["Order"]
        OrderCancel["order.cancel()"]
    end
    
    StrategyPosition --> PosSize
    StrategyPosition --> PosPL
    StrategyPosition --> PosPLPct
    StrategyPosition --> PosIsLong
    StrategyPosition --> PosIsShort
    StrategyPosition --> PosClose
    
    StrategyTrades --> Trade1
    Trade1 --> TradeSize
    Trade1 --> TradeEntry
    Trade1 --> TradeExit
    Trade1 --> TradeSL
    Trade1 --> TradeTP
    Trade1 --> TradeClose
    Trade1 --> TradeTag
    
    StrategyOrders --> Order1
    Order1 --> OrderCancel
```

### Position Object

The `self.position` property aggregates information about all active trades [backtesting/backtesting.py:304-307]():

```python
if self.position:  # True if position exists
    print(f"Position size: {self.position.size}")
    if self.position.is_long:
        self.position.close(portion=0.5)  # Close half [backtesting/backtesting.py:388-397]()
```

### Individual Trades

Access individual trades through `self.trades` [backtesting/backtesting.py:314-317]():

```python
for trade in self.trades:
    # Modify stop-loss dynamically
    trade.sl = self.data.Close[-1] * 0.98  [backtesting/backtesting.py:465-483]()
```

Sources: [backtesting/backtesting.py:304-323](), [backtesting/backtesting.py:346-397](), [backtesting/backtesting.py:403-558](), [backtesting/backtesting.py:560-741]()

---

## Data Access Patterns

### The _Data Object

The `self.data` property provides access to OHLCV data [backtesting/backtesting.py:270-302]():

| Property | Type | Description |
|----------|------|-------------|
| `data.Open` | array | Open prices [backtesting/backtesting.py:284]() |
| `data.Close` | array | Close prices [backtesting/backtesting.py:293]() |
| `data.index` | DatetimeIndex | Time index [backtesting/backtesting.py:301-302]() |
| `data.pip` | float | Minimum price increment [backtesting/backtesting.py:299-300]() |

### Pandas Series Access

Convert arrays to Pandas Series for advanced operations:

```python
def init(self):
    # Access as pandas Series [backtesting/backtesting.py:270-271]()
    close_series = self.data.Close.s
```

Sources: [backtesting/backtesting.py:270-302](), [backtesting/lib.py:207-212]()

---

## Integration with Composable Base Classes

The framework provides specialized strategy base classes in `backtesting.lib` [backtesting/lib.py:1-3]():

### Extending SignalStrategy

For vectorized, signal-based strategies [backtesting/lib.py:375-445]():

```python
from backtesting.lib import SignalStrategy

class MySignalStrategy(SignalStrategy):
    def init(self):
        super().init() # Important! [doc/examples/Strategies Library.py:85]()
        self.set_signal(entry_size=my_signals) [backtesting/lib.py:421-432]()
```

### Extending TrailingStrategy

For automatic trailing stop management [backtesting/lib.py:447-507]():

```python
from backtesting.lib import TrailingStrategy

class MyTrailingStrategy(TrailingStrategy):
    def init(self):
        super().init()
        self.set_trailing_sl(2) # Trail 2x ATR [backtesting/lib.py:495-507]()
```

Sources: [backtesting/lib.py:375-507](), [doc/examples/Strategies Library.py:33-85]()

---

