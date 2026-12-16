<!-- source: DeepWiki mcp.deepwiki.com · repo edtechre/pybroker · page 6 Machine Learning Integration · fetched 2026-11-12 -->

# Machine Learning Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarks/bench_backtest.py](benchmarks/bench_backtest.py)
- [benchmarks/bench_data.py](benchmarks/bench_data.py)
- [benchmarks/print_bench_diff.py](benchmarks/print_bench_diff.py)
- [benchmarks/run_numba_trial.py](benchmarks/run_numba_trial.py)
- [src/pybroker/model.py](src/pybroker/model.py)
- [tests/test_model.py](tests/test_model.py)
- [tests/test_model_lags.py](tests/test_model_lags.py)
- [tests/test_model_timeseries.py](tests/test_model_timeseries.py)

</details>



This page provides a high-level overview of machine learning model integration capabilities in PyBroker. PyBroker enables seamless incorporation of machine learning estimators into trading strategies, supporting custom training workflows, indicator-derived feature matrices, lag transformations, and pre-trained model loading during backtesting and walkforward analysis.

For deep technical details, see the child pages:
- [Defining Models](#6.1)
- [Model Training and Prediction](#6.2)
- [Model Caching and Pre-trained Models](#6.3)
- [Time Series Models and Lag Features](#6.4)

---

## 6.1 Defining Models

PyBroker uses the `model()` factory function defined in `src/pybroker/model.py` to instantiate and configure machine learning models [src/pybroker/model.py:27-37](). Users specify indicator dependencies that serve as features, optional input data preparation functions (`input_data_fn`), and custom prediction functions (`predict_fn`) [src/pybroker/model.py:131-152](). Depending on whether a model is trained during backtesting or loaded externally, `model()` returns either a `ModelTrainer` or a `ModelLoader` instance [src/pybroker/model.py:147]().

```mermaid
graph TD
    sub5[""model()""] --> |"pretrained=False"| sub6[""ModelTrainer""]
    sub5 --> |"pretrained=True"| sub7[""ModelLoader""]
    sub6 --> |"registers in"| sub8[""StaticScope""]
    sub7 --> |"registers in"| sub8
    sub8 --> |"stores"| sub9[""_model_sources""]

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
*Figure 6.1.1: Model Definition Flow from `model()` to `StaticScope` registration.*

Sources: [src/pybroker/model.py:27-37](), [src/pybroker/model.py:131-152](), [tests/test_model.py:131-147]()

For details, see [Defining Models](#6.1).

---

## 6.2 Model Training and Prediction

During walkforward analysis and backtesting, `ModelTrainer` coordinates training via user-defined `train_fn` callbacks [src/pybroker/model.py:66-72](). Training data is split into training and test sets per symbol (or pooled across multiple symbols when `pooled=True`), enriched with indicator features, and passed to the estimator [src/pybroker/model.py:154-162](). During strategy execution, model predictions are retrieved via `ExecContext.preds()` and consumed within strategy execution logic [src/pybroker/strategy.py:176-179]().

```mermaid
graph TD
    sub10[""Strategy.walkforward()""] --> |"splits data"| sub11[""ModelTrainer.train_models()""]
    sub11 --> |"invokes"| sub12[""train_fn()""]
    sub12 --> |"returns"| sub13[""TrainedModel""]
    sub13 --> |"generates preds via"| sub14[""predict_fn()""]
    sub14 --> |"accessed in"| sub15[""ExecContext.preds()""]

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
*Figure 6.2.1: Training and Prediction Execution Lifecycle.*

Sources: [src/pybroker/model.py:66-72](), [src/pybroker/strategy.py:176-179](), [tests/test_model_timeseries.py:27-59]()

For details, see [Model Training and Prediction](#6.2).

---

## 6.3 Model Caching and Pre-trained Models

To avoid redundant computation during repetitive backtest runs and walkforward windows, PyBroker implements model caching keyed by `ModelCacheKey` configurations, tracking symbols, model names, and training date intervals [src/pybroker/model.py:18](). Additionally, `ModelLoader` enables the integration of pre-trained models or external inference pipelines directly into strategy executions without retraining [src/pybroker/model.py:102-110]().

```mermaid
graph TD
    sub16[""ModelCacheKey""] --> |"queries"| sub17[""Model Cache""]
    sub17 --> |"cache hit"| sub18[""Load Cached Model""]
    sub17 --> |"cache miss"| sub19[""Train or Load via ModelLoader""]
    sub19 --> |"stores result"| sub17

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
*Figure 6.3.1: Model Caching and Lookup Flow.*

Sources: [src/pybroker/cache.py:18](), [src/pybroker/model.py:18](), [tests/test_model.py:102-110]()

For details, see [Model Caching and Pre-trained Models](#6.3).

---

## 6.4 Time Series Models and Lag Features

For time series models requiring historical context, PyBroker supports lag feature matrices (`ModelInput.lag_features`), full-history `LagSeriesCache` lookups, lag warmup trimming (`drop_lag_warmup`), Numba-accelerated lag kernels, and per-bar incremental prediction updates [src/pybroker/model.py:68-168](). These capabilities ensure lookahead bias protection when constructing lagged inputs across multi-symbol and multi-interval strategies.

```mermaid
graph TD
    sub20[""ModelInput""] --> |"contains"| sub21[""lag_features""]
    sub21 --> |"computed via"| sub22[""compute_lag_series_cache()""]
    sub22 --> |"trimmed by"| sub23[""drop_lag_warmup()""]
    sub23 --> |"consumed by"| sub24[""predict_fn()""]

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
*Figure 6.4.1: Lag Feature Pipeline and Warmup Management.*

Sources: [src/pybroker/model.py:68-168](), [tests/test_model_lags.py:73-136]()

For details, see [Time Series Models and Lag Features](#6.4).

---

