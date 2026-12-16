<!-- source: DeepWiki mcp.deepwiki.com · repo jesse-ai/jesse · page 4 Strategy Development · fetched 2026-11-12 -->

# Strategy Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jesse/controllers/auth_controller.py](jesse/controllers/auth_controller.py)
- [jesse/controllers/strategy_controller.py](jesse/controllers/strategy_controller.py)
- [jesse/services/api.py](jesse/services/api.py)
- [jesse/services/auth.py](jesse/services/auth.py)
- [jesse/services/broker.py](jesse/services/broker.py)
- [jesse/services/strategy_handler/ExampleStrategy/__init__.py](jesse/services/strategy_handler/ExampleStrategy/__init__.py)
- [jesse/services/strategy_handler/__init__.py](jesse/services/strategy_handler/__init__.py)
- [jesse/strategies/Strategy.py](jesse/strategies/Strategy.py)
- [jesse/strategies/TestWithoutCancelMethod/__init__.py](jesse/strategies/TestWithoutCancelMethod/__init__.py)
- [jesse/testing_utils.py](jesse/testing_utils.py)
- [tests/test_backtest.py](tests/test_backtest.py)
- [tests/test_broker.py](tests/test_broker.py)
- [tests/test_parent_strategy.py](tests/test_parent_strategy.py)

</details>



