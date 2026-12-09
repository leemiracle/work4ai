<!-- source: DeepWiki mcp.deepwiki.com · repo deepchecks/deepchecks · page 3 Tabular Module · fetched 2026-11-28 -->

# Tabular Module

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deepchecks/checks.py](deepchecks/checks.py)
- [deepchecks/tabular/checks/__init__.py](deepchecks/tabular/checks/__init__.py)
- [deepchecks/tabular/checks/train_test_validation/__init__.py](deepchecks/tabular/checks/train_test_validation/__init__.py)
- [deepchecks/tabular/context.py](deepchecks/tabular/context.py)
- [deepchecks/tabular/dataset.py](deepchecks/tabular/dataset.py)
- [deepchecks/tabular/deprecation_warnings.py](deepchecks/tabular/deprecation_warnings.py)
- [deepchecks/tabular/metric_utils/scorers.py](deepchecks/tabular/metric_utils/scorers.py)
- [deepchecks/tabular/suites/default_suites.py](deepchecks/tabular/suites/default_suites.py)
- [deepchecks/tabular/utils/validation.py](deepchecks/tabular/utils/validation.py)
- [deepchecks/vision/deprecation_warnings.py](deepchecks/vision/deprecation_warnings.py)
- [docs/source/checks/tabular/train_test_validation/plot_multivariate_drift.py](docs/source/checks/tabular/train_test_validation/plot_multivariate_drift.py)
- [tests/base/dataset_test.py](tests/base/dataset_test.py)
- [tests/base/test_tabular_deprecation_warnings.py](tests/base/test_tabular_deprecation_warnings.py)
- [tests/examples_validation.py](tests/examples_validation.py)
- [tests/nlp/checks/model_evaluation/single_dataset_performance_test.py](tests/nlp/checks/model_evaluation/single_dataset_performance_test.py)
- [tests/tabular/conftest.py](tests/tabular/conftest.py)
- [tests/tabular/suites/test_suites.py](tests/tabular/suites/test_suites.py)
- [tests/tabular/test_dummy_model.py](tests/tabular/test_dummy_model.py)
- [tests/utils/metrics_test.py](tests/utils/metrics_test.py)
- [tests/vision/base/test_suite.py](tests/vision/base/test_suite.py)

</details>



The Tabular Module is a core component of Deepchecks, designed specifically for working with tabular data (data structured in rows and columns). It provides a comprehensive framework for validating both data quality and machine learning models that operate on tabular data.

