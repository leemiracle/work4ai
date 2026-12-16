<!-- source: DeepWiki mcp.deepwiki.com · repo jesse-ai/jesse · page 8 Metrics and Analysis · fetched 2026-11-12 -->

# Metrics and Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jesse/controllers/candles_controller.py](jesse/controllers/candles_controller.py)
- [jesse/mcp/tools/candles.py](jesse/mcp/tools/candles.py)
- [jesse/mcp/tools/config.py](jesse/mcp/tools/config.py)
- [jesse/mcp/tools/services/candles.py](jesse/mcp/tools/services/candles.py)
- [jesse/mcp/tools/services/indicator.py](jesse/mcp/tools/services/indicator.py)
- [jesse/mcp/tools/strategy.py](jesse/mcp/tools/strategy.py)
- [jesse/modes/backtest_mode.py](jesse/modes/backtest_mode.py)
- [jesse/repositories/candle_repository.py](jesse/repositories/candle_repository.py)
- [jesse/research/backtest.py](jesse/research/backtest.py)
- [jesse/services/charts.py](jesse/services/charts.py)
- [jesse/services/file.py](jesse/services/file.py)
- [jesse/services/metrics.py](jesse/services/metrics.py)
- [jesse/services/tradingview.py](jesse/services/tradingview.py)
- [tests/test_config_safety.py](tests/test_config_safety.py)
- [tests/test_isolated_backtest.py](tests/test_isolated_backtest.py)

</details>



## Purpose and Scope

This document provides an overview of the metrics calculation and performance analysis system in Jesse. After backtests or optimization trials complete, Jesse calculates 45+ performance metrics from completed trades and daily balance data. This page covers the metrics calculation pipeline, data flow, and integration with other systems.

