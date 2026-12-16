<!-- source: DeepWiki mcp.deepwiki.com · repo edtechre/pybroker · page 3 Strategy System · fetched 2026-11-12 -->

# Strategy System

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



The Strategy System is the central orchestrator of PyBroker, coordinating data sources, technical indicators, machine learning models, and portfolio management to execute and evaluate algorithmic trading strategies. At its core, the `Strategy` class [src/pybroker/strategy.py:819-870]() integrates multiple mixins (`BacktestMixin`, `WalkforwardMixin`, `IndicatorsMixin`, `ModelsMixin`, `EvaluateMixin`) to manage execution lifecycles, single-period backtests, and multi-window walkforward analyses.

```mermaid
graph TB
    Strategy["Strategy<br/>(src/pybroker/strategy.py)"]
    BacktestMixin["BacktestMixin<br/>(src/pybroker/strategy.py)"]
    WalkforwardMixin["WalkforwardMixin<br/>(src/pybroker/strategy.py)"]
    IndicatorsMixin["IndicatorsMixin<br/>(src/pybroker/indicator.py)"]
    ModelsMixin["ModelsMixin<br/>(src/pybroker/model.py)"]
    EvaluateMixin["EvaluateMixin<br/>(src/pybroker/eval.py)"]

    Strategy --> |"inherits"| BacktestMixin
    Strategy --> |"inherits"| WalkforwardMixin
    Strategy --> |"inherits"| IndicatorsMixin
    Strategy --> |"inherits"| ModelsMixin
    Strategy --> |"inherits"| EvaluateMixin
```

**Sources:** [src/pybroker/strategy.py:819-870]()

---

## 3.1 Creating Strategies

Trading strategies are defined by registering execution functions via `add_execution()` [src/pybroker/strategy.py:905-1000](). An execution binds a user-defined function (taking an `ExecContext` [src/pybroker/context.py:62-156]()) to a set of symbols, along with any required indicators and machine learning models.

For details on defining strategy logic, registering indicators, and adding models, see [Creating Strategies](#3.1).

**Sources:** [src/pybroker/strategy.py:905-1000](), [src/pybroker/context.py:62-156]()

---

## 3.2 Backtesting

Single-period backtesting executes registered strategies over a historical data range. The `backtest()` method [src/pybroker/strategy.py:1043-1133]() handles date filtering, warmup bar skipping, indicator calculation, and performance evaluation, returning a comprehensive `TestResult` [src/pybroker/strategy.py:783-816]() containing portfolio state, orders, trades, and metrics.

For details on configuration options, warmup periods, and result interpretation, see [Backtesting](#3.2).

**Sources:** [src/pybroker/strategy.py:783-816](), [src/pybroker/strategy.py:1043-1133]()

---

## 3.3 Walkforward Analysis

To prevent overfitting and simulate realistic out-of-sample performance, PyBroker provides walkforward analysis via `walkforward()` [src/pybroker/strategy.py:1135-1307](). This methodology splits historical data into multiple train/test windows, incorporating lookahead protection and model retraining across boundaries.

For details on train/test splitting algorithms and lookahead safeguards, see [Walkforward Analysis](#3.3).

**Sources:** [src/pybroker/strategy.py:1135-1307]()

---

## 3.4 Execution Lifecycle

PyBroker operates on a per-bar execution lifecycle. On each bar, the strategy evaluates warmup conditions, checks and triggers stop orders (`Stop` [src/pybroker/portfolio.py:79-116]()), runs execution hooks (`before_exec`, `after_exec`, `pos_size_handler`), manages pending or persistent limit orders, and calculates target positions.

For details on the per-bar event loop and order placement flow, see [Execution Lifecycle](#3.4).

**Sources:** [src/pybroker/strategy.py:121-392](), [src/pybroker/portfolio.py:79-116]()

---

## 3.5 Rotational Trading and Rebalancing

For portfolio-level rotation strategies, PyBroker supports `RotationContext`, score-based ranking (`long_score` and `short_score` [src/pybroker/context.py:73-90]()), `worst_rank_held` rotation policies, and periodic rebalancing patterns to dynamically shift capital among top-ranked assets.

For details on rotation contexts and rebalancing mechanics, see [Rotational Trading and Rebalancing](#3.5).

**Sources:** [src/pybroker/context.py:73-90](), [tests/test_strategy.py:119-168]()

---

## 3.6 Dynamic Symbol Selection

Strategies can operate on dynamic universes using `SymbolSelector` callables [src/pybroker/common.py:24](). This allows asset pools to update per window or per bar without introducing lookahead bias into indicator computation or execution resolution.

For details on `SymbolSelector` integration and universe selection, see [Dynamic Symbol Selection](#3.6).

**Sources:** [src/pybroker/common.py:24]()

---

