<!-- source: DeepWiki mcp.deepwiki.com · repo goldmansachs/gs-quant · page 6 Backtesting Framework · fetched 2026-11-12 -->

# Backtesting Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gs_quant/backtests/actions.py](gs_quant/backtests/actions.py)
- [gs_quant/backtests/backtest_objects.py](gs_quant/backtests/backtest_objects.py)
- [gs_quant/backtests/equity_vol_engine.py](gs_quant/backtests/equity_vol_engine.py)
- [gs_quant/backtests/generic_engine.py](gs_quant/backtests/generic_engine.py)
- [gs_quant/backtests/generic_engine_action_impls.py](gs_quant/backtests/generic_engine_action_impls.py)
- [gs_quant/backtests/strategy_systematic.py](gs_quant/backtests/strategy_systematic.py)
- [gs_quant/backtests/triggers.py](gs_quant/backtests/triggers.py)
- [gs_quant/documentation/04_backtesting/examples/03_GenericEngine/040314_gradual_entries.ipynb](gs_quant/documentation/04_backtesting/examples/03_GenericEngine/040314_gradual_entries.ipynb)
- [gs_quant/target/backtests.py](gs_quant/target/backtests.py)
- [gs_quant/test/backtest/test_backtest_eq_vol_engine.py](gs_quant/test/backtest/test_backtest_eq_vol_engine.py)
- [gs_quant/test/backtest/test_generic_engine.py](gs_quant/test/backtest/test_generic_engine.py)

</details>



This page introduces the two backtesting approaches available in gs-quant and explains when to use each. It covers the high-level architecture, key abstractions, and how the components relate. For detailed documentation of individual components, see:

