<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/tabfm · page 5 Benchmarking and Results · fetched 2026-11-24 -->

# Benchmarking and Results

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/tabarena_classification_example.py](examples/tabarena_classification_example.py)
- [examples/tabarena_regression_example.py](examples/tabarena_regression_example.py)
- [results/.gitkeep](results/.gitkeep)
- [results/tabfm-ensemble-jax-tpu-tabarena-classification.parquet](results/tabfm-ensemble-jax-tpu-tabarena-classification.parquet)
- [results/tabfm-ensemble-jax-tpu-tabarena-regression.parquet](results/tabfm-ensemble-jax-tpu-tabarena-regression.parquet)
- [results/tabfm-jax-tpu-tabarena-classification.parquet](results/tabfm-jax-tpu-tabarena-classification.parquet)
- [results/tabfm-jax-tpu-tabarena-regression.parquet](results/tabfm-jax-tpu-tabarena-regression.parquet)

</details>



This page provides a technical overview of the TabArena benchmarking suite, the evaluation methodologies used for TabFM, and the interpretation of pre-computed results stored within the repository.

## TabArena Benchmarking Suite

TabArena is the primary evaluation framework for TabFM, consisting of curated tasks from OpenML designed to test tabular model performance across diverse domains. The benchmarking logic is demonstrated in the `examples/` directory through scripts that interface with OpenML to fetch specific task IDs, splits, and metadata.

### Data Flow for Benchmarking
The evaluation process follows a structured pipeline from raw OpenML data to final performance metrics.

**TabArena Evaluation Pipeline**
```mermaid
graph TD
    subgraph "OpenML Data Layer"
        TaskID["TASK_ID (e.g., 363685)"] --> Task["openml.tasks.get_task()"]
        Task --> Dataset["task.get_dataset()"]
        Dataset --> Splits["task.download_split()"]
    end

    subgraph "TabFM Processing"
        Splits --> Fold0["Fold 0 / Repeat 0"]
        Fold0 --> Fit["clf.fit(X_train, y_train)"]
        Fit --> Predict["clf.predict_proba(X_test)"]
    end

    subgraph "Metric Calculation"
        Predict --> Metrics["sklearn.metrics"]
        Metrics --> ROC["ROC AUC"]
        Metrics --> LL["Log Loss"]
        Metrics --> RMSE["RMSE"]
    end

    Fit -.-> |"Internal"| Enc["CategoricalOrdinalEncoder"]
```
Sources: [examples/tabarena_classification_example.py:34-56](), [examples/tabarena_regression_example.py:35-59]()

## Evaluation Metrics

TabFM is evaluated using standard industry metrics to ensure comparability with other tabular models (e.g., XGBoost, CatBoost).

### Classification Metrics
For classification tasks, TabFM focuses on probability-based metrics:
*   **ROC AUC**: For binary classification, the second sorted label is treated as the positive class [examples/tabarena_classification_example.py:75-79](). For multiclass, a "one-vs-rest" (OvR) macro-averaged AUC is calculated [examples/tabarena_classification_example.py:81-83]().
*   **Log Loss**: Evaluates the quality of predicted probabilities against the ground truth labels [examples/tabarena_classification_example.py:74-74]().

### Regression Metrics
For regression tasks, the suite reports:
*   **RMSE (Root Mean Squared Error)**: The primary error metric [examples/tabarena_regression_example.py:72-72]().
*   **R² (Coefficient of Determination)**: Measures the proportion of variance explained [examples/tabarena_regression_example.py:73-73]().
*   **MAE (Mean Absolute Error)**: Provides a linear error scale [examples/tabarena_regression_example.py:73-73]().

## Pre-computed Results (`results/`)

The repository contains pre-computed performance data in Apache Parquet format. These files represent the performance of TabFM v1.0.0 across the full TabArena suite.

