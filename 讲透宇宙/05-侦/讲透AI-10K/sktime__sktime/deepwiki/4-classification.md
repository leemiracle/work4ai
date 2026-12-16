<!-- source: DeepWiki mcp.deepwiki.com · repo sktime/sktime · page 4 Classification · fetched 2026-11-19 -->

# Classification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sktime/base/_base_panel.py](sktime/base/_base_panel.py)
- [sktime/classification/all/__init__.py](sktime/classification/all/__init__.py)
- [sktime/classification/base.py](sktime/classification/base.py)
- [sktime/classification/distance_based/__init__.py](sktime/classification/distance_based/__init__.py)
- [sktime/classification/dummy/_dummy.py](sktime/classification/dummy/_dummy.py)
- [sktime/classification/early_classification/base.py](sktime/classification/early_classification/base.py)
- [sktime/classification/kernel_based/__init__.py](sktime/classification/kernel_based/__init__.py)
- [sktime/classification/kernel_based/_svc.py](sktime/classification/kernel_based/_svc.py)
- [sktime/classification/kernel_based/tests/__init__.py](sktime/classification/kernel_based/tests/__init__.py)
- [sktime/classification/shapelet_based/__init__.py](sktime/classification/shapelet_based/__init__.py)
- [sktime/classification/shapelet_based/_mrseql.py](sktime/classification/shapelet_based/_mrseql.py)
- [sktime/classification/shapelet_based/_mrsqm.py](sktime/classification/shapelet_based/_mrsqm.py)
- [sktime/classification/tests/test_all_classifiers.py](sktime/classification/tests/test_all_classifiers.py)
- [sktime/classification/tests/test_base.py](sktime/classification/tests/test_base.py)
- [sktime/detection/all/__init__.py](sktime/detection/all/__init__.py)
- [sktime/forecasting/all/__init__.py](sktime/forecasting/all/__init__.py)
- [sktime/forecasting/tests/test_categorical.py](sktime/forecasting/tests/test_categorical.py)
- [sktime/param_est/base.py](sktime/param_est/base.py)
- [sktime/performance_metrics/_annotation/__init__.py](sktime/performance_metrics/_annotation/__init__.py)
- [sktime/performance_metrics/_annotation/metrics.py](sktime/performance_metrics/_annotation/metrics.py)
- [sktime/performance_metrics/all/__init__.py](sktime/performance_metrics/all/__init__.py)
- [sktime/performance_metrics/tests/test_annotation_metrics.py](sktime/performance_metrics/tests/test_annotation_metrics.py)
- [sktime/performance_metrics/tests/test_segmentation_metrics.py](sktime/performance_metrics/tests/test_segmentation_metrics.py)
- [sktime/regression/all/__init__.py](sktime/regression/all/__init__.py)
- [sktime/regression/base.py](sktime/regression/base.py)
- [sktime/regression/interval_based/__init__.py](sktime/regression/interval_based/__init__.py)
- [sktime/regression/tests/test_all_regressors.py](sktime/regression/tests/test_all_regressors.py)
- [sktime/transformations/all/__init__.py](sktime/transformations/all/__init__.py)
- [sktime/transformations/tests/test_categorical_in_composite.py](sktime/transformations/tests/test_categorical_in_composite.py)
- [sktime/utils/_testing/scenarios_param_est.py](sktime/utils/_testing/scenarios_param_est.py)
- [sktime/utils/sklearn/_metrics.py](sktime/utils/sklearn/_metrics.py)

</details>



Time series classification in sktime predicts class labels for time series data. The classification module provides a unified interface through `BaseClassifier` and implements various algorithm families optimized for time series characteristics. These include dictionary-based methods that convert series to symbolic representations, distance-based methods that use specialized time series distance measures, interval-based methods that extract features from random intervals, and shapelet-based methods that discover discriminative subsequences.

All classifiers inherit from `BaseClassifier` which provides standardized `fit`, `predict`, and `predict_proba` methods compatible with scikit-learn workflows.

## Classification Module Architecture