For detailed documentation on specific areas, see the child pages:
- [Performance Metrics](#8.1) — Detailed explanation of ratios (Sharpe, Sortino, Calmar), drawdown analysis, and win/loss statistics.
- [Statistics and Advanced Analysis](#8.2) — Advanced statistical functions, Monte Carlo confidence intervals, and portfolio analytics.
- [Charts, Visualization, and Export](#8.3) — Equity curve generation, chart data formats, and export options (JSON, CSV, TradingView).

## System Overview

The metrics system operates as a post-processing layer that transforms raw trading data (completed trades, daily balance) into statistical performance measures. It executes after backtest completion, during optimization fitness evaluation, and for live trading summary reports.

```mermaid
graph TB
    subgraph "Input Data Sources"
        CompletedTrades["store.completed_trades<br/>(List of ClosedTrade)"]
        DailyBalance["store.app.daily_balance<br/>(List of floats)"]
        ExchangeState["store.exchanges<br/>(Starting/Current Balance)"]
        AppState["store.app<br/>(timestamps, open trades)"]
    end
    
    subgraph "Metrics Calculation Engine"
        TradesFunc["metrics.trades()<br/>Main Calculation Function"]
        DataFrame["pandas DataFrame<br/>Trade Analysis"]
        ReturnsSeries["pandas Series<br/>Daily Returns"]
    end
    
    subgraph "Metric Categories"
        TradeStats["Trade Statistics<br/>win_rate, expectancy, streaks"]
        RiskMetrics["Risk Metrics<br/>sharpe, sortino, calmar"]
        DrawdownMetrics["Drawdown Analysis<br/>max_drawdown, ulcer_index"]
        ReturnMetrics["Return Metrics<br/>CAGR, net_profit_percentage"]
    end
    
    subgraph "Output"
        MetricsDict["Dictionary<br/>45+ key-value pairs"]
    end
    
    CompletedTrades --> TradesFunc
    DailyBalance --> TradesFunc
    ExchangeState --> TradesFunc
    AppState --> TradesFunc
    
    TradesFunc --> DataFrame
    TradesFunc --> ReturnsSeries
    
    DataFrame --> TradeStats
    ReturnsSeries --> RiskMetrics
    ReturnsSeries --> DrawdownMetrics
    ReturnsSeries --> ReturnMetrics
    
    TradeStats --> MetricsDict
    RiskMetrics --> MetricsDict
    DrawdownMetrics --> MetricsDict
    ReturnMetrics --> MetricsDict
```

**Metrics System Data Flow**

The system consumes data from the global `store` object, processes it through pandas DataFrames and Series, and produces a dictionary of metrics. The `trades()` function serves as the central orchestrator, delegating to specialized calculation functions for each metric category.

Sources: [jesse/services/metrics.py:257-382]()

## Metrics Calculation Pipeline

### Main Entry Point: `trades()` Function

The `trades()` function at [jesse/services/metrics.py:257-382]() is the primary interface for metrics calculation. It accepts `trades_list`, `daily_balance`, and a `final` flag to determine the scope of calculation.

The calculation proceeds in phases:
1. **Data Preparation**: Transforms raw `ClosedTrade` objects into a pandas DataFrame [jesse/services/metrics.py:268]().
2. **Trade Analysis**: Computes basic statistics like win rate, net profit, and streaks using vectorized NumPy operations [jesse/services/metrics.py:270-313]().
3. **Risk Analysis**: Calculates mathematical models such as the Sharpe Ratio [jesse/services/metrics.py:67-83](), Sortino Ratio [jesse/services/metrics.py:86-107](), and Calmar Ratio [jesse/services/metrics.py:120-153]().
4. **Output Assembly**: Converts all values to safe types using the `safe_convert()` helper [jesse/services/metrics.py:324-332]().

For a full list of available indicators and their formulas, see [Performance Metrics](#8.1).

Sources: [jesse/services/metrics.py:257-382](), [jesse/services/metrics.py:67-153]()

## Visualization and Charts

Jesse provides automated visualization capabilities to help developers understand strategy behavior beyond raw numbers.

### Equity Curves
The system generates time-series data for portfolio value. The primary equity curve uses `store.app.daily_balance` [jesse/services/charts.py:185](). If requested, benchmark curves are generated for each trading route to compare strategy performance against a buy-and-hold approach [jesse/services/charts.py:170-190]().

### Automated Chart Generation
The internal function `_plot_backtest_charts()` generates seven distinct PNG images for completed backtests [jesse/services/charts.py:170-180]():
- `equity_curve`
- `cumulative_returns`
- `drawdown` and `underwater`
- `monthly_heatmap` and `monthly_distribution`
- `trade_pnl`

For details on chart configuration and visual themes, see [Charts, Visualization, and Export](#8.3).

Sources: [jesse/services/charts.py:17-18](), [jesse/services/charts.py:170-190]()

## Data Export Capabilities

Jesse supports exporting trading results into several formats for external analysis or record-keeping. These are managed by the `store_logs()` function [jesse/services/file.py:13-61]().

| Format | Purpose | File Path Pattern |
|--------|---------|-------------------|
| **JSON** | Machine-readable full trade data | `storage/json/{session_id}.json` |
| **CSV** | Spreadsheet-compatible trade logs | `storage/csv/{session_id}.csv` |
| **TradingView** | Pine Script v4 for chart overlay | `storage/trading-view-pine-editor/{session_id}.txt` |

The TradingView export is particularly useful for visual debugging, as it generates Pine Script that can be pasted into the TradingView Pine Editor to see backtest entries and exits directly on exchange charts [jesse/services/tradingview.py:7-30]().

For detailed export schemas, see [Charts, Visualization, and Export](#8.3).

Sources: [jesse/services/file.py:13-61](), [jesse/services/tradingview.py:7-30]()

## Integration with Research and AI

The metrics system is designed to be highly modular, allowing it to be used in isolated environments such as Jupyter notebooks or AI training loops via `jesse.research.backtest()` [jesse/research/backtest.py:15-84]().

```mermaid
graph LR
    subgraph "Execution Contexts"
        BT_Mode["Backtest Mode<br/>(Dashboard/CLI)"]
        Research["Research Module<br/>(Notebooks/Scripts)"]
        Opt_Mode["Optimization Mode<br/>(Optuna/Ray)"]
    end

    subgraph "Core Metrics Engine"
        Metrics["jesse.services.metrics"]
        Charts["jesse.services.charts"]
    end

    BT_Mode --> Metrics
    Research --> Metrics
    Opt_Mode --> Metrics
    
    BT_Mode --> Charts
    Research --> Charts
```

**Metrics Engine Usage Contexts**

In optimization mode, specific metrics like the Sharpe or Calmar ratio are extracted from the metrics dictionary to serve as the "fitness score" for the genetic algorithm or hyperparameter search.

Sources: [jesse/research/backtest.py:15-84](), [jesse/modes/backtest_mode.py:147-157]()

---

