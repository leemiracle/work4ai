<!-- source: DeepWiki mcp.deepwiki.com · repo edtechre/pybroker · page 14 Glossary · fetched 2026-11-12 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/pybroker/common.py](src/pybroker/common.py)
- [src/pybroker/context.py](src/pybroker/context.py)
- [src/pybroker/portfolio.py](src/pybroker/portfolio.py)
- [src/pybroker/scope.py](src/pybroker/scope.py)
- [src/pybroker/strategy.py](src/pybroker/strategy.py)
- [tests/fixtures.py](tests/fixtures.py)
- [tests/test_common.py](tests/test_common.py)
- [tests/test_context.py](tests/test_context.py)
- [tests/test_portfolio.py](tests/test_portfolio.py)
- [tests/test_scope.py](tests/test_scope.py)
- [tests/test_strategy.py](tests/test_strategy.py)

</details>



This page provides technical definitions for domain concepts, architectural terms, and codebase-specific jargon used throughout PyBroker. Each entry includes detailed explanations of its mechanics, role in the framework, and pointers to the relevant source code.

---

## 1. Walkforward Analysis and Lookahead Protection

### Walkforward Analysis
A validation methodology that simulates out-of-sample trading by splitting a dataset into sequential training and testing windows. PyBroker applies this to train machine learning models and select features without leaking future information.
- **Sources:** `[src/pybroker/strategy.py:53]()`, `[tests/test_strategy.py:48-53]()`

### Lookahead Bias
An error in backtesting where information from the future (e.g., test window data, future close prices, or post-split indicators) is inadvertently used to make trading or training decisions in the past. PyBroker enforces strict isolation between training frames and testing bars.
- **Sources:** `[src/pybroker/common.py:35-59]()`

### SymbolSelector
A callable function that selects a subset of ticker symbols dynamically per walkforward window based strictly on training data (`train_size`). This prevents lookahead bias by ensuring symbol selection occurs before test execution.
- **Sources:** `[src/pybroker/common.py:35-59]()`, `[tests/test_strategy.py:197-227]()`

```mermaid
graph TD
    "StrategyConfig" -->|"Defines Splits"| "WalkforwardMixin"
    "WalkforwardMixin" -->|"Passes Train Frame"| "SymbolSelector"
    "SymbolSelector" -->|"Returns Active Symbols"| "BacktestMixin"
    "BacktestMixin" -->|"Isolates Test Data"| "ExecContext"

    subkey["Sources: [src/pybroker/strategy.py:53](), [src/pybroker/common.py:35-59]()"]
```
Sources: `[src/pybroker/strategy.py:53]()`, `[src/pybroker/common.py:35-59]()`

---

## 2. Portfolio, Accounting, and Risk Metrics

### MAE / MFE (Maximum Adverse Excursion / Maximum Favorable Excursion)
Intra-trade risk and performance metrics tracked on every `Entry` and aggregated into `Trade` records. MAE measures the maximum unrealized loss experienced during a position's lifetime, while MFE measures the maximum unrealized gain.
- **Sources:** `[src/pybroker/portfolio.py:176-190](), [tests/test_portfolio.py:96-107]()`

### BCa Bootstrap (Bias-Corrected and Accelerated Bootstrap)
A resampling statistical technique used in performance evaluation to compute robust confidence intervals for trading metrics (e.g., Sharpe, Sortino) by correcting for bias and skewness in the empirical bootstrap distribution.
- **Sources:** `[src/pybroker/eval.py:50]()`

### Position Intent
An enumeration (`PositionIntent`) classifying orders by their portfolio lifecycle impact: `BUY_TO_OPEN`, `BUY_TO_CLOSE`, `SELL_TO_OPEN`, and `SELL_TO_CLOSE`.
- **Sources:** `[src/pybroker/common.py:218-229]()`, `[src/pybroker/portfolio.py:20-25]()`

---

## 3. Data Storage and Scope Architecture

### SymbolArrayStore
An optimized internal memory layout (`SymbolArrayStore`) that stores time-series arrays aligned by symbol and date to enable fast O(1) lookups and slicing during backtest execution.
- **Sources:** `[src/pybroker/strategy.py:81-88](), [src/pybroker/scope.py]()`

### Scope System
A hierarchy of read-only access contexts (`StaticScope`, `ColumnScope`, `IndicatorScope`, `ModelInputScope`, `PredictionScope`, `PriceScope`, `IntervalScope`, and `PendingOrderScope`) that expose strategy inputs without letting user functions mutate global state or peek ahead.
- **Sources:** `[src/pybroker/scope.py:130-148](), [src/pybroker/context.py:157-165]()`

```mermaid
graph TD
    "StaticScope" -->|"Manages Caches"| "ColumnScope"
    "ColumnScope" -->|"Provides Bar Data"| "IndicatorScope"
    "IndicatorScope" -->|"Computes Features"| "ModelInputScope"
    "ModelInputScope" -->|" Feeds Features"| "PredictionScope"
    "PredictionScope" -->|"Exposes Preds"| "ExecContext"

    subkey2["Sources: [src/pybroker/scope.py:130-148](), [src/pybroker/context.py:157-165]()"]
```
Sources: `[src/pybroker/scope.py:130-148]()`, `[src/pybroker/context.py:157-165]()`

---

## 4. Machine Learning and Feature Engineering

### Lag Warmup
The process of trimming initial bar rows where rolling lag feature matrices contain undefined values (`NaN`) due to insufficient historical lookback, ensuring models receive clean feature blocks.
- **Sources:** `[src/pybroker/model.py()`, `[src/pybroker/scope.py:59-60]()`

### Pooled Models
Machine learning models trained on combined data matrices spanning multiple symbols simultaneously rather than training isolated models for each individual ticker.
- **Sources:** `[src/pybroker/model.py]()`

### LagSeriesCache
An internal cache (`LagSeriesCache`) storing precomputed lag feature arrays for model training and incremental per-bar inference.
- **Sources:** `[src/pybroker/scope.py:59-60](), [src/pybroker/model.py]()`

---

## 5. Execution, Rotation, and Multi-Interval Concepts

### Rotational Trading and Rebalancing
A strategy pattern where assets are periodically ranked by long or short scores (`long_score`, `short_score`), and capital is rotated into top-ranked symbols using parameters like `worst_rank_held`.
- **Sources:** `[src/pybroker/context.py:63-120](), [src/pybroker/strategy.py:188-210]()`

### Interval-Bound Indicator / Model
Indicators (`IntervalBoundIndicator`) or models (`IntervalBoundModel`) tied explicitly to coarser timeframes (`TimeframeInterval`), allowing strategies to execute on base bars while referencing compressed higher-timeframe features safely.
- **Sources:** `[src/pybroker/strategy.py:52-63](), [src/pybroker/interval.py:90-102]()`

### PendingOrder
An order representation (`PendingOrder`) stored in `PendingOrderScope` that tracks limit orders or multi-bar retry orders waiting for execution across subsequent bars.
- **Sources:** `[src/pybroker/strategy.py:72-88](), [src/pybroker/context.py:25-34]()`

---
Sources: `[src/pybroker/strategy.py:1-120]()`, `[src/pybroker/portfolio.py:79-190]()`, `[src/pybroker/common.py:35-134]()`, `[src/pybroker/scope.py:1-148]()`