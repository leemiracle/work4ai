<!-- source: DeepWiki mcp.deepwiki.com · repo sktime/sktime · page 8 Additional Learning Tasks · fetched 2026-11-19 -->

# Additional Learning Tasks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sktime/base/_base_panel.py](sktime/base/_base_panel.py)
- [sktime/classification/base.py](sktime/classification/base.py)
- [sktime/classification/early_classification/base.py](sktime/classification/early_classification/base.py)
- [sktime/classification/tests/test_all_classifiers.py](sktime/classification/tests/test_all_classifiers.py)
- [sktime/classification/tests/test_base.py](sktime/classification/tests/test_base.py)
- [sktime/forecasting/tests/test_categorical.py](sktime/forecasting/tests/test_categorical.py)
- [sktime/param_est/base.py](sktime/param_est/base.py)
- [sktime/regression/base.py](sktime/regression/base.py)
- [sktime/regression/tests/test_all_regressors.py](sktime/regression/tests/test_all_regressors.py)
- [sktime/transformations/tests/test_categorical_in_composite.py](sktime/transformations/tests/test_categorical_in_composite.py)
- [sktime/utils/_testing/scenarios_param_est.py](sktime/utils/_testing/scenarios_param_est.py)
- [sktime/utils/sklearn/_metrics.py](sktime/utils/sklearn/_metrics.py)

</details>



This page provides a high-level overview of `sktime`'s learning tasks beyond the primary domains of forecasting and classification. The framework provides a unified interface for regression, clustering, detection, alignment, and parameter estimation, ensuring that users can switch between these tasks using the same consistent API patterns.

## Overview of Tasks

`sktime` extends the `fit`/`predict` paradigm to several specialized time series tasks. Each task is defined by a base class that inherits from `BaseEstimator` and often a mixin like `BasePanelMixin` [sktime/base/_base_panel.py:21-27]() for handling collections of series.

### System Architecture: Task Interfaces

The following diagram illustrates how the various "Additional Tasks" are structured within the `sktime` hierarchy, bridging the conceptual learning tasks to their core base classes.

**Diagram: Learning Task Class Hierarchy**
```mermaid
graph TD
    subgraph "skbase"
        BaseObject["BaseObject"]
    end

    subgraph "sktime.base"
        BaseEstimator["BaseEstimator"]
        BasePanelMixin["BasePanelMixin"]
    end

    BaseObject --> BaseEstimator
    BaseEstimator --> BasePanelMixin
    BaseEstimator --> BaseDetector["BaseDetector (detection)"]
    BaseEstimator --> BaseClusterer["BaseClusterer (clustering)"]
    BaseEstimator --> BaseParamFitter["BaseParamFitter (param_est)"]

    BasePanelMixin --> BaseRegressor["BaseRegressor (regression)"]
    BasePanelMixin --> BaseClassifier["BaseClassifier (classification)"]

    style BaseRegressor stroke-dasharray: 5 5
    style BaseClusterer stroke-dasharray: 5 5
    style BaseDetector stroke-dasharray: 5 5
```
**Sources:** [sktime/classification/base.py:35-35](), [sktime/regression/base.py:35-35](), [sktime/clustering/base.py:18-18](), [sktime/detection/base/_base.py:35-35](), [sktime/param_est/base.py:48-48]().

---

## Time Series Regression (8.1)
Time series regression involves predicting a continuous target variable $y$ from time series input $X$. Unlike forecasting, where $y$ is a future value of the series, regression in `sktime` typically refers to "Panel Regression" where each instance in a collection of series maps to a scalar or vector target.

*   **Core Interface:** `BaseRegressor` [sktime/regression/base.py:35-47](). This class defines the `fit(X, y)` and `predict(X)` methods for regression tasks.
*   **Key Methods:** `fit(self, X, y)` [sktime/regression/base.py:175-184]() and `predict(self, X)` [sktime/regression/base.py:186-190]().
*   **Algorithms:** Includes distance-based regressors, interval-based methods, and deep learning architectures. Regressors can also handle multioutput targets by vectorizing the problem if they don't natively support it [sktime/regression/tests/test_all_regressors.py:90-114]().

