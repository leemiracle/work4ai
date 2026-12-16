<!-- source: DeepWiki mcp.deepwiki.com · repo akfamily/akquant · page 3 Strategy Development · fetched 2026-11-12 -->

# Strategy Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [docs/en/guide/strategy.md](docs/en/guide/strategy.md)
- [docs/en/reference/api.md](docs/en/reference/api.md)
- [docs/zh/guide/strategy.md](docs/zh/guide/strategy.md)
- [docs/zh/reference/api.md](docs/zh/reference/api.md)
- [pyproject.toml](pyproject.toml)
- [python/akquant/backtest/engine.py](python/akquant/backtest/engine.py)
- [python/akquant/strategy.py](python/akquant/strategy.py)
- [python/akquant/strategy_trading_api.py](python/akquant/strategy_trading_api.py)
- [tests/test_engine.py](tests/test_engine.py)
- [tests/test_strategy_extras.py](tests/test_strategy_extras.py)

</details>



## Purpose and Scope

This page provides a comprehensive guide to developing quantitative trading strategies within AKQuant. AKQuant uses an event-driven hybrid Rust-Python architecture where user strategies inherit from `Strategy` (`[python/akquant/strategy.py:218-350]`) and respond to market events dispatched by the engine (`[python/akquant/backtest/engine.py:30-114]`). 

As a parent overview, this page introduces the core strategy development patterns and links out to dedicated child pages for deep technical dives:

- **3.1 Strategy Class**: Base class design, lifecycle callbacks (`on_bar`, `on_start`, `on_stop`, `on_pre_open`, etc.), and scheduler. For details, see [Strategy Class](#3.1).
- **3.2 Trading API**: Execution methods (`buy`, `sell`, `short`, `cover`, `order_target_percent`, `rebalance_weights`), order modification, and sizers. For details, see [Trading API](#3.2).
- **3.3 Data Access**: Historical bar/tick access via `get_history()`, `get_history_df()`, rolling windows, and feed replay. For details, see [Data Access](#3.3).
- **3.4 Indicators and Features**: Declarative `self.I()` API, built-in Rust indicators, TA-Lib compatibility, and `bar.extra` factors. For details, see [Indicators and Features](#3.4).
- **3.5 Strategy Examples**: Reference strategy implementations including SMA crossover, grid trading, ATR breakout, and momentum rotation. For details, see [Strategy Examples](#3.5).
- **3.6 Strategy Loader and ParamModel**: Plugin loading systems (`strategy_loader`) and parameter validation DSL (`ParamModel`). For details, see [Strategy Loader and ParamModel](#3.6).

Sources: `[python/akquant/strategy.py:218-350]`, `[python/akquant/backtest/engine.py:30-114]`, `[docs/zh/guide/strategy.md:1-63]()`

---

## Strategy Architecture and Execution Flow

Strategies interact with the underlying Rust execution engine through `StrategyContext` bindings (`[python/akquant/akquant.py]`) and event handlers managed by `StrategyHandler` (`[src/engine/strategy_handler.rs]`). 

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User Strategy Class"] --> B["Lifecycle Callbacks"]
        B --> C["Order Placement"]
    end

    subgraph "Code Entity Space"
        D["Strategy (python/akquant/strategy.py)"] --> E["_on_bar_event() / on_bar()"]
        E --> F["StrategyContext (akquant.akquant)"]
        F --> G["buy() / sell() / order_target_percent()"]
    end

    A -.-> D
    B -.-> E
    C -.-> G
```
Title: "Strategy Architecture Mapping"

Sources: `[python/akquant/strategy.py:218-235]`, `[python/akquant/strategy_trading_api.py:33-191]()`

### Event-Driven Callback Lifecycle

The engine dispatches events chronologically through a multi-stage pipeline, invoking user callbacks defined on the `Strategy` class.

```mermaid
sequenceDiagram
    participant Engine as "Engine (src/engine/)"
    participant Handler as "StrategyHandler"
    participant Strat as "Strategy (python/akquant/strategy.py)"
    participant Ctx as "StrategyContext"

    Engine->>Handler: "dispatch_bar_event()"
    Handler->>Strat: "__init__() / on_start()"
    loop Event Loop
        Engine->>Handler: "on_bar / on_tick / on_timer"
        Handler->>Strat: "_on_bar_event(bar, ctx)"
        Strat->>Ctx: "get_position(symbol)"
        Strat->>Strat: "on_bar(bar)"
        Strat->>Ctx: "buy(symbol, quantity)"
    end
    Engine->>Handler: "on_stop()"
    Handler->>Strat: "on_stop()"
```
Title: "Strategy Event Dispatch Lifecycle"

Sources: `[python/akquant/strategy.py:572-692]`, `[docs/zh/guide/strategy.md:20-61]()`

---

## 3.1 Strategy Class

The `Strategy` base class (`[python/akquant/strategy.py:218-350]`) provides core state properties (`self.symbol`, `self.current_bar`, `self.position`, `self.portfolio`) and lifecycle hooks. Key callbacks include `on_start()`, `on_bar()`, `on_tick()`, `on_order()`, `on_trade()`, and `on_pre_open()`.

For comprehensive documentation on class inheritance, scheduling decorators (`@schedule`), and framework hooks, see [Strategy Class](#3.1).

Sources: `[python/akquant/strategy.py:218-350]`, `[docs/zh/guide/strategy.md:20-96]()`

---

## 3.2 Trading API

Strategies execute trades via high-level helper functions defined in `[python/akquant/strategy_trading_api.py]()` exposed directly on the strategy instance:

- **Order Creation**: `self.buy()`, `self.sell()`, `self.short()`, `self.cover()` (`[python/akquant/strategy_trading_api.py:123-203]()`).
- **Target Rebalancing**: `self.order_target_percent()`, `self.order_target_value()`, `self.rebalance_weights()` (`[python/akquant/strategy_trading_api.py:178-192]()`).
- **Position Queries**: `self.get_position()`, `self.get_available_position()`, `self.get_positions()` (`[python/akquant/strategy_trading_api.py:49-67]()`).

```mermaid
graph TD
    subgraph "Trading API Methods"
        API1["buy() / sell()"]
        API2["order_target_percent()"]
        API3["rebalance_weights()"]
    end

    subgraph "Execution Layer"
        EX["StrategyContext (akquant.akquant)"]
        RM["RiskManager (src/risk/)"]
        OM["OrderManager (src/order/)"]
    end

    API1 --> EX
    API2 --> EX
    API3 --> EX
    EX --> RM
    RM --> OM
```
Title: "Trading API to Engine Execution Flow"

For details on sizers, order cancellation, and group management, see [Trading API](#3.2).

Sources: `[python/akquant/strategy_trading_api.py:33-203]`, `[docs/zh/reference/api.md:14-95]()`

---

## 3.3 Data Access

Strategies access historical market data for indicators and lookback computations without leaving the fast execution boundary. 

- **History Retrieval**: `self.get_history(symbol, count)` and `self.get_history_df(symbol, count)` return zero-copy NumPy arrays or Pandas DataFrames (`[python/akquant/strategy_history.py]()`).
- **Rolling Windows**: Managed via `self.set_rolling_window()` or `subscribe_bars()`.

For full details on dual-stream history and feed replay, see [Data Access](#3.3).

Sources: `[python/akquant/strategy.py:79-84]`, `[docs/zh/guide/strategy.md]()`

---

## 3.4 Indicators and Features

AKQuant offers both built-in Rust indicators and a flexible Python declarative layer (`self.I()`). 

- **Declarative Indicators**: Wrap user-defined functions or technical primitives using `self.I(talib.SMA, self.close, timeperiod=30)` (`[python/akquant/indicator_script.py]()`).
- **Custom Factors**: Attach arbitrary attributes or data streams via `bar.extra` or precomputed factor tables.

For information on the TA-Lib compatibility layer and intrabar indicators, see [Indicators and Features](#3.4).

Sources: `[python/akquant/indicator_script.py:1-61]`, `[docs/zh/guide/strategy.md]()`

---

## 3.5 Strategy Examples

AKQuant includes a comprehensive examples directory (`examples/`) showcasing standard and advanced trading topologies. Common patterns include:
- SMA Crossover (`examples/01_quickstart.py`)
- Grid Trading (`examples/strategies/`)
- ATR Breakout & OCO Bracket Orders
- Multi-Asset Momentum Rotation (`examples/strategies/09_stock_momentum_rotation_after_bar.py`)

For full code listings and implementation walkthroughs, see [Strategy Examples](#3.5).

Sources: `[tests/test_engine.py:34-170]`, `[examples/]`

---

## 3.6 Strategy Loader and ParamModel

Strategies can be instantiated dynamically or validated programmatically:
- **Strategy Loader**: The `strategy_loader` plugin system supports loading strategies from file paths, raw bytes, or module entrypoints (`[python/akquant/strategy_loader.py]()`).
- **ParamModel DSL**: Strategy parameters are declared using `ParamModel` and typed descriptors (e.g., `IntParam`, `FloatParam`), supporting automatic schema export, validation, and grid search integration (`[python/akquant/params.py]()`).

For details on parameter parsing and plugin specifications, see [Strategy Loader and ParamModel](#3.6).

Sources: `[python/akquant/strategy_loader.py]`, `[python/akquant/params.py:1-56]`, `[pyproject.toml:54-60]()`

---