Classification Module Structure
```mermaid
graph TB
    subgraph "Base Layer"
        BaseEstimator["BaseEstimator<br/>sktime/base/_base.py"]
        BaseClassifier["BaseClassifier<br/>sktime/classification/base.py"]
    end
    
    subgraph "Algorithm Families"
        DictionaryBased["Dictionary-Based<br/>sktime/classification/dictionary_based/"]
        DistanceBased["Distance-Based<br/>sktime/classification/distance_based/"]
        IntervalBased["Interval-Based<br/>sktime/classification/interval_based/"]
        ShapeletBased["Shapelet-Based<br/>sktime/classification/shapelet_based/"]
        KernelBased["Kernel-Based<br/>sktime/classification/kernel_based/"]
    end
    
    subgraph "Dictionary-Based Classifiers"
        BOSS["BOSSEnsemble<br/>_boss.py"]
        TDE["TemporalDictionaryEnsemble<br/>_tde.py"]
WEASEL["WEASEL<br/>_weasel.py"]
        MUSE["MUSE<br/>_muse.py"]
        CBOSS["ContractableBOSS<br/>_cboss.py"]
    end
    
    subgraph "Distance-Based Classifiers"
        KNN["KNeighborsTimeSeriesClassifier<br/>_time_series_neighbors.py"]
        ElasticEns["ElasticEnsemble<br/>_elastic_ensemble.py"]
        ProxForest["ProximityForest<br/>_proximity_forest.py"]
    end
    
    subgraph "Interval/Shapelet/Kernel Classifiers"
        TSF["TimeSeriesForestClassifier<br/>_tsf.py"]
        STC["ShapeletTransformClassifier<br/>_stc.py"]
        Arsenal["Arsenal<br/>_arsenal.py"]
    end
    
    BaseEstimator --> BaseClassifier
    BaseClassifier --> DictionaryBased
    BaseClassifier --> DistanceBased
    BaseClassifier --> IntervalBased
    BaseClassifier --> ShapeletBased
    BaseClassifier --> KernelBased
    
    DictionaryBased --> BOSS
    DictionaryBased --> TDE
    DictionaryBased --> WEASEL
    DictionaryBased --> MUSE
    DictionaryBased --> CBOSS
    
    DistanceBased --> KNN
    DistanceBased --> ElasticEns
    DistanceBased --> ProxForest
    
    IntervalBased --> TSF
    ShapeletBased --> STC
    KernelBased --> Arsenal
```

Sources: [sktime/classification/base.py:35-89](), [sktime/classification/distance_based/_elastic_ensemble.py:31-102](), [sktime/classification/distance_based/_proximity_forest.py:658-721](), [sktime/classification/distance_based/_time_series_neighbors.py:28-140](), [sktime/classification/shapelet_based/_stc.py:20-144]()

## BaseClassifier Interface

The `BaseClassifier` class in [sktime/classification/base.py:35-89]() provides the unified interface for all time series classifiers. It inherits from `BasePanelMixin` and `BaseEstimator`, following scikit-learn conventions while supporting time series specific data types.

### Core Methods

| Method | Description | Returns |
|--------|-------------|---------|
| `fit(X, y)` | Train the classifier on time series X with labels y. Calls `_fit` internally. | `self` |
| `predict(X)` | Predict class labels for time series X. Calls `_predict` internally. | `ndarray` of shape (n_instances,) |
| `predict_proba(X)` | Predict class probabilities for time series X. Calls `_predict_proba` internally. | `ndarray` of shape (n_instances, n_classes) |
| `get_fitted_params()` | Retrieve fitted parameters from the estimator. | `dict` |

### Implementation Requirements

Concrete classifiers must implement:
- **`_fit(X, y)`**: Core training logic. X is typically converted to `numpy3D` format (n_instances, n_channels, n_timepoints) by default [sktime/classification/base.py:53-54]().
- **`_predict(X)`**: Core prediction logic. Returns predicted class labels.
- **`_predict_proba(X)`** (optional): Returns class probability estimates.

The base class handles all data validation, type conversion, and vectorization automatically based on capability tags [sktime/classification/base.py:31-35]().

### Key Capability Tags

Classifiers declare their capabilities via the `_tags` dictionary [sktime/classification/base.py:51-71]():

| Tag | Purpose |
|-----|---------|
| `capability:multivariate` | Whether classifier handles multivariate time series. |
| `capability:unequal_length` | Whether classifier handles unequal length series. |
| `capability:missing_values` | Whether classifier handles missing values. |
| `capability:predict_proba` | Whether `predict_proba` is available. |
| `capability:contractable` | Whether classifier supports time-limited training (contracts). |
| `object_type` | Algorithm family (e.g., "classifier", "early_classifier"). |

