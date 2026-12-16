<!-- source: DeepWiki mcp.deepwiki.com · repo scikit-learn/scikit-learn · page 5 Model Evaluation & Selection · fetched 2026-11-19 -->

# Model Evaluation & Selection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/modules/cross_validation.rst](doc/modules/cross_validation.rst)
- [doc/modules/grid_search.rst](doc/modules/grid_search.rst)
- [doc/modules/model_evaluation.rst](doc/modules/model_evaluation.rst)
- [doc/visualizations.rst](doc/visualizations.rst)
- [doc/whats_new/upcoming_changes/sklearn.model_selection/34250.api.rst](doc/whats_new/upcoming_changes/sklearn.model_selection/34250.api.rst)
- [doc/whats_new/v1.5.rst](doc/whats_new/v1.5.rst)
- [sklearn/metrics/__init__.py](sklearn/metrics/__init__.py)
- [sklearn/metrics/_classification.py](sklearn/metrics/_classification.py)
- [sklearn/metrics/_ranking.py](sklearn/metrics/_ranking.py)
- [sklearn/metrics/_scorer.py](sklearn/metrics/_scorer.py)
- [sklearn/metrics/tests/test_classification.py](sklearn/metrics/tests/test_classification.py)
- [sklearn/metrics/tests/test_ranking.py](sklearn/metrics/tests/test_ranking.py)
- [sklearn/metrics/tests/test_score_objects.py](sklearn/metrics/tests/test_score_objects.py)
- [sklearn/model_selection/_search.py](sklearn/model_selection/_search.py)
- [sklearn/model_selection/_search_successive_halving.py](sklearn/model_selection/_search_successive_halving.py)
- [sklearn/model_selection/_split.py](sklearn/model_selection/_split.py)
- [sklearn/model_selection/_validation.py](sklearn/model_selection/_validation.py)
- [sklearn/model_selection/tests/test_search.py](sklearn/model_selection/tests/test_search.py)
- [sklearn/model_selection/tests/test_split.py](sklearn/model_selection/tests/test_split.py)
- [sklearn/model_selection/tests/test_successive_halving.py](sklearn/model_selection/tests/test_successive_halving.py)
- [sklearn/model_selection/tests/test_validation.py](sklearn/model_selection/tests/test_validation.py)

</details>



## Purpose and Scope

This document covers the systems in scikit-learn for evaluating model performance and selecting optimal hyperparameters. The model evaluation & selection subsystem provides tools for:

1.  **Scoring models** using predefined or custom metrics.
2.  **Cross-validation** to estimate generalization performance.
3.  **Hyperparameter search** via grid search, randomized search, or successive halving.

