<!-- source: DeepWiki mcp.deepwiki.com · repo dmlc/xgboost · page 3 Python Package · fetched 2026-11-19 -->

# Python Package

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [demo/README.md](demo/README.md)
- [doc/.gitignore](doc/.gitignore)
- [doc/Makefile](doc/Makefile)
- [doc/python/callbacks.rst](doc/python/callbacks.rst)
- [doc/python/data_input.rst](doc/python/data_input.rst)
- [doc/python/index.rst](doc/python/index.rst)
- [doc/python/python_api.rst](doc/python/python_api.rst)
- [doc/python/python_intro.rst](doc/python/python_intro.rst)
- [doc/python/sklearn_estimator.rst](doc/python/sklearn_estimator.rst)
- [doc/sphinx_util.py](doc/sphinx_util.py)
- [doc/tutorials/input_format.rst](doc/tutorials/input_format.rst)
- [doc/tutorials/model.rst](doc/tutorials/model.rst)
- [python-package/xgboost/__init__.py](python-package/xgboost/__init__.py)
- [python-package/xgboost/callback.py](python-package/xgboost/callback.py)
- [python-package/xgboost/compat.py](python-package/xgboost/compat.py)
- [python-package/xgboost/core.py](python-package/xgboost/core.py)
- [python-package/xgboost/plotting.py](python-package/xgboost/plotting.py)
- [python-package/xgboost/sklearn.py](python-package/xgboost/sklearn.py)
- [python-package/xgboost/training.py](python-package/xgboost/training.py)
- [tests/python/test_basic.py](tests/python/test_basic.py)
- [tests/python/test_basic_models.py](tests/python/test_basic_models.py)
- [tests/python/test_callback.py](tests/python/test_callback.py)
- [tests/python/test_early_stopping.py](tests/python/test_early_stopping.py)
- [tests/python/test_eval_metrics.py](tests/python/test_eval_metrics.py)
- [tests/python/test_plotting.py](tests/python/test_plotting.py)
- [tests/python/test_training_continuation.py](tests/python/test_training_continuation.py)
- [tests/python/test_with_sklearn.py](tests/python/test_with_sklearn.py)

</details>



The Python package provides the primary interface for using XGBoost from Python. It wraps the C API layer with Pythonic interfaces, handles data conversion from various Python data structures, and provides both functional and scikit-learn compatible APIs for training and prediction.

