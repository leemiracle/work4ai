<!-- source: DeepWiki mcp.deepwiki.com · repo sktime/sktime · page 7 Utilities · fetched 2026-11-19 -->

# Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sktime/benchmarking/tests/test_experiments.py](sktime/benchmarking/tests/test_experiments.py)
- [sktime/utils/estimators/_base.py](sktime/utils/estimators/_base.py)
- [sktime/utils/estimators/tests/test_base.py](sktime/utils/estimators/tests/test_base.py)
- [sktime/utils/sampling.py](sktime/utils/sampling.py)
- [sktime/utils/seasonality.py](sktime/utils/seasonality.py)
- [sktime/utils/sklearn/tests/test_sklearn_df_adapt.py](sktime/utils/sklearn/tests/test_sklearn_df_adapt.py)
- [sktime/utils/sklearn/tests/test_sklearn_typing.py](sktime/utils/sklearn/tests/test_sklearn_typing.py)
- [sktime/utils/tests/__init__.py](sktime/utils/tests/__init__.py)
- [sktime/utils/tests/test_sampling.py](sktime/utils/tests/test_sampling.py)
- [sktime/utils/tests/test_seasonal.py](sktime/utils/tests/test_seasonal.py)
- [sktime/utils/tests/test_utils_time_series.py](sktime/utils/tests/test_utils_time_series.py)
- [sktime/utils/validation/tests/__init__.py](sktime/utils/validation/tests/__init__.py)
- [sktime/utils/validation/tests/test_check_window_length.py](sktime/utils/validation/tests/test_check_window_length.py)
- [sktime/utils/validation/tests/test_forecasting.py](sktime/utils/validation/tests/test_forecasting.py)

</details>



This page documents supporting utilities in sktime that provide essential infrastructure for parallelization, time handling, and data consistency. These utilities are used extensively throughout the library to enable efficient computation, flexible time series specification, and automatic broadcasting of operations across data structures.