For detailed information about individual metrics and their implementations, see [Metrics & Scoring](#5.1). For cross-validation strategies and splitters, see [Cross-Validation](#5.2). For hyperparameter tuning, see [Hyperparameter Search](#5.3). For pairwise metrics, see [Pairwise Metrics and Distance Computation](#5.4). For model interpretation tools, see [Model Inspection](#5.5).

---

## Overview Architecture

The model evaluation & selection system consists of interconnected subsystems that work together to provide a complete workflow from model training to hyperparameter optimization.

### System Architecture

```mermaid
graph TB
    subgraph "User Interface"
        CrossValScore["cross_val_score()"]
        CrossValidate["cross_validate()"]
        GridSearchCV["GridSearchCV"]
        RandomSearchCV["RandomizedSearchCV"]
    end
    
    subgraph "Scoring System"
        CheckScoring["check_scoring()"]
        MakeScorer["make_scorer()"]
        BaseScorer["_BaseScorer"]
        MultimetricScorer["_MultimetricScorer"]
        ScorersRegistry["get_scorer_names()"]
    end
    
    subgraph "Cross-Validation Engine"
        FitAndScore["_fit_and_score()"]
        CheckCV["check_cv()"]
        ProcessRouting["process_routing()"]
    end
    
    subgraph "CV Splitters"
        KFold["KFold"]
        StratifiedKFold["StratifiedKFold"]
        GroupKFold["GroupKFold"]
        ShuffleSplit["ShuffleSplit"]
    end
    
    subgraph "Hyperparameter Tools"
        ParameterGrid["ParameterGrid"]
        ParameterSampler["ParameterSampler"]
        BaseSearchCV["BaseSearchCV"]
    end
    
    CrossValScore --> CheckScoring
    CrossValidate --> CheckScoring
    CrossValidate --> CheckCV
    CrossValidate --> FitAndScore
    
    GridSearchCV --> BaseSearchCV
    RandomSearchCV --> BaseSearchCV
    BaseSearchCV --> CheckScoring
    BaseSearchCV --> CheckCV
    BaseSearchCV --> FitAndScore
    
    CheckScoring --> ScorersRegistry
    CheckScoring --> BaseScorer
    CheckScoring --> MultimetricScorer
    MakeScorer --> BaseScorer
    
    CheckCV --> KFold
    CheckCV --> StratifiedKFold
    CheckCV --> GroupKFold
    
    GridSearchCV --> ParameterGrid
    RandomSearchCV --> ParameterSampler
    
    FitAndScore --> ProcessRouting
```

Sources: [sklearn/model_selection/_validation.py:101-117](), [sklearn/model_selection/_search.py:440-485](), [sklearn/metrics/_scorer.py:115-132](), [sklearn/model_selection/_split.py:38-56]()

---

## Scoring System Architecture

The scoring system normalizes the interface for evaluating model performance. All scorers follow the convention that **higher values are better** [sklearn/metrics/_classification.py:1-8]().

### Scoring Components

```mermaid
graph TB
    subgraph "User API"
        StringNames["String names<br/>'accuracy', 'roc_auc', etc"]
        CustomCallable["Custom callable<br/>scorer(estimator, X, y)"]
        MakeScorerCall["make_scorer(metric_func,<br/>greater_is_better,<br/>response_method)"]
    end
    
    subgraph "Normalization Layer"
        CheckScoring["check_scoring(estimator,<br/>scoring, raise_exc)"]
        CheckMultimetric["_check_multimetric_scoring()"]
    end
    
    subgraph "Scorer Objects"
        BaseScorer["_BaseScorer<br/>response_method handling"]
        MultimetricScorerClass["_MultimetricScorer<br/>Efficient caching"]
    end
    
    subgraph "Registry"
        ScorersDict["get_scorer_names()"]
    end
    
    subgraph "Metric Functions"
        AccuracyScore["accuracy_score()"]
        RocAucScore["roc_auc_score()"]
        LogLoss["log_loss()"]
        R2Score["r2_score()"]
    end
    
    StringNames --> CheckScoring
    CustomCallable --> CheckScoring
    MakeScorerCall --> BaseScorer
    
    CheckScoring --> ScorersDict
    CheckScoring --> CheckMultimetric
    CheckMultimetric --> MultimetricScorerClass
    
    BaseScorer --> AccuracyScore
    BaseScorer --> RocAucScore
    BaseScorer --> LogLoss
    BaseScorer --> R2Score
```

Sources: [sklearn/metrics/_scorer.py:260-395](), [sklearn/metrics/_scorer.py:115-185](), [sklearn/metrics/_classification.py:1-8]()

### Key Classes and Functions

| Component | Location | Purpose |
| :--- | :--- | :--- |
| `check_scoring()` | [sklearn/metrics/_scorer.py:260-395]() | Normalizes scoring parameter to a scorer object. |
| `make_scorer()` | [sklearn/metrics/_scorer.py:652-807]() | Creates a custom scorer from a metric function. |
| `_BaseScorer` | [sklearn/metrics/_scorer.py:169-258]() | Internal base for scorers that handle `response_method`. |
| `_MultimetricScorer` | [sklearn/metrics/_scorer.py:115-185]() | Evaluates multiple metrics efficiently using prediction caching. |
| `get_scorer_names()` | [sklearn/metrics/_scorer.py:39]() | Returns the list of all available predefined scorers. |

### Scorer Response Methods

The scoring system handles different prediction methods (probabilities, decision scores, or hard labels) via `response_method` [sklearn/metrics/_scorer.py:169-228]().

```mermaid
graph LR
    Estimator["Estimator"]
    
    subgraph "Response Priority"
        ResponseMethod["response_method list<br/>e.g., ['decision_function',<br/>'predict_proba', 'predict']"]
    end
    
    subgraph "Estimator Methods"
        DecisionFunction["decision_function()"]
        PredictProba["predict_proba()"]
        Predict["predict()"]
    end
    
    subgraph "Output"
        Predictions["Predictions/Scores"]
    end
    
    ResponseMethod --> DecisionFunction
    ResponseMethod --> PredictProba
    ResponseMethod --> Predict
    
    DecisionFunction --> Predictions
    PredictProba --> Predictions
    Predict --> Predictions
    
    Estimator --> DecisionFunction
    Estimator --> PredictProba
    Estimator --> Predict
```

Sources: [sklearn/metrics/_scorer.py:92-104](), [sklearn/utils/_response.py:77-105]()

---

## Cross-Validation Framework

The cross-validation framework evaluates models by splitting data, training on subsets, and computing scores on held-out data [sklearn/model_selection/_validation.py:1-4]().

### Cross-Validation Components

```mermaid
graph TB
    subgraph "Entry Points"
        CVScore["cross_val_score(estimator,<br/>X, y, cv, scoring)"]
        CVValidate["cross_validate(estimator,<br/>X, y, cv, scoring,<br/>return_train_score)"]
        CVPredict["cross_val_predict(estimator,<br/>X, y, cv, method)"]
    end
    
    subgraph "Validation Layer"
        CheckCV["check_cv(cv, y, classifier)"]
        IndexableCheck["indexable(X, y, groups)"]
    end
    
    subgraph "Core Engine"
        FitAndScore["_fit_and_score(estimator,<br/>X, y, scorer, train,<br/>test, parameters,<br/>fit_params)"]
    end
    
    subgraph "Parallel Execution"
        ParallelObj["Parallel(n_jobs,<br/>pre_dispatch)"]
        DelayedCall["delayed(_fit_and_score)"]
    end
    
    CVScore --> CheckCV
    CVValidate --> CheckCV
    CVValidate --> IndexableCheck
    CVValidate --> ParallelObj
    
    ParallelObj --> DelayedCall
    DelayedCall --> FitAndScore
```

Sources: [sklearn/model_selection/_validation.py:101-424](), [sklearn/model_selection/_validation.py:667-915]()

### The _fit_and_score Function

The `_fit_and_score()` function is the internal workhorse for cross-validation. It handles a single fold: splitting data, fitting the model, and computing scores [sklearn/model_selection/_validation.py:667-915]().

### CV Splitter Hierarchy

| Category | Splitters | Purpose |
| :--- | :--- | :--- |
| **Basic** | `KFold`, `ShuffleSplit` | General purpose i.i.d. data splitting. |
| **Stratified** | `StratifiedKFold`, `StratifiedShuffleSplit` | Preserves class proportions in folds. |
| **Grouped** | `GroupKFold`, `GroupShuffleSplit` | Ensures same group isn't in both train and test. |
| **Leave-P** | `LeaveOneOut`, `LeavePOut`, `LeaveOneGroupOut` | Exhaustive or high-fold count splitting. |

Sources: [sklearn/model_selection/_split.py:38-56](), [sklearn/model_selection/_split.py:171-215]()

---

## Hyperparameter Search

The hyperparameter search system automates finding optimal model parameters through systematic exploration [sklearn/model_selection/_search.py:1-4]().

### Search Architecture

```mermaid
graph TB
    subgraph "Search Classes"
        GridSearchCV["GridSearchCV(estimator,<br/>param_grid, scoring,<br/>cv, refit)"]
        RandomizedSearchCV["RandomizedSearchCV(estimator,<br/>param_distributions,<br/>n_iter, scoring, cv)"]
    end
    
    subgraph "Base Implementation"
        BaseSearchCV["BaseSearchCV<br/>score(), predict()<br/>best_estimator_<br/>cv_results_"]
    end
    
    subgraph "Parameter Generation"
        ParameterGrid["ParameterGrid(param_grid)"]
        ParameterSampler["ParameterSampler(param_distributions,<br/>n_iter)"]
    end
    
    GridSearchCV --> BaseSearchCV
    RandomizedSearchCV --> BaseSearchCV
    
    GridSearchCV --> ParameterGrid
    RandomizedSearchCV --> ParameterSampler
```

Sources: [sklearn/model_selection/_search.py:67-151](), [sklearn/model_selection/_search.py:220-354]()

### Successive Halving
Scikit-learn also provides `HalvingGridSearchCV` and `HalvingRandomSearchCV` for more efficient searches by iteratively discarding poorly performing candidates on small data subsets [sklearn/model_selection/_search_successive_halving.py]().

---

## Metadata Routing

Scikit-learn supports a metadata routing system to pass parameters like `sample_weight` or `groups` through meta-estimators and validation functions [sklearn/model_selection/_validation.py:42-48]().

**Routing Mechanism:**
- `MetadataRouter` and `process_routing` manage parameter forwarding [sklearn/model_selection/_validation.py:47]().
- Consumers must request metadata via `set_{method}_request` methods [sklearn/model_selection/_split.py:114]().

---

## Error Handling and Performance

### Parallel Execution
Parallelization is handled via `joblib`. The `n_jobs` parameter determines the number of concurrent processes, and `pre_dispatch` controls memory consumption by limiting the number of tasks sent to workers [sklearn/model_selection/_validation.py:186-191]().

### Error Handling
The `error_score` parameter in cross-validation and search classes allows the system to catch fit failures and return a specified value (like `np.nan`) instead of crashing the entire process [sklearn/model_selection/_validation.py:116]().

Sources: [sklearn/model_selection/_validation.py:101-117](), [sklearn/model_selection/_search.py:854-967]()

---

