<!-- source: DeepWiki mcp.deepwiki.com · repo edtechre/pybroker · page 9 Evaluation System · fetched 2026-11-12 -->

# Evaluation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/pybroker/config.py](src/pybroker/config.py)
- [src/pybroker/eval.py](src/pybroker/eval.py)
- [tests/test_eval.py](tests/test_eval.py)

</details>



The Evaluation System is responsible for computing comprehensive performance metrics, risk-adjusted returns, and statistical analysis of backtesting results in PyBroker. It processes portfolio state snapshots and trade history produced by the execution lifecycle to generate performance summaries, trade statistics, and confidence intervals [src/pybroker/eval.py:809-952]().

For information on how evaluation results are triggered during strategy execution, see [Backtesting](#3.2). For portfolio state tracking that feeds into evaluation, see [Portfolio State Tracking](#8.3).

```mermaid
graph TB
    subgraph NaturalLanguageSpace ["System Components"]
    Strategy["Strategy Engine"]
    Portfolio["Portfolio State Tracking"]
    Evaluation["Evaluation System"]
    end

    subgraph CodeEntitySpace ["Code Entities"]
    StratClass["pybroker.strategy.Strategy"]
    PortClass["pybroker.portfolio.Portfolio"]
    EvalMixin["pybroker.eval.EvaluateMixin"]
    EvalResultClass["pybroker.eval.EvalResult"]
    end

    Strategy -->|uses| StratClass
    Portfolio -->|uses| PortClass
    Evaluation -->|implements| EvalMixin
    EvalMixin -->|returns| EvalResultClass

    StratClass -->|captures bars| PortClass
    PortClass -->|feeds trades & portfolio_df| EvalMixin
```
Sources: [src/pybroker/eval.py:809-952](), [src/pybroker/config.py:16-124]()

## Core Data Structures

The evaluation system organizes its output into structured data classes defined in `src/pybroker/eval.py`. The top-level container is `EvalResult`, which bundles `EvalMetrics` and optional bootstrap results [src/pybroker/eval.py:809-819]().

```mermaid
classDiagram
    class EvalResult {
        +EvalMetrics metrics
        +Optional[BootstrapResult] bootstrap
    }
    
    class EvalMetrics {
        +int trade_count
        +float total_return_pct
        +float sharpe
        +float sortino
        +float profit_factor
        +float max_drawdown
        +float win_rate
    }
    
    class BootstrapResult {
        +DataFrame conf_intervals
        +DataFrame drawdown_conf
        +BootConfIntervals profit_factor
        +BootConfIntervals sharpe
        +DrawdownMetrics drawdown
    }

    EvalResult --> EvalMetrics
    EvalResult --> BootstrapResult
```
Sources: [src/pybroker/eval.py:664-819]()

## 9.1 Performance Metrics

The evaluation system computes over 40 distinct performance metrics spanning portfolio returns, risk-adjusted ratios, drawdowns, and trade statistics. These metrics are calculated via NumPy and Numba-accelerated functions in `pybroker.eval` and returned inside `EvalMetrics` [src/pybroker/eval.py:684-791]().

For details on specific calculations for the Sharpe ratio, Sortino ratio, Calmar ratio, max drawdown, win rate, profit factor, Ulcer Index, and UPI, see [Performance Metrics](#9.1).

Sources: [src/pybroker/eval.py:1-217](), [src/pybroker/eval.py:684-791]()

## 9.2 Bootstrap Analysis

To evaluate the statistical robustness of a trading strategy, PyBroker supports bootstrap resampling using the Bias-Corrected and Accelerated (BCa) method with jackknife acceleration. This generates confidence intervals for key metrics like the Sharpe ratio, profit factor, and maximum drawdown [src/pybroker/eval.py:41-141]().

For details on BCa bootstrap resampling, seed management, jackknife acceleration, and confidence interval bounds, see [Bootstrap Analysis](#9.2).

Sources: [src/pybroker/eval.py:41-141](), [src/pybroker/eval.py:664-682]()

---