For details on parallelization and backend configuration, see [Parallelization](#7.1). For details on forecasting horizons and datetime utilities, see [ForecastingHorizon](#7.2). For plotting and validation utilities, see [Plotting and Validation Utilities](#7.3). For soft dependency management, see [Soft Dependency Management](#7.4). For serialization and MLflow integration, see [Serialization and MLflow Integration](#7.5).

---

## Parallelization Infrastructure

The `parallelize()` function in [sktime/utils/parallel.py:20-89]() provides a unified interface for executing loops with different parallelization backends. This abstraction allows sktime to support multiple parallel computing frameworks without requiring changes to calling code.

### Parallelization Architecture

```mermaid
graph TB
    subgraph "Calling Code"
        EVALUATE["evaluate()<br/>model_evaluation/_functions.py"]
        VECDF["VectorizedDF.reconstruct()<br/>datatypes/_vectorize.py"]
    end

    subgraph "Parallelization Layer"
        PARALLELIZE["parallelize(fun, iter, meta)<br/>utils/parallel.py:20"]
        BACKEND_DICT["backend_dict<br/>Maps backend name to type"]
        PARA_DICT["para_dict<br/>Maps type to implementation"]
    end

    subgraph "Backend Implementations"
        NONE["_parallelize_none<br/>Sequential execution"]
        JOBLIB["_parallelize_joblib<br/>joblib.Parallel"]
        DASK["_parallelize_dask<br/>dask.compute"]
        RAY["_parallelize_ray<br/>ray.remote"]
    end

    subgraph "Backend Types"
        NONE_TYPE["'none'"]
        JOBLIB_TYPE["'joblib'<br/>loky, multiprocessing, threading"]
        DASK_TYPE["'dask'"]
        RAY_TYPE["'ray'"]
    end

    EVALUATE --> PARALLELIZE
    VECDF --> PARALLELIZE

    PARALLELIZE --> BACKEND_DICT
    BACKEND_DICT --> PARA_DICT

    PARA_DICT --> NONE
    PARA_DICT --> JOBLIB
    PARA_DICT --> DASK
    PARA_DICT --> RAY

    NONE_TYPE -.-> NONE
    JOBLIB_TYPE -.-> JOBLIB
    DASK_TYPE -.-> DASK
    RAY_TYPE -.-> RAY
```

**Sources:** [sktime/utils/parallel.py:20-111](), [sktime/forecasting/model_evaluation/_functions.py:20-21]()

### Usage in Model Evaluation

The `evaluate()` function uses `parallelize()` to accelerate cross-validation by distributing window-wise evaluations across available resources.

```mermaid
graph LR
    subgraph "evaluate() workflow"
        SPLITS["CV splits<br/>y_train, y_test per fold"]
        EVAL_WIN["_evaluate_window()<br/>Fit & score one fold"]
        PARALLELIZE["parallelize()"]
        RESULTS["Aggregated results<br/>pd.DataFrame"]
    end

    SPLITS --> PARALLELIZE
    PARALLELIZE --> EVAL_WIN
    EVAL_WIN --> RESULTS
```

Each parallel task executes `_evaluate_window()` [sktime/forecasting/model_evaluation/_functions.py:193-215](), which handles fitting the forecaster and calculating scores for a specific temporal split.

**Sources:** [sktime/forecasting/model_evaluation/_functions.py:193-215](), [sktime/utils/parallel.py:20-89]()

For details, see [Parallelization](#7.1).

---

## ForecastingHorizon

The `ForecastingHorizon` class provides a flexible representation of prediction time points with automatic conversion between relative and absolute representations. It is a core utility for the forecasting module, ensuring that prediction indices match the temporal structure of the input data.

| Type | Example | Description |
|------|---------|-------------|
| **Relative** | `[1, 2, 3]` | Steps ahead from the cutoff (last seen data point). |
| **Absolute** | `pd.DatetimeIndex` | Specific timestamps or periods in the future. |

The utility `_select_fh_from_y` [sktime/forecasting/model_evaluation/_functions.py:167-179]() demonstrates how horizons are extracted from series indices, handling both standard and hierarchical indices.

**Sources:** [sktime/forecasting/model_evaluation/_functions.py:167-179](), [sktime/forecasting/model_evaluation/_functions.py:19-19]()

For details, see [ForecastingHorizon](#7.2).

---

## Plotting and Validation Utilities

sktime provides specialized plotting functions and rigorous validation helpers to ensure data consistency across the pipeline.

### Plotting Utilities
Functions like `plot_series` [sktime/utils/plotting.py:14-181]() and `plot_interval` [sktime/utils/plotting.py:183-200]() allow for standardized visualization of time series data and forecast uncertainty (prediction intervals). These utilities handle conversion of various sktime-compatible data types to matplotlib-friendly formats.

### Validation Helpers
Validation utilities ensure that inputs meet the requirements of time series algorithms. Key functions include:
- `check_y` and `check_X` [sktime/utils/validation/forecasting.py:78-152](): Validate forecasting target and exogenous variables.
- `check_series` [sktime/utils/validation/series.py:73-170](): Central validator for time series mtypes.
- `check_cv` [sktime/utils/validation/forecasting.py:155-177](): Validates cross-validation splitters.
- `autocorrelation_seasonality_test` [sktime/utils/seasonality.py:18-66]() performs a seasonality test used in the M4 competition.
- `_pivot_sp` [sktime/utils/seasonality.py:69-168]() and `_unpivot_sp` [sktime/utils/seasonality.py:181-203]() are used for pivoting and unpivoting time series data based on seasonality.

**Sources:** [sktime/utils/plotting.py:14-200](), [sktime/utils/validation/forecasting.py:78-177](), [sktime/utils/validation/series.py:73-170](), [sktime/utils/seasonality.py:18-66](), [sktime/utils/seasonality.py:69-168](), [sktime/utils/seasonality.py:181-203]()

For details, see [Plotting and Validation Utilities](#7.3).

---

## VectorizedDF

The `VectorizedDF` class [sktime/datatypes/_vectorize.py:21-59]() is a wrapper that enables easy iteration and vectorization over instances in Panel or Hierarchical data formats. It allows estimators designed for a single `Series` to be applied automatically to collections of series.

### Vectorization Workflow
1. **Coercion**: Inputs are converted to a standard pandas MultiIndex format via `_coerce_to_df` [sktime/datatypes/_vectorize.py:131-152]().
2. **Iteration**: The utility identifies iteration indices (rows/columns) [sktime/datatypes/_vectorize.py:159-183]().
3. **Reconstruction**: After individual series are processed, `reconstruct()` [sktime/datatypes/_vectorize.py:56-58]() assembles them back into the original scitype (Panel or Hierarchical).

**Sources:** [sktime/datatypes/_vectorize.py:21-183](), [sktime/forecasting/base/tests/test_base.py:43-145]()

---

## Soft Dependency Management

sktime uses a robust system to manage optional dependencies, ensuring the core library remains lightweight while supporting a vast ecosystem of external models.

- **Checking**: `_check_soft_dependencies` is used throughout the codebase to verify if required packages are installed before executing dependent code [sktime/utils/plotting.py:77-83]().
- **Tags**: Estimators use the `python_dependencies` tag to declare requirements.
- **Diagnostics**: The `show_versions` utility (referenced in [sktime/utils/plotting.py]()) helps in debugging environment issues by listing installed versions of key dependencies.

**Sources:** [sktime/utils/plotting.py:77-83](), [sktime/forecasting/model_evaluation/_functions.py:15-15]()

For details, see [Soft Dependency Management](#7.4).

---

## Serialization and MLflow Integration

sktime provides utilities for saving and loading estimators, as well as integration with MLflow for model management.

- **Estimator Save/Load**: The library includes mechanisms for serializing and deserializing estimators, allowing trained models to be persisted and reused.
- **`deep_equals`**: The `deep_equals` utility [sktime/utils/deep_equals.py]() is used for comprehensive comparison of sktime objects, ensuring that saved and loaded models are identical.
- **MLflow Integration**: The `mlflow_sktime` model flavor provides a standardized way to log, load, and deploy sktime models within the MLflow ecosystem.

For details, see [Serialization and MLflow Integration](#7.5).

---

