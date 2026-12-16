<!-- source: DeepWiki mcp.deepwiki.com · repo edtechre/pybroker · page 7 Execution Context · fetched 2026-11-12 -->

# Execution Context

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/pybroker/context.py](src/pybroker/context.py)
- [src/pybroker/portfolio.py](src/pybroker/portfolio.py)
- [src/pybroker/strategy.py](src/pybroker/strategy.py)
- [tests/test_context.py](tests/test_context.py)
- [tests/test_portfolio.py](tests/test_portfolio.py)
- [tests/test_strategy.py](tests/test_strategy.py)

</details>



The Execution Context system provides the interface through which user-defined strategy functions interact with PyBroker's backtesting engine. Context objects encapsulate market data, portfolio state, and order placement capabilities, giving strategies controlled access to the system during per-bar execution [src/pybroker/context.py:1-2]().

This page provides an overview of the context architecture and lifecycle. For detailed API documentation of `ExecContext` methods and properties, see [ExecContext API](#7.1). For information about position sizing with `PosSizeContext`, see [Position Sizing](#7.2). To understand how contexts fit into the overall strategy execution flow, see [Execution Lifecycle](#3.4).

## Context Class Hierarchy

PyBroker provides context classes that serve different roles during strategy execution:

```mermaid
classDiagram
    class BaseContext {
        +StrategyConfig config
        +Portfolio _portfolio
        +ColumnScope _col_scope
        +IndicatorScope _ind_scope
        +ModelInputScope _input_scope
        +PredictionScope _pred_scope
        +PendingOrderScope _pending_order_scope
        +total_equity: Decimal
        +cash: Decimal
        +total_margin: Decimal
        +total_market_value: Decimal
        +win_rate: Decimal
        +loss_rate: Decimal
        +orders() Iterator~Order~
        +trades() Iterator~Trade~
        +positions() Iterator~Position~
        +long_positions() Iterator~Position~
        +short_positions() Iterator~Position~
        +pos() Optional~Position~
        +indicator() NDArray
        +preds() NDArray
        +input() DataFrame
        +model() Any
        +calc_target_shares() Decimal
    }
    
    class ExecContext {
        +str symbol
        +datetime dt
        +NDArray date
        +NDArray open
        +NDArray high
        +NDArray low
        +NDArray close
        +NDArray volume
        +NDArray vwap
        +Mapping session
        +Optional buy_shares
        +Optional sell_shares
        +Optional buy_fill_price
        +Optional sell_fill_price
        +Optional buy_limit_price
        +Optional sell_limit_price
        +Optional hold_bars
        +Optional score
        +Optional stop_loss
        +Optional stop_loss_pct
        +Optional stop_profit
        +Optional stop_profit_pct
        +Optional stop_trailing
        +Optional stop_trailing_pct
        +foreign() BarData
        +sell_all_shares()
        +cover_all_shares()
        +long_pos() Optional~Position~
        +short_pos() Optional~Position~
        +cancel_pending_order() bool
        +cancel_all_pending_orders()
        +cancel_stop() bool
        +cancel_stops()
        +to_result() Optional~ExecResult~
    }
    
    class PosSizeContext {
        +Mapping~str,Mapping~ sessions
        +signals() Iterator~ExecSignal~
        +set_shares() void
    }
    
    class ExecResult {
        +str symbol
        +datetime64 date
        +buy_fill_price
        +sell_fill_price
        +Optional score
        +Optional hold_bars
        +Optional buy_shares
        +Optional buy_limit_price
        +Optional sell_shares
        +Optional sell_timeout_bars
        +Optional long_stops
        +Optional short_stops
        +bool cover
        +Optional pending_order_id
    }
    
    class ExecSignal {
        +int id
        +str symbol
        +Decimal shares
        +Optional score
        +BarData bar_data
        +Literal type
    }
    
    BaseContext <|-- ExecContext
    BaseContext <|-- PosSizeContext
    ExecContext ..> ExecResult : creates
    PosSizeContext ..> ExecSignal : yields
```

**Sources:** [src/pybroker/context.py:62-156](), [src/pybroker/context.py:415-517](), [src/pybroker/context.py:536-1395]()

| Class | Purpose | Used By |
|-------|---------|---------|
| `BaseContext` | Provides common functionality for accessing portfolio state, indicators, model predictions, and positions | All context types inherit from this [src/pybroker/context.py:536-538]() |
| `ExecContext` | Main context for user strategy functions (`exec_fn`), provides bar data access and order placement capabilities | Strategy execution functions, before_exec hooks, after_exec hooks [src/pybroker/context.py:536-540]() |
| `PosSizeContext` | Context for position sizing handlers, provides access to all pending buy/sell signals across symbols | Position sizing handler (`pos_size_handler`) [src/pybroker/context.py:415-419]() |
| `ExecResult` | Data class capturing all signals and configuration set on an `ExecContext` during execution | Internal - returned by `ExecContext.to_result()` [src/pybroker/context.py:63-120]() |
| `ExecSignal` | Represents a single buy or sell signal with associated metadata | Yielded by `PosSizeContext.signals()` [src/pybroker/context.py:393-413]() |

---

## Context Integration in Strategy Execution

The following diagram shows how contexts flow through the per-bar execution loop:

Diagram: Context Flow in Strategy Execution
```mermaid
flowchart TB
    subgraph "Strategy Execution Loop"
        BarLoop["For each bar (date)"]
        
        subgraph "Before Execution Phase"
            CreateBefore["Create BaseContext"]
            CallBefore["Call before_exec_fn(ctx)"]
        end
        
        subgraph "Symbol Execution Phase"
            SymLoop["For each symbol"]
            CreateExec["Create ExecContext for symbol"]
            SetData["set_exec_ctx_data(ctx, date)"]
            CallExec["Call exec_fn(ctx)"]
            ToResult["ctx.to_result() → ExecResult"]
            CollectResults["Collect ExecResults"]
        end
        
        subgraph "After Execution Phase"
            CreateAfter["Create BaseContext"]
            CallAfter["Call after_exec_fn(ctx)"]
        end
        
        subgraph "Position Sizing Phase"
            RankSignals["Rank signals by score"]
            CreatePosSize["Create PosSizeContext"]
            SetPosData["set_pos_size_ctx_data(ctx, buy_results, sell_results)"]
            CallPosSize["Call pos_size_handler(ctx)"]
            GetShares["Retrieve modified shares via ctx._signal_shares"]
        end
        
        subgraph "Order Placement Phase"
            ScheduleOrders["Schedule orders with buy_delay/sell_delay"]
            ExecuteOrders["Portfolio.buy()/sell()"]
        end
        
        BarLoop --> CreateBefore
        CreateBefore --> CallBefore
        CallBefore --> SymLoop
        SymLoop --> CreateExec
        CreateExec --> SetData
        SetData --> CallExec
        CallExec --> ToResult
        ToResult --> CollectResults
        CollectResults --> SymLoop
        SymLoop --> CreateAfter
        CreateAfter --> CallAfter
        CallAfter --> RankSignals
        RankSignals --> CreatePosSize
        CreatePosSize --> SetPosData
        SetPosData --> CallPosSize
        CallPosSize --> GetShares
        GetShares --> ScheduleOrders
        ScheduleOrders --> ExecuteOrders
    end
```

**Sources:** [src/pybroker/strategy.py:1-100](), [src/pybroker/context.py:415-534]()

---

## Data Access Through Contexts

Contexts serve as the primary interface between strategy logic and PyBroker's internal data structures. The following diagram illustrates how contexts access different data sources:

Diagram: Context Data Access Paths
```mermaid
flowchart LR
    subgraph "Context Layer"
        ExecCtx["ExecContext"]
        PosCtx["PosSizeContext"]
    end
    
    subgraph "Scope Layer"
        ColScope["ColumnScope"]
        IndScope["IndicatorScope"]
        InputScope["ModelInputScope"]
        PredScope["PredictionScope"]
        PendingScope["PendingOrderScope"]
    end
    
    subgraph "Portfolio Layer"
        Portfolio["Portfolio"]
        Positions["long_positions/short_positions"]
        Orders["orders deque"]
        Trades["trades deque"]
    end
    
    subgraph "Model Storage"
        TrainedModels["models: Mapping[ModelSymbol, TrainedModel]"]
    end
    
    ExecCtx -->|"fetch(symbol, col, end_index)"| ColScope
    ExecCtx -->|"fetch(symbol, name, end_index)"| IndScope
    ExecCtx -->|"fetch(symbol, model, end_index)"| InputScope
    ExecCtx -->|"fetch(symbol, model, end_index)"| PredScope
    ExecCtx -->|"orders(symbol)"| PendingScope
    ExecCtx -->|"equity, cash, margin"| Portfolio
    ExecCtx -->|"long_pos(), short_pos()"| Positions
    ExecCtx -->|"orders(), trades()"| Orders
    ExecCtx -->|"orders(), trades()"| Trades
    ExecCtx -->|"model(name, symbol)"| TrainedModels
    
    PosCtx -->|"signals() → ExecSignal"| ColScope
    PosCtx -->|"Same access as ExecCtx"| IndScope
    PosCtx -->|"Same access as ExecCtx"| Portfolio
```

**Sources:** [src/pybroker/context.py:58-79](), [src/pybroker/context.py:283-326](), [src/pybroker/context.py:698-765]()

### Data Scope Boundaries

Contexts enforce boundaries on data access:

| Data Type | Access Scope | Notes |
|-----------|--------------|-------|
| Bar Data (OHLCV) | All bars up to current `end_index` | Accessed via `ctx.open`, `ctx.close`, etc. Arrays sorted chronologically [src/pybroker/context.py:683-765]() |
| Indicators | All values up to current bar | Retrieved via `ctx.indicator(name)` [src/pybroker/context.py:767-789]() |
| Model Predictions | All predictions up to current bar | Retrieved via `ctx.preds(model_name)` [src/pybroker/context.py:791-815]() |
| Model Inputs | Feature DataFrame up to current bar | Retrieved via `ctx.input(model_name)` [src/pybroker/context.py:817-826]() |
| Foreign Symbol Data | All bars up to current date | Retrieved via `ctx.foreign(symbol, col)` [src/pybroker/context.py:850-878]() |
| Portfolio State | Current snapshot | `ctx.total_equity`, `ctx.cash`, etc. [src/pybroker/context.py:619-681]() |
| Positions | Currently open positions | `ctx.long_pos()`, `ctx.positions()` [src/pybroker/context.py:328-391]() |
| Orders/Trades | All completed orders/trades | `ctx.orders()`, `ctx.trades()` [src/pybroker/context.py:328-391]() |

**Sources:** [src/pybroker/context.py:328-391](), [src/pybroker/context.py:619-878]()

---

## Child Pages

For detailed information on specific execution context capabilities, refer to the following child pages:

- [ExecContext API](#7.1) — Reference for ExecContext methods and properties: indicators, predictions, positions, scores, target shares, and order placement.
- [Position Sizing](#7.2) — Explain PosSizeContext and position sizing handlers for portfolio-level risk management.

**Sources:** [src/pybroker/context.py:1-2]()

---