### Result File Schema
The result files (e.g., `results/tabfm-jax-tpu-tabarena-classification.parquet`) contain the following columns:
*   `dataset`: The name of the OpenML dataset [results/tabfm-jax-tpu-tabarena-classification.parquet:2-2]().
*   `fold`: The cross-validation fold index [results/tabfm-jax-tpu-tabarena-classification.parquet:4-4]().
*   `method`: The preset used (`TabFM` for default or `TabFM-Ensemble`) [results/tabfm-ensemble-jax-tpu-tabarena-classification.parquet:5-5]().
*   `metric`: The specific metric being reported (e.g., `roc_auc`, `log_loss`, `rmse`) [results/tabfm-jax-tpu-tabarena-classification.parquet:19-19]().
*   `metric_error`: The numerical value of the metric [results/tabfm-jax-tpu-tabarena-classification.parquet:23-23]().
*   `problem_type`: Either `binary`, `multiclass`, or `regression` [results/tabfm-jax-tpu-tabarena-classification.parquet:20-20]().

### Key Result Variants
The results are partitioned by backend, hardware, and model configuration:

| File Pattern | Description |
| :--- | :--- |
| `tabfm-jax-tpu-...` | Results using the JAX backend on TPU hardware. |
| `tabfm-ensemble-...` | Results utilizing the `.ensemble()` preset (feature crosses, SVD, and NNLS weighting). |
| `...-classification.parquet` | Metrics for classification tasks (ROC AUC, Log Loss). |
| `...-regression.parquet` | Metrics for regression tasks (RMSE). |

Sources: [results/tabfm-jax-tpu-tabarena-classification.parquet:1-25](), [results/tabfm-ensemble-jax-tpu-tabarena-regression.parquet:1-12]()

## Reproducing Benchmarks

Users can reproduce specific benchmarks using the provided example scripts. These scripts demonstrate how to load a specific fold from OpenML and compare the "default" preset against the "ensemble" preset.

### Implementation Logic
The `run_example` function in the benchmarking scripts handles the end-to-end evaluation for a single task:

1.  **Model Loading**: Loads the model for the specified backend (JAX or PyTorch) [examples/tabarena_classification_example.py:97-102]().
2.  **Data Loading**: Fetches the specific fold (Repeat 0, Fold 0) from OpenML [examples/tabarena_classification_example.py:104-104]().
3.  **Default Evaluation**: Initializes `TabFMClassifier` (or `TabFMRegressor`) with default settings and runs the `_evaluate` helper [examples/tabarena_classification_example.py:107-110]().
4.  **Ensemble Evaluation**: Initializes the model via the `.ensemble()` class method, which enables feature engineering and calibration [examples/tabarena_classification_example.py:111-114]().

**Entity Mapping: Benchmarking Script to API**
```mermaid
graph LR
    subgraph "Script: tabarena_classification_example.py"
        Run["run_example()"]
        Eval["_evaluate()"]
    end

    subgraph "Core API: classifier_and_regressor.py"
        Clf["TabFMClassifier"]
        Ens["TabFMClassifier.ensemble()"]
    end

    subgraph "Data Source"
        OML["OpenML Task 363685"]
    end

    Run --> OML
    Run --> Clf
    Run --> Ens
    Eval --> Clf
    Eval --> Ens
```
Sources: [examples/tabarena_classification_example.py:59-84](), [examples/tabarena_classification_example.py:87-115]()

### Hardware and Compilation
When running these benchmarks for the first time, JAX will perform AOT (Ahead-of-Time) compilation for the `_predict_step_fn`. This may take several minutes depending on the CPU/GPU/TPU capabilities [examples/tabarena_classification_example.py:121-122](). Subsequent runs on the same hardware with the same input shapes will be significantly faster.

Sources: [examples/tabarena_classification_example.py:1-128](), [examples/tabarena_regression_example.py:1-117](), [results/tabfm-jax-tpu-tabarena-classification.parquet:1-31]()

---

