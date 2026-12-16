<!-- source: DeepWiki mcp.deepwiki.com · repo sktime/sktime · page 3 Forecasting · fetched 2026-11-19 -->

# Forecasting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sktime/base/_base.py](sktime/base/_base.py)
- [sktime/base/tests/test_base.py](sktime/base/tests/test_base.py)
- [sktime/base/tests/test_base_sktime.py](sktime/base/tests/test_base_sktime.py)
- [sktime/forecasting/base/_base.py](sktime/forecasting/base/_base.py)
- [sktime/forecasting/compose/_multiplexer.py](sktime/forecasting/compose/_multiplexer.py)
- [sktime/forecasting/compose/_pipeline.py](sktime/forecasting/compose/_pipeline.py)
- [sktime/forecasting/compose/tests/test_multiplex.py](sktime/forecasting/compose/tests/test_multiplex.py)
- [sktime/forecasting/compose/tests/test_pipeline.py](sktime/forecasting/compose/tests/test_pipeline.py)
- [sktime/forecasting/tests/test_all_forecasters.py](sktime/forecasting/tests/test_all_forecasters.py)
- [sktime/utils/_testing/forecasting.py](sktime/utils/_testing/forecasting.py)

</details>



This page provides an overview of forecasting capabilities in `sktime`, including the `BaseForecaster` interface, composition strategies, and links to child pages covering specific subsystems. For detailed documentation on specific aspects, see the sub-pages: [BaseForecaster](#3.1), [Forecasting Pipelines](#3.2), [Reduction Approaches](#3.3), [Ensemble Forecasting](#3.4), [Model Evaluation and Tuning](#3.5), [Naive and Baseline Forecasters](#3.6), [Performance Metrics](#3.7), [Statistical and External Library Adapters](#3.8), [Foundation Models and Deep Learning Forecasters](#3.9), and [Probabilistic Wrappers and Hierarchical Forecasting](#3.10).

## Purpose and Scope

Forecasting in `sktime` refers to the task of predicting future values of a time series given historical observations. All forecasters in `sktime` implement a unified interface defined by `BaseForecaster`, which extends the `BaseEstimator` class with forecasting-specific methods [sktime/forecasting/base/_base.py:86-93]().

The forecasting module supports:
- Univariate and multivariate time series forecasting [sktime/forecasting/base/_base.py:107]().
- Exogenous variables (`X`) integration [sktime/forecasting/base/_base.py:108]().
- Probabilistic forecasting (prediction intervals, quantiles, distributions) [sktime/forecasting/base/_base.py:18-21]().
- Composition, reduction, ensembles, evaluation, tuning, and external library integration.

Sources: [sktime/forecasting/base/_base.py:1-93]()

## Forecasting Architecture

The following diagram illustrates the mapping between natural language concepts and code entities in `sktime`'s forecasting framework:

```mermaid
graph TB
    subgraph "Natural Language Space"
        NL_Base["Base Forecaster Interface"]
        NL_Pipeline["Pipelines & Transforms"]
        NL_Reduction["Reduction Strategies"]
        NL_Ensemble["Ensembles"]
        NL_Evaluation["Evaluation & Tuning"]
        NL_Baselines["Baseline Models"]
        NL_Metrics["Performance Metrics"]
        NL_Adapters["External Adapters"]
        NL_Foundations["Foundation Models"]
        NL_Probabilistic["Probabilistic Wrappers"]
    end

    subgraph "Code Entity Space"
        CE_Base["BaseForecaster<br/>(forecasting/base/_base.py)"]
        CE_FH["ForecastingHorizon<br/>(forecasting/base/_fh.py)"]
        CE_Pipeline["ForecastingPipeline, TransformedTargetForecaster<br/>(forecasting/compose/_pipeline.py)"]
        CE_Reduce["make_reduction<br/>(forecasting/compose/_reduce.py)"]
        CE_Ensemble["EnsembleForecaster, MultiplexForecaster<br/>(forecasting/compose/_ensemble.py, _multiplexer.py)"]
        CE_Eval["evaluate()<br/>(forecasting/model_evaluation/_evaluate.py)"]
        CE_Naive["NaiveForecaster<br/>(forecasting/naive.py)"]
        CE_Adapter["StatsForecastAdapter, PytorchForecastingNBeats<br/>(forecasting/statsforecast.py)"]
    end

    NL_Base --> CE_Base
    NL_Base --> CE_FH
    NL_Pipeline --> CE_Pipeline
    NL_Reduction --> CE_Reduce
    NL_Ensemble --> CE_Ensemble
    NL_Evaluation --> CE_Eval
    NL_Baselines --> CE_Naive
    NL_Adapters --> CE_Adapter
```
Title: Forecasting Architecture: Natural Language to Code Entity Mapping

Sources: [sktime/forecasting/base/_base.py:86-93](), [sktime/forecasting/compose/_pipeline.py:4-19](), [sktime/forecasting/compose/_multiplexer.py:14-22]()

## Subsystem Overviews and Child Pages

### 3.1. BaseForecaster
The `BaseForecaster` class defines the foundational interface for all forecasters, including `fit`, `predict`, `update`, `predict_quantiles`, `predict_interval`, and `predict_proba` [sktime/forecasting/base/_base.py:7-21](). It manages parameter configuration, tags, and streaming/delegation wrappers. For details, see [BaseForecaster](#3.1).
Sources: [sktime/forecasting/base/_base.py:1-93]()

### 3.2. Forecasting Pipelines
Pipelines enable chaining transformations with forecasters. `ForecastingPipeline` handles exogenous variable transformations (`X`), while `TransformedTargetForecaster` handles target transformations (`y`) with automatic inverse-transformation of predictions [sktime/forecasting/compose/_pipeline.py:4]() [sktime/forecasting/compose/tests/test_pipeline.py:56-81](). Generic graph pipelines and dunder compositions (such as `|` via `MultiplexForecaster`) are also supported [sktime/forecasting/compose/tests/test_multiplex.py:107-143](). For details, see [Forecasting Pipelines](#3.2).
Sources: [sktime/forecasting/compose/_pipeline.py:1-19](), [sktime/forecasting/compose/_multiplexer.py:14-22]()

### 3.3. Reduction Approaches
Reduction strategies convert time series forecasting into tabular regression problems using sliding windows. Supported strategies include direct, recursive, multioutput, and dirrec, along with local vs global pooling and skforecast/var reduction wrappers. For details, see [Reduction Approaches](#3.3).
Sources: [sktime/forecasting/compose/_pipeline.py:21-25]()

### 3.4. Ensemble Forecasting
Ensemble forecasters combine multiple model predictions. Key classes include `EnsembleForecaster`, `AutoEnsembleForecaster`, `StackingForecaster`, `ColumnEnsembleForecaster`, and `MultiplexForecaster` for selecting among different model classes (often used in auto-ML pipelines with grid search) [sktime/forecasting/compose/_multiplexer.py:14-32](). For details, see [Ensemble Forecasting](#3.4).
Sources: [sktime/forecasting/compose/_multiplexer.py:1-22]()

### 3.5. Model Evaluation and Tuning
Model evaluation provides robust time series cross-validation via `evaluate()`, supporting sliding and expanding windows, global evaluation mode, and hyperparameter tuning using grid, random, or Optuna search. For details, see [Model Evaluation and Tuning](#3.5).
Sources: [sktime/forecasting/model_selection/]()

### 3.6. Naive and Baseline Forecasters
Simple baseline models such as `NaiveForecaster`, polynomial trend forecasters, Croston, and Theta models provide reference points for benchmarking advanced algorithms [sktime/forecasting/compose/tests/test_pipeline.py:25-27](). For details, see [Naive and Baseline Forecasters](#3.6).
Sources: [sktime/forecasting/naive.py]()

### 3.7. Performance Metrics
Evaluation metrics quantify forecasting accuracy, including point metrics (MAE, MASE, MAPE), probabilistic metrics (PinballLoss, Coverage), distributional metrics (CRPS), and detection metrics. For details, see [Performance Metrics](#3.7).
Sources: [sktime/performance_metrics/forecasting/]()

### 3.8. Statistical and External Library Adapters
`sktime` provides seamless adapters for prominent external forecasting libraries, including statsmodels (ARIMA, ETS, VAR, VECM), pmdarima, Prophet, TBATS, statsforecast, NeuralForecast, darts, autots, and pytorch-forecasting [sktime/forecasting/compose/tests/test_pipeline.py:26](). For details, see [Statistical and External Library Adapters](#3.8).
Sources: [sktime/forecasting/pytorchforecasting.py]()

### 3.9. Foundation Models and Deep Learning Forecasters
Pre-trained and deep learning forecasters integrate cutting-edge architectures such as Chronos, TimesFM, TinyTimeMixer, Moirai, LagLlama, PatchTST, Flowstate, and vendor forks supporting them. For details, see [Foundation Models and Deep Learning Forecasters](#3.9).
Sources: [sktime/forecasting/foundation/]()

### 3.10. Probabilistic Wrappers and Hierarchical Forecasting
Probabilistic wrappers (e.g., ConformalIntervals, EnbPI, residual squaring) and hierarchical reconciliation methods handle grouped and hierarchical time series structures. For details, see [Probabilistic Wrappers and Hierarchical Forecasting](#3.10).
Sources: [sktime/forecasting/hierarchical/]()

## Data Flow and Execution Architecture

```mermaid
graph LR
    subgraph "Input Space"
        y["y (Target Series)"]
        X["X (Exogenous)"]
        fh["ForecastingHorizon"]
    end

    subgraph "Execution Pipeline"
        Base["BaseForecaster._fit() / _predict()"]
        Pipe["TransformedTargetForecaster / ForecastingPipeline"]
        Model["Concrete Forecaster / Adapter"]
    end

    subgraph "Output Space"
        Pred["Point Forecast (pd.Series / pd.DataFrame)"]
        Prob["Probabilistic Forecast (Quantiles / Intervals)"]
    end

    y --> Base
    X --> Base
    fh --> Base
    Base --> Pipe
    Pipe --> Model
    Model --> Pred
    Model --> Prob
```
Title: Forecasting Data Flow and Execution Pipeline

Sources: [sktime/forecasting/base/_base.py:7-21](), [sktime/forecasting/compose/_pipeline.py:4-19]()

---