For details, see [Time Series Regression](#8.1).

## Clustering (8.2)
Clustering partitions a collection of time series into groups based on similarity. `sktime` provides a unified interface for clustering that supports time-series-specific distance measures like Dynamic Time Warping (DTW).

*   **Core Interface:** `BaseClusterer` [sktime/clustering/base.py:18-25]().
*   **Key Methods:** `fit(X)` and `predict(X)` to return cluster assignments [sktime/clustering/base.py:110-160]().
*   **Algorithms:** Implementations include `TimeSeriesKMeans`, `TimeSeriesKMedoids`, and `TimeSeriesDBSCAN` [sktime/clustering/dbscan.py:13-17]().

For details, see [Clustering](#8.2).

## Detection (8.3)
Detection tasks involve identifying specific events or structural changes within a time series. `sktime` categorizes these into three main tasks via the `task` tag [sktime/detection/base/_base.py:40-49]():
1.  **Anomaly Detection:** Finding outliers or unusual observations.
2.  **Change Point Detection:** Identifying points where statistical properties change.
3.  **Segmentation:** Dividing a series into discrete, homogeneous chunks.

*   **Core Interface:** `BaseDetector` [sktime/detection/base/_base.py:35-65]().
*   **Key Methods:** `fit(X, y)`, `predict(X)`, and `update(X)` for stream-based detection [sktime/detection/base/_base.py:7-11]().

For details, see [Detection](#8.3).

## Distances, Kernels, and Alignment (8.4)
This module provides the mathematical foundations for many other tasks. It includes pairwise transformers that calculate distance/kernel matrices between time series and aligners that find the optimal mapping between time points.

*   **Pairwise Transformers:** Interfaces like `BasePairwiseTransformerPanel` [sktime/dists_kernels/compose_tab_to_panel.py:20-20]() for computing $N \times M$ distance matrices.
*   **Alignment:** The `BaseAligner` interface for finding warping paths between series, such as `AlignerDtwNumba` [sktime/alignment/dtw_numba.py:11-21]().

For details, see [Distances, Kernels, and Alignment](#8.4).

## Parameter Estimation (8.5)
Parameter estimation focuses on fitting statistical models to a series to extract properties (e.g., mean, variance, seasonality) rather than predicting future values. These are often used as components in larger pipelines.

*   **Core Interface:** `BaseParamFitter` [sktime/param_est/base.py:48-64](). This class defines the `fit(X, y=None)` and `get_fitted_params()` methods.
*   **Plugin Pattern:** Parameter fitters can be "plugged into" forecasters or transformers using the `*` dunder operator, resulting in objects like `PluginParamsForecaster` and `PluginParamsTransformer` [sktime/param_est/base.py:110-142](). This allows for dynamic parameter estimation within larger `sktime` pipelines.

For details, see [Parameter Estimation](#8.5).

---

### Task Metadata and Capabilities
All estimators in these tasks use the `sktime` tag system to communicate their requirements and capabilities to the user and the framework.

**Table: Common Tags across Additional Tasks**
| Tag | Purpose | Example Values |
| :--- | :--- | :--- |
| `X_inner_mtype` | Internal data format preferred by `_fit`/`_predict` | `"numpy3D"`, `"pd.DataFrame"` |
| `capability:multivariate` | Whether the estimator handles multiple variables | `True`, `False` |
| `capability:unequal_length` | Support for series with different numbers of time points | `True`, `False` |
| `object_type` | The scitype of the estimator | `"regressor"`, `"clusterer"`, `"detector"`, `"param_est"` |
| `capability:missing_values` | Whether the estimator can handle missing data | `True`, `False` |
| `capability:categorical_in_X` | Whether the estimator can handle categorical features in `X` | `True`, `False` |

**Sources:** [sktime/classification/base.py:51-71](), [sktime/regression/base.py:49-64](), [sktime/clustering/base.py:27-41](), [sktime/detection/base/_base.py:67-88](), [sktime/param_est/base.py:67-83](), [sktime/forecasting/tests/test_categorical.py:33-36]().

---