For details on the `BaseClassifier` interface, including panel base classes and classification-specific tags, see [BaseClassifier](#4.1). For early classification, refer to `BaseEarlyClassifier` [sktime/classification/early_classification/base.py:38-84]().

Sources: [sktime/classification/base.py:35-105](), [sktime/classification/base.py:51-71](), [sktime/classification/early_classification/base.py:38-84]()

## Algorithm Families

sktime organizes time series classifiers into several algorithm families, each exploiting different characteristics of time series data.

### Dictionary-Based Classifiers

Dictionary-based classifiers convert time series to symbolic representations using sliding windows and discretization via the Symbolic Fourier Approximation (SFA) transform.

Dictionary-Based Classification Pipeline
```mermaid
graph LR
    TimeSeries["Time Series<br/>X: (n_instances, n_dims, length)"]
    SFA["SFA Transform<br/>sktime/transformations/dictionary_based/"]
    Histogram["Word Histograms<br/>Bag of Patterns"]
    Distance["Histogram Distance<br/>or Linear Model"]
    Prediction["Class Prediction"]
    
    TimeSeries --> SFA
    SFA --> Histogram
    Histogram --> Distance
    Distance --> Prediction
```

Key classifiers:
- **BOSSEnsemble**: An ensemble of Bag of Symbolic Fourier Approximation Symbols (BOSS). Uses 1-NN with a bespoke asymmetric distance function.
- **TemporalDictionaryEnsemble (TDE)**: Advanced dictionary ensemble using Gaussian process parameter selection and spatial pyramids.
- **WEASEL**: Word Extraction for Time Series Classification. Builds a BoP model and learns a logistic regression or Ridge classifier.
- **MUSE**: Multivariate Symbolic Extension. The multivariate version of WEASEL.
- **ContractableBOSS (cBOSS)**: A faster, time-contractable version of BOSS that randomly samples parameters.

For details on these algorithms and the SFA transformation, see [Dictionary-based Classifiers](#4.2).

Sources: [sktime/classification/base.py:51-71]()

### Distance-Based Classifiers

Distance-based classifiers use specialized time series distance measures (like DTW) with nearest-neighbor approaches.

Distance-Based Classification Flow
```mermaid
graph LR
    TimeSeries["Time Series<br/>X_test"]
    Dist["Distance Measure<br/>sktime.dists_kernels"]
    KNN["KNeighborsTimeSeriesClassifier<br/>sktime/classification/distance_based/_time_series_neighbors.py"]
    Vote["Majority Vote<br/>or Weighted"]
    Prediction["Class Prediction"]
    
    TimeSeries --> Dist
    Dist --> KNN
    KNN --> Vote
    Vote --> Prediction
```

Key classifiers:
- **KNeighborsTimeSeriesClassifier** [sktime/classification/distance_based/_time_series_neighbors.py:28-140](): Adapted version of scikit-learn's KNN supporting distances like DTW, MSM, and LCSS.
- **ElasticEnsemble** [sktime/classification/distance_based/_elastic_ensemble.py:31-102](): An ensemble of elastic nearest neighbor classifiers using multiple distance measures.
- **ProximityForest** [sktime/classification/distance_based/_proximity_forest.py:658-721](): A forest of trees that uses distance measures to partition data at each node.
- **ShapeDTW** [sktime/classification/distance_based/_shape_dtw.py:20-100](): Uses Shape Dynamic Time Warping for classification.
- Adapters for `tslearn` and `pyts` distance-based classifiers are also available, such as `KNeighborsTimeSeriesClassifierPyts` [sktime/classification/distance_based/_time_series_neighbors_pyts.py:20-100]() and `KNeighborsTimeSeriesClassifierTslearn` [sktime/classification/distance_based/_time_series_neighbors_tslearn.py:20-100]().

For details, see [Distance-based Classifiers](#4.3).

Sources: [sktime/classification/distance_based/_elastic_ensemble.py:31-102](), [sktime/classification/distance_based/_proximity_forest.py:658-721](), [sktime/classification/distance_based/_shape_dtw.py:20-100](), [sktime/classification/distance_based/_time_series_neighbors.py:28-140](), [sktime/classification/distance_based/_time_series_neighbors_pyts.py:20-100](), [sktime/classification/distance_based/_time_series_neighbors_tslearn.py:20-100]()

### Interval, Shapelet and Hybrid Classifiers

These classifiers focus on local features, either by extracting summary statistics from random intervals or finding discriminative subsequences (shapelets).

- **TimeSeriesForestClassifier**: Extracts mean, std, and slope from random intervals to build an ensemble of trees.
- **RISE**: Random Interval Spectral Ensemble.
- **DrCIF**: Diverse Random CIF.
- **STSF**: Supervised Time Series Forest.
- **CIF**: Canonical Interval Forest.
- **ShapeletTransformClassifier (STC)** [sktime/classification/shapelet_based/_stc.py:20-144](): Transforms series into a vector of distances to "shapelets" (subsequences) and trains a standard classifier (Rotation Forest by default).
- **MrSQM** [sktime/classification/shapelet_based/_mrsqm.py:20-100](): Multi-Resolution Shapelet Quality Measure.
- **MrSEQL** [sktime/classification/shapelet_based/_mrseql.py:20-100](): Multi-Resolution Symbolic-representation-based time series Classifier.
- **HIVE-COTE**: A hybrid ensemble combining multiple types of classifiers for state-of-the-art performance.
- `RotationForest` and `CanonicalIntervalTree` from `sklearn` are also supported.

For details, see [Interval, Shapelet and Hybrid Classifiers](#4.4).

Sources: [sktime/classification/shapelet_based/_mrseql.py:20-100](), [sktime/classification/shapelet_based/_mrsqm.py:20-100](), [sktime/classification/shapelet_based/_stc.py:20-144]()

### Deep Learning and Feature-based Classifiers

This family includes neural network architectures and methods that transform time series into a high-dimensional feature space.

- **Deep Learning Classifiers**: sktime includes wrappers for various deep learning architectures such as FCN, ResNet, and InceptionTime. These often leverage `sktime/networks` for their backbones.
- **ROCKET/Arsenal** [sktime/classification/kernel_based/_arsenal.py:29-110](): An ensemble of ROCKET (Random Convolutional Kernel Transform) classifiers using Ridge regression.
- **Feature-based Classifiers**: These transform time series into a tabular feature representation using libraries like `TSFresh`, `Catch22`, or `FreshPRINCE`, and then apply standard tabular classifiers.

For details, see [Deep Learning and Feature-based Classifiers](#4.5).

Sources: [sktime/classification/kernel_based/_arsenal.py:29-110]()

### Classifier Composition and Ensembles

sktime supports various methods for combining classifiers and building complex classification workflows. This includes:
- **Classification Pipelines**: Combining transformers with classifiers.
- **Column Ensembles**: Applying different classifiers to different columns (features) of multivariate time series.
- **Weighted/Bagging Ensembles**: Combining predictions from multiple classifiers.
- **Classifier Tuning**: Optimizing hyperparameters of classifiers using search strategies.

For details, see [Classifier Composition and Ensembles](#4.6).

## Choosing a Classifier

| Requirement | Recommended Family | Example |
|-------------|--------------------|---------|
| **High Accuracy (SOTA)** | Kernel-based / Ensemble | `Arsenal`, `HIVE-COTE V2` |
| **Speed / Large Data** | Interval-based | `TimeSeriesForestClassifier` |
| **Interpretability** | Shapelet-based | `ShapeletTransformClassifier` |
| **Robustness to Noise** | Dictionary-based | `BOSSEnsemble` |
| **Custom Distances** | Distance-based | `KNeighborsTimeSeriesClassifier` |

### Example: Basic Usage

```python
from sktime.classification.distance_based import KNeighborsTimeSeriesClassifier
from sktime.datasets import load_unit_test

X_train, y_train = load_unit_test(split="train", return_X_y=True)
X_test, y_test = load_unit_test(split="test", return_X_y=True)

# Using DTW distance
clf = KNeighborsTimeSeriesClassifier(distance="dtw")
clf.fit(X_train, y_train)
y_pred = clf.predict(X_test)
```

Sources: [sktime/classification/distance_based/_time_series_neighbors.py:28-140]()

---