- [Generic Engine](#6.1)
- [Systematic Strategies](#6.2)
- [Triggers and Actions](#6.3)
- [Portfolio Optimization and Hedging](#6.4)
- [Cross-Asset Backtesting](#6.5)

---

## Overview

The backtesting framework in gs-quant supports simulating trading strategies over historical date ranges. Two distinct engines exist, designed for different use cases:

| Engine | Primary Class | Use Case |
|---|---|---|
| **Generic Engine** | `GenericEngine` | Arbitrary multi-asset strategies defined via triggers and actions; local Python execution using the pricing API |
| **Systematic Strategy / Equity Vol Engine** | `StrategySystematic` / `EquityVolEngine` | Structured volatility flow strategies (equity options, FX options, IR swaptions); delegates to the Marquee backtest service |

A third engine, `PredefinedAssetEngine`, supports backtesting with pre-loaded price data for liquid, non-derivative instruments without calling the pricing API.

All engines share the same `Strategy` abstraction: a set of _triggers_ that fire on conditions, each attached to one or more _actions_ that modify a portfolio.

---

## Architecture

**Figure 1: Backtesting Framework — Major Components**

```mermaid
graph TD
    subgraph "User_Code"
        U["Strategy(triggers, initial_portfolio)"]
    end

    subgraph "gs_quant/backtests/"
        GE["GenericEngine\n.run_backtest()"]
        EVE["EquityVolEngine\n.run_backtest()"]
        SS["StrategySystematic\n.backtest()"]
        BT["BackTest\n(result object)"]
        TRIG["Trigger hierarchy\n(DateTrigger, PeriodicTrigger,\nMktTrigger, StrategyRiskTrigger)"]
        ACT["Action hierarchy\n(AddTradeAction, HedgeAction,\nExitTradeAction, AddScaledTradeAction)"]
        DS["DataSource\n(GenericDataSource, GsDataSource)"]
        TCM["TransactionModel\n(Constant, Scaled, Aggregate)"]
    end

    subgraph "API_Layer"
        XAPI["GsBacktestXassetApi\n.calculate_basic_backtest()"]
        GSBT["GsBacktestApi\n.run_backtest()"]
    end

    subgraph "gs_quant/markets/"
        PC["PricingContext / HistoricalPricingContext"]
        PORT["Portfolio"]
    end

    U --> GE
    U --> EVE
    U --> SS

    GE --> TRIG
    GE --> ACT
    GE --> BT
    GE --> PC
    GE --> PORT

    EVE --> SS
    SS --> XAPI
    SS --> GSBT

    TRIG --> DS
    ACT --> TCM
```

Sources: [gs_quant/backtests/generic_engine.py:89-155](), [gs_quant/backtests/strategy_systematic.py:64-182](), [gs_quant/backtests/equity_vol_engine.py:146-210]()

---

## The Two Main Engines

### Generic Engine

`GenericEngine` is a fully local, event-driven backtesting engine located in [gs_quant/backtests/generic_engine.py]().

It simulates a strategy by:
1. Building a date schedule from `start`, `end`, `frequency`, or an explicit list of `states` [gs_quant/backtests/generic_engine.py:137-155]()
2. On each date, evaluating every trigger's `has_triggered()` condition [gs_quant/backtests/triggers.py:122-138]()
3. Dispatching matched triggers to the corresponding action implementation via `GenericEngineActionFactory` [gs_quant/backtests/generic_engine.py:70-87]()
4. Pricing the resulting portfolio on every date using `PricingContext` and `HistoricalPricingContext` [gs_quant/backtests/generic_engine.py:110-135]()
5. Tracking cash flows, transaction costs, and mark-to-market values in the `BackTest` result object [gs_quant/backtests/backtest_objects.py:93-120]()

The engine supports any instrument priceable by the GS risk API. Transaction costs can be modeled as fixed (`ConstantTransactionModel`), proportional (`ScaledTransactionModel`), or composed (`AggregateTransactionModel`) [gs_quant/backtests/backtest_objects.py:393-438]().

**When to use:** Custom multi-asset strategies (FX options, IR swaps, FX forwards, etc.), strategies that require path-dependent logic, or any use case where the exact trigger/action sequence needs to be controlled at the Python level.

### Systematic Strategy / Equity Vol Engine

`StrategySystematic` in [gs_quant/backtests/strategy_systematic.py]() provides a higher-level interface for volatility-flow backtests. It:

1. Accepts one or more underlier instruments (equity options, FX options, IR swaptions) [gs_quant/backtests/strategy_systematic.py:64-91]()
2. Packages them into a `BasicBacktestRequest` with `BacktestTradingParameters`, transaction cost configuration, and optional hedge settings [gs_quant/backtests/strategy_systematic.py:101-182]()
3. Delegates execution to the Marquee xasset backtesting service via `GsBacktestXassetApi.calculate_basic_backtest()` [gs_quant/backtests/strategy_systematic.py:23-24]()
4. Returns a `BacktestResult` with risk time series, portfolio history, and trade events [gs_quant/backtests/equity_vol_engine.py:96-143]()

`EquityVolEngine` in [gs_quant/backtests/equity_vol_engine.py]() wraps `StrategySystematic` with validation logic. It accepts a `Strategy` defined with the standard trigger/action model and converts it to a `StrategySystematic` call, enforcing constraints like supported instrument types and trigger structure [gs_quant/backtests/equity_vol_engine.py:146-210]().

**When to use:** Structured equity/FX/IR vol flow strategies (rolling options, delta-hedged positions, variance swaps). The service handles pricing and roll logic server-side, providing faster execution and GS-calibrated models.

---

## Shared Strategy Abstraction

Both engines consume the same `Strategy` object from `gs_quant.backtests.strategy`.

**Figure 2: Strategy, Trigger, and Action Class Hierarchy**

```mermaid
classDiagram
    class Strategy {
        +initial_portfolio
        +triggers: List~Trigger~
    }

    class Trigger {
        +trigger_requirements: TriggerRequirements
        +actions: List~Action~
        +has_triggered(state, backtest) TriggerInfo
    }

    class TriggerRequirements {
        +has_triggered(state, backtest) TriggerInfo
        +get_trigger_times() List~date~
    }

    class PeriodicTriggerRequirements {
        +start_date
        +end_date
        +frequency: str
    }

    class MktTriggerRequirements {
        +data_source: DataSource
        +trigger_level: float
        +direction: TriggerDirection
    }

    class RiskTriggerRequirements {
        +risk: RiskMeasure
        +trigger_level: float
        +direction: TriggerDirection
    }

    class Action {
        +name: str
        +transaction_cost: TransactionModel
    }

    class AddTradeAction {
        +priceables
        +trade_duration
    }

    class AddScaledTradeAction {
        +priceables
        +scaling_type: ScalingActionType
        +scaling_level
        +scaling_risk: RiskMeasure
    }

    class HedgeAction {
        +risk: RiskMeasure
        +priceables
        +trade_duration
    }

    Strategy --> Trigger
    Trigger --> TriggerRequirements
    Trigger --> Action
    TriggerRequirements <|-- PeriodicTriggerRequirements
    TriggerRequirements <|-- MktTriggerRequirements
    TriggerRequirements <|-- RiskTriggerRequirements
    Action <|-- AddTradeAction
    Action <|-- AddScaledTradeAction
    Action <|-- HedgeAction
```

Sources: [gs_quant/backtests/triggers.py:58-200](), [gs_quant/backtests/actions.py:63-220]()

---

## Data Flow: Generic Engine

**Figure 3: GenericEngine.run_backtest() Data Flow**

```mermaid
sequenceDiagram
    participant User
    participant "GenericEngine" as GE
    participant "Trigger.has_triggered()" as TR
    participant "ActionHandler.apply_action()" as AH
    participant "BackTest" as BT
    participant "PricingContext" as PC

    User->>GE: run_backtest(strategy, states, risks, ...)
    GE->>BT: BackTest(strategy, states, risks)
    loop For each state (date)
        GE->>TR: has_triggered(state, backtest)
        TR-->>GE: TriggerInfo(triggered, info_dict)
        alt triggered
            GE->>AH: apply_action(state, backtest, trigger_info)
            AH->>BT: update portfolio_dict, cash_payments
        end
    end
    GE->>PC: batch price all portfolios across all states
    PC-->>BT: PortfolioRiskResult per state
    GE-->>User: BackTest (result_summary, trade_ledger)
```

Sources: [gs_quant/backtests/generic_engine.py:137-155](), [gs_quant/backtests/backtest_objects.py:93-185](), [gs_quant/backtests/generic_engine_action_impls.py:103-140]()

---

## Data Flow: Systematic Strategy

**Figure 4: StrategySystematic execution Data Flow**

```mermaid
sequenceDiagram
    participant User
    participant "StrategySystematic" as SS
    participant "GsBacktestXassetApi" as XAPI
    participant "MarqueeService" as SVC
    participant "BacktestResult" as BR

    User->>SS: backtest(start, end)
    SS->>SS: Build BasicBacktestRequest\n(Trade, Configuration, StrategyHedge)
    SS->>XAPI: calculate_basic_backtest(request)
    XAPI->>SVC: HTTP POST /backtests/xasset/calculate
    SVC-->>XAPI: BasicBacktestResponse
    XAPI-->>SS: BasicBacktestResponse
    SS->>BR: BacktestResult(results)
    BR-->>User: .get_measure_series(FlowVolBacktestMeasure)
```

Sources: [gs_quant/backtests/strategy_systematic.py:101-182](), [gs_quant/backtests/equity_vol_engine.py:96-143]()

---

## Transaction Cost Models

Transaction costs are modeled at the action level and apply to both entry and exit of positions.

| Class | Location | Behavior |
|---|---|---|
| `ConstantTransactionModel` | [gs_quant/backtests/backtest_objects.py:393-400]() | Fixed cost per trade (e.g., `cost=10`) |
| `ScaledTransactionModel` | [gs_quant/backtests/backtest_objects.py:403-420]() | Cost proportional to a risk measure or instrument attribute |
| `AggregateTransactionModel` | [gs_quant/backtests/backtest_objects.py:423-438]() | Combines multiple models via SUM, MAX, or MIN |
| `TransactionCostConfig` | [gs_quant/api/gs/backtests_xasset/response_datatypes/backtest_datatypes.py:289-294]() | Configuration for service-based backtests |

The generic engine uses `TransactionCostEntry` [gs_quant/backtests/backtest_objects.py:442-556]() as a stateful wrapper that links a cost model to a specific instrument on a specific date.

---

## Result Objects

**Generic Engine** returns a `BackTest` object ([gs_quant/backtests/backtest_objects.py:93-370]()) with the following key properties:

| Property / Method | Description |
|---|---|
| `result_summary` | DataFrame with daily PV, risk measures, cumulative cash, and transaction costs |
| `trade_ledger()` | DataFrame of each trade's open/close dates and P&L |
| `portfolio_dict` | `Dict[date, Portfolio]` of holdings on each date |
| `cash_payments` | `Dict[date, List[CashPayment]]` of all entry/exit cash flows |

**Systematic Strategy** returns a `BacktestResult` ([gs_quant/backtests/equity_vol_engine.py:96-143]()) with:

| Method | Description |
|---|---|
| `get_measure_series(FlowVolBacktestMeasure)` | Returns a `pd.Series` for a named measure (PNL, delta, vega, etc.) |
| `get_portfolio_history()` | DataFrame of daily holdings |
| `get_trade_history()` | DataFrame of all transactions with price, quantity, and cost |

---

## Decision Guide: Which Engine to Use

```mermaid
flowchart TD
    A["What instruments are in the strategy?"]
    A -->|"Equity options / variance swaps\nFX options\nIR swaptions"| B["Does strategy fit the\nVolatilityFlow parameter model?"]
    A -->|"IR swaps, FX forwards,\nbonds, mixed"| C["Use GenericEngine"]

    B -->|"Yes – periodic rolls,\ndelta hedge optional"| E["Use EquityVolEngine\nor StrategySystematic"]
    B -->|"No – complex path\ndependency or custom logic"| C
```

Sources: [gs_quant/backtests/generic_engine.py:89-109](), [gs_quant/backtests/equity_vol_engine.py:146-210](), [gs_quant/backtests/strategy_systematic.py:64-91]()

---