For information about the underlying C++ implementation, see [Core C++ Implementation](#2). For details on the C API that this package wraps, see [C API Layer](#2.1). For distributed training capabilities, the Dask-specific functionality is covered in [Distributed Training with Dask](#3.3).

## Architecture Overview

The Python package is organized into several key modules that provide different levels of abstraction:

```mermaid
graph TB
    subgraph "Python Package Structure"
        Init["__init__.py<br/>Public API exports"]
        Core["core.py<br/>DMatrix, Booster, DataIter"]
        Training["training.py<br/>train(), cv()"]
        Sklearn["sklearn.py<br/>XGBClassifier, XGBRegressor"]
        Data["data.py<br/>Data dispatching and conversion"]
        Callback["callback.py<br/>TrainingCallback implementations"]
        Plotting["plotting.py<br/>plot_tree, plot_importance"]
    end
    
    subgraph "C API Bridge"
        CAPI["ctypes binding to<br/>libxgboost.so"]
    end
    
    subgraph "User Entry Points"
        FunctionalAPI["Functional API:<br/>xgb.train(), xgb.DMatrix()"]
        SklearnAPI["Sklearn API:<br/>XGBClassifier.fit()"]
    end
    
    FunctionalAPI --> Training
    FunctionalAPI --> Core
    SklearnAPI --> Sklearn
    
    Training --> Core
    Sklearn --> Core
    Sklearn --> Training
    
    Core --> Data
    Core --> CAPI
    Training --> Callback
    
    style Core fill:#e8e8e8
    style Training fill:#e8e8e8
    style Sklearn fill:#e8e8e8
```

**Sources:** [python-package/xgboost/core.py:1-46](), [python-package/xgboost/sklearn.py:1-74](), [python-package/xgboost/training.py:1-39]()

The package uses `ctypes` to load and call the native XGBoost library, with the global `_LIB` object serving as the bridge to C API functions [python-package/xgboost/core.py:39-49]().

## Core Data Structures

### DMatrix and Variants

The `DMatrix` class is the fundamental data structure used by XGBoost. It wraps the C API's `DMatrixHandle` and provides methods for setting metadata and accessing information.

```mermaid
graph TB
    subgraph "DMatrix Class Hierarchy"
        DMatrix["DMatrix<br/>core.py:828-1329<br/>XGDMatrixCreate*"]
        QuantileDMatrix["QuantileDMatrix<br/>core.py:1332-1476"]
    end
    
    subgraph "Data Sources"
        NumpyArray["np.ndarray"]
        PandasDF["pd.DataFrame"]
        ScipySparse["scipy.sparse matrices"]
        CupyArray["cupy.ndarray"]
    end
    
    NumpyArray --> DMatrix
    PandasDF --> DMatrix
    ScipySparse --> DMatrix
    CupyArray --> DMatrix
    
    DMatrix --> QuantileDMatrix
    
    style DMatrix fill:#e8e8e8
```

**DMatrix Construction**

The `DMatrix` constructor [python-package/xgboost/core.py:838-1005]() accepts various data types. For large-scale data, `QuantileDMatrix` [python-package/xgboost/core.py:1332-1476]() is preferred as it is optimized for the histogram-based tree method by performing quantile sketching during construction.

**Sources:** [python-package/xgboost/core.py:828-1476]()

### Booster

The `Booster` class [python-package/xgboost/core.py:1665-2763]() wraps a trained XGBoost model and provides methods for prediction, model inspection, and serialization.

**Key Booster Methods:**

| Method | C API Reference | Purpose |
|--------|---------------|---------|
| `update(dtrain, iteration, fobj)` | `XGBoosterUpdateOneIter` | Perform one boosting iteration [python-package/xgboost/core.py:2140-2178]() |
| `predict(data, ...)` | `XGBoosterPredictFromDMatrix` | Generate predictions [python-package/xgboost/core.py:2334-2475]() |
| `save_model(fname)` | `XGBoosterSaveModel` | Serialize model to file [python-package/xgboost/core.py:2020-2059]() |
| `get_score(importance_type)` | `XGBoosterFeatureScore` | Get feature importance scores [python-package/xgboost/core.py:2637-2688]() |

**Sources:** [python-package/xgboost/core.py:1665-2763]()

## Training and Callbacks

The functional training API is centered around the `train()` function [python-package/xgboost/training.py:53-209]().

### train() Function Workflow

1.  **Booster Initialization**: Creates a `Booster` instance using the training data and parameters [python-package/xgboost/training.py:183]().
2.  **Callback Setup**: Wraps provided callbacks into a `CallbackContainer` [python-package/xgboost/training.py:191-193]().
3.  **Training Loop**: Iterates for `num_boost_round`, calling `bst.update()` each iteration [python-package/xgboost/training.py:197-203]().
4.  **Early Stopping**: If enabled, the `EarlyStopping` callback monitors validation metrics and can terminate training early [python-package/xgboost/callback.py:189-190]().

**Sources:** [python-package/xgboost/training.py:53-209](), [python-package/xgboost/callback.py:149-208]()

## Scikit-Learn Integration

The `sklearn.py` module provides wrappers that allow XGBoost to be used as a standard scikit-learn estimator.

```mermaid
graph TB
    subgraph "Estimator Hierarchy"
        XGBModel["XGBModel<br/>Base Class"]
        XGBClassifier["XGBClassifier<br/>Classification"]
        XGBRegressor["XGBRegressor<br/>Regression"]
        XGBRanker["XGBRanker<br/>Ranking"]
    end
    
    XGBModel --> XGBClassifier
    XGBModel --> XGBRegressor
    XGBModel --> XGBRanker
    
    style XGBModel fill:#e8e8e8
```

The `XGBModel` base class [python-package/xgboost/sklearn.py:802-1381]() manages the internal `Booster` and provides the `fit()` and `predict()` methods. It automatically handles the conversion of input data to `DMatrix` or `QuantileDMatrix` based on the `tree_method` [python-package/xgboost/sklearn.py:97-99]().

For details, see [Scikit-Learn Integration](#3.2).

**Sources:** [python-package/xgboost/sklearn.py:802-1758]()

## Visualization and Analysis

XGBoost provides utilities in `plotting.py` for model interpretation:

*   **`plot_importance`**: Visualizes feature importance scores (weight, gain, or cover) [python-package/xgboost/plotting.py:21-150]().
*   **`plot_tree`**: Visualizes individual decision trees using Graphviz [python-package/xgboost/plotting.py:270-305]().
*   **`to_graphviz`**: Converts a tree to a Graphviz object for flexible rendering [python-package/xgboost/plotting.py:154-267]().

For details, see [Visualization and Analysis](#3.4).

**Sources:** [python-package/xgboost/plotting.py:1-305]()

## Distributed Computing

XGBoost supports distributed training via multiple frameworks. The Python package includes specialized logic for:

*   **Dask**: Using `DaskDMatrix` and `dask.train()` for distributed execution on Dask clusters.
*   **Collective Communication**: Using the `collective` module for synchronization across workers [python-package/xgboost/callback.py:26-27]().
*   **Distributed Validation**: Parameters are validated to ensure compatibility with distributed environments (e.g., preventing specific device ordinals) [python-package/xgboost/core.py:134-154]().

For details, see [Distributed Training with Dask](#3.3).

**Sources:** [python-package/xgboost/core.py:134-154](), [python-package/xgboost/callback.py:130-147]()

---