This page provides a comprehensive guide to developing trading strategies in Jesse. It covers the core `Strategy` base class, its lifecycle, required and optional methods, and how strategies interact with the trading system. For specific topics: creating and managing strategies via CLI/API, see [Creating and Managing Strategies](#4.1); for technical indicators usage, see [Technical Indicators](#4.2); for detailed order submission methods, see [Broker Interface and Order Submission](#4.3).

---

## Strategy Base Class

All trading strategies in Jesse must inherit from the `Strategy` abstract base class. This class provides the framework for defining entry/exit logic, managing positions, and interacting with market data.

**Class Definition**: `jesse.strategies.Strategy` [jesse/strategies/Strategy.py:25]()

The Strategy class is initialized with core attributes and provides access to:
- Current and historical price data (`candles`, `current_candle`, `price`)
- Position information (`position`, `is_long`, `is_short`, `is_close`)
- Order management (`buy`, `sell`, `stop_loss`, `take_profit`)
- Broker interface for submitting orders (`broker`)
- Technical indicators (`jesse.indicators`)
- Market context (`exchange`, `symbol`, `timeframe`)
- Machine Learning data recording (`record_features`, `record_label`) [jesse/strategies/Strategy.py:93-135]()

Sources: [jesse/strategies/Strategy.py:25-135]()

---

## Required vs Optional Methods

### Required Methods

Every strategy must implement these abstract methods:

| Method | Return Type | Purpose |
|--------|-------------|---------|
| `should_long()` | `bool` | Determines if the strategy should open a long position |
| `go_long()` | `None` | Defines the entry orders for a long position by setting `self.buy` |

### Optional Methods

| Method | Return Type | Purpose | Default Behavior |
|--------|-------------|---------|------------------|
| `should_short()` | `bool` | Determines if the strategy should open a short position | Returns `False` |
| `go_short()` | `None` | Defines the entry orders for a short position | Does nothing |
| `should_cancel_entry()` | `bool` | Whether to cancel pending entry orders | Returns `True` |
| `before()` | `None` | Executes before strategy logic on each candle | Does nothing |
| `after()` | `None` | Executes after strategy logic on each candle | Does nothing |
| `update_position()` | `None` | Updates stop-loss/take-profit while position is open | Does nothing |
| `on_open_position(order)` | `None` | Callback when position opens | Does nothing |
| `on_close_position(order)` | `None` | Callback when position closes | Does nothing |
| `on_increased_position(order)` | `None` | Callback when position size increases | Does nothing |
| `on_reduced_position(order)` | `None` | Callback when position size reduces | Does nothing |
| `on_cancel()` | `None` | Callback when entry orders are cancelled | Does nothing |
| `filters()` | `list` | Returns list of filter functions to validate entries | Returns `[]` |
| `hyperparameters()` | `list` | Defines optimizable parameters | Returns `[]` |
| `terminate()` | `None` | Cleanup logic at backtest end | Does nothing |

Sources: [jesse/strategies/Strategy.py:6-20](), [jesse/services/strategy_handler/ExampleStrategy/__init__.py:6-19]()

---

## Strategy Lifecycle

The strategy execution follows a well-defined lifecycle on each new candle:

```mermaid
flowchart TD
    NewCandle["New Candle Received"]
    Before["before() method"]
    CheckPosition{"Position Open?"}
    
    UpdatePos["update_position() method"]
    DetectMod["_detect_and_handle_entry_and_exit_modifications()"]
    
    CheckClose{"Position Closed?"}
    ShouldCancel{"should_cancel_entry()?"}
    CancelOrders["Cancel Entry Orders"]
    OnCancel["on_cancel() callback"]
    
    CheckEntry{"Has Entry Orders?"}
    ShouldLong["should_long()"]
    ShouldShort["should_short()"]
    
    ExecLong["_execute_long()"]
    GoLong["go_long() method"]
    PrepBuy["Prepare buy orders"]
    ExecFilters["Execute filters()"]
    SubmitBuy["Submit buy orders"]
    
    ExecShort["_execute_short()"]
    GoShort["go_short() method"]
    PrepSell["Prepare sell orders"]
    SubmitSell["Submit sell orders"]
    
    After["after() method"]
    Done["Done"]
    
    NewCandle --> Before
    Before --> CheckPosition
    
    CheckPosition -->|Yes| UpdatePos
    UpdatePos --> DetectMod
    DetectMod --> After
    
    CheckPosition -->|No| CheckClose
    CheckClose -->|Has Entry Orders| ShouldCancel
    CheckClose -->|No Entry Orders| CheckEntry
    
    ShouldCancel -->|True| CancelOrders
    CancelOrders --> OnCancel
    OnCancel --> CheckEntry
    ShouldCancel -->|False| After
    
    CheckEntry -->|No| ShouldLong
    CheckEntry -->|Yes| After
    
    ShouldLong -->|True| ExecLong
    ShouldLong -->|False| ShouldShort
    
    ExecLong --> GoLong
    GoLong --> PrepBuy
    PrepBuy --> ExecFilters
    ExecFilters -->|Pass| SubmitBuy
    ExecFilters -->|Fail| After
    SubmitBuy --> After
    
    ShouldShort -->|True| ExecShort
    ShouldShort -->|False| After
    
    ExecShort --> GoShort
    GoShort --> PrepSell
    PrepSell --> ExecFilters
    SubmitSell --> After
    
    After --> Done
```

**Key Execution Points**:

1. **Before Phase**: The `before()` method executes first, allowing pre-processing or indicator calculations.
2. **Position Management**: If position is open, `update_position()` is called to modify stop-loss/take-profit.
3. **Entry Cancellation**: If position is closed but entry orders exist, `should_cancel_entry()` determines whether to cancel them.
4. **Entry Signal Detection**: If no position and no entry orders, `should_long()` and `should_short()` are checked.
5. **Order Definition**: If entry signal fires, `go_long()` or `go_short()` defines the orders via `self.buy` or `self.sell`.
6. **Filter Validation**: The `filters()` list is executed; any filter returning `False` prevents order submission.
7. **Order Submission**: Valid orders are submitted to the broker.
8. **After Phase**: The `after()` method executes last for any cleanup or logging.

Sources: [jesse/strategies/Strategy.py:76-81](), [jesse/services/strategy_handler/ExampleStrategy/__init__.py:6-19]()

---

## Order Definition Format

### Entry Orders

When defining entry orders in `go_long()` or `go_short()`, set `self.buy` or `self.sell` to one of these formats:

**Single Order**:
```python
self.buy = (quantity, price)  # Tuple of (qty, price)
```

**Multiple Orders**:
```python
self.buy = [
    (quantity1, price1),
    (quantity2, price2),
    (quantity3, price3)
]
```

**Order Type Determination** (automatic by `Broker`):
- If `price ≈ current_price`: MARKET order [jesse/services/broker.py:97-105]()
- If `price > current_price` (for buy) or `price < current_price` (for sell): STOP order [jesse/services/broker.py:120-129]()
- If `price < current_price` (for buy) or `price > current_price` (for sell): LIMIT order [jesse/services/broker.py:108-117]()

### Exit Orders

Stop-loss and take-profit can be defined in `go_long()`/`go_short()` (futures only) or `on_open_position()`:

```python
def go_long(self):
    self.buy = 1, self.price
    self.stop_loss = 1, self.price * 0.98  # 2% stop loss
    self.take_profit = 1, self.price * 1.05  # 5% take profit
```

**Multiple Exit Points**:
```python
self.take_profit = [
    (0.5, self.price * 1.03),  # Take 50% profit at 3%
    (0.5, self.price * 1.06)   # Take remaining 50% at 6%
]
```

Sources: [jesse/strategies/Strategy.py:49-56](), [jesse/services/broker.py:78-131]()

---

## Creating a New Strategy

### File Structure

Strategies are organized in the `strategies/` directory, with each strategy in its own subdirectory:

```
strategies/
├── MyStrategy/
│   └── __init__.py
├── AnotherStrategy/
│   └── __init__.py
└── ExampleStrategy/
    └── __init__.py
```

### Template Strategy

The framework provides an `ExampleStrategy` template [jesse/services/strategy_handler/ExampleStrategy/__init__.py:1-20]().

### Strategy Generation and Management

Jesse provides several ways to manage strategies via the `strategy_controller`:

| Operation | Endpoint | Internal Service |
|-----------|----------|------------------|
| **Create** | `POST /strategy/make` | `strategy_handler.generate(name)` [jesse/services/strategy_handler/__init__.py:6]() |
| **Get All** | `GET /strategy/all` | `strategy_handler.get_strategies()` [jesse/services/strategy_handler/__init__.py:39]() |
| **Save** | `POST /strategy/save` | `strategy_handler.save_strategy(name, content)` [jesse/services/strategy_handler/__init__.py:76]() |
| **Delete** | `POST /strategy/delete` | `strategy_handler.delete_strategy(name)` [jesse/services/strategy_handler/__init__.py:162]() |
| **Import** | `POST /strategy/import` | `strategy_handler.import_strategy(name, code)` [jesse/services/strategy_handler/__init__.py:119]() |

The `import_strategy` function handles sanitization of strategy names, removing non-alphanumeric characters to ensure valid directory paths [jesse/services/strategy_handler/__init__.py:122-128]().

Sources: [jesse/controllers/strategy_controller.py:22-103](), [jesse/services/strategy_handler/__init__.py:1-183]()

---

## Machine Learning Integration

The `Strategy` class includes built-in methods for gathering data for Machine Learning models:

- **`record_features(features_dict)`**: Records independent variables (e.g., RSI, MACD) for the current candle [jesse/strategies/Strategy.py:93-112]().
- **`record_label(name, value)`**: Records the target variable (e.g., trade profit) and associates it with the previously recorded features [jesse/strategies/Strategy.py:114-132]().
- **`export_ml_data(directory)`**: Exports all recorded data points to a CSV file in an `ml_data` subdirectory [jesse/strategies/Strategy.py:136-162]().

Sources: [jesse/strategies/Strategy.py:93-162]()

---

## Broker Interface and Order Submission

Strategies interact with the exchange through a `Broker` instance. The `Broker` translates high-level strategy intents into specific order types.

```mermaid
graph TD
    subgraph "Strategy Logic"
        S["Strategy Instance"]
    end
    
    subgraph "Broker Service"
        B["Broker Class"]
        B_Buy["buy_at()"]
        B_Sell["sell_at()"]
        B_Reduce["reduce_position_at()"]
    end
    
    subgraph "API Driver Space"
        API["API Class"]
        D_Mkt["market_order()"]
        D_Lim["limit_order()"]
        D_Stp["stop_order()"]
    end

    S -->|qty, price| B_Buy
    S -->|qty, price| B_Reduce
    
    B_Buy -->|sides.BUY| API
    B_Reduce -->|reduce_only=True| API
    
    API --> D_Mkt
    API --> D_Lim
    API --> D_Stp
```

**Key Broker Methods**:
- `buy_at(qty, price)`: Submits a limit buy order [jesse/services/broker.py:63]().
- `sell_at(qty, price)`: Submits a limit sell order [jesse/services/broker.py:36]().
- `reduce_position_at(qty, price, current_price)`: Intelligently selects between MARKET, LIMIT, or STOP orders to reduce an existing position [jesse/services/broker.py:78]().
- `cancel_all_orders()`: Cancels all active orders for the symbol [jesse/services/broker.py:157]().

Sources: [jesse/services/broker.py:10-162](), [jesse/services/api.py:34-88]()

---

## Testing Strategies

Jesse provides comprehensive utilities for testing strategy behavior:

- **`single_route_backtest`**: Runs a backtest for a single strategy on a specific trend (up/down) [jesse/testing_utils.py:62-87]().
- **`two_routes_backtest`**: Tests interactions between two different strategies/symbols [jesse/testing_utils.py:90-108]().
- **`test_broker.py`**: Validates order execution, fee calculations, and margin management [tests/test_broker.py:82-203]().

Sources: [jesse/testing_utils.py:1-135](), [tests/test_broker.py:1-203]()

---

