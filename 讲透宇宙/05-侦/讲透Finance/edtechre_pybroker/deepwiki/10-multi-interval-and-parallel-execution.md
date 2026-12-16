<!-- source: DeepWiki mcp.deepwiki.com · repo edtechre/pybroker · page 10 Multi-Interval and Parallel Execution · fetched 2026-11-12 -->

# Multi-Alignment and Parallel Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/pybroker/interval.py](src/pybroker/interval.py)
- [src/pybroker/parallel.py](src/pybroker/parallel.py)
- [tests/test_interval.py](tests/test_interval.py)
- [tests/test_parallel.py](tests/test_parallel.py)

</details>



This page provides a high-level overview of advanced runtime features in PyBroker, including coarser timeframe compression for multi-interval indicators and models, parallel and distributed execution using `joblib` or `ray`, and Optuna-based parameter optimization. 

As a parent page, this document outlines how these capabilities integrate into the broader execution architecture. For deep technical details, implementation specifics, and usage guides, refer to the child pages:
- [Multiple Time Intervals](#10.1)
- [Parallelization](#10.2)
- [Parameter Optimization](#10.3)

---

## 10.1 Multiple Time Intervals

PyBroker supports multi-interval analysis, allowing strategies to compute indicators and run machine learning models on coarser timeframes (e.g., `5m`, `1h`, or calendar boundaries like `"weekly"` or `"monthly"`) alongside the base execution timeframe. 

Base bars are compressed into aggregated OHLCV structures using `compress_bars` and related helper functions defined in `[src/pybroker/interval.py:1-105]()`. Strategy execution contexts interact with these compressed frames through `IntervalContext` and interval-bound indicators or models (`IntervalBoundIndicator`/`Model`), ensuring that higher-timeframe features do not introduce lookahead bias during backtesting and walk-forward analysis.

For details, see [Multiple Time Intervals](#10.1).

```mermaid
graph TD
    A["BaseTimeframeData"] --> B["compress_bars()"]
    B --> C["TimeframeInterval"]
    C --> D["IntervalData"]
    D --> E["IntervalContext"]
```
*Figure 1: Natural Language Space to Code Entity Space mapping for multi-interval data compression.*

Sources: `[src/pybroker/interval.py:1-154]()`

---

## 10.2 Parallelization

To accelerate heavy computational workloads—such as batch indicator generation, multi-symbol model training, and parameter tuning—PyBroker integrates with `joblib` and supports distributed execution via `ray`.

Parallel configurations are managed through the `ParallelConfig` dataclass and modified globally via `set_parallel()` (`[src/pybroker/parallel.py:20-125]()`). Worker state propagation is handled seamlessly across background processes, with mechanisms to filter noisy log warnings (such as `_RayContextWarningFilter`) and ensure that parallel workloads execute safely without breaking strategy scoping.

For details, see [Parallelization](#10.2).

```mermaid
graph TD
    A["UserCall"] --> B["set_parallel()"]
    B --> C["ParallelConfig"]
    C --> D["parallel()"]
    D --> E["JoblibOrRayBackend"]
```
*Figure 2: Natural Language Space to Code Entity Space mapping for execution parallelization.*

Sources: `[src/pybroker/parallel.py:20-167]()`

---

## 10.3 Parameter Optimization

PyBroker integrates with Optuna to provide automated strategy tuning and hyperparameter optimization. Strategies can define search spaces using `Hyperparam` and `hyperparam()` descriptors, which are evaluated concurrently during optimization runs.

Optimization jobs construct objective functions via `make_objective()` and return structured results using `OptimizeResult` and `WindowOptimizeResult` classes. When combined with parallel backends, optimization trials scale across available CPU cores while preserving historical sequence integrity.

For details, see [Parameter Optimization](#10.3).

Sources: `[src/pybroker/parallel.py:20-46]()`

---