This documentation covers the key components and architecture of the tabular module. For information about other data types, please refer to the [Vision Module](#4) or [NLP Module](#5).

## Architecture Overview

The Tabular Module is built around several key components that work together to provide data and model validation capabilities.

```mermaid
graph TD
    subgraph "Tabular Module Core Components"
        A["Dataset"] --> B["Context"]
        C["Checks"] --> D["Suites"]
        B --> C
        
        E["Metrics & Scorers"] --> C
        F["Task Types"] --> B
        G["Feature Importance"] --> B
    end
    
    subgraph "Check Categories"
        C --> H["Data Integrity Checks"]
        C --> I["Train-Test Validation Checks"]
        C --> J["Model Evaluation Checks"]
    end
    
    subgraph "External Components"
        K["ML Models"] --> B
        L["Pandas DataFrames"] --> A
    end
```

The module centers around the `Dataset` and `Context` classes that manage data and execution context respectively. Checks and Suites are the validation tools that analyze different aspects of data and models, using various metrics and scorers.

Sources: [deepchecks/tabular/dataset.py](https://github.com/deepchecks/deepchecks), [deepchecks/tabular/context.py](https://github.com/deepchecks/deepchecks), [deepchecks/tabular/suites/default_suites.py](https://github.com/deepchecks/deepchecks)

## Dataset Class

The `Dataset` class is a fundamental data container in the Tabular Module. It wraps pandas DataFrames and adds ML-specific metadata.

```mermaid
classDiagram
    class Dataset {
        +DataFrame data
        +List[Hashable] features
        +List[Hashable] cat_features
        +List[Hashable] numerical_features
        +Hashable label_name
        +Optional[TaskType] label_type
        +Optional[Hashable] index_name
        +Optional[Hashable] datetime_name
        +copy(new_data)
        +sample(n_samples)
        +train_test_split()
        +from_numpy()
        +cast_to_dataset()
    }
```

### Key Features

- **Data Wrapping**: Stores a pandas DataFrame with additional metadata
- **Feature Classification**: Manages lists of features, categorical features, and numerical features
- **Data Handling**: Provides methods for copying, sampling, and splitting data
- **Type Inference**: Can automatically infer categorical features and task type
- **Special Columns**: Supports designation of label, index, and datetime columns

### Initialization

The `Dataset` class can be initialized with a pandas DataFrame and various parameters to specify columns roles and types:

```python
Dataset(df, 
        label=None,  # Label column name or Series
        features=None,  # List of feature column names
        cat_features=None,  # List of categorical feature names
        index_name=None,  # Index column name
        datetime_name=None,  # Date/time column name
        label_type=None)  # Task type: 'binary', 'multiclass', or 'regression'
```

Sources: [deepchecks/tabular/dataset.py:39-442](https://github.com/deepchecks/deepchecks), [tests/base/dataset_test.py:25-79](https://github.com/deepchecks/deepchecks)

## Context Class

The `Context` class manages the execution environment for checks and suites. It holds datasets, models, and related properties, ensuring they're compatible and properly validated.

```mermaid
classDiagram
    class Context {
        +Dataset train
        +Dataset test
        +BasicModel model
        +TaskType task_type
        +List model_classes
        +List observed_classes
        +Series feature_importance
        +validate_model()
        +assert_classification_task()
        +assert_regression_task()
        +get_scorers()
        +get_single_scorer()
    }
    
    class _DummyModel {
        +DataFrame predictions
        +DataFrame probas
        +predict()
        +predict_proba()
    }
    
    Context --> _DummyModel: Creates if needed
```

### Key Responsibilities

- **Data Management**: Holds train and test datasets
- **Model Access**: Provides validated access to the model
- **Task Inference**: Determines task type (classification/regression)
- **Model Evaluation**: Provides scorers for model performance evaluation
- **Validation**: Ensures compatibility between datasets and models

### Dummy Model Support

The `Context` includes a `_DummyModel` class that enables working with pre-calculated predictions and probabilities instead of an actual model object.

Sources: [deepchecks/tabular/context.py:11-411](https://github.com/deepchecks/deepchecks), [tests/tabular/test_dummy_model.py:30-230](https://github.com/deepchecks/deepchecks)

## Checks and Suites

Checks and Suites are the primary validation tools in the Tabular Module.

### Check Categories

```mermaid
graph TD
    subgraph "Tabular Checks"
        A["BaseCheck"] --> B["SingleDatasetCheck"]
        A --> C["TrainTestCheck"]
        A --> D["ModelOnlyCheck"]
        
        B --> E["Data Integrity Checks"]
        C --> F["Train-Test Validation Checks"]
        D --> G["Model Evaluation Checks"]
        
        E --> E1["IsSingleValue"]
        E --> E2["MixedNulls"]
        E --> E3["DataDuplicates"]
        E --> E4["StringMismatch"]
        
        F --> F1["FeatureDrift"]
        F --> F2["LabelDrift"]
        F --> F3["MultivariateDrift"]
        F --> F4["NewLabelTrainTest"]
        
        G --> G1["TrainTestPerformance"]
        G --> G2["RocReport"]
        G --> G3["SimpleModelComparison"]
        G --> G4["WeakSegmentsPerformance"]
    end
```

### Default Suites

The Tabular Module provides several pre-built suites for common validation scenarios:

1. **Data Integrity Suite**: Detects integrity issues within a single dataset
2. **Train Test Validation Suite**: Validates the correctness of train-test split
3. **Model Evaluation Suite**: Evaluates model performance across metrics and segments
4. **Production Suite**: Combines critical checks for production models
5. **Full Suite**: Comprehensive validation with all default checks

Each suite can be customized by modifying its checks or conditions.

Sources: [deepchecks/tabular/suites/default_suites.py:13-431](https://github.com/deepchecks/deepchecks), [deepchecks/tabular/checks/__init__.py:12-86](https://github.com/deepchecks/deepchecks), [tests/tabular/suites/test_suites.py:11-225](https://github.com/deepchecks/deepchecks)

## Metrics and Scoring

The Tabular Module includes a comprehensive set of metrics and scorers for evaluating model performance.

```mermaid
classDiagram
    class DeepcheckScorer {
        +scorer
        +model_classes
        +observed_classes
        +name
        +run_on_data_and_label()
        +run_on_pred()
        +score_perfect()
        +validate_fitting()
    }
    
    class TaskType {
        <<enumeration>>
        BINARY
        MULTICLASS
        REGRESSION
    }
    
    DeepcheckScorer --> TaskType
```

### Scorer Types

The module provides default scorers for different task types:

| Task Type | Default Scorers |
|-----------|----------------|
| Binary Classification | Accuracy, Precision, Recall |
| Multiclass Classification | Accuracy, Precision - Macro Average, Recall - Macro Average |
| Regression | Neg RMSE, Neg MAE, R2 |

Additional scorers include:
- Per-class metrics (F1, Precision, Recall)
- Error rates (False Positive Rate, False Negative Rate)
- AUC and calibration metrics
- Regression error metrics

### Initialization and Usage

Scorers are typically initialized and used through the `Context` class:

```python
# Get default scorers for the current task
scorers = context.get_scorers()

# Get a specific scorer
scorer = context.get_single_scorer()

# Run scorer on model and dataset
score = scorer(model, dataset)
```

Sources: [deepchecks/tabular/metric_utils/scorers.py:11-487](https://github.com/deepchecks/deepchecks), [tests/utils/metrics_test.py:11-230](https://github.com/deepchecks/deepchecks)

## Data Flow and Execution

This diagram illustrates how data and models flow through the Tabular Module during check execution:

```mermaid
sequenceDiagram
    participant User
    participant Suite
    participant Check
    participant Context
    participant Dataset
    participant Model
    
    User->>Suite: run(train_dataset, test_dataset, model)
    Suite->>Context: create(train_dataset, test_dataset, model)
    
    loop For each check in suite
        Suite->>Check: run(context)
        Check->>Context: get datasets, model, task_type
        Context->>Dataset: get features, labels
        Context->>Model: predict/predict_proba
        Check->>Check: compute metrics
        Check-->>Suite: return CheckResult
    end
    
    Suite-->>User: return SuiteResult
```

Sources: [deepchecks/tabular/context.py:160-411](https://github.com/deepchecks/deepchecks), [tests/vision/base/test_suite.py:11-285](https://github.com/deepchecks/deepchecks)

## Task Type Detection

The Tabular Module automatically determines whether a dataset represents a binary classification, multiclass classification, or regression task.

Task type detection follows this hierarchy:
1. Use explicitly specified `label_type` if provided
2. Infer from `model_classes` if available
3. Analyze label values to determine task type

| Task Type | Detection Criteria |
|-----------|-------------------|
| Binary | Two unique classes |
| Multiclass | More than two distinct classes |
| Regression | Continuous numeric values |

Sources: [deepchecks/tabular/context.py:235-244](https://github.com/deepchecks/deepchecks), [deepchecks/tabular/dataset.py:486-494](https://github.com/deepchecks/deepchecks)

## Model Integration

The Tabular Module integrates with various ML model types:

- **Scikit-learn** models and compatible APIs
- **XGBoost**, **LightGBM**, and **CatBoost** models
- **Custom models** that implement predict/predict_proba methods
- **Pre-calculated predictions** through the `_DummyModel` interface

Models are validated to ensure:
1. They can predict on the provided datasets
2. Their output format is compatible with the task type
3. When used with probability-based metrics, they provide proper probabilities

Sources: [deepchecks/tabular/context.py:41-159](https://github.com/deepchecks/deepchecks), [deepchecks/tabular/utils/validation.py:11-128](https://github.com/deepchecks/deepchecks)

## Feature Importance

Feature importance plays a key role in several checks. The Tabular Module supports multiple methods for obtaining feature importance:

1. **User-provided** feature importance
2. **Model-based** feature importance (if the model has a feature_importances_ or coef_ attribute)
3. **Permutation-based** feature importance (calculated if other methods are unavailable)

Feature importance is used for:
- Identifying unused features
- Prioritizing features in drift detection
- Visualizing key features in check results

Sources: [deepchecks/tabular/context.py:319-352](https://github.com/deepchecks/deepchecks)

---

